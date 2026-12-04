#include "http.hpp"
#include "discord.hpp"
#include "sockets.hpp"
#include "process.hpp"
#include "system.hpp"
#include "crypto.hpp"
#include "regex.hpp"

#include <curl/curl.h>

#include <array>
#include <cerrno>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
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
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>
#endif

namespace {
namespace fs = std::filesystem;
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

bool plain_path(const fs::path& path, fs::file_type kind) {
    std::error_code error;
#ifdef _WIN32
    auto flags = GetFileAttributesW(path.c_str());
    if (flags == INVALID_FILE_ATTRIBUTES || flags & FILE_ATTRIBUTE_REPARSE_POINT) return false;
#endif
    return fs::symlink_status(path, error).type() == kind;
}

bool version_name(std::string_view name) {
    if (name == "bundled") return true;
    if (name.empty() || name.size() > 64) return false;
    size_t start = 0;
    unsigned fields = 0;
    for (size_t i = 0; i <= name.size(); ++i) {
        if (i == name.size() || name[i] == '.') {
            if (i == start || (i - start > 1 && name[start] == '0')) return false;
            ++fields;
            start = i + 1;
        } else if (name[i] < '0' || name[i] > '9') return false;
    }
    return fields == 3;
}

fs::path packaged_launcher() {
#ifdef _WIN32
    std::wstring filename(32768, L'\0');
    auto length = GetModuleFileNameW(nullptr, filename.data(), static_cast<DWORD>(filename.size()));
    if (!length || length >= filename.size()) throw std::runtime_error("unable to locate the launcher");
    filename.resize(length);
    return filename;
#else
    return fs::canonical("/proc/self/exe");
#endif
}

void managed_environment(const char* name, const fs::path& value) {
#ifdef _WIN32
    std::wstring key;
    while (*name) key.push_back(static_cast<wchar_t>(*name++));
    if (!SetEnvironmentVariableW(key.c_str(), value.c_str())) throw std::runtime_error("unable to configure launcher environment");
#else
    if (setenv(name, value.c_str(), 1) != 0) throw std::runtime_error("unable to configure launcher environment");
#endif
}

fs::path managed_compiler(bool rollback) {
    const auto root = packaged_launcher().parent_path();
#ifdef _WIN32
    const auto name = "tripc.exe";
#else
    const auto name = "tripc";
#endif
    const auto bundled = root / name;
    const auto updates = root / "updates";
    managed_environment("TRIPOL_UPDATE_ROOT", updates);
    managed_environment("TRIPOL_UPDATE_BUNDLED", bundled);
    const auto key = root / "tripol-update.pub";
    if (plain_path(key, fs::file_type::regular)) managed_environment("TRIPOL_UPDATE_KEY", key);
    if (rollback || !plain_path(updates, fs::file_type::directory)) return bundled;
    const auto current = updates / "current";
    if (!plain_path(current, fs::file_type::regular)) return bundled;
    std::ifstream selection(current, std::ios::binary);
    std::array<char, 131> buffer{};
    selection.read(buffer.data(), buffer.size());
    const std::string_view record(buffer.data(), static_cast<size_t>(selection.gcount()));
    const auto newline = record.find('\n');
    if (record.empty() || record.size() >= buffer.size() || newline == record.npos || record.back() != '\n' ||
        newline + 1 >= record.size() - 1) return bundled;
    auto active = record.substr(0, newline);
    auto previous = record.substr(newline + 1, record.size() - newline - 2);
    if (!version_name(active) || !version_name(previous)) return bundled;
    for (auto version : {active, previous}) {
        if (version == "bundled") return bundled;
        const auto directory = updates / version;
        if (!plain_path(directory, fs::file_type::directory)) continue;
        const auto candidate = directory / name;
        if (plain_path(candidate, fs::file_type::regular)) return candidate;
    }
    return bundled;
}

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
void reject_reference_bundle(Handle executable) {
    static constexpr char bytes[] = "\0TRIPOL-DISCORD-ELF-V1\0";
    static constexpr std::string_view marker(bytes, sizeof(bytes) - 1);
    struct stat info{};
    if (fstat(executable, &info) != 0 || !S_ISREG(info.st_mode)) {
        throw std::runtime_error("the program must be a readable regular executable");
    }
    if (info.st_size < static_cast<off_t>(marker.size())) return;
    std::array<char, marker.size()> footer{};
    ssize_t count;
    do {
        count = pread(executable, footer.data(), footer.size(), info.st_size - static_cast<off_t>(footer.size()));
    } while (count < 0 && errno == EINTR);
    if (count != static_cast<ssize_t>(footer.size())) throw std::runtime_error("unable to inspect executable");
    if (std::string_view(footer.data(), footer.size()) == marker) {
        throw std::runtime_error("the executable includes a Go transport; rebuild with --external-transport");
    }
}

struct Process {
    pid_t pid;

