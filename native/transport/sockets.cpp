#include "sockets.hpp"

#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <winsock2.h>
#include <ws2tcpip.h>
#else
#include <arpa/inet.h>
#include <cerrno>
#include <netdb.h>
#include <netinet/tcp.h>
#include <fcntl.h>
#include <poll.h>
#include <sys/socket.h>
#include <unistd.h>
#endif

#include <ares.h>
#include <curl/curl.h>
#include <nlohmann/json.hpp>
#include <openssl/err.h>
#include <openssl/pem.h>
#include <openssl/ssl.h>

#include <algorithm>
#include <array>
#include <charconv>
#include <chrono>
#include <condition_variable>
#include <filesystem>
#include <fstream>
#include <mutex>
#include <set>
#include <stdexcept>
#include <thread>
#include <unordered_map>
#include <utility>

namespace tripol {
namespace {

using Json = nlohmann::json;
using Clock = std::chrono::steady_clock;
using namespace std::chrono_literals;
constexpr size_t limit = 8192;
constexpr size_t slots = 16;
constexpr std::string_view hex_digits = "0123456789abcdef";
#ifdef _WIN32
constexpr short connect_failed = 8;
#endif

#ifdef _WIN32
constexpr int send_flags = 0;
constexpr int half_close = SD_SEND;
using AddressSize = int;
void close_socket(curl_socket_t fd) { closesocket(fd); }
int last_socket_error() { return WSAGetLastError(); }
bool pending(int error) { return error == WSAEWOULDBLOCK || error == WSAEINPROGRESS; }
bool interrupted(int error) { return error == WSAEINTR; }
#else
constexpr int send_flags = MSG_NOSIGNAL;
constexpr int half_close = SHUT_WR;
using AddressSize = socklen_t;
void close_socket(curl_socket_t fd) { close(fd); }
int last_socket_error() { return errno; }
bool pending(int error) { return error == EAGAIN || error == EWOULDBLOCK || error == EINPROGRESS; }
bool interrupted(int error) { return error == EINTR; }
#endif

struct SocketSystem {
    SocketSystem() {
#ifdef _WIN32
        WSADATA data{};
        if (WSAStartup(MAKEWORD(2, 2), &data) != 0) throw std::runtime_error("socket_startup");
#endif
    }
    ~SocketSystem() {
#ifdef _WIN32
        WSACleanup();
#endif
    }
};

struct Socket {
    curl_socket_t value = CURL_SOCKET_BAD;
    Socket() = default;
    Socket(const Socket&) = delete;
    Socket& operator=(const Socket&) = delete;
    ~Socket() { reset(); }
    void reset() {
        if (value != CURL_SOCKET_BAD) close_socket(value);
        value = CURL_SOCKET_BAD;
    }
};

std::string result(std::string_view error, std::string_view data = {}) {
    return Json{{"error", error}, {"data", data}}.dump();
}

std::string decode_hex(std::string_view raw) {
    if (raw.size() % 2 != 0 || raw.size() > limit * 2) throw std::runtime_error("invalid_data");
    std::string output;
    output.reserve(raw.size() / 2);
    for (size_t i = 0; i < raw.size(); i += 2) {
        auto high = hex_digits.find(raw[i]);
        auto low = hex_digits.find(raw[i + 1]);
        if (high == std::string_view::npos || low == std::string_view::npos) throw std::runtime_error("invalid_data");
        output += static_cast<char>(high * 16 + low);
    }
    return output;
}

std::string encode_hex(std::string_view data) {
    std::string output;
    output.reserve(data.size() * 2);
    for (unsigned char byte : data) {
        output += hex_digits[byte >> 4];
        output += hex_digits[byte & 15];
    }
    return output;
}

enum class JobState { Connecting, Sending, Receiving, Done };

struct Job {
    Socket socket;
    JobState state = JobState::Connecting;
    Clock::time_point deadline;
    std::string input, output, reason;
    size_t written = 0;
    bool udp, hex;
    bool cancel = false, drop = false;

