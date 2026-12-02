#include "http.hpp"

#include <array>
#include <cerrno>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <stdexcept>
#include <string>
#include <vector>

#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <cwchar>
#else
#include <csignal>
#include <fcntl.h>
#include <sys/wait.h>
#include <unistd.h>
#endif

namespace {
#ifdef _WIN32
using Handle = HANDLE;
using Character = wchar_t;
const Handle invalid = INVALID_HANDLE_VALUE;
void close_handle(Handle handle) { CloseHandle(handle); }
#else
using Handle = int;
using Character = char;
constexpr Handle invalid = -1;
void close_handle(Handle handle) { close(handle); }
#endif

struct File {
    Handle handle = invalid;
    File() = default;
    explicit File(Handle value) : handle(value) {}
    File(const File&) = delete;
    File& operator=(const File&) = delete;
    ~File() { reset(); }

    void reset() {
        if (handle != invalid) close_handle(handle);
        handle = invalid;
    }
};

struct Pipe {
    File input, output;
    Pipe() {
#ifdef _WIN32
        HANDLE ends[2];
        if (!CreatePipe(ends, ends + 1, nullptr, 0)) throw std::runtime_error("pipe creation failed");
#else
        int ends[2];
        if (pipe2(ends, O_CLOEXEC) != 0) throw std::runtime_error("pipe creation failed");
#endif
        input.handle = ends[0];
        output.handle = ends[1];
    }
};

#ifdef _WIN32
std::wstring quote(const wchar_t* value) {
    std::wstring result = L"\"";
    size_t slashes = 0;
    for (; *value; ++value) {
        if (*value == L'\\') {
            ++slashes;
            continue;
        }
        result.append(slashes * (*value == L'"' ? 2 : 1) + (*value == L'"' ? 1 : 0), L'\\');
        slashes = 0;
        result += *value;
    }
    result.append(slashes * 2, L'\\');
    return result + L'"';
}

void duplicate(File& file, HANDLE original) {
    HANDLE process = GetCurrentProcess();
    if (!DuplicateHandle(process, original, process, &file.handle, 0, TRUE, DUPLICATE_SAME_ACCESS)) {
        throw std::runtime_error("unable to inherit child streams");
    }
}

struct Process {
    File process;

    Process(Character** args, Handle command, Handle reply) {
        std::array<File, 5> streams;
        duplicate(streams[0], command);
        duplicate(streams[1], reply);
        duplicate(streams[2], GetStdHandle(STD_INPUT_HANDLE));
        duplicate(streams[3], GetStdHandle(STD_OUTPUT_HANDLE));
        duplicate(streams[4], GetStdHandle(STD_ERROR_HANDLE));
        std::array<HANDLE, 5> handles;
        for (size_t i = 0; i < handles.size(); ++i) handles[i] = streams[i].handle;

        wchar_t address[17];
        auto set_address = [&](const wchar_t* name, HANDLE pipe) {
            std::swprintf(address, 17, L"%016llx", static_cast<unsigned long long>(reinterpret_cast<uintptr_t>(pipe)));
            if (!SetEnvironmentVariableW(name, address)) throw std::runtime_error("unable to pass child streams");
        };
        set_address(L"TRIPOL_DISCORD_WRITE", handles[0]);
        set_address(L"TRIPOL_DISCORD_READ", handles[1]);

        std::wstring command_line;
        for (size_t i = 0; args[i]; ++i) {
            if (i) command_line += L' ';
            command_line += quote(args[i]);
        }
        SIZE_T length = 0;
        InitializeProcThreadAttributeList(nullptr, 1, 0, &length);
        std::vector<unsigned char> buffer(length);
        auto* list = reinterpret_cast<LPPROC_THREAD_ATTRIBUTE_LIST>(buffer.data());
        if (!InitializeProcThreadAttributeList(list, 1, 0, &length)) throw std::runtime_error("child stream setup failed");
        STARTUPINFOEXW startup{};
        startup.StartupInfo.cb = sizeof(startup);
        startup.StartupInfo.dwFlags = STARTF_USESTDHANDLES;
        startup.StartupInfo.hStdInput = handles[2];
        startup.StartupInfo.hStdOutput = handles[3];
        startup.StartupInfo.hStdError = handles[4];
        startup.lpAttributeList = list;
        PROCESS_INFORMATION info{};
        bool started = UpdateProcThreadAttribute(list, 0, PROC_THREAD_ATTRIBUTE_HANDLE_LIST,
                                                  handles.data(), handles.size() * sizeof(HANDLE), nullptr, nullptr) &&
                       CreateProcessW(args[0], command_line.data(), nullptr, nullptr, TRUE,
                                      EXTENDED_STARTUPINFO_PRESENT, nullptr, nullptr, &startup.StartupInfo, &info);
        DeleteProcThreadAttributeList(list);
        if (!started) throw std::runtime_error("unable to start program");
        process.handle = info.hProcess;
        CloseHandle(info.hThread);
    }

    ~Process() {
        if (process.handle != invalid && WaitForSingleObject(process.handle, 0) == WAIT_TIMEOUT) {
            TerminateProcess(process.handle, 1);
            WaitForSingleObject(process.handle, INFINITE);
        }
    }

    int join() {
        DWORD status = 1;
        if (WaitForSingleObject(process.handle, INFINITE) == WAIT_OBJECT_0) GetExitCodeProcess(process.handle, &status);
        process.reset();
        return static_cast<int>(status);
    }
};
#else
struct Process {
    pid_t pid;

