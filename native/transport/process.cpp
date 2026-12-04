#include "process.hpp"

#include <nlohmann/json.hpp>
#include <openssl/rand.h>

#include <algorithm>
#include <array>
#include <chrono>
#include <condition_variable>
#include <filesystem>
#include <fstream>
#include <sstream>
#include <map>
#include <mutex>
#include <stdexcept>
#include <system_error>
#include <thread>
#include <vector>

#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <psapi.h>
#include <cwchar>
#else
#include <cerrno>
#include <csignal>
#include <fcntl.h>
#include <spawn.h>
#include <sys/wait.h>
#include <unistd.h>
#endif

namespace tripol {
namespace {
using Json = nlohmann::json;
using Clock = std::chrono::steady_clock;
namespace fs = std::filesystem;

#ifdef _WIN32
using Handle = HANDLE;
auto const invalid = INVALID_HANDLE_VALUE;
void close_handle(Handle handle) { CloseHandle(handle); }
#else
using Handle = int;
constexpr Handle invalid = -1;
void close_handle(Handle handle) { close(handle); }
#endif

struct File {
    Handle handle = invalid;
    ~File() { if (handle != invalid) close_handle(handle); }
    File() = default;
    File(File const&) = delete;
    File& operator=(File const&) = delete;
    void close() {
        if (handle != invalid) close_handle(handle);
        handle = invalid;
    }
};

struct Pipe {
    File reader, writer;
    std::string tail;
    void open() {
#ifdef _WIN32
        SECURITY_ATTRIBUTES attributes{sizeof attributes, nullptr, TRUE};
        if (!CreatePipe(&reader.handle, &writer.handle, &attributes, 0) ||
            !SetHandleInformation(reader.handle, HANDLE_FLAG_INHERIT, 0)) {
            throw std::runtime_error("pipe");
        }
#else
        int descriptors[2];
        if (pipe2(descriptors, O_CLOEXEC) != 0) throw std::runtime_error("pipe");
        reader.handle = descriptors[0];
        writer.handle = descriptors[1];
        if (fcntl(reader.handle, F_SETFL, O_NONBLOCK) < 0) throw std::runtime_error("pipe");
#endif
    }

    std::string read(bool stopped, bool raw = false) {
        std::array<char, 4096> buffer{};
        size_t count = 0;
        if (reader.handle != invalid) {
#ifdef _WIN32
            DWORD ready = 0, received = 0;
            if (!PeekNamedPipe(reader.handle, nullptr, 0, nullptr, &ready, nullptr)) {
                reader.close();
            } else if (ready && ReadFile(reader.handle, buffer.data(), std::min<DWORD>(ready, buffer.size()), &received, nullptr)) {
                count = received;
            }
#else
            ssize_t received;
            do { received = ::read(reader.handle, buffer.data(), buffer.size()); } while (received < 0 && errno == EINTR);
            if (received > 0) count = static_cast<size_t>(received);
            else if (received == 0 || errno != EAGAIN) reader.close();
#endif
        }
        if (!count && !stopped && reader.handle != invalid) return {};
        auto bytes = std::move(tail);
        tail.clear();
        bytes.append(buffer.data(), count);
        if (raw) return bytes;
        // Delay an incomplete UTF-8 character until the next read. Invalid
        // sequences already present in the stream are replaced at JSON encoding.
        if (count && reader.handle != invalid) {
            auto index = bytes.size() - 1;
            while (index > 0 && bytes.size() - index < 4 &&
                   (static_cast<unsigned char>(bytes[index]) & 0xc0) == 0x80) --index;
            const auto lead = static_cast<unsigned char>(bytes[index]);
            const unsigned width = lead >= 0xc2 && lead <= 0xdf ? 2 :
                (lead >= 0xe0 && lead <= 0xef ? 3 : (lead >= 0xf0 && lead <= 0xf4 ? 4 : 0));
            if (width > bytes.size() - index) {
                tail = bytes.substr(index);
                bytes.resize(index);
                // An immediate additional read after exit flushes the tail.
                if (bytes.empty() && stopped) bytes.swap(tail);
            }
        }
        std::replace(bytes.begin(), bytes.end(), '\0', '?');
        return bytes;
    }
};

struct Input {
    File reader, writer;

