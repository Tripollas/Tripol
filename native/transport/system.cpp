#include "system.hpp"

#include <nlohmann/json.hpp>
#include <cpuid.h>

#include <algorithm>
#include <array>
#include <chrono>
#include <cstdlib>
#include <cstring>
#include <cwchar>
#include <filesystem>
#include <fstream>
#include <limits>
#include <memory>
#include <set>
#include <thread>

#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <psapi.h>
#else
#include <mntent.h>
#include <pwd.h>
#include <sys/utsname.h>
#include <time.h>
#include <unistd.h>
#endif

namespace tripol {
namespace {
using Json = nlohmann::json;
namespace fs = std::filesystem;
using Counters = std::array<uint64_t, 2>;

#ifdef _WIN32
std::string utf8(std::wstring_view text) {
    if (text.empty()) return {};
    auto size = WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS, text.data(), int(text.size()), nullptr, 0, nullptr, nullptr);
    if (!size) return {};
    std::string result(size, '\0');
    WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS, text.data(), int(text.size()), result.data(), size, nullptr, nullptr);
    return result;
}

Json identity() {
    std::array<wchar_t, 32768> buffer{};
    DWORD size = buffer.size();
    auto hostname = GetComputerNameExW(ComputerNameDnsHostname, buffer.data(), &size)
        ? utf8({buffer.data(), size}) : "";
    size = buffer.size();
    auto user = GetUserNameW(buffer.data(), &size) ? utf8({buffer.data(), size - 1}) : "";
    size = GetTempPathW(buffer.size(), buffer.data());
    auto temp = size && size < buffer.size() ? utf8({buffer.data(), size}) : "";
    OSVERSIONINFOW version{};
    version.dwOSVersionInfoSize = sizeof version;
    using Version = LONG(WINAPI*)(OSVERSIONINFOW*);
    auto version_proc = GetProcAddress(GetModuleHandleW(L"ntdll.dll"), "RtlGetVersion");
    Version get_version = nullptr;
    static_assert(sizeof get_version == sizeof version_proc);
    std::memcpy(&get_version, &version_proc, sizeof get_version);
    std::string release;
    if (get_version && get_version(&version) == 0)
        release = std::to_string(version.dwMajorVersion) + "." + std::to_string(version.dwMinorVersion) +
                  "." + std::to_string(version.dwBuildNumber);
    return {{"hostname", hostname}, {"username", user}, {"release", release}, {"temp", temp}};
}

uint64_t uptime() { return GetTickCount64() / 1000; }
uint64_t cores() { return GetActiveProcessorCount(ALL_PROCESSOR_GROUPS); }

Counters cpu_times() {
    auto ticks = [](FILETIME time) { return (uint64_t(time.dwHighDateTime) << 32) | time.dwLowDateTime; };
    FILETIME idle, kernel, user;
    if (!GetSystemTimes(&idle, &kernel, &user)) return {};
    return {ticks(kernel) + ticks(user), ticks(idle)};
}

Json memory() {
    MEMORYSTATUSEX status{};
    status.dwLength = sizeof status;
    if (!GlobalMemoryStatusEx(&status)) return {{"error", "memory_query"}};
    return {{"total", status.ullTotalPhys}, {"available", status.ullAvailPhys}};
}

#else
Json identity() {
    std::array<char, 256> hostname{};
    if (gethostname(hostname.data(), hostname.size() - 1) != 0) hostname.fill(0);
    std::array<char, 16384> buffer{};
    passwd entry{};
    passwd* found = nullptr;
    getpwuid_r(geteuid(), &entry, buffer.data(), buffer.size(), &found);
    utsname name{};
    uname(&name);
    const char* temp = std::getenv("TMPDIR");
    return {{"hostname", hostname.data()}, {"username", found ? found->pw_name : ""}, {"release", name.release},
            {"home", found ? found->pw_dir : ""}, {"temp", temp && *temp ? temp : "/tmp"}};
}