    explicit Job(std::string_view payload) {
        const auto request = Json::parse(payload, [](int depth, Json::parse_event_t, Json&) {
            if (depth > 4) throw std::runtime_error("invalid_request");
            return true;
        });
        auto mode = request.at("kind").get<std::string>();
        if (mode != "udp" && mode != "tcp") throw std::runtime_error("invalid_request");
        udp = mode == "udp";
        const auto port = request.at("port").get<int64_t>();
        const auto timeout = request.at("timeout").get<int64_t>();
        if (!request["port"].is_number_integer() || !request["timeout"].is_number_integer() ||
            port < 1 || port > 65535 || timeout < 1 || timeout > 60000) throw std::runtime_error("invalid_limits");
        deadline = Clock::now() + std::chrono::milliseconds(timeout);
        auto address = request.at("address").get<std::string>();
        if (address.empty() || address.size() > 45 || address.find('\0') != std::string::npos) {
            throw std::runtime_error("invalid_address");
        }
        hex = request.value("hex", false);
        input = request.at("data").get<std::string>();
        if (hex) input = decode_hex(input);
        if (input.size() > limit) throw std::runtime_error("data_limit");

        sockaddr_in ipv4{};
        sockaddr_in6 ipv6{};
        const sockaddr* target = nullptr;
        AddressSize length = 0;
        if (inet_pton(AF_INET, address.c_str(), &ipv4.sin_addr) == 1) {
            ipv4.sin_family = AF_INET;
            ipv4.sin_port = htons(static_cast<uint16_t>(port));
            target = reinterpret_cast<const sockaddr*>(&ipv4);
            length = sizeof(ipv4);
        } else if (inet_pton(AF_INET6, address.c_str(), &ipv6.sin6_addr) == 1) {
            ipv6.sin6_family = AF_INET6;
            ipv6.sin6_port = htons(static_cast<uint16_t>(port));
            target = reinterpret_cast<const sockaddr*>(&ipv6);
            length = sizeof(ipv6);
        } else throw std::runtime_error("invalid_address");

        const int type = udp ? SOCK_DGRAM : SOCK_STREAM;
#ifdef _WIN32
        socket.value = ::socket(target->sa_family, type, 0);
        u_long nonblock = 1;
        if (socket.value == CURL_SOCKET_BAD || ioctlsocket(socket.value, FIONBIO, &nonblock) != 0) {
            throw std::runtime_error("socket_open");
        }
#else
        socket.value = ::socket(target->sa_family, type | SOCK_CLOEXEC | SOCK_NONBLOCK, 0);
        if (socket.value == CURL_SOCKET_BAD) throw std::runtime_error("socket_open");
#endif
        if (connect(socket.value, target, length) == 0) state = JobState::Sending;
        else {
            const auto error = last_socket_error();
            if (!pending(error) && !interrupted(error)) finish("connect");
        }
    }

    void finish(std::string why = {}) {
        reason = std::move(why);
        state = JobState::Done;
        socket.reset();
    }

    void advance() {
        if (state == JobState::Connecting) {
            int error = 0;
            AddressSize size = sizeof(error);
#ifdef _WIN32
            auto* contents = reinterpret_cast<char*>(&error);
#else
            auto* contents = &error;
#endif
            if (getsockopt(socket.value, SOL_SOCKET, SO_ERROR, contents, &size) != 0 || error) {
                finish("connect");
                return;
            }
            state = JobState::Sending;
        }
        if (state == JobState::Sending) {
            const auto count = static_cast<int>(input.size() - written);
            if (udp || count) {
                auto sent = send(socket.value, input.data() + written, count, send_flags);
                if (sent < 0) {
                    const auto error = last_socket_error();
                    if (!pending(error) && !interrupted(error)) finish("send");
                    return;
                }
                written += static_cast<size_t>(sent);
                if (written != input.size()) {
                    if (udp || sent == 0) finish("send");
                    return;
                }
            }
            if (!udp && shutdown(socket.value, half_close) != 0) {
                finish("shutdown");
                return;
            }
            state = JobState::Receiving;
            return;
        }
        std::array<char, limit + 1> buffer;
        auto received = recv(socket.value, buffer.data(), static_cast<int>(buffer.size()), 0);
        if (received < 0) {
            const auto error = last_socket_error();
#ifdef _WIN32
            if (error == WSAEMSGSIZE) { finish("data_limit"); return; }
#endif
            if (!pending(error) && !interrupted(error)) finish("receive");
            return;
        }
        if (static_cast<size_t>(received) > limit - output.size()) finish("data_limit");
        else {
            output.append(buffer.data(), received);
            if (udp || received == 0) finish();
        }
    }