    void open() {
#ifdef _WIN32
        // A local, byte-mode nonblocking pipe allows bounded writes to a
        // child without dedicating a thread to each inherited stdin.
        std::array<unsigned char, 16> salt{};
        if (RAND_bytes(salt.data(), salt.size()) != 1) throw std::runtime_error("stdin");
        std::wstring name = L"\\\\.\\pipe\\TRIPOL.Child.";
        for (auto value : salt) {
            name += L"0123456789abcdef"[value >> 4];
            name += L"0123456789abcdef"[value & 15];
        }
        writer.handle = CreateNamedPipeW(name.c_str(), PIPE_ACCESS_OUTBOUND | FILE_FLAG_FIRST_PIPE_INSTANCE,
                                         PIPE_TYPE_BYTE | PIPE_READMODE_BYTE | PIPE_NOWAIT | PIPE_REJECT_REMOTE_CLIENTS,
                                         1, 8192, 0, 0, nullptr);
        if (writer.handle == invalid) throw std::runtime_error("stdin");
        SECURITY_ATTRIBUTES attributes{sizeof attributes, nullptr, TRUE};
        reader.handle = CreateFileW(name.c_str(), GENERIC_READ, 0, &attributes,
                                    OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, nullptr);
        if (reader.handle == invalid ||
            (!ConnectNamedPipe(writer.handle, nullptr) && GetLastError() != ERROR_PIPE_CONNECTED))
            throw std::runtime_error("stdin");
#else
        int descriptors[2];
        if (pipe2(descriptors, O_CLOEXEC) != 0) throw std::runtime_error("stdin");
        reader.handle = descriptors[0];
        writer.handle = descriptors[1];
        if (fcntl(writer.handle, F_SETFL, O_NONBLOCK) < 0) throw std::runtime_error("stdin");
#endif
    }

    Json write(std::string const& data) {
        if (writer.handle == invalid) return {{"error","stdin_closed"}};
#ifdef _WIN32
        DWORD size = 0;
        if (WriteFile(writer.handle, data.data(), static_cast<DWORD>(data.size()), &size, nullptr))
            return {{"sent", size}};
        const auto code = GetLastError();
        if (code == ERROR_NO_DATA || code == ERROR_PIPE_BUSY) return {{"sent", 0}};
#else
        ssize_t size;
        do { size = ::write(writer.handle, data.data(), data.size()); } while (size < 0 && errno == EINTR);
        if (size >= 0) return {{"sent", size}};
        if (errno == EAGAIN || errno == EWOULDBLOCK) return {{"sent", 0}};
#endif
        writer.close();
        return {{"error","stdin_closed"}};
    }
};

std::string decode_input(std::string_view hexadecimal) {
    if (hexadecimal.size() > 16384 || hexadecimal.size() % 2) throw std::runtime_error("invalid_data");
    const auto digit = [](unsigned char c) {
        if (c >= '0' && c <= '9') return c - '0';
        if (c >= 'a' && c <= 'f') return c - 'a' + 10;
        if (c >= 'A' && c <= 'F') return c - 'A' + 10;
        throw std::runtime_error("invalid_data");
    };
    std::string decoded(hexadecimal.size() / 2, '\0');
    for (size_t i = 0; i < decoded.size(); ++i) decoded[i] = char(16 * digit(hexadecimal[2*i]) + digit(hexadecimal[2*i+1]));
    return decoded;
}

std::string encode_output(std::string_view value) {
    constexpr std::string_view digits = "0123456789abcdef";
    std::string output;
    output.reserve(value.size() * 2);
    for (unsigned char byte : value) {
        output += digits[byte >> 4];
        output += digits[byte & 15];
    }
    return output;
}

struct Spawn {
    std::string executable, directory;
    std::vector<std::string> arguments;
    std::map<std::string, std::string> overrides;
    bool inherit;
    int timeout;
    bool tree;
};

void check_text(std::string const& value) {
    if (value.find('\0') != value.npos) throw std::runtime_error("nul_argument");
}

#ifdef _WIN32
std::wstring wide(std::string const& value) { return fs::u8path(value).wstring(); }

std::wstring quote(std::wstring const& argument) {
    std::wstring result(1, L'"');
    size_t slashes = 0;
    for (auto c : argument) {
        if (c == L'\\') { ++slashes; continue; }
        result.append(slashes * (c == L'"' ? 2 : 1) + (c == L'"' ? 1 : 0), L'\\');
        result += c;
        slashes = 0;
    }
    result.append(slashes * 2, L'\\');
    return result + L'"';
}

struct Attributes {
    std::vector<unsigned char> storage;
    LPPROC_THREAD_ATTRIBUTE_LIST ptr;
    Attributes() : ptr(nullptr) {
        SIZE_T size = 0;
        InitializeProcThreadAttributeList(nullptr, 1, 0, &size);
        storage.resize(size);
        ptr = reinterpret_cast<LPPROC_THREAD_ATTRIBUTE_LIST>(storage.data());
        if (!InitializeProcThreadAttributeList(ptr, 1, 0, &size)) throw std::runtime_error("streams");
    }
    ~Attributes() { DeleteProcThreadAttributeList(ptr); }
};

struct CaseInsensitive {
    bool operator()(std::wstring const& a, std::wstring const& b) const {
        return CompareStringOrdinal(a.c_str(), -1, b.c_str(), -1, TRUE) == CSTR_LESS_THAN;
    }
};

using Environment = std::map<std::wstring, std::wstring, CaseInsensitive>;
Environment environment(Spawn const& spec) {
    Environment values;
    if (spec.inherit) {
        std::unique_ptr<wchar_t, decltype(&FreeEnvironmentStringsW)> raw(GetEnvironmentStringsW(), FreeEnvironmentStringsW);
        for (auto pos = raw.get(); pos && *pos; pos += std::wcslen(pos) + 1) {
            std::wstring pair(pos);
            auto split = pair.find(L'=', 1);
            if (split != pair.npos) values[pair.substr(0, split)] = pair.substr(split + 1);
        }
    }
    values.erase(L"TRIPOL_DISCORD_WRITE");
    values.erase(L"TRIPOL_DISCORD_READ");
    for (const auto& [key, value] : spec.overrides) values[wide(key)] = wide(value);
    return values;
}

struct Child {
    File process, job;
    unsigned long pid = 0;
    Pipe output, errors;
    Input input;
    Clock::time_point started = Clock::now();
    Clock::time_point finished = started;
    int64_t status = -2;
    int timeout = 0;