    Process(Character** args, Handle command, Handle reply) {
        File opened(open(args[0], O_RDONLY | O_CLOEXEC | O_NONBLOCK));
        if (opened.handle == invalid) throw std::runtime_error("unable to open executable for inspection");
        reject_reference_bundle(opened.handle);
        // Keep the inspected file above the two descriptors reserved for the bridge.
        File executable(fcntl(opened.handle, F_DUPFD_CLOEXEC, 5));
        if (executable.handle == invalid) throw std::runtime_error("unable to retain executable for launch");
        opened.reset();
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
        fexecve(executable.handle, args, environ);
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

struct CurlRuntime {
    CurlRuntime() {
        if (curl_global_init(CURL_GLOBAL_DEFAULT) != CURLE_OK) throw std::runtime_error("curl initialization failed");
    }
    ~CurlRuntime() { curl_global_cleanup(); }
};

void bridge(Handle input, Handle output) {
    std::unique_ptr<CurlRuntime> runtime;
    std::unique_ptr<tripol::HttpService> service;
    std::unique_ptr<tripol::DiscordService> discord;
    std::unique_ptr<tripol::SocketService> sockets;
    std::unique_ptr<tripol::ProcessService> processes;
    std::unique_ptr<tripol::RegexService> patterns;
    std::array<uint8_t, 16> header{};
    std::array<std::string, 3> args;
    while (read_full(input, header.data(), header.size(), true)) {
        auto opcode = word(header.data());
        if (opcode == 0 || opcode > 19) throw std::runtime_error("invalid native transport opcode");
        for (size_t i = 0; i < args.size(); ++i) {
            auto length = word(header.data() + 4 + i * 4);
            if (length > 65535) throw std::runtime_error("oversized native transport frame");
            args[i].resize(length);
            if (length) read_full(input, args[i].data(), length);
            if (args[i].find('\0') != std::string::npos) throw std::runtime_error("invalid native transport text");
        }
        if (!runtime) runtime = std::make_unique<CurlRuntime>();
        if (opcode == 19) {
            if (args[0].empty() || args[0].size() > 8 || !args[1].empty() || args[2].empty()) {
                throw std::runtime_error("invalid HTTP bridge frame");
            }
            if (args[0] == "route" || args[0] == "next" || args[0] == "complete" || args[0] == "queue" || args[0] == "cancelcb") {
                reply(output, discord ? discord->continuation(args[0], args[2]) : "0");
            } else if (args[0] == "regex") {
                if (!patterns) patterns = std::make_unique<tripol::RegexService>();
                reply(output, patterns->handle(args[2]));
            } else if (args[0] == "crypto") {
                reply(output, tripol::crypto_request(args[2]));
            } else if (args[0] == "sys") {
                reply(output, tripol::system_info(args[2]));
            } else if (args[0] == "proc") {
                if (!processes) processes = std::make_unique<tripol::ProcessService>();
                reply(output, processes->handle(args[2]));
            } else if (args[0] == "netstart" || args[0] == "netready" || args[0] == "netpoll" ||
                       args[0] == "netstop" || args[0] == "netdrop" || args[0] == "stream") {
                if (!sockets) sockets = std::make_unique<tripol::SocketService>();
                reply(output, sockets->handle(args[0], args[2]));
            } else {
                if (!service) service = std::make_unique<tripol::HttpService>();
                reply(output, service->handle(args[0], args[2]));
            }
        } else {
            if (!service) service = std::make_unique<tripol::HttpService>();
            if (!discord) discord = std::make_unique<tripol::DiscordService>(*service);
            reply(output, discord->handle(opcode, args));
        }
    }
}

int launch(int count, Character** args) {
    if (count < 2) {
        std::fputs("Usage: tripol-net-run FILE [ARG ...] | --tripc [ARG ...] | --tripc-dev [ARG ...]\n", stderr);
        return 2;
    }
    try {
        fs::path::string_type selected;
        std::vector<Character*> command;
        const auto mode = fs::path(args[1]);
        if (mode == "--tripc" || mode == "--tripc-dev") {
            const bool development = mode == "--tripc-dev";
            if (development) {
                const auto library = packaged_launcher().parent_path() / "stdlib-development";
                if (!plain_path(library, fs::file_type::directory))
                    throw std::runtime_error("development standard library is missing from the installation");
                managed_environment("TRIPOL_STDLIB", library);
            }
            const bool rollback = count == 4 && fs::path(args[2]) == fs::path("update") &&
                                  fs::path(args[3]) == fs::path("--rollback");
            selected = managed_compiler(rollback || development).native();
            command.push_back(selected.data());
            command.insert(command.end(), args + 2, args + count + 1);
        }
        Pipe requests, replies;
        Process child(command.empty() ? args + 1 : command.data(), requests.output.handle, replies.input.handle);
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