    std::string response() const {
        if (!reason.empty()) return result(reason);
        if (hex) return result("", encode_hex(output));
        if (output.find('\0') != std::string::npos) return result("binary_response");
        try {
            return result("", output);
        } catch (const Json::exception&) {
            return result("binary_response");
        }
    }
};

uint64_t task_id(std::string_view payload) {
    uint64_t id = 0;
    const auto parsed = std::from_chars(payload.data(), payload.data() + payload.size(), id);
    return parsed.ec == std::errc() && parsed.ptr == payload.data() + payload.size() ? id : 0;
}

bool nonblocking(curl_socket_t descriptor) {
#ifdef _WIN32
    u_long enabled = 1;
    return ioctlsocket(descriptor, FIONBIO, &enabled) == 0;
#else
    const auto flags = fcntl(descriptor, F_GETFL);
    return flags >= 0 && fcntl(descriptor, F_SETFL, flags | O_NONBLOCK) == 0 &&
           fcntl(descriptor, F_SETFD, FD_CLOEXEC) == 0;
#endif
}

using Addresses = std::unique_ptr<addrinfo, decltype(&freeaddrinfo)>;
Addresses addresses(std::string const& host, std::string const& port, int flags, int type = SOCK_STREAM) {
    if (host.empty() || host.size() > 253 || host.find('\0') != host.npos) return {nullptr, freeaddrinfo};
    addrinfo hints{};
    hints.ai_family = AF_UNSPEC;
    hints.ai_flags = flags;
    hints.ai_socktype = type;
    addrinfo* result = nullptr;
    if (getaddrinfo(host.c_str(), port.empty() ? nullptr : port.c_str(), &hints, &result) != 0)
        return {nullptr, freeaddrinfo};
    return {result, freeaddrinfo};
}

Json stream_error(std::string_view error) { return {{"error", error}}; }

using TlsContext = std::unique_ptr<SSL_CTX, decltype(&SSL_CTX_free)>;
using TlsConnection = std::unique_ptr<SSL, decltype(&SSL_free)>;
using Bio = std::unique_ptr<BIO, decltype(&BIO_free)>;

Bio pem_file(const std::string& path, std::string& buffer) {
    Bio bio(nullptr, BIO_free);
    if (path.empty() || path.size() > 4096 || path.find('\0') != std::string::npos) return bio;
    std::error_code error;
    const auto file = std::filesystem::u8path(path);
    if (!std::filesystem::is_regular_file(file, error)) return bio;
    const auto size = std::filesystem::file_size(file, error);
    if (error || size == 0 || size > 1024 * 1024) return bio;
    std::ifstream input(file, std::ios::binary);
    buffer.resize(size);
    if (!input.read(buffer.data(), buffer.size())) return bio;
    bio.reset(BIO_new_mem_buf(buffer.data(), static_cast<int>(buffer.size())));
    return bio;
}

int no_pem_password(char*, int, int, void*) { return 0; }

TlsContext server_context(const Json& config) {
    TlsContext context(SSL_CTX_new(TLS_server_method()), SSL_CTX_free);
    if (!context || SSL_CTX_set_min_proto_version(context.get(), TLS1_2_VERSION) != 1)
        throw std::runtime_error("tls_config");
    SSL_CTX_set_options(context.get(), SSL_OP_NO_COMPRESSION);
    SSL_CTX_set_mode(context.get(), SSL_MODE_ACCEPT_MOVING_WRITE_BUFFER | SSL_MODE_ENABLE_PARTIAL_WRITE);
    std::string certificates;
    auto certificate = pem_file(config.at("certificate").get<std::string>(), certificates);
    if (!certificate) throw std::runtime_error("tls_certificate");
    std::unique_ptr<X509, decltype(&X509_free)> leaf(
        PEM_read_bio_X509_AUX(certificate.get(), nullptr, no_pem_password, nullptr), X509_free);
    if (!leaf || SSL_CTX_use_certificate(context.get(), leaf.get()) != 1)
        throw std::runtime_error("tls_certificate");
    while (true) {
        ERR_clear_error();
        std::unique_ptr<X509, decltype(&X509_free)> chain(
            PEM_read_bio_X509(certificate.get(), nullptr, no_pem_password, nullptr), X509_free);
        if (!chain) {
            const auto error = ERR_peek_last_error();
            if (ERR_GET_LIB(error) != ERR_LIB_PEM || ERR_GET_REASON(error) != PEM_R_NO_START_LINE)
                throw std::runtime_error("tls_certificate");
            ERR_clear_error();
            break;
        }
        if (SSL_CTX_add1_chain_cert(context.get(), chain.get()) != 1)
            throw std::runtime_error("tls_certificate");
    }
    std::string key;
    auto private_key = pem_file(config.at("key").get<std::string>(), key);
    std::unique_ptr<EVP_PKEY, decltype(&EVP_PKEY_free)> identity(
        private_key ? PEM_read_bio_PrivateKey(private_key.get(), nullptr, no_pem_password, nullptr) : nullptr,
        EVP_PKEY_free);
    if (!key.empty()) OPENSSL_cleanse(key.data(), key.size());
    if (!identity || SSL_CTX_use_PrivateKey(context.get(), identity.get()) != 1 ||
        SSL_CTX_check_private_key(context.get()) != 1) throw std::runtime_error("tls_key");
    return context;
}

std::string tls_status(SSL* ssl, int status, std::string_view fallback) {
    const auto error = SSL_get_error(ssl, status);
    if (error == SSL_ERROR_WANT_READ || error == SSL_ERROR_WANT_WRITE) return "pending";
    return std::string(fallback);
}

struct Stream {
    Socket socket;
    bool listener = false;
    bool udp = false;
    bool connecting = false;
    bool handshaking = false;
    TlsContext tls_listener{nullptr, SSL_CTX_free};
    TlsConnection tls{nullptr, SSL_free};
    std::string retry_write;