    void open(Spawn const& spec) {
        auto env = environment(spec);
        auto name = fs::u8path(spec.executable);
        if (name.extension().empty()) name += L".exe";
        const auto work = fs::absolute(fs::u8path(spec.directory));
        if (name.has_parent_path() || name.has_root_path()) {
            name = fs::absolute(name);
        } else {
            const auto path = env.find(L"PATH");
            if (path == env.end()) throw std::runtime_error("executable_not_found");
            std::wstring_view rest = path->second;
            bool found = false;
            for (;;) {
                auto split = rest.find(L';');
                auto part = rest.substr(0, split);
                if (part.size() >= 2 && part.front() == L'"' && part.back() == L'"') {
                    part.remove_prefix(1);
                    part.remove_suffix(1);
                }
                fs::path base(part);
                // Ignore relative and empty PATH entries on both platforms.
                if (base.is_absolute()) {
                    std::error_code error;
                    auto option = base / name;
                    if (fs::is_regular_file(option, error)) { name = std::move(option); found = true; break; }
                }
                if (split == rest.npos) break;
                rest.remove_prefix(split + 1);
            }
            if (!found) throw std::runtime_error("executable_not_found");
        }
        std::wstring cmd = quote(name.wstring());
        for (const auto& arg : spec.arguments) cmd += L" " + quote(wide(arg));
        if (cmd.size() >= 32767) throw std::runtime_error("argument_limit");
        std::wstring block;
        for (const auto& [key, value] : env) {
            block += key + L"=" + value;
            block.push_back(L'\0');
        }
        if (block.empty()) block.push_back(L'\0');
        block.push_back(L'\0');
        output.open();
        errors.open();
        input.open();
        std::array<HANDLE, 3> handles{input.reader.handle, output.writer.handle, errors.writer.handle};
        Attributes allow;
        if (!UpdateProcThreadAttribute(allow.ptr, 0, PROC_THREAD_ATTRIBUTE_HANDLE_LIST,
                                       handles.data(), sizeof handles, nullptr, nullptr)) throw std::runtime_error("streams");
        STARTUPINFOEXW startup{};
        startup.StartupInfo.cb = sizeof startup;
        startup.StartupInfo.dwFlags = STARTF_USESTDHANDLES;
        startup.StartupInfo.hStdInput = handles[0];
        startup.StartupInfo.hStdOutput = handles[1];
        startup.StartupInfo.hStdError = handles[2];
        startup.lpAttributeList = allow.ptr;
        PROCESS_INFORMATION info{};
        started = Clock::now();
        DWORD flags = EXTENDED_STARTUPINFO_PRESENT | CREATE_UNICODE_ENVIRONMENT | CREATE_NO_WINDOW;
        if (spec.tree) {
            job.handle = CreateJobObjectW(nullptr, nullptr);
            if (!job.handle) {job.handle = invalid; throw std::runtime_error("process_tree");}
            JOBOBJECT_EXTENDED_LIMIT_INFORMATION policy{};
            policy.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
            if (!SetInformationJobObject(job.handle, JobObjectExtendedLimitInformation, &policy, sizeof policy))
                throw std::runtime_error("process_tree");
            flags |= CREATE_SUSPENDED;
        }
        if (!CreateProcessW(name.c_str(), cmd.data(), nullptr, nullptr, TRUE, flags,
                            block.data(), work.c_str(), &startup.StartupInfo, &info)) throw std::runtime_error("spawn");
        process.handle = info.hProcess;
        pid = info.dwProcessId;
        File thread;
        thread.handle = info.hThread;
        if (spec.tree && (!AssignProcessToJobObject(job.handle, process.handle) ||
                          ResumeThread(thread.handle) == static_cast<DWORD>(-1))) {
            TerminateProcess(process.handle, 1);
            throw std::runtime_error("process_tree");
        }
        output.writer.close();
        errors.writer.close();
        input.reader.close();
        timeout = spec.timeout;
    }

