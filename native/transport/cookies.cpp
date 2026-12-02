#include "cookies.hpp"
#include "staged_file.hpp"

#include <nlohmann/json.hpp>

#include <algorithm>
#include <array>
#include <charconv>
#include <ctime>
#include <optional>
#include <vector>

#ifndef _WIN32
#include <sys/file.h>
#include <sys/stat.h>
#endif

namespace tripol {
namespace {

using Json = nlohmann::json;
constexpr size_t max_file = 1024 * 1024;
constexpr size_t max_cookies = 512;

bool plain(std::string_view text, std::string_view rejected = "") {
    return std::all_of(text.begin(), text.end(), [&](unsigned char c) {
        return c >= 32 && c < 127 && rejected.find(c) == std::string_view::npos;
    });
}

std::string lower(std::string_view text) {
    std::string value(text);
    for (char& c : value) if (c >= 'A' && c <= 'Z') c += 'a' - 'A';
    return value;
}

std::string normal_host(std::string_view value) {
    if (value.size() > 2 && value.front() == '[' && value.back() == ']') value = value.substr(1, value.size() - 2);
    if (!value.empty() && value.back() == '.') value.remove_suffix(1);
    return lower(value);
}

bool ascii_host(std::string_view host) {
    return !host.empty() && plain(host, " /\\?#@\t") &&
           std::all_of(host.begin(), host.end(), [](unsigned char c) {
               return (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '.' || c == '-' || c == ':';
           });
}

bool numeric_host(std::string_view host) {
    return host.find(':') != std::string_view::npos ||
           std::all_of(host.begin(), host.end(), [](unsigned char c) { return (c >= '0' && c <= '9') || c == '.'; });
}

int decimal(std::string_view text) {
    int result = 0;
    auto parse = std::from_chars(text.data(), text.data() + text.size(), result);
    return (!text.empty() && parse.ec == std::errc() && parse.ptr == text.data() + text.size() && result >= 0)
        ? result : -1;
}

bool utc(std::time_t seconds, std::tm& result) {
#ifdef _WIN32
    return gmtime_s(&result, &seconds) == 0;
#else
    return gmtime_r(&seconds, &result) != nullptr;
#endif
}

std::optional<std::time_t> parse_expiry(std::string_view text) {
    if (text.size() < 20 || text[4] != '-' || text[7] != '-' || text[10] != 'T' || text[13] != ':' || text[16] != ':') {
        return std::nullopt;
    }
    std::tm result{};
    const int year = decimal(text.substr(0, 4));
    const int month = decimal(text.substr(5, 2));
    result.tm_mday = decimal(text.substr(8, 2));
    result.tm_hour = decimal(text.substr(11, 2));
    result.tm_min = decimal(text.substr(14, 2));
    result.tm_sec = decimal(text.substr(17, 2));
    if (year < 1970 || month < 1 || month > 12 || result.tm_mday < 1 || result.tm_mday > 31 ||
        result.tm_hour < 0 || result.tm_hour > 23 || result.tm_min < 0 || result.tm_min > 59 ||
        result.tm_sec < 0 || result.tm_sec > 59) return std::nullopt;
    result.tm_year = year - 1900;
    result.tm_mon = month - 1;
    auto zone = text.substr(19);
    if (!zone.empty() && zone.front() == '.') {
        auto end = zone.find_first_not_of("0123456789", 1);
        if (end == std::string_view::npos || end < 2 || end > 10) return std::nullopt;
        zone.remove_prefix(end);
    }
    int offset = 0;
    if (zone != "Z") {
        if (zone.size() != 6 || (zone[0] != '+' && zone[0] != '-') || zone[3] != ':') return std::nullopt;
        auto hours = decimal(zone.substr(1, 2));
        auto minutes = decimal(zone.substr(4, 2));
        if (hours < 0 || hours > 23 || minutes < 0 || minutes > 59) return std::nullopt;
        offset = (hours * 60 + minutes) * 60 * (zone[0] == '+' ? 1 : -1);
    }
    const auto original = result;
#ifdef _WIN32
    const std::time_t seconds = _mkgmtime(&result);
#else
    const std::time_t seconds = timegm(&result);
#endif
    if (seconds < 0 || result.tm_mday != original.tm_mday || result.tm_mon != original.tm_mon ||
        result.tm_year != original.tm_year) return std::nullopt;
    return seconds - offset;
}

std::string format_expiry(std::time_t value) {
    std::tm time{};
    std::array<char, 32> text{};
    if (!utc(value, time) || std::strftime(text.data(), text.size(), "%Y-%m-%dT%H:%M:%SZ", &time) != 20) return {};
    return text.data();
}

bool field_name(std::string_view name) {
    return !name.empty() && std::all_of(name.begin(), name.end(), [](unsigned char c) {
        return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') ||
               std::string_view("!#$%&'*+-.^`_|~").find(c) != std::string_view::npos;
    });
}

struct Cookie {
    std::string name, value, path, domain;
    std::time_t expires = 0;
    bool secure = false, http_only = false;

    bool valid(std::string_view host, bool https) const {
        if (!field_name(name) || !plain(value, "\";\\") || path.empty() || path.front() != '/' ||
            !plain(path, ";") || (secure && !https) ||
            name.size() + value.size() + path.size() + domain.size() > 4096) return false;
        if (domain.empty() || domain == host) return true;
        return !numeric_host(host) && ascii_host(domain) && host.size() > domain.size() &&
            host[host.size() - domain.size() - 1] == '.' && host.substr(host.size() - domain.size()) == domain;
    }

    std::string curl_record(const std::string& host) const {
        std::string line = http_only ? "#HttpOnly_" : "";
        line += domain.empty() ? host + "\tFALSE\t" : "." + domain + "\tTRUE\t";
        return line + path + (secure ? "\tTRUE\t" : "\tFALSE\t") + std::to_string(expires) +
            '\t' + name + '\t' + value;
    }

    Json record() const {
        return Json{{"Name", name}, {"Value", value}, {"Path", path}, {"Domain", domain},
                    {"Expires", format_expiry(expires)}, {"Secure", secure}, {"HttpOnly", http_only}};
    }
};

std::optional<Cookie> split_cookie(std::string_view text, std::string_view host) {
    Cookie cookie;
    const std::string_view only = "#HttpOnly_";
    cookie.http_only = text.substr(0, only.size()) == only;
    if (cookie.http_only) text.remove_prefix(only.size());
    std::array<std::string_view, 7> fields;
    for (size_t i = 0; i + 1 < fields.size(); ++i) {
        auto tab = text.find('\t');
        if (tab == std::string_view::npos) return std::nullopt;
        fields[i] = text.substr(0, tab);
        text.remove_prefix(tab + 1);
    }
    fields.back() = text;
    if (fields[0].empty() || (fields[1] == "FALSE" && normal_host(fields[0]) != host) ||
        (fields[1] != "FALSE" && fields[1] != "TRUE") || (fields[3] != "FALSE" && fields[3] != "TRUE")) {
        return std::nullopt;
    }
    cookie.domain = fields[1] == "TRUE" ? lower(fields[0]) : "";
    if (!cookie.domain.empty() && cookie.domain.front() == '.') cookie.domain.erase(0, 1);
    cookie.path = fields[2];
    cookie.secure = fields[3] == "TRUE";
    auto epoch = std::from_chars(fields[4].data(), fields[4].data() + fields[4].size(), cookie.expires);
    if (epoch.ec != std::errc() || epoch.ptr != fields[4].data() + fields[4].size()) return std::nullopt;
    cookie.name = fields[5];
    cookie.value = fields[6];
    return cookie;
}

class Lock {
public:
    explicit Lock(const fs::path& path) {
#ifdef _WIN32
        handle = CreateFileW(path.c_str(), GENERIC_READ | GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE,
                             nullptr, OPEN_ALWAYS, FILE_FLAG_OPEN_REPARSE_POINT, nullptr);
        if (handle == INVALID_HANDLE_VALUE) throw CookieError("cookie_store_locked");
        BY_HANDLE_FILE_INFORMATION info{};
        OVERLAPPED at{};
        if (!GetFileInformationByHandle(handle, &info) ||
            (info.dwFileAttributes & (FILE_ATTRIBUTE_DIRECTORY | FILE_ATTRIBUTE_REPARSE_POINT)) ||
            !LockFileEx(handle, LOCKFILE_FAIL_IMMEDIATELY | LOCKFILE_EXCLUSIVE_LOCK, 0, 1, 0, &at)) {
            CloseHandle(handle);
            throw CookieError("cookie_store_locked");
        }
#else
        handle = open(path.c_str(), O_RDWR | O_CREAT | O_NOFOLLOW | O_CLOEXEC | O_NONBLOCK, 0600);
        if (handle < 0) throw CookieError("cookie_store_locked");
        struct stat info{};
        if (fstat(handle, &info) != 0 || !S_ISREG(info.st_mode) || flock(handle, LOCK_EX | LOCK_NB) != 0) {
            close(handle);
            throw CookieError("cookie_store_locked");
        }
#endif
    }

    ~Lock() {
#ifdef _WIN32
        CloseHandle(handle);
#else
        close(handle);
#endif
    }

    Lock(const Lock&) = delete;
    Lock& operator=(const Lock&) = delete;

private:
#ifdef _WIN32
    HANDLE handle = INVALID_HANDLE_VALUE;
#else
    int handle = -1;
#endif
};

fs::path store_path(const std::string& raw) {
    if (raw.empty() || raw.find('\0') != std::string::npos) throw CookieError("cookie_store_path");
    std::error_code problem;
    auto path = fs::absolute(fs::u8path(raw), problem);
    if (problem || path.filename().empty()) throw CookieError("cookie_store_path");
#ifdef _WIN32
    if (!fs::is_directory(path.parent_path(), problem)) throw CookieError("cookie_store_path");
#else
    struct stat parent{};
    if (stat(path.parent_path().c_str(), &parent) != 0 || !S_ISDIR(parent.st_mode) ||
        (parent.st_mode & 0022) != 0) throw CookieError("cookie_store_path");
#endif
    return path;
}

std::optional<std::string> read_snapshot(const fs::path& path) {
    std::FILE* input = nullptr;
#ifdef _WIN32
    HANDLE handle = CreateFileW(path.c_str(), GENERIC_READ, FILE_SHARE_READ, nullptr, OPEN_EXISTING,
                                FILE_FLAG_OPEN_REPARSE_POINT, nullptr);
    if (handle == INVALID_HANDLE_VALUE) {
        if (GetLastError() == ERROR_FILE_NOT_FOUND) return std::nullopt;
        throw CookieError("cookie_store_file");
    }
    BY_HANDLE_FILE_INFORMATION info{};
    if (GetFileType(handle) != FILE_TYPE_DISK || !GetFileInformationByHandle(handle, &info) ||
        (info.dwFileAttributes & (FILE_ATTRIBUTE_REPARSE_POINT | FILE_ATTRIBUTE_DIRECTORY)) ||
        info.nFileSizeHigh != 0 || info.nFileSizeLow > max_file) {
        CloseHandle(handle);
        throw CookieError("cookie_store_file");
    }
    const auto descriptor = _open_osfhandle(reinterpret_cast<intptr_t>(handle), _O_RDONLY | _O_BINARY);
    if (descriptor < 0) CloseHandle(handle);
    else {
        input = _fdopen(descriptor, "rb");
        if (!input) _close(descriptor);
    }
#else
    int descriptor = open(path.c_str(), O_RDONLY | O_NOFOLLOW | O_CLOEXEC | O_NONBLOCK);
    if (descriptor < 0) {
        if (errno == ENOENT) return std::nullopt;
        throw CookieError("cookie_store_file");
    }
    struct stat info{};
    if (fstat(descriptor, &info) == 0 && S_ISREG(info.st_mode) && (info.st_mode & 0077) == 0 &&
        info.st_size >= 0 && static_cast<uint64_t>(info.st_size) <= max_file) input = fdopen(descriptor, "rb");
    if (!input) close(descriptor);
#endif
    if (!input) throw CookieError("cookie_store_file");
    auto close_file = [](std::FILE* file) { std::fclose(file); };
    std::unique_ptr<std::FILE, decltype(close_file)> stream(input, close_file);
    std::string contents;
    std::array<char, 4096> chunk;
    while (auto count = std::fread(chunk.data(), 1, chunk.size(), stream.get())) {
        if (count > max_file - contents.size()) throw CookieError("cookie_store_file");
        contents.append(chunk.data(), count);
    }
    if (std::ferror(stream.get())) throw CookieError("cookie_store_file");
    return contents;
}

// Limit parser nesting before constructing a JSON tree from the disk file.
bool shallow(std::string_view text) {
    unsigned depth = 0;
    bool quoted = false, escape = false;
    for (char item : text) {
        if (quoted) {
            if (escape) escape = false;
            else if (item == '\\') escape = true;
            else if (item == '"') quoted = false;
        } else if (item == '"') quoted = true;
        else if (item == '{' || item == '[') {
            if (++depth > 8) return false;
        } else if (item == '}' || item == ']') {
            if (depth == 0) return false;
            --depth;
        }
    }
    return depth == 0 && !quoted;
}

} // namespace

struct CookieStore::Storage {
    fs::path path;
    Lock lock;
    std::string origin, host;
    bool https;
    std::vector<Cookie> loaded;
    std::optional<std::string> pending;