    std::string handshake() {
        if (!handshaking) return {};
        ERR_clear_error();
        const int accepted = SSL_accept(tls.get());
        if (accepted == 1) {
            handshaking = false;
            return {};
        }
        auto error = tls_status(tls.get(), accepted, "tls_handshake");
        if (error != "pending") socket.reset();
        return error;
    }

    std::string status() {
        if (socket.value == CURL_SOCKET_BAD) return "closed";
        if (!connecting) return handshake();
#ifdef _WIN32
        fd_set writes, errors;
        FD_ZERO(&writes);
        FD_ZERO(&errors);
        FD_SET(socket.value, &writes);
        FD_SET(socket.value, &errors);
        timeval timeout{};
        const int ready = select(0, nullptr, &writes, &errors, &timeout);
#else
        pollfd fd{socket.value, POLLOUT, 0};
        const int ready = poll(&fd, 1, 0);
#endif
        if (ready == 0 || (ready < 0 && interrupted(last_socket_error()))) return "pending";
        int code = 0;
        AddressSize length = sizeof(code);
#ifdef _WIN32
        auto* value = reinterpret_cast<char*>(&code);
#else
        auto* value = &code;
#endif
        if (ready < 0 || getsockopt(socket.value, SOL_SOCKET, SO_ERROR, value, &length) != 0 || code) {
            socket.reset();
            return "connect";
        }
        connecting = false;
        return {};
    }
};

// Each request owns its resolver channel, so cancellation does not affect peers.
class DnsRequests {
    struct Query {
        ares_channel channel = nullptr;
        Clock::time_point deadline;
        std::string error;
        std::array<std::array<char, 64>, 32> hosts{};
        size_t count = 0;
        int remaining = 0;
        bool done = false;
        bool timed_out = false;

        ~Query() { if (channel) ares_destroy(channel); }

        static void complete(void* context, int status, int, ares_addrinfo* result) {
            auto& query = *static_cast<Query*>(context);
            if (status == ARES_SUCCESS && result) {
                for (auto p = result->nodes; p && query.count < query.hosts.size(); p = p->ai_next) {
                    auto& host = query.hosts[query.count];
                    if (getnameinfo(p->ai_addr, p->ai_addrlen, host.data(), host.size(),
                                    nullptr, 0, NI_NUMERICHOST) == 0) ++query.count;
                }
            }
            query.timed_out = query.timed_out || status == ARES_ETIMEOUT;
            if (result) ares_freeaddrinfo(result);
            query.done = --query.remaining == 0;
        }

        void pump() {
            if (done) return;
            // Query sockets are non-blocking. The bridge stays responsive while
            // the caller alternates DNS, connection I/O and other work.
            std::array<ares_socket_t, ARES_GETSOCK_MAXNUM> sockets{};
            const unsigned mask = ares_getsock(channel, sockets.data(), sockets.size());
            for (unsigned i = 0; i < sockets.size(); ++i) {
                const bool read = mask & (1U << i);
                const bool write = mask & (1U << (i + ARES_GETSOCK_MAXNUM));
                if (!read && !write) continue;
                const auto fd = sockets[i];
#ifdef _WIN32
                WSAPOLLFD descriptor{fd, static_cast<short>((read ? POLLRDNORM : 0) | (write ? POLLWRNORM : 0)), 0};
                if (WSAPoll(&descriptor, 1, 0) <= 0) continue;
                constexpr short input = POLLRDNORM, output = POLLWRNORM;
#else
                pollfd descriptor{fd, static_cast<short>((read ? POLLIN : 0) | (write ? POLLOUT : 0)), 0};
                if (poll(&descriptor, 1, 0) <= 0) continue;
                constexpr short input = POLLIN, output = POLLOUT;
#endif
                const bool failed = descriptor.revents & (POLLERR | POLLHUP | POLLNVAL);
                ares_process_fd(channel, (failed || (descriptor.revents & input)) ? fd : ARES_SOCKET_BAD,
                                (failed || (descriptor.revents & output)) ? fd : ARES_SOCKET_BAD);
                if (done) return;
            }
            if (Clock::now() >= deadline && !done) {
                ares_cancel(channel);
                if (!count) error = "timeout";
            } else if (!done) {
                ares_process_fd(channel, ARES_SOCKET_BAD, ARES_SOCKET_BAD);
            }
        }

