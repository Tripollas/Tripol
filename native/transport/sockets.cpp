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
#include <fcntl.h>
#include <poll.h>
#include <sys/socket.h>
#include <unistd.h>
#endif

#include <curl/curl.h>
#include <nlohmann/json.hpp>

#include <algorithm>
#include <array>
#include <charconv>
#include <chrono>
#include <condition_variable>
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

struct Stream {
    Socket socket;
    bool listener = false;
    bool udp = false;
    bool connecting = false;

    std::string status() {
        if (socket.value == CURL_SOCKET_BAD) return "closed";
        if (!connecting) return {};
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

struct Streams {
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

    Json open(Json const& request, bool listener, bool udp) {
        auto port = request.at("port").get<int64_t>();
        if (port < (listener ? 0 : 1) || port > 65535) return stream_error("invalid_port");
        const int type = udp ? SOCK_DGRAM : SOCK_STREAM;
        auto target = addresses(request.at("host").get<std::string>(), std::to_string(port), AI_NUMERICHOST, type);
        if (!target) return stream_error("invalid_address");
        if (streams.size() >= 64) return stream_error("connection_capacity");
        auto stream = std::make_unique<Stream>();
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
        if (op == "connect" || op == "listen" || op == "udp_bind")
            return open(request, op != "connect", op == "udp_bind");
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
            return {{"id", keep(std::move(child))}};
        }
        if (op == "ready") return {{"ready", true}};
        if (op == "shutdown") {
            return shutdown(fd, half_close) == 0 ? Json{{"closed", true}} : stream_error("shutdown");
        }
        if (op == "send") {
            auto data = request.at("data").get<std::string>();
            if (request.value("hex", false)) data = decode_hex(data);
            if (data.size() > limit) return stream_error("data_limit");
            const auto count = send(fd, data.data(), int(data.size()), send_flags);
            if (count >= 0) return {{"count", count}};
            const auto code = last_socket_error();
            return stream_error(pending(code) || interrupted(code) ? "pending" : "send");
        }
        if (op == "read") {
            const auto maximum = request.at("max").get<int64_t>();
            if (maximum <= 0 || maximum > int64_t(limit)) return stream_error("data_limit");
            std::array<char, limit> buffer{};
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