int64_t uptime() {
    timespec elapsed{};
    return clock_gettime(CLOCK_BOOTTIME, &elapsed) == 0 ? elapsed.tv_sec : -1;
}
int64_t cores() { return sysconf(_SC_NPROCESSORS_ONLN); }

Counters cpu_times() {
    std::ifstream stats("/proc/stat");
    std::string label;
    std::array<uint64_t, 8> values{};
    if (!(stats >> label) || label != "cpu") return {};
    uint64_t total = 0;
    for (auto& value : values) {
        if (!(stats >> value)) return {};
        total += value;
    }
    return {total, values[3] + values[4]};
}

Json memory() {
    std::ifstream stats("/proc/meminfo");
    uint64_t total = 0, available = 0;
    for (std::string line; std::getline(stats, line);) {
        if (line.compare(0, 9, "MemTotal:") == 0) total = std::stoull(line.substr(9)) * 1024;
        if (line.compare(0, 13, "MemAvailable:") == 0) available = std::stoull(line.substr(13)) * 1024;
        if (total && available) break;
    }
    if (!total) return {{"error", "memory_query"}};
    return {{"total", total}, {"available", std::min(available, total)}};
}
#endif

Json hardware() {
    unsigned a = 0, b = 0, c = 0, d = 0;
    std::array<char, 13> vendor{};
    if (__get_cpuid(0, &a, &b, &c, &d)) {
        std::memcpy(vendor.data(), &b, 4);
        std::memcpy(vendor.data() + 4, &d, 4);
        std::memcpy(vendor.data() + 8, &c, 4);
    }
    bool sse42 = false, aes = false;
    if (__get_cpuid(1, &a, &b, &c, &d)) {
        sse42 = (c & bit_SSE4_2) != 0;
        aes = (c & bit_AES) != 0;
    }
    std::array<char, 49> model{};
    if (__get_cpuid_max(0x80000000, nullptr) >= 0x80000004) {
        for (unsigned i = 0; i < 3; ++i) {
            std::array<unsigned, 4> part{};
            __cpuid(0x80000002 + i, part[0], part[1], part[2], part[3]);
            std::memcpy(model.data() + i * 16, part.data(), 16);
        }
    }
    std::string label(model.data());
    auto start = label.find_first_not_of(' ');
    if (start != label.npos) label.erase(0,start);
    auto end = label.find_last_not_of(' ');
    if (end != label.npos) label.erase(end + 1);
#ifdef _WIN32
    SYSTEM_INFO info{};
    GetNativeSystemInfo(&info);
    const auto page = info.dwPageSize;
#else
    const auto page = sysconf(_SC_PAGESIZE);
#endif
    return {{"vendor", vendor.data()}, {"model", label}, {"page", page}, {"cores", cores()},
            {"aes", aes}, {"sse42", sse42}, {"avx2", bool(__builtin_cpu_supports("avx2"))}};
}

Json memory_detail() {
#ifdef _WIN32
    PERFORMANCE_INFORMATION info{};
    if (!GetPerformanceInfo(&info, sizeof info)) return {{"error", "memory_query"}};
    return {{"page", info.PageSize}, {"committed", uint64_t(info.CommitTotal) * info.PageSize},
            {"commit_limit", uint64_t(info.CommitLimit) * info.PageSize},
            {"cache", uint64_t(info.SystemCache) * info.PageSize}};
#else
    auto values = Json{{"page", sysconf(_SC_PAGESIZE)}};
    std::ifstream stats("/proc/meminfo");
    for (std::string line; std::getline(stats, line);) {
        auto colon = line.find(':');
        if (colon == line.npos) continue;
        auto name = line.substr(0, colon);
        char const* key = nullptr;
        if (name == "Committed_AS") key = "committed";
        if (name == "CommitLimit") key = "commit_limit";
        if (name == "Cached") key = "cache";
        if (name == "SwapTotal") key = "swap_total";
        if (name == "SwapFree") key = "swap_free";
        if (key) values[key] = std::stoull(line.substr(colon + 1)) * 1024;
    }
    return values;
#endif
}