        Json response() const {
            if (!error.empty()) return stream_error(error);
            if (!done) return stream_error("pending");
            if (!count) return stream_error(timed_out ? "timeout" : "dns");
            std::set<std::string_view> unique;
            auto result = Json::array();
            for (size_t i = 0; i < count; ++i)
                if (unique.insert(hosts[i].data()).second) result.push_back(hosts[i].data());
            return {{"addresses", result}};
        }
    };

    const int startup = ares_library_init(ARES_LIB_INIT_ALL);
    std::unordered_map<uint64_t, std::unique_ptr<Query>> queries;
    uint64_t next = 0;

public:
    ~DnsRequests() {
        queries.clear();
        if (startup == ARES_SUCCESS) ares_library_cleanup();
    }

    Json handle(Json const& request, std::string_view op) {
        if (op == "dns_start") {
            if (startup != ARES_SUCCESS) return stream_error("dns");
            const auto host = request.at("host").get<std::string>();
            const auto timeout = request.at("timeout").get<int64_t>();
            const auto nameserver = request.value("nameserver", std::string{});
            if (host.empty() || host.size() > 253 ||
                host.find_first_not_of("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._:%") != std::string::npos)
                return stream_error("invalid_address");
            if (timeout < 1 || timeout > 60000) return stream_error("invalid_timeout");
            if (nameserver.size() > 64 ||
                nameserver.find_first_not_of("0123456789abcdefABCDEF:.[]") != std::string::npos)
                return stream_error("invalid_nameserver");
            if (queries.size() >= 32) return stream_error("dns_capacity");
            auto query = std::make_unique<Query>();
            ares_options options{};
            options.timeout = static_cast<int>(std::clamp<int64_t>(timeout / 4, 10, 1000));
            options.tries = 3;
            if (ares_init_options(&query->channel, &options, ARES_OPT_TIMEOUTMS | ARES_OPT_TRIES) != ARES_SUCCESS)
                return stream_error("dns");
            if (!nameserver.empty() && ares_set_servers_ports_csv(query->channel, nameserver.c_str()) != ARES_SUCCESS)
                return stream_error("invalid_nameserver");
            query->deadline = Clock::now() + std::chrono::milliseconds(timeout);
            ares_addrinfo_hints hints{};
            hints.ai_socktype = SOCK_STREAM;
            auto numeric = addresses(host, "0", AI_NUMERICHOST);
            if (numeric) {
                if (getnameinfo(numeric->ai_addr, numeric->ai_addrlen, query->hosts[0].data(), query->hosts[0].size(),
                                nullptr, 0, NI_NUMERICHOST) == 0) query->count = 1;
                query->done = true;
            } else {
                // Keep each family's usable results even if the other times out.
                query->remaining = 2;
                for (int family : {AF_INET, AF_INET6}) {
                    hints.ai_family = family;
                    ares_getaddrinfo(query->channel, host.c_str(), nullptr, &hints, Query::complete, query.get());
                }
            }
            const auto id = ++next;
            queries.emplace(id, std::move(query));
            return {{"id", id}};
        }
        const auto found = queries.find(request.at("id").get<uint64_t>());
        if (found == queries.end()) return stream_error("closed");
        if (op == "dns_cancel") {
            queries.erase(found);
            return {{"closed", true}};
        }
        found->second->pump();
        auto reply = found->second->response();
        if (found->second->done) queries.erase(found);
        return reply;
    }
};

struct Streams {
    std::unique_ptr<DnsRequests> dns;
    std::unordered_map<uint64_t, std::unique_ptr<Stream>> streams;
    uint64_t next = 0;

    uint64_t keep(std::unique_ptr<Stream> stream) {
        auto id = ++next;
        streams.emplace(id, std::move(stream));
        return id;
    }

    Json resolve(Json const& request) {
        auto entries = addresses(request.at("host").get<std::string>(), "", 0);
        if (!entries) return stream_error("dns");
        std::set<std::string> seen;
        auto result = Json::array();
        for (auto p = entries.get(); p && result.size() < 32; p = p->ai_next) {
            std::array<char, NI_MAXHOST> host{};
            if (getnameinfo(p->ai_addr, p->ai_addrlen, host.data(), host.size(), nullptr, 0, NI_NUMERICHOST) == 0 &&
                seen.insert(host.data()).second) result.push_back(host.data());
        }
        return {{"addresses", result}};
    }