    Process(Character** args, Handle command, Handle reply) {
        File send(fcntl(command, F_DUPFD_CLOEXEC, 5));
        File receive(fcntl(reply, F_DUPFD_CLOEXEC, 5));
        if (send.handle == invalid || receive.handle == invalid) throw std::runtime_error("unable to inherit child streams");
        pid = fork();
        if (pid < 0) throw std::runtime_error("unable to start program");
        if (pid != 0) return;
        if (dup2(send.handle, 3) != 3 || dup2(receive.handle, 4) != 4 ||
            setenv("TRIPOL_DISCORD_PIPE", "1", 1) != 0) {
            _exit(126);
        }
        execv(args[0], args);
        static constexpr char diagnostic[] = "tripol-net-run: unable to execute program\n";
        (void) write(STDERR_FILENO, diagnostic, sizeof(diagnostic) - 1);
        _exit(127);
    }

    ~Process() {
        if (pid > 0) {
            kill(pid, SIGKILL);
            join();
        }
    }

    int join() {
        int status = 0;
        pid_t result;
        do { result = waitpid(pid, &status, 0); } while (result < 0 && errno == EINTR);
        pid = -1;
        if (result < 0) return 1;
        if (WIFEXITED(status)) return WEXITSTATUS(status);
        return WIFSIGNALED(status) ? 128 + WTERMSIG(status) : 1;
    }
};
#endif

size_t transfer(Handle handle, void* bytes, size_t length, bool write_data) {
#ifdef _WIN32
    DWORD actual = 0;
    const auto requested = static_cast<DWORD>(length);
    bool ok = write_data ? WriteFile(handle, bytes, requested, &actual, nullptr) :
                          ReadFile(handle, bytes, requested, &actual, nullptr);
    if (ok) return actual;
    auto issue = GetLastError();
    if (!write_data && (issue == ERROR_BROKEN_PIPE || issue == ERROR_NO_DATA)) return 0;
#else
    ssize_t actual;
    do { actual = write_data ? write(handle, bytes, length) : read(handle, bytes, length); }
    while (actual < 0 && errno == EINTR);
    if (actual >= 0) return static_cast<size_t>(actual);
#endif
    throw std::runtime_error("private pipe disconnected");
}

bool read_full(Handle handle, void* buffer, size_t length, bool allow_eof = false) {
    auto* bytes = static_cast<char*>(buffer);
    size_t position = 0;
    while (position < length) {
        auto count = transfer(handle, bytes + position, length - position, false);
        if (!count) {
            if (!position && allow_eof) return false;
            throw std::runtime_error("incomplete private pipe request");
        }
        position += count;
    }
    return true;
}

void write_full(Handle handle, const void* buffer, size_t length) {
    const auto* bytes = static_cast<const char*>(buffer);
    while (length) {
        auto count = transfer(handle, const_cast<char*>(bytes), length, true);
        if (!count) throw std::runtime_error("private pipe disconnected");
        bytes += count;
        length -= count;
    }
}

uint32_t word(const uint8_t* number) {
    return uint32_t(number[0]) | uint32_t(number[1]) << 8 | uint32_t(number[2]) << 16 | uint32_t(number[3]) << 24;
}

void reply(Handle output, const std::string& text) {
    auto length = static_cast<uint32_t>(text.size());
    const std::array<uint8_t, 4> header{
        static_cast<uint8_t>(length), static_cast<uint8_t>(length >> 8), static_cast<uint8_t>(length >> 16),
        static_cast<uint8_t>(length >> 24)};
    write_full(output, header.data(), header.size());
    write_full(output, text.data(), text.size());
}

void bridge(Handle input, Handle output) {
    std::unique_ptr<tripol::HttpService> service;
    std::array<uint8_t, 16> header{};
    std::array<char, 8> action{};
    std::string payload;
    while (read_full(input, header.data(), header.size(), true)) {
        auto opcode = word(header.data());
        auto action_length = word(header.data() + 4);
        auto middle_length = word(header.data() + 8);
        auto payload_length = word(header.data() + 12);
        if (opcode != 19) throw std::runtime_error("this native launcher supports HTTP and HTTPS operations");
        if (action_length == 0 || action_length > action.size() || middle_length != 0 ||
            payload_length == 0 || payload_length > 65535) throw std::runtime_error("invalid HTTP bridge frame");
        read_full(input, action.data(), action_length);
        payload.resize(payload_length);
        read_full(input, payload.data(), payload.size());
        if (!service) service = std::make_unique<tripol::HttpService>();
        reply(output, service->handle(std::string_view(action.data(), action_length), payload));
    }
}

int launch(int count, Character** args) {
    if (count < 2) {
        std::fputs("Usage: tripol-net-run FILE [ARG ...]\n", stderr);
        return 2;
    }
    try {
        Pipe requests, replies;
        Process child(args + 1, requests.output.handle, replies.input.handle);
        requests.output.reset();
        replies.input.reset();
#ifndef _WIN32
        std::signal(SIGPIPE, SIG_IGN);
#endif
        bridge(requests.input.handle, replies.output.handle);
        requests.input.reset();
        replies.output.reset();
        return child.join();
    } catch (const std::exception& e) {
        std::fprintf(stderr, "tripol-net-run: %s\n", e.what());
        return 15;
    }
}
}

#ifdef _WIN32
int wmain(int count, wchar_t** args) { return launch(count, args); }
#else
int main(int count, char** args) { return launch(count, args); }
#endif