    bool collect() {
        if (WaitForSingleObject(process.handle, 0) != WAIT_OBJECT_0) return false;
        DWORD value = 0;
        if (status == -2) status = GetExitCodeProcess(process.handle, &value) ? int64_t(value) : -3;
        job.close();  // A supervised root's exit ends the tree.
        return true;
    }
    void stop() {
        if (job.handle != invalid) TerminateJobObject(job.handle, 1);
        else TerminateProcess(process.handle, 1);
    }
#else
using Environment = std::map<std::string, std::string>;
Environment environment(Spawn const& spec) {
    Environment values;
    if (spec.inherit) {
        for (auto list = environ; *list; ++list) {
            std::string pair(*list);
            auto split = pair.find('=');
            if (split != pair.npos) values[pair.substr(0, split)] = pair.substr(split + 1);
        }
    }
    values.erase("TRIPOL_DISCORD_WRITE");
    values.erase("TRIPOL_DISCORD_READ");
    for (const auto& [key, value] : spec.overrides) values[key] = value;
    return values;
}

struct Actions {
    posix_spawn_file_actions_t value;
    Actions() {
        if (posix_spawn_file_actions_init(&value)) throw std::runtime_error("streams");
    }
    ~Actions() { posix_spawn_file_actions_destroy(&value); }
};

struct Child {
    pid_t pid = 0;
    bool tree = false;
    Pipe output, errors;
    Input input;
    Clock::time_point started = Clock::now();
    Clock::time_point finished = started;
    int64_t status = -2;
    int timeout = 0;

    void open(Spawn const& spec) {
        auto env = environment(spec);
        fs::path name(spec.executable);
        const auto work = fs::absolute(fs::u8path(spec.directory));
        if (name.has_parent_path()) {
            name = fs::absolute(name);
        } else {
            const auto path = env.find("PATH");
            if (path == env.end()) throw std::runtime_error("executable_not_found");
            std::string_view rest = path->second;
            bool found = false;
            for (;;) {
                auto split = rest.find(':');
                fs::path base(rest.substr(0, split));
                if (base.is_absolute()) {
                    std::error_code error;
                    auto option = base / name;
                    if (fs::is_regular_file(option, error) && access(option.c_str(), X_OK) == 0) {
                        name = std::move(option); found = true; break;
                    }
                }
                if (split == rest.npos) break;
                rest.remove_prefix(split + 1);
            }
            if (!found) throw std::runtime_error("executable_not_found");
        }
        std::vector<std::string> owned{spec.executable};
        owned.insert(owned.end(), spec.arguments.begin(), spec.arguments.end());
        std::vector<char*> argv, envp;
        for (auto& a : owned) argv.push_back(a.data());
        argv.push_back(nullptr);
        std::vector<std::string> pairs;
        for (const auto& [key, value] : env) pairs.push_back(key + "=" + value);
        for (auto& entry : pairs) envp.push_back(entry.data());
        envp.push_back(nullptr);
        output.open();
        errors.open();
        input.open();
        Actions io;
        if (posix_spawn_file_actions_addchdir_np(&io.value, work.c_str()) ||
            posix_spawn_file_actions_adddup2(&io.value, input.reader.handle, STDIN_FILENO) ||
            posix_spawn_file_actions_adddup2(&io.value, output.writer.handle, STDOUT_FILENO) ||
            posix_spawn_file_actions_adddup2(&io.value, errors.writer.handle, STDERR_FILENO)) throw std::runtime_error("streams");
        posix_spawnattr_t attributes;
        if (posix_spawnattr_init(&attributes)) throw std::runtime_error("spawn");
        sigset_t signals;
        sigemptyset(&signals);
        sigaddset(&signals, SIGPIPE);
        int result = posix_spawnattr_setsigdefault(&attributes, &signals);
        tree = spec.tree;
        if (!result && tree) result = posix_spawnattr_setpgroup(&attributes, 0);
        if (!result) result = posix_spawnattr_setflags(&attributes, POSIX_SPAWN_SETSIGDEF | (tree ? POSIX_SPAWN_SETPGROUP : 0));
        started = Clock::now();
        if (!result) result = posix_spawn(&pid, name.c_str(), &io.value, &attributes, argv.data(), envp.data());
        posix_spawnattr_destroy(&attributes);
        if (result) { pid = 0; throw std::runtime_error("spawn"); }
        output.writer.close();
        errors.writer.close();
        input.reader.close();
        timeout = spec.timeout;
    }