    Json open(Json const& request, bool listener, bool udp, bool tls) {
        auto port = request.at("port").get<int64_t>();
        if (port < (listener ? 0 : 1) || port > 65535) return stream_error("invalid_port");
        const int type = udp ? SOCK_DGRAM : SOCK_STREAM;
        auto target = addresses(request.at("host").get<std::string>(), std::to_string(port), AI_NUMERICHOST, type);
        if (!target) return stream_error("invalid_address");
        if (streams.size() >= 64) return stream_error("connection_capacity");
        auto stream = std::make_unique<Stream>();
        if (tls) stream->tls_listener = server_context(request);
        stream->socket.value = socket(target->ai_family, type, 0);
        if (stream->socket.value == CURL_SOCKET_BAD || !nonblocking(stream->socket.value)) return stream_error("socket_open");
        auto descriptor = stream->socket.value;
        stream->listener = listener && !udp;
        stream->udp = udp;
        if (listener) {
            if (bind(descriptor, target->ai_addr, target->ai_addrlen) != 0 || (!udp && listen(descriptor, SOMAXCONN) != 0))
                return stream_error("listen");
            sockaddr_storage local{};
            AddressSize length = sizeof local;
            if (getsockname(descriptor, reinterpret_cast<sockaddr*>(&local), &length) != 0) return stream_error("listen");
            port = local.ss_family == AF_INET ? ntohs(reinterpret_cast<sockaddr_in*>(&local)->sin_port)
                                             : ntohs(reinterpret_cast<sockaddr_in6*>(&local)->sin6_port);
        } else if (connect(descriptor, target->ai_addr, target->ai_addrlen) != 0) {
            auto code = last_socket_error();
            if (!pending(code) && !interrupted(code)) return stream_error("connect");
            stream->connecting = true;
        }
        return {{"id", keep(std::move(stream))}, {"port", port}};
    }