Json cpu(std::string_view request) {
    unsigned interval = 100;
    {
        auto milliseconds = request.substr(4);
        if (milliseconds.empty() || milliseconds.size() > 4 ||
            milliseconds.find_first_not_of("0123456789") != milliseconds.npos) return {{"error", "sampling_interval"}};
        interval = std::stoul(std::string(milliseconds));
        if (interval < 10 || interval > 1000) return {{"error", "sampling_interval"}};
    }
    auto a = cpu_times();
    std::this_thread::sleep_for(std::chrono::milliseconds(interval));
    auto b = cpu_times();
    int64_t usage = -1;
    if (a[0] && b[0] > a[0] && b[1] >= a[1]) {
        const double elapsed = double(b[0] - a[0]);
        usage = static_cast<int64_t>(std::clamp(1.0 - double(b[1] - a[1]) / elapsed, 0.0, 1.0) * 10000);
    }
    return {{"cores", cores()}, {"usage", usage}, {"sample_ms", interval}};
}

Json disk(fs::path const& path, std::string const& name, std::string const& type) {
    std::error_code failure;
    const auto space = fs::space(path, failure);
    if (failure || space.capacity > uint64_t(std::numeric_limits<int64_t>::max())) return nullptr;
    return {{"name", name}, {"mount", path.u8string()}, {"type", type}, {"total", space.capacity},
            {"free", space.free}, {"available", space.available}};
}

Json disks() {
    Json result = Json::array();
#ifdef _WIN32
    std::array<wchar_t, 512> drives{};
    auto size = GetLogicalDriveStringsW(drives.size(), drives.data());
    if (!size || size >= drives.size()) return result;
    for (auto path = drives.data(); *path; path += std::wcslen(path) + 1) {
        if (GetDriveTypeW(path) != DRIVE_FIXED) continue;
        std::array<wchar_t, 64> fs_name{};
        GetVolumeInformationW(path, nullptr, 0, nullptr, nullptr, nullptr, fs_name.data(), fs_name.size());
        auto row = disk(path, utf8(path), utf8(fs_name.data()));
        if (!row.is_null()) result.push_back(std::move(row));
    }
#else
    std::unique_ptr<FILE, decltype(&endmntent)> mounts(setmntent("/proc/self/mounts", "r"), endmntent);
    if (!mounts) return result;
    std::set<std::string> seen;
    std::array<char, 8192> buffer{};
    mntent entry{};
    while (getmntent_r(mounts.get(), &entry, buffer.data(), buffer.size())) {
        const std::string_view path(entry.mnt_dir), device(entry.mnt_fsname);
        if (path != "/" && device.compare(0, 5, "/dev/") != 0) continue;
        if (!seen.insert(std::string(path)).second) continue;
        auto row = disk(entry.mnt_dir, entry.mnt_fsname, entry.mnt_type);
        if (!row.is_null()) result.push_back(std::move(row));
    }
#endif
    return result;
}
}

std::string system_info(std::string_view request) {
    try {
        Json value;
        if (request == "identity") value = identity();
        else if (request == "epoch") value = {{"milliseconds", std::chrono::duration_cast<std::chrono::milliseconds>(
            std::chrono::system_clock::now().time_since_epoch()).count()}};
        else if (request == "uptime") value = {{"seconds", uptime()}};
        else if (request == "memory") value = memory();
        else if (request == "disks") value = disks();
        else if (request == "hardware") value = hardware();
        else if (request == "memdetail") value = memory_detail();
        else if (request.substr(0,5) == "disk:" && request.size() > 5 && request.size() <= 4101)
            value = disk(fs::u8path(request.substr(5)), "", "");
        else if (request.substr(0, 4) == "cpu:") value = cpu(request);
        else return R"({"error":"unknown_operation"})";
        auto result = value.dump(-1, ' ', false, Json::error_handler_t::replace);
        if (result.size() > 65535) return R"({"error":"result_limit"})";
        return result;
    } catch (std::exception const&) {
        return R"({"error":"system_query"})";
    }
}
}