    bool collect() {
        if (tree) {
            // Keep the leader's PID reserved while signaling the group.
            siginfo_t info{};
            int result;
            do { result = waitid(P_PID, static_cast<id_t>(pid), &info, WEXITED | WNOHANG | WNOWAIT); }
            while (result < 0 && errno == EINTR);
            if (result < 0) { if (status == -2) status = -3; return true; }
            if (!info.si_pid) return false;
            kill(-pid, SIGKILL);
        }
        int value = 0;
        pid_t result;
        do { result = waitpid(pid, &value, WNOHANG); } while (result < 0 && errno == EINTR);
        if (!result) return false;
        if (status == -2) status = result < 0 ? -3 :
            (WIFEXITED(value) ? WEXITSTATUS(value) : (WIFSIGNALED(value) ? 128 + WTERMSIG(value) : -3));
        return true;
    }
    void stop() { kill(tree ? -pid : pid, SIGKILL); }
#endif

    bool reaped = false;
    void refresh() {
        if (reaped) return;
        reaped = collect();
        if (reaped) {
            input.writer.close();
            finished = Clock::now();
        } else if (status == -2 && Clock::now() - started >= std::chrono::milliseconds(timeout)) {
            status = -1;
            stop();
        }
    }
    int64_t duration() const {
        return std::chrono::duration_cast<std::chrono::milliseconds>((reaped ? finished : Clock::now()) - started).count();
    }
    ~Child() {
        if (!pid || reaped) return;
        if (!collect()) {
            stop();
            for (int attempt = 0; attempt < 100 && !collect(); ++attempt)
                std::this_thread::sleep_for(std::chrono::milliseconds(1));
        }
    }
};

Json process_sample(Child const& child) {
    if (child.reaped) return {{"error", "process_exited"}};
#ifdef _WIN32
    FILETIME created, exited, kernel, user;
    PROCESS_MEMORY_COUNTERS usage{};
    if (!GetProcessTimes(child.process.handle, &created, &exited, &kernel, &user) ||
        !GetProcessMemoryInfo(child.process.handle, &usage, sizeof usage)) return {{"error", "process_sample"}};
    auto ticks = [](FILETIME time) { return (uint64_t(time.dwHighDateTime) << 32) | time.dwLowDateTime; };
    return {{"cpu_ms", (ticks(kernel) + ticks(user)) / 10000}, {"rss", usage.WorkingSetSize}};
#else
    std::ifstream stat("/proc/" + std::to_string(child.pid) + "/stat");
    std::string line;
    if (!std::getline(stat, line) || line.rfind(')') == line.npos) return {{"error", "process_sample"}};
    std::istringstream fields(line.substr(line.rfind(')') + 1));
    uint64_t ticks = 0, rss = 0;
    for (int field = 3; field <= 24; ++field) {
        std::string value;
        if (!(fields >> value)) return {{"error", "process_sample"}};
        if (field == 14 || field == 15) ticks += std::stoull(value);
        if (field == 24) rss = std::stoull(value);
    }
    const auto hz = sysconf(_SC_CLK_TCK);
    const auto page = sysconf(_SC_PAGESIZE);
    if (hz <= 0 || page <= 0) return {{"error", "process_sample"}};
    return {{"cpu_ms", ticks / uint64_t(hz) * 1000 + (ticks % uint64_t(hz)) * 1000 / uint64_t(hz)},
            {"rss", rss * uint64_t(page)}};
#endif
}

std::string serialize(Json const& value) {
    return value.dump(-1, ' ', false, Json::error_handler_t::replace);
}

Spawn parse_spawn(Json const& request) {
    Spawn spec{request.at("path"), request.at("directory"), request.at("args"), request.at("env"),
               request.at("inherit"), request.at("timeout"), request.value("tree",false)};
    if (spec.executable.empty() || spec.directory.empty() || spec.timeout < 1 || spec.timeout > 3600000)
        throw std::runtime_error("invalid_options");
    if (spec.arguments.size() > 256 || spec.overrides.size() > 128)
        throw std::runtime_error("argument_limit");
    check_text(spec.executable);
    check_text(spec.directory);
    for (const auto& arg : spec.arguments) check_text(arg);
    for (const auto& [name, value] : spec.overrides) {
        if (name.empty() || name.find('=') != name.npos) throw std::runtime_error("environment_name");
        check_text(name);
        check_text(value);
    }
    return spec;
}
}

struct ProcessService::State {
    std::map<int64_t, std::unique_ptr<Child>> children;
    int64_t next_id = 1;
    std::mutex mutex;
    std::condition_variable changed;
    bool stopping = false;
    std::thread worker{[this] { monitor(); }};