    Storage(const std::string& raw, std::string scoped_origin, std::string scoped_host, bool secure)
        : path(store_path(raw)), lock(fs::path(path).concat(".lock")),
          origin(std::move(scoped_origin)), host(normal_host(scoped_host)), https(secure) {
        if (!ascii_host(host)) throw CookieError("cookie_store_requires_base");
        read();
    }

    void read() {
        auto body = read_snapshot(path);
        if (!body) return;
        if (!shallow(*body)) throw CookieError("cookie_store_format");
        try {
            const auto snapshot = Json::parse(*body);
            if (snapshot.value("Version", 0) != 1) throw CookieError("cookie_store_format");
            if (snapshot.at("Origin").get_ref<const std::string&>() != origin) throw CookieError("cookie_store_origin");
            const auto& values = snapshot.at("Cookies");
            if (values.is_null()) return; // The reference emits null for an empty store.
            if (!values.is_array() || values.size() > max_cookies) throw CookieError("cookie_store_format");
            for (const auto& value : values) {
                Cookie cookie;
                cookie.name = value.at("Name").get<std::string>();
                cookie.value = value.at("Value").get<std::string>();
                cookie.path = value.at("Path").get<std::string>();
                cookie.domain = lower(value.value("Domain", ""));
                if (!cookie.domain.empty() && cookie.domain.front() == '.') cookie.domain.erase(0, 1);
                cookie.secure = value.value("Secure", false);
                cookie.http_only = value.value("HttpOnly", false);
                auto expires = parse_expiry(value.at("Expires").get_ref<const std::string&>());
                if (!expires || value.value("MaxAge", 0) != 0 || value.value("Partitioned", false) ||
                    !cookie.valid(host, https)) throw CookieError("cookie_store_format");
                cookie.expires = *expires;
                if (cookie.expires > std::time(nullptr)) loaded.push_back(std::move(cookie));
            }
        } catch (const Json::exception&) {
            throw CookieError("cookie_store_format");
        }
    }
};

CookieStore::CookieStore(const std::string& path, std::string origin, std::string host, bool secure)
    : storage(std::make_unique<Storage>(path, std::move(origin), std::move(host), secure)) {}

CookieStore::~CookieStore() = default;

bool CookieStore::allows(std::string_view origin) const { return origin == storage->origin; }

void CookieStore::load(CURLSH* share) const {
    if (storage->loaded.empty()) return;
    std::unique_ptr<CURL, decltype(&curl_easy_cleanup)> easy(curl_easy_init(), curl_easy_cleanup);
    if (!easy || curl_easy_setopt(easy.get(), CURLOPT_SHARE, share) != CURLE_OK ||
        curl_easy_setopt(easy.get(), CURLOPT_COOKIEFILE, "") != CURLE_OK) throw CookieError("cookie_store_format");
    for (const auto& cookie : storage->loaded) {
        auto line = cookie.curl_record(storage->host);
        if (curl_easy_setopt(easy.get(), CURLOPT_COOKIELIST, line.c_str()) != CURLE_OK) {
            throw CookieError("cookie_store_format");
        }
    }
    std::vector<Cookie>().swap(storage->loaded);
}

bool CookieStore::save(const curl_slist* cookies) {
    auto records = Json::array();
    const auto now = std::time(nullptr);
    for (auto* item = cookies; item; item = item->next) {
        auto cookie = split_cookie(item->data, storage->host);
        if (!cookie || cookie->expires <= now || !cookie->valid(storage->host, storage->https) ||
            format_expiry(cookie->expires).empty()) continue;
        records.push_back(cookie->record());
    }
    if (records.size() > max_cookies) return false;
    auto contents = Json{{"Version", 1}, {"Origin", storage->origin}, {"Cookies", std::move(records)}}.dump();
    if (contents.size() > max_file) return false;
    storage->pending = std::move(contents);
    return flush();
}

bool CookieStore::flush() {
    if (!storage->pending) return true;
    StagedFile file(storage->path, true);
    const auto& data = *storage->pending;
    if (!file.open() || std::fwrite(data.data(), 1, data.size(), file.stream) != data.size() || !file.publish()) {
        return false;
    }
    storage->pending.reset();
    return true;
}

} // namespace tripol