    Json handle(std::string_view payload) {
        const auto request = Json::parse(payload);
        const auto op = request.at("op").get<std::string>();
        if (op == "resolve") return resolve(request);
        if (op == "dns_start" || op == "dns_poll" || op == "dns_cancel") {
            if (!dns) dns = std::make_unique<DnsRequests>();
            return dns->handle(request, op);
        }
        if (op == "connect" || op == "listen" || op == "tls_listen" || op == "udp_bind")
            return open(request, op != "connect", op == "udp_bind", op == "tls_listen");
        const auto found = streams.find(request.at("id").get<uint64_t>());
        if (found == streams.end()) return stream_error("closed");
        if (op == "close") { streams.erase(found); return {{"closed", true}}; }
        auto& stream = *found->second;
        const auto ready = stream.status();
        if (!ready.empty()) return stream_error(ready);
        auto fd = stream.socket.value;
        if (stream.udp) {
            if (op == "udp_send") {
                const auto port = request.at("port").get<int64_t>();
                if (port < 1 || port > 65535) return stream_error("invalid_port");
                auto peer = addresses(request.at("host").get<std::string>(), std::to_string(port), AI_NUMERICHOST, SOCK_DGRAM);
                if (!peer) return stream_error("invalid_address");
                const auto data = decode_hex(request.at("data").get<std::string>());
                const auto count = sendto(fd, data.data(), static_cast<int>(data.size()), send_flags,
                                          peer->ai_addr, peer->ai_addrlen);
                if (count >= 0) return {{"count", count}};
                const auto code = last_socket_error();
                return stream_error(pending(code) || interrupted(code) ? "pending" : "send");
            }
            if (op == "udp_receive") {
                sockaddr_storage peer{};
                AddressSize length = sizeof peer;
                std::array<char, limit + 1> data{};
                auto count = recvfrom(fd, data.data(), static_cast<int>(data.size()), 0,
                                      reinterpret_cast<sockaddr*>(&peer), &length);
                if (count < 0) {
                    const auto code = last_socket_error();
#ifdef _WIN32
                    if (code == WSAEMSGSIZE) return stream_error("data_limit");
#endif
                    return stream_error(pending(code) || interrupted(code) ? "pending" : "receive");
                }
                if (static_cast<size_t>(count) > limit) return stream_error("data_limit");
                std::array<char, NI_MAXHOST> host{};
                std::array<char, NI_MAXSERV> port{};
                if (getnameinfo(reinterpret_cast<sockaddr*>(&peer), length, host.data(), host.size(),
                                port.data(), port.size(), NI_NUMERICHOST | NI_NUMERICSERV) != 0)
                    return stream_error("peer_address");
                return {{"host", host.data()}, {"port", std::stoi(port.data())}, {"bytes", count},
                        {"data", encode_hex({data.data(), static_cast<size_t>(count)})}};
            }
            return stream_error("invalid_operation");
        }
        if (stream.listener) {
            if (op != "accept") return stream_error("invalid_operation");
            if (streams.size() >= 64) return stream_error("connection_capacity");
            auto child = std::make_unique<Stream>();
            child->socket.value = accept(fd, nullptr, nullptr);
            if (child->socket.value == CURL_SOCKET_BAD) {
                const auto code = last_socket_error();
                return stream_error(pending(code) || interrupted(code) ? "pending" : "accept");
            }
            if (!nonblocking(child->socket.value)) return stream_error("socket_open");
            if (stream.tls_listener) {
                child->tls.reset(SSL_new(stream.tls_listener.get()));
                if (!child->tls || SSL_set_fd(child->tls.get(), static_cast<int>(child->socket.value)) != 1)
                    return stream_error("tls_socket");
                child->handshaking = true;
            }
            return {{"id", keep(std::move(child))}};
        }
        if (op == "ready") return {{"ready", true}};
        if (op == "tcp_option") {
            const auto option = request.at("option").get<std::string>();
            const int enabled = request.at("enabled").get<bool>() ? 1 : 0;
            const auto* value = reinterpret_cast<const char*>(&enabled);
            int status;
            if (option == "keep_alive") status = setsockopt(fd, SOL_SOCKET, SO_KEEPALIVE, value, sizeof(enabled));
            else if (option == "no_delay") status = setsockopt(fd, IPPROTO_TCP, TCP_NODELAY, value, sizeof(enabled));
            else return stream_error("invalid_option");
            if (status != 0) return stream_error("socket_option");
            return {{"configured", true}};
        }
        if (op == "shutdown") {
            if (stream.tls) {
                ERR_clear_error();
                const int status = SSL_shutdown(stream.tls.get());
                if (status >= 0) return {{"closed", true}};
                return stream_error(tls_status(stream.tls.get(), status, "tls_shutdown"));
            }
            return shutdown(fd, half_close) == 0 ? Json{{"closed", true}} : stream_error("shutdown");
        }
        if (op == "send") {
            auto data = request.at("data").get<std::string>();
            if (request.value("hex", false)) data = decode_hex(data);
            if (data.size() > limit) return stream_error("data_limit");
            if (stream.tls) {
                if (data.empty()) return {{"count", 0}};
                if (!stream.retry_write.empty() && stream.retry_write != data)
                    return stream_error("tls_write_pending");
                ERR_clear_error();
                size_t count = 0;
                const int sent = SSL_write_ex(stream.tls.get(), data.data(), data.size(), &count);
                if (sent == 1) {
                    stream.retry_write.clear();
                    return {{"count", count}};
                }
                auto error = tls_status(stream.tls.get(), sent, "tls_send");
                if (error == "pending") stream.retry_write = std::move(data);
                else stream.socket.reset();
                return stream_error(error);
            }
            const auto count = send(fd, data.data(), int(data.size()), send_flags);
            if (count >= 0) return {{"count", count}};
            const auto code = last_socket_error();
            return stream_error(pending(code) || interrupted(code) ? "pending" : "send");
        }
        if (op == "read") {
            const auto maximum = request.at("max").get<int64_t>();
            if (maximum <= 0 || maximum > int64_t(limit)) return stream_error("data_limit");
            std::array<char, limit> buffer{};
            if (stream.tls) {
                ERR_clear_error();
                size_t count = 0;
                const int received = SSL_read_ex(stream.tls.get(), buffer.data(), static_cast<size_t>(maximum), &count);
                if (received == 1)
                    return {{"data", encode_hex({buffer.data(), count})}, {"bytes", count}, {"eof", false}};
                if (SSL_get_error(stream.tls.get(), received) == SSL_ERROR_ZERO_RETURN)
                    return {{"data", ""}, {"bytes", 0}, {"eof", true}};
                return stream_error(tls_status(stream.tls.get(), received, "tls_receive"));
            }
            const auto count = recv(fd, buffer.data(), int(maximum), 0);
            if (count >= 0) return {{"data", encode_hex({buffer.data(), size_t(count)})}, {"bytes", count}, {"eof", count == 0}};
            const auto code = last_socket_error();
            return stream_error(pending(code) || interrupted(code) ? "pending" : "receive");
        }
        return stream_error("invalid_operation");
    }
};
} // namespace

struct SocketService::State {
    SocketSystem platform;
    Streams streams;
#ifndef _WIN32
    std::unique_ptr<CURLM, decltype(&curl_multi_cleanup)> poller{curl_multi_init(), curl_multi_cleanup};
#endif
    std::unordered_map<uint64_t, std::unique_ptr<Job>> jobs;
    std::mutex mutex;
    std::condition_variable changed;
    uint64_t next = 0;
    bool stopping = false;
    std::thread worker;

    State() {
#ifndef _WIN32
        if (!poller) throw std::bad_alloc();
#endif
        worker = std::thread([this] { work(); });
    }

    ~State() {
        {
            std::lock_guard guard(mutex);
            stopping = true;
            wake();
        }
        worker.join();
    }

