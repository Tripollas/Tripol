#include "cookies.hpp"
#include "snapshot_file.hpp"

#include <nlohmann/json.hpp>

#include <algorithm>
#include <array>
#include <charconv>
#include <ctime>
#include <optional>
#include <vector>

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
    SnapshotLock<CookieError> lock;
    std::string origin, host;
    bool https;
    std::vector<Cookie> loaded;
    std::optional<std::string> pending;

    Storage(const std::string& raw, std::string scoped_origin, std::string scoped_host, bool secure)
        : path(snapshot_path<CookieError>(raw, "cookie_store_path")),
          lock(fs::path(path).concat(".lock"), "cookie_store_locked"),
          origin(std::move(scoped_origin)), host(normal_host(scoped_host)), https(secure) {
        if (!ascii_host(host)) throw CookieError("cookie_store_requires_base");
        read();
    }

    void read() {
        auto body = read_snapshot<CookieError>(path, max_file, "cookie_store_file");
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
    if (!write_snapshot(storage->path, *storage->pending)) return false;
    storage->pending.reset();
    return true;
}

} // namespace tripol
