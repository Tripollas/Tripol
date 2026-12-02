#include "sockets.hpp"

#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <winsock2.h>
#include <ws2tcpip.h>
#else
#include <arpa/inet.h>
#include <cerrno>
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
} // namespace

struct SocketService::State {
    SocketSystem platform;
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