    void wake() {
        changed.notify_one();
#ifndef _WIN32
        curl_multi_wakeup(poller.get());
#endif
    }

    bool wait(std::array<curl_waitfd, slots>& sockets, unsigned count, int delay) {
#ifdef _WIN32
        // select reports a failed nonblocking connect in the exception set.
        // Keep the timeout short so cancellations and new jobs are admitted.
        fd_set reads, writes, failures;
        FD_ZERO(&reads);
        FD_ZERO(&writes);
        FD_ZERO(&failures);
        for (unsigned i = 0; i < count; ++i) {
            auto& socket = sockets[i];
            if (socket.events & CURL_WAIT_POLLIN) FD_SET(socket.fd, &reads);
            if (socket.events & CURL_WAIT_POLLOUT) FD_SET(socket.fd, &writes);
            FD_SET(socket.fd, &failures);
        }
        timeval timeout{0, std::min(delay, 20) * 1000L};
        const auto ready = select(0, &reads, &writes, &failures, &timeout);
        if (ready == SOCKET_ERROR) return false;
        for (unsigned i = 0; i < count; ++i) {
            auto& socket = sockets[i];
            socket.revents = (FD_ISSET(socket.fd, &reads) ? CURL_WAIT_POLLIN : 0) |
                             (FD_ISSET(socket.fd, &writes) ? CURL_WAIT_POLLOUT : 0) |
                             (FD_ISSET(socket.fd, &failures) ? connect_failed : 0);
        }
        return true;
#else
        return curl_multi_poll(poller.get(), sockets.data(), count, delay, nullptr) == CURLM_OK;
#endif
    }

    void work() {
        std::unique_lock guard(mutex);
        while (!stopping) {
            std::array<curl_waitfd, slots> ready{};
            std::array<Job*, slots> mapping{};
            unsigned count = 0;
            const auto now = Clock::now();
            auto deadline = now + 250ms;
            for (auto it = jobs.begin(); it != jobs.end();) {
                auto& job = *it->second;
                if (job.drop) {
                    it = jobs.erase(it);
                    continue;
                }
                if (job.state != JobState::Done) {
                    if (job.cancel) job.finish("canceled");
                    else if (now >= job.deadline) job.finish("timeout");
                    else {
                        deadline = std::min(deadline, job.deadline);
                        const auto events = job.state == JobState::Receiving ? CURL_WAIT_POLLIN : CURL_WAIT_POLLOUT;
                        ready[count] = {job.socket.value, static_cast<short>(events), 0};
                        mapping[count++] = &job;
                    }
                }
                ++it;
            }
            if (!count) {
                changed.wait(guard);
                continue;
            }
            guard.unlock();
            int delay = static_cast<int>(std::chrono::ceil<std::chrono::milliseconds>(deadline - now).count());
            const bool waited = wait(ready, count, delay);
            guard.lock();
            if (stopping) return;
            for (unsigned i = 0; i < count; ++i) {
                auto& job = *mapping[i];
                if (job.cancel || job.drop || Clock::now() >= job.deadline) continue;
                if (!waited) job.finish("poll");
#ifdef _WIN32
                else if (job.state == JobState::Connecting && (ready[i].revents & connect_failed)) job.finish("connect");
#endif
                else if (ready[i].revents) {
                    try { job.advance(); }
                    catch (const std::exception&) { job.finish("transport_resource"); }
                }
            }
        }
    }

    std::string handle(std::string_view action, std::string_view payload) {
        std::lock_guard guard(mutex);
        if (action == "netstart") {
            if (jobs.size() >= slots) return result("task_limit");
            auto job = std::make_unique<Job>(payload);
            auto id = ++next;
            jobs.emplace(id, std::move(job));
            wake();
            return std::to_string(id);
        }
        auto found = jobs.find(task_id(payload));
        if (found == jobs.end()) return result("closed");
        auto& job = *found->second;
        if (action == "netready") return job.state == JobState::Done ? "1" : "0";
        if (action == "netstop" || action == "netdrop") {
            if (action == "netstop" && job.state == JobState::Done) return "0";
            job.cancel = true;
            job.drop = action == "netdrop";
            wake();
            return "1";
        }
        if (job.state != JobState::Done) return "0";
        auto answer = job.response();
        jobs.erase(found);
        return answer;
    }
};

SocketService::SocketService() : state(std::make_unique<State>()) {}
SocketService::~SocketService() = default;

std::string SocketService::handle(std::string_view action, std::string_view payload) {
    try {
        if (action == "stream") return state->streams.handle(payload).dump();
        return state->handle(action, payload);
    } catch (const Json::exception&) {
        return result("invalid_request");
    } catch (const std::runtime_error& error) {
        return result(error.what());
    } catch (const std::exception&) {
        return result("transport_resource");
    }
}
}