    ~State() {
        {
            std::lock_guard lock(mutex);
            stopping = true;
            changed.notify_one();
        }
        worker.join();
    }

    void monitor() {
        std::unique_lock lock(mutex);
        while (!stopping) {
            const auto now = Clock::now();
            auto next = now + std::chrono::milliseconds(100);
            bool running = false;
            for (auto& entry : children) {
                auto& child = *entry.second;
                child.refresh();
                if (child.reaped) continue;
                running = true;
                if (child.status == -2) next = std::min(next, child.started + std::chrono::milliseconds(child.timeout));
            }
            if (running) changed.wait_until(lock, next);
            else changed.wait(lock);
        }
    }
};

ProcessService::ProcessService() : state(std::make_unique<State>()) {}
ProcessService::~ProcessService() = default;

std::string ProcessService::handle(std::string_view payload) {
    try {
        auto request = Json::parse(payload);
        std::lock_guard lock(state->mutex);
        const auto op = request.at("op").get<std::string>();
        if (op == "start") {
            if (state->children.size() >= 64) return serialize({{"error", "process_capacity"}});
            const auto spec = parse_spawn(request);
            auto child = std::make_unique<Child>();
            child->open(spec);
            const auto id = state->next_id++;
            const auto pid = child->pid;
            state->children.emplace(id, std::move(child));
            state->changed.notify_one();
            return serialize({{"id", id}, {"pid", pid}});
        }
        auto it = state->children.find(request.at("id").get<int64_t>());
        if (it == state->children.end()) return serialize({{"error", "closed"}});
        auto& child = *it->second;
        child.refresh();
        if (op == "status")
            return serialize({{"running", !child.reaped}, {"code", child.status}, {"duration", child.duration()}});
        if (op == "sample") return serialize(process_sample(child));
        if (op == "write") {
            const auto data = decode_input(request.at("hex").get_ref<std::string const&>());
            return serialize(child.input.write(data));
        }
        if (op == "close_in") {
            if (child.input.writer.handle == invalid) return "0";
            child.input.writer.close();
            return "1";
        }
        if (op == "read" || op == "stderr" || op == "read_hex" || op == "stderr_hex") {
            const bool raw = op == "read_hex" || op == "stderr_hex";
            auto& pipe = op == "read" || op == "read_hex" ? child.output : child.errors;
            auto data = pipe.read(child.reaped, raw);
            return serialize({{"data", raw ? encode_output(data) : std::move(data)}});
        }
        if (op == "stop") {
            if (child.reaped || child.status != -2) return "0";
            child.status = -4;
            child.stop();
            return "1";
        }
        if (op == "close") {
            state->children.erase(it);
            return "1";
        }
        return serialize({{"error", "unknown_operation"}});
    } catch (Json::exception const&) {
        return serialize({{"error", "invalid_request"}});
    } catch (std::exception const& failure) {
        return serialize({{"error", failure.what()}});
    }
}
}
