#include "http.hpp"

#include <curl/curl.h>
#include <nlohmann/json.hpp>

#include <algorithm>
#include <charconv>
#include <chrono>
#include <condition_variable>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <memory>
#include <mutex>
#include <stdexcept>
#include <thread>
#include <unordered_map>
#include <vector>

#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <fcntl.h>
#include <io.h>
#else
#include <fcntl.h>
#include <sys/stat.h>
#include <unistd.h>
#endif

namespace tripol {
namespace {

using Json = nlohmann::json;
using Clock = std::chrono::steady_clock;
using namespace std::chrono_literals;
namespace fs = std::filesystem;

constexpr size_t frame_limit = 65535;
constexpr size_t body_limit = 48 * 1024;
constexpr size_t header_limit = 64 * 1024;

std::string error(std::string_view code) {
    return Json{{"error", code}}.dump();
}

struct RequestError : std::runtime_error {
    using std::runtime_error::runtime_error;
};

std::string lower(std::string value) {
    for (char& c : value) if (c >= 'A' && c <= 'Z') c += 'a' - 'A';
    return value;
}

bool valid_text(std::string_view value) {
    // Inline results must be valid UTF-8 without embedded NUL.
    for (size_t i = 0; i < value.size();) {
        unsigned char c = value[i++];
        if (c == 0) return false;
        if (c < 128) continue;
        if (c < 0xc2 || c > 0xf4) return false;
        unsigned int rest = c < 0xe0 ? 1 : c < 0xf0 ? 2 : 3;
        if (value.size() - i < rest) return false;
        unsigned char first = value[i];
        if ((c == 0xe0 && first < 0xa0) || (c == 0xed && first > 0x9f) ||
            (c == 0xf0 && first < 0x90) || (c == 0xf4 && first > 0x8f)) return false;
        while (rest--) if ((static_cast<unsigned char>(value[i++]) & 0xc0) != 0x80) return false;
    }
    return true;
}

bool token(std::string_view name) {
    if (name.empty() || name.size() > 128) return false;
    return std::all_of(name.begin(), name.end(), [](unsigned char c) {
        return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') ||
               std::string_view("!#$%&'*+-.^`_|~").find(c) != std::string_view::npos;
    });
}

void safe_header(const std::string& name, std::string_view value) {
    const auto key = lower(name);
    if (!token(name) || value.size() > 8192 || std::any_of(value.begin(), value.end(), [](unsigned char c) {
            return c != '\t' && (c < 32 || c == 127);
        }) || key == "host" || key == "content-length" || key == "transfer-encoding" ||
        key == "connection" || key == "upgrade" || key == "proxy-authorization" ||
        key == "proxy-connection" || key == "trailer") throw RequestError("invalid_header");
}

using Url = std::unique_ptr<CURLU, decltype(&curl_url_cleanup)>;

std::string part(CURLU* url, CURLUPart field, unsigned flags = 0) {
    char* raw = nullptr;
    if (curl_url_get(url, field, &raw, flags) != CURLUE_OK) return {};
    std::unique_ptr<char, decltype(&curl_free)> value(raw, curl_free);
    return value.get();
}

std::string origin(CURLU* url) {
    auto scheme = part(url, CURLUPART_SCHEME);
    auto host = lower(part(url, CURLUPART_HOST));
    auto port = part(url, CURLUPART_PORT, CURLU_DEFAULT_PORT);
    if ((scheme != "https" && scheme != "http") || host.empty() || port.empty() || port == "0") {
        throw RequestError("invalid_url");
    }
    return scheme + "://" + host + ':' + port;
}

void set_url(CURLU* url, const std::string& text) {
    if (text.empty() || text.find('#') != std::string::npos ||
        std::any_of(text.begin(), text.end(), [](unsigned char c) { return c <= 32 || c == 127 || c == '\\'; }) ||
        curl_url_set(url, CURLUPART_URL, text.c_str(), CURLU_DISALLOW_USER) != CURLUE_OK) {
        throw RequestError("invalid_url");
    }
}

bool has_http_scheme(std::string_view address) {
    const auto scheme = lower(std::string(address.substr(0, address.find(':'))));
    return (scheme == "http" || scheme == "https") && address.substr(scheme.size(), 3) == "://";
}

std::string escaped(const std::string& input) {
    std::unique_ptr<char, decltype(&curl_free)> value(
        curl_easy_escape(nullptr, input.data(), static_cast<int>(input.size())), curl_free);
    if (!value) throw std::bad_alloc();
    return value.get();
}

std::string form_data(const Json& entries) {
    if (!entries.is_array()) throw RequestError("invalid_request");
    std::string form;
    for (const auto& entry : entries) {
        if (!form.empty()) form += '&';
        form += escaped(entry.at("name").get<std::string>()) + '=' + escaped(entry.at("value").get<std::string>());
    }
    return form;
}

struct Request {
    Json data;
    Url url{curl_url(), curl_url_cleanup};
    std::string method, base, original_origin, bearer, user, password, key_name, key_value;
    std::string encoding, body, destination;
    Json headers, form, files;
    uint64_t session = 0;
    int retries = 0;
    long timeout = 15000;
    bool redirect = false;
    bool basic = false;

    explicit Request(Json value) : data(std::move(value)) {
        if (!url) throw std::bad_alloc();
        method = data.value("method", "");
        if (method != "GET" && method != "POST" && method != "PUT" && method != "PATCH" &&
            method != "DELETE" && method != "HEAD" && method != "OPTIONS") throw RequestError("invalid_method");
        session = data.value("session", uint64_t{0});
        base = data.value("base", "");
        retries = data.value("retries", 0);
        timeout = data.value("timeout", 0L);
        if (timeout < 0 || timeout > 3600000 || retries < 0 || retries > 3) throw RequestError("invalid_limits");
        if (timeout == 0) timeout = 15000;
        const auto policy = data.value("redirect", "none");
        if (policy != "none" && policy != "same-origin") throw RequestError("invalid_redirect");
        redirect = policy == "same-origin" && (method == "GET" || method == "HEAD");

        headers = data.value("headers", Json::array());
        form = data.value("form", Json::array());
        files = data.value("files", Json::array());
        if (!headers.is_array() || !form.is_array() || !files.is_array()) throw RequestError("invalid_request");
        if (files.size() > 32) throw RequestError("upload_limit");
        for (const auto& item : headers) safe_header(item.at("name").get<std::string>(), item.at("value").get<std::string>());
        bearer = data.value("bearer", "");
        basic = data.value("basic", false);
        user = data.value("user", "");
        password = data.value("password", "");
        if (!bearer.empty()) safe_header("Authorization", bearer);
        if ((basic && (!bearer.empty() || user.find(':') != std::string::npos || !valid_text(user) ||
                       !valid_text(password)))) throw RequestError("invalid_authentication");
        key_name = data.value("keyName", "");
        key_value = data.value("keyValue", "");
        if (!key_name.empty()) safe_header(key_name, key_value);
        if (session && base.empty() && (!bearer.empty() || basic || !key_name.empty())) {
            throw RequestError("authentication_requires_base");
        }

        const auto target = data.value("url", "");
        if (!base.empty()) {
            if (!has_http_scheme(base)) throw RequestError("invalid_base_url");
            set_url(url.get(), base);
            original_origin = origin(url.get());
            if (target.compare(0, 2, "//") == 0) throw RequestError("cross_origin");
        }
        else if (!has_http_scheme(target)) throw RequestError("invalid_url");
        set_url(url.get(), target);
        const auto target_origin = origin(url.get());
        if (!original_origin.empty() && original_origin != target_origin) throw RequestError("cross_origin");
        original_origin = target_origin;
        if (data.value("secure", false) && part(url.get(), CURLUPART_SCHEME) != "https") throw RequestError("invalid_url");
        const auto query = form_data(data.value("query", Json::array()));
        if (!query.empty() && curl_url_set(url.get(), CURLUPART_QUERY, query.c_str(), CURLU_APPENDQUERY) != CURLUE_OK) {
            throw RequestError("invalid_query");
        }

        encoding = data.value("encoding", "");
        body = data.value("body", "");
        destination = data.value("destination", "");
        if (!destination.empty() && (method != "GET" || !valid_text(destination))) throw RequestError("invalid_download");
        if (encoding == "json" && !Json::accept(body)) throw RequestError("invalid_json");
        if (encoding != "" && encoding != "text" && encoding != "json") throw RequestError("invalid_request");
        if ((!files.empty() || !form.empty()) && (!body.empty() || !encoding.empty())) {
            throw RequestError("mixed_request_body");
        }
    }

    bool can_retry() const {
        return body.empty() && encoding.empty() && form.empty() && files.empty() &&
               (method == "GET" || method == "HEAD" || method == "OPTIONS");
    }
};

struct Download {
    fs::path temporary;
    fs::path destination;
    std::FILE* stream = nullptr;
    const char* error = "file_error";

    explicit Download(const std::string& name) : destination(fs::u8path(name)) {}

    ~Download() { reset(); }

    void reset() noexcept {
        if (stream) std::fclose(stream);
        stream = nullptr;
        if (!temporary.empty()) {
            std::error_code ignored;
            fs::remove(temporary, ignored);
        }
        temporary.clear();
    }

    bool open() {
        std::error_code issue;
        if (fs::exists(fs::symlink_status(destination, issue))) {
            error = "file_exists";
            return false;
        }
#ifdef _WIN32
        static uint64_t serial = 0;  // All downloads are opened by the transport thread.
        for (int attempt = 0; attempt < 16; ++attempt) {
            auto candidate = destination.parent_path() / ("tripol-download-" +
                std::to_string(GetCurrentProcessId()) + "-" + std::to_string(++serial) + ".tmp");
            HANDLE handle = CreateFileW(candidate.c_str(), GENERIC_WRITE, 0, nullptr, CREATE_NEW,
                                        FILE_ATTRIBUTE_NORMAL, nullptr);
            if (handle == INVALID_HANDLE_VALUE) {
                if (GetLastError() == ERROR_FILE_EXISTS || GetLastError() == ERROR_ALREADY_EXISTS) continue;
                return false;
            }
            temporary = std::move(candidate);
            int fd = _open_osfhandle(reinterpret_cast<intptr_t>(handle), _O_WRONLY | _O_BINARY);
            if (fd < 0) CloseHandle(handle);
            else {
                stream = _fdopen(fd, "wb");
                if (!stream) _close(fd);
            }
            return stream != nullptr;
        }
        return false;
#else
        auto pattern = (destination.parent_path() / ".tripol-download-XXXXXX").string();
        int fd = mkstemp(pattern.data());
        if (fd < 0) return false;
        temporary = pattern;
        stream = fdopen(fd, "wb");
        if (!stream) close(fd);
        return stream != nullptr;
#endif
    }

    bool publish() {
        if (!stream && !open()) return false;
        bool flushed = std::fflush(stream) == 0;
#ifdef _WIN32
        flushed = flushed && _commit(_fileno(stream)) == 0;
#else
        flushed = flushed && fsync(fileno(stream)) == 0;
#endif
        const bool closed = std::fclose(stream) == 0;
        stream = nullptr;
        if (!flushed || !closed) return false;
#ifdef _WIN32
        if (MoveFileExW(temporary.c_str(), destination.c_str(), MOVEFILE_WRITE_THROUGH)) return true;
        auto issue = GetLastError();
        if (issue == ERROR_FILE_EXISTS || issue == ERROR_ALREADY_EXISTS) error = "file_exists";
#else
        if (link(temporary.c_str(), destination.c_str()) == 0) return true;
        if (errno == EEXIST) error = "file_exists";
#endif
        return false;
    }
};

struct Upload {
    std::FILE* file = nullptr;
    curl_off_t length = 0, position = 0;
    curl_off_t& progress;

    Upload(const fs::path& path, curl_off_t& sent) : progress(sent) {
#ifdef _WIN32
        HANDLE handle = CreateFileW(path.c_str(), GENERIC_READ, FILE_SHARE_READ, nullptr, OPEN_EXISTING,
                                   FILE_FLAG_OPEN_REPARSE_POINT | FILE_FLAG_SEQUENTIAL_SCAN, nullptr);
        if (handle == INVALID_HANDLE_VALUE) throw RequestError("upload_open");
        BY_HANDLE_FILE_INFORMATION info{};
        if (GetFileType(handle) != FILE_TYPE_DISK || !GetFileInformationByHandle(handle, &info) ||
            (info.dwFileAttributes & (FILE_ATTRIBUTE_DIRECTORY | FILE_ATTRIBUTE_REPARSE_POINT)) ||
            (info.nFileSizeHigh & 0x80000000U)) {
            CloseHandle(handle);
            throw RequestError("upload_open");
        }
        length = (static_cast<curl_off_t>(info.nFileSizeHigh) << 32) + info.nFileSizeLow;
        int descriptor = _open_osfhandle(reinterpret_cast<intptr_t>(handle), _O_RDONLY | _O_BINARY);
        if (descriptor < 0) CloseHandle(handle);
        else {
            file = _fdopen(descriptor, "rb");
            if (!file) _close(descriptor);
        }
#else
        int descriptor = open(path.c_str(), O_RDONLY | O_NOFOLLOW | O_CLOEXEC | O_NONBLOCK);
        if (descriptor < 0) throw RequestError("upload_open");
        struct stat info{};
        if (fstat(descriptor, &info) == 0 && S_ISREG(info.st_mode) && info.st_size >= 0) {
            length = info.st_size;
            file = fdopen(descriptor, "rb");
        }
        if (!file) close(descriptor);
#endif
        if (!file) throw RequestError("upload_open");
    }

    ~Upload() { std::fclose(file); }

    static size_t read(char* buffer, size_t size, size_t count, void* opaque) noexcept {
        auto& part = *static_cast<Upload*>(opaque);
        if (size && count > SIZE_MAX / size) return CURL_READFUNC_ABORT;
        auto wanted = std::min<uint64_t>(size * count, part.length - part.position);
        auto got = std::fread(buffer, 1, wanted, part.file);
        if (got != wanted) return CURL_READFUNC_ABORT;
        part.position += got;
        part.progress += got;
        return got;
    }

    static int seek(void* opaque, curl_off_t offset, int origin) noexcept {
        auto& part = *static_cast<Upload*>(opaque);
        if (origin != SEEK_SET || offset < 0 || offset > part.length) return CURL_SEEKFUNC_CANTSEEK;
#ifdef _WIN32
        if (_fseeki64(part.file, offset, SEEK_SET) != 0) return CURL_SEEKFUNC_FAIL;
#else
        if (fseeko(part.file, offset, SEEK_SET) != 0) return CURL_SEEKFUNC_FAIL;
#endif
        part.progress += offset - part.position;
        part.position = offset;
        return CURL_SEEKFUNC_OK;
    }
};

struct Session {
    CURLSH* share = nullptr;
    unsigned in_flight = 0, completed = 0, failed = 0, canceled = 0, attempts = 0, connections = 0, reused = 0;
    uint64_t downloaded = 0, uploaded = 0, elapsed_us = 0;

    explicit Session(bool cookies) {
        if (!cookies) return;
        share = curl_share_init();
        if (!share) throw std::bad_alloc();
        if (curl_share_setopt(share, CURLSHOPT_SHARE, CURL_LOCK_DATA_COOKIE) != CURLSHE_OK) {
            curl_share_cleanup(share);
            throw RequestError("client_open");
        }
    }

    ~Session() { if (share) curl_share_cleanup(share); }

    std::string metrics() const {
        return Json{{"completed", completed}, {"failed", failed}, {"canceled", canceled}, {"attempts", attempts},
                    {"connections", connections}, {"reused", reused}, {"downloaded", downloaded},
                    {"uploaded", uploaded}, {"elapsed_us", elapsed_us}, {"in_flight", in_flight}}.dump();
    }
};

struct Transfer {
    Request request;
    std::shared_ptr<Session> session;
    CURL* easy = nullptr;
    curl_slist* headers = nullptr;
    curl_mime* mime = nullptr;
    Json response_headers = Json::object();
    std::unique_ptr<Download> download;
    std::string response, failure, protocol;
    size_t header_bytes = 0;
    uint64_t bytes = 0;
    curl_off_t total = -1, uploaded = 0, upload_total = 0;
    std::vector<std::unique_ptr<Upload>> uploads;
    long status = 0;
    unsigned attempt = 0, redirects = 0;
    bool attached = false, canceled = false, abandoned = false, done = false, following = false;
    Clock::time_point start = Clock::now(), due = start, finished = start;

    Transfer(Request q, std::shared_ptr<Session> owner) : request(std::move(q)), session(std::move(owner)) {
        if (!request.destination.empty()) download = std::make_unique<Download>(request.destination);
    }

    ~Transfer() {
        if (easy) curl_easy_cleanup(easy);
        if (mime) curl_mime_free(mime);
        if (headers) curl_slist_free_all(headers);
    }

    void add_header(const std::string& field) {
        auto* next = curl_slist_append(headers, field.c_str());
        if (!next) throw std::bad_alloc();
        headers = next;
    }

    template<class T>
    void option(CURLoption setting, T value) {
        if (curl_easy_setopt(easy, setting, value) != CURLE_OK) throw RequestError("transport_config");
    }

    static size_t write(char* data, size_t size, size_t count, void* ctx) noexcept;
    static size_t header(char* data, size_t size, size_t count, void* ctx) noexcept;
    static int progress(void* ctx, curl_off_t receive_total, curl_off_t, curl_off_t sent_total, curl_off_t sent) noexcept {
        auto& job = *static_cast<Transfer*>(ctx);
        auto coding = job.response_headers.find("content-encoding");
        if (receive_total > 0 && (coding == job.response_headers.end() || *coding == "identity")) job.total = receive_total;
        if (job.uploads.empty()) {
            job.uploaded = sent;
            job.upload_total = sent_total;
        }
        return 0;
    }

    void configure();
    void reset_result();
    std::string result(bool text_frame) const;
};

size_t Transfer::write(char* data, size_t size, size_t count, void* ctx) noexcept {
    auto& job = *static_cast<Transfer*>(ctx);
    try {
        if (size != 0 && count > SIZE_MAX / size) return 0;
        const size_t length = size * count;
        if (job.download && job.status >= 200 && job.status < 300) {
            if (!job.download->stream && !job.download->open()) {
                job.failure = job.download->error;
                return 0;
            }
            if (std::fwrite(data, 1, length, job.download->stream) != length) {
                job.failure = "transfer_failed";
                return 0;
            }
        } else {
            if (length > body_limit - job.response.size()) {
                job.failure = "body_too_large";
                return 0;
            }
            job.response.append(data, length);
        }
        job.bytes += length;
        return length;
    } catch (...) {
        return 0;
    }
}

size_t Transfer::header(char* data, size_t size, size_t count, void* ctx) noexcept {
    auto& job = *static_cast<Transfer*>(ctx);
    try {
        if (size != 0 && count > SIZE_MAX / size) return 0;
        const size_t length = size * count;
        if (length > header_limit - job.header_bytes) {
            job.failure = "headers_too_large";
            return 0;
        }
        job.header_bytes += length;
        std::string_view line(data, length);
        if (line.compare(0, 5, "HTTP/") == 0) {
            job.response_headers = Json::object();
            auto separator = line.find(' ');
            if (separator != std::string_view::npos) {
                std::from_chars(line.data() + separator + 1, line.data() + line.size(), job.status);
            }
        } else if (auto colon = line.find(':'); colon != std::string_view::npos && token(line.substr(0, colon))) {
            auto field = lower(std::string(line.substr(0, colon)));
            auto value = line.substr(colon + 1);
            auto begin = value.find_first_not_of(" \t\r\n");
            if (!job.response_headers.contains(field)) {
                job.response_headers[field] = begin == std::string_view::npos ? "" :
                    std::string(value.substr(begin, value.find_last_not_of(" \t\r\n") - begin + 1));
            }
        }
        return length;
    } catch (...) {
        return 0;
    }
}

void Transfer::configure() {
    if (!easy) {
        easy = curl_easy_init();
        if (!easy) throw std::bad_alloc();
        option(CURLOPT_PRIVATE, this);
        option(CURLOPT_PROTOCOLS_STR, "http,https");
        option(CURLOPT_REDIR_PROTOCOLS_STR, "http,https");
        option(CURLOPT_FOLLOWLOCATION, 0L);
        option(CURLOPT_SUPPRESS_CONNECT_HEADERS, 1L);
        option(CURLOPT_NOSIGNAL, 1L);
        option(CURLOPT_SSL_VERIFYPEER, 1L);
        option(CURLOPT_SSL_VERIFYHOST, 2L);
        option(CURLOPT_SSLVERSION, static_cast<long>(CURL_SSLVERSION_TLSv1_2));
#ifdef _WIN32
        option(CURLOPT_SSL_OPTIONS, static_cast<long>(CURLSSLOPT_NATIVE_CA));
#endif
        if (const char* ca = std::getenv("TRIPOL_CA_BUNDLE"); ca && *ca) option(CURLOPT_CAINFO, ca);
        if (curl_version_info(CURLVERSION_NOW)->features & CURL_VERSION_HTTP2) {
            option(CURLOPT_HTTP_VERSION, static_cast<long>(CURL_HTTP_VERSION_2TLS));
        }
        option(CURLOPT_TCP_KEEPALIVE, 1L);
        option(CURLOPT_CONNECTTIMEOUT_MS, 5000L);
        option(CURLOPT_WRITEFUNCTION, &Transfer::write);
        option(CURLOPT_WRITEDATA, this);
        option(CURLOPT_HEADERFUNCTION, &Transfer::header);
        option(CURLOPT_HEADERDATA, this);
        option(CURLOPT_NOPROGRESS, 0L);
        option(CURLOPT_XFERINFOFUNCTION, &Transfer::progress);
        option(CURLOPT_XFERINFODATA, this);
        if (session->share) {
            option(CURLOPT_SHARE, session->share);
            option(CURLOPT_COOKIEFILE, "");
        }
        option(CURLOPT_CUSTOMREQUEST, request.method.c_str());
        if (request.method == "HEAD") option(CURLOPT_NOBODY, 1L);
        bool range = false, explicit_encoding = false;
        for (const auto& entry : request.headers) {
            auto name = entry.at("name").get<std::string>();
            auto key = lower(name);
            auto value = entry.at("value").get<std::string>();
            range = range || key == "range";
            explicit_encoding = explicit_encoding || key == "accept-encoding";
            if ((!request.bearer.empty() || request.basic) && key == "authorization") continue;
            if (!request.key_name.empty() && key == lower(request.key_name)) continue;
            if (key == "accept-encoding") option(CURLOPT_ACCEPT_ENCODING, value.c_str());
            else add_header(name + (value.empty() ? ";" : ": " + value));
        }
        if (!range && !explicit_encoding && request.method != "HEAD") option(CURLOPT_ACCEPT_ENCODING, "");
        if (!request.bearer.empty()) add_header("Authorization: Bearer " + request.bearer);
        if (request.basic) {
            option(CURLOPT_HTTPAUTH, static_cast<long>(CURLAUTH_BASIC));
            option(CURLOPT_USERNAME, request.user.c_str());
            option(CURLOPT_PASSWORD, request.password.c_str());
        }
        if (!request.key_name.empty()) add_header(request.key_name + ": " + request.key_value);

        if (!request.files.empty()) {
            mime = curl_mime_init(easy);
            if (!mime) throw std::bad_alloc();
            for (const auto& field : request.form) {
                auto* node = curl_mime_addpart(mime);
                auto name = field.at("name").get<std::string>();
                auto value = field.at("value").get<std::string>();
                if (!node || name.empty() || name.find_first_of("\r\n") != std::string::npos ||
                    !valid_text(name) || curl_mime_name(node, name.c_str()) != CURLE_OK ||
                    curl_mime_data(node, value.data(), value.size()) != CURLE_OK) throw RequestError("invalid_request");
            }
            for (const auto& file : request.files) {
                auto* node = curl_mime_addpart(mime);
                auto name = file.at("name").get<std::string>();
                auto path = file.at("path").get<std::string>();
                if (!node || name.empty() || name.find_first_of("\r\n") != std::string::npos ||
                    !valid_text(name) || !valid_text(path)) throw RequestError("invalid_multipart");
                const auto file_path = fs::u8path(path);
                const auto filename = file_path.filename().u8string();
                if (filename.find_first_of("\r\n") != std::string::npos) throw RequestError("invalid_multipart");
                auto upload = std::make_unique<Upload>(file_path, uploaded);
                auto& part = *uploads.emplace_back(std::move(upload));
                if (part.length > INT64_MAX - upload_total) throw RequestError("upload_limit");
                upload_total += part.length;
                if (curl_mime_name(node, name.c_str()) != CURLE_OK ||
                    curl_mime_filename(node, filename.c_str()) != CURLE_OK ||
                    curl_mime_type(node, "application/octet-stream") != CURLE_OK ||
                    curl_mime_data_cb(node, part.length, &Upload::read, &Upload::seek, nullptr, &part) != CURLE_OK) {
                    throw RequestError("upload_open");
                }
            }
            option(CURLOPT_MIMEPOST, mime);
        } else {
            if (!request.form.empty()) {
                request.body = form_data(request.form);
                add_header("Content-Type: application/x-www-form-urlencoded");
            } else if (request.encoding == "json") add_header("Content-Type: application/json");
            else if (request.encoding == "text") add_header("Content-Type: text/plain; charset=utf-8");
            if (!request.body.empty() || !request.encoding.empty()) {
                option(CURLOPT_POSTFIELDS, request.body.data());
                option(CURLOPT_POSTFIELDSIZE_LARGE, static_cast<curl_off_t>(request.body.size()));
            }
        }
        option(CURLOPT_HTTPHEADER, headers);
    }
    option(CURLOPT_CURLU, request.url.get());
    const auto remaining = std::chrono::duration_cast<std::chrono::milliseconds>(start +
                            std::chrono::milliseconds(request.timeout) - Clock::now()).count();
    if (remaining <= 0) throw RequestError("timeout");
    option(CURLOPT_TIMEOUT_MS, static_cast<long>(remaining));
}

void Transfer::reset_result() {
    failure.clear();
    response.clear();
    response_headers = Json::object();
    header_bytes = 0;
    bytes = 0;
    total = -1;
    status = 0;
    if (download) download->reset();
}

std::string Transfer::result(bool text_frame) const {
    auto elapsed = std::chrono::duration_cast<std::chrono::milliseconds>(finished - start).count();
    auto file = failure.empty() && download && status >= 200 && status < 300 ? request.destination : "";
    const auto clean = Json::error_handler_t::replace;
    if (text_frame) {
        auto value = "@" + std::to_string(status) + '\n' + std::to_string(bytes) + '\n' +
            std::to_string(elapsed) + '\n' + std::to_string(attempt) + '\n' + std::to_string(uploaded) + '\n' +
            std::to_string(upload_total) + '\n' + protocol + '\n' + failure + '\n' +
            Json(file).dump() + '\n' + response_headers.dump(-1, ' ', false, clean) + '\n' + response;
        return value.size() <= frame_limit ? value : error("response_too_large");
    }
    auto value = Json{{"status", status}, {"text", response}, {"headers", response_headers}, {"protocol", protocol},
                     {"error", failure}, {"bytes", bytes}, {"elapsed_ms", elapsed}, {"attempts", attempt},
                     {"file", file}, {"uploaded", uploaded}, {"upload_total", upload_total}}.dump(-1, ' ', false, clean);
    return value.size() <= frame_limit ? value : error("response_too_large");
}

const char* protocol_name(long version) {
    switch (version) {
    case CURL_HTTP_VERSION_1_0: return "HTTP/1.0";
    case CURL_HTTP_VERSION_1_1: return "HTTP/1.1";
    case CURL_HTTP_VERSION_2_0: return "HTTP/2.0";
    default: return "";
    }
}

uint64_t number(std::string_view value) {
    uint64_t id = 0;
    auto parsed = std::from_chars(value.data(), value.data() + value.size(), id);
    if (parsed.ec != std::errc() || parsed.ptr != value.data() + value.size()) return 0;
    return id;
}

} // namespace

struct HttpService::State {
    struct Global {
        Global() {
            if (curl_global_init(CURL_GLOBAL_DEFAULT) != CURLE_OK) throw RequestError("curl_init");
        }
        ~Global() { curl_global_cleanup(); }
    } global;

    std::unique_ptr<CURLM, decltype(&curl_multi_cleanup)> multi{curl_multi_init(), curl_multi_cleanup};
    std::shared_ptr<Session> anonymous = std::make_shared<Session>(false);
    std::unordered_map<uint64_t, std::shared_ptr<Session>> sessions;
    std::unordered_map<uint64_t, std::unique_ptr<Transfer>> transfers;
    std::mutex mutex;
    std::condition_variable changed;
    uint64_t next = 0;
    bool stopping = false;
    std::thread worker;

    State() {
        if (!multi ||
            curl_multi_setopt(multi.get(), CURLMOPT_MAX_TOTAL_CONNECTIONS, 16L) != CURLM_OK ||
            curl_multi_setopt(multi.get(), CURLMOPT_MAX_HOST_CONNECTIONS, 8L) != CURLM_OK ||
            curl_multi_setopt(multi.get(), CURLMOPT_MAXCONNECTS, 16L) != CURLM_OK) {
            throw RequestError("curl_init");
        }
        worker = std::thread([this] { run(); });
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
        changed.notify_all();
        curl_multi_wakeup(multi.get());
    }

    void detach(Transfer& job) {
        if (!job.attached) return;
        curl_multi_remove_handle(multi.get(), job.easy);
        job.attached = false;
    }

    void finish(Transfer& job) {
        detach(job);
        if (job.failure.empty()) {
            if (job.download && job.status >= 200 && job.status < 300) {
                if (!job.download->publish()) job.failure = job.download->error;
            } else if (!valid_text(job.response)) {
                job.failure = "binary_body";
            }
        }
        if (!job.failure.empty()) job.response.clear();
        job.download.reset();
        if (job.easy) {
            curl_easy_cleanup(job.easy);
            job.easy = nullptr;
        }
        if (job.mime) {
            curl_mime_free(job.mime);
            job.mime = nullptr;
        }
        job.uploads.clear();
        if (job.headers) {
            curl_slist_free_all(job.headers);
            job.headers = nullptr;
        }
        auto& client = *job.session;
        --client.in_flight;
        ++client.completed;
        if (!job.failure.empty()) ++client.failed;
        if (job.failure == "canceled") ++client.canceled;
        client.downloaded += job.bytes;
        client.uploaded += job.uploaded;
        job.finished = Clock::now();
        client.elapsed_us += std::chrono::duration_cast<std::chrono::microseconds>(job.finished - job.start).count();
        job.done = true;
        changed.notify_all();
    }

    bool follow(Transfer& job) {
        if (!job.request.redirect || job.redirects >= 9 || job.status < 300 || job.status > 399) return false;
        auto target = job.response_headers.find("location");
        if (target == job.response_headers.end()) return false;
        Url candidate(curl_url_dup(job.request.url.get()), curl_url_cleanup);
        if (!candidate) return false;
        try {
            set_url(candidate.get(), target->get_ref<const std::string&>());
            if (origin(candidate.get()) != job.request.original_origin) return false;
        } catch (const RequestError&) {
            return false;
        }
        // CURLOPT_CURLU borrows the handle. Update it before releasing the old one.
        job.option(CURLOPT_CURLU, candidate.get());
        job.request.url = std::move(candidate);
        ++job.redirects;
        job.following = true;
        job.reset_result();
        job.due = Clock::now();
        return true;
    }

    void complete(Transfer& job, CURLcode code) {
        curl_easy_getinfo(job.easy, CURLINFO_RESPONSE_CODE, &job.status);
        long version = 0, connects = 0;
        char* ip = nullptr;
        curl_easy_getinfo(job.easy, CURLINFO_HTTP_VERSION, &version);
        curl_easy_getinfo(job.easy, CURLINFO_NUM_CONNECTS, &connects);
        curl_easy_getinfo(job.easy, CURLINFO_PRIMARY_IP, &ip);
        job.protocol = protocol_name(version);
        job.session->connections += connects;
        if (connects == 0 && ip && *ip) ++job.session->reused;
        detach(job);
        if (job.session->share && job.response_headers.contains("set-cookie")) {
            curl_slist* values = nullptr;
            if (curl_easy_getinfo(job.easy, CURLINFO_COOKIELIST, &values) == CURLE_OK) {
                std::unique_ptr<curl_slist, decltype(&curl_slist_free_all)> cookies(values, curl_slist_free_all);
                size_t entries = 0, bytes = 0;
                for (auto* item = values; item; item = item->next) {
                    bytes += std::char_traits<char>::length(item->data);
                    if (++entries > 512 || bytes > 1024 * 1024) {
                        job.option(CURLOPT_COOKIELIST, "ALL");
                        job.failure = "cookie_store_full";
                        finish(job);
                        return;
                    }
                }
            }
        }
        if (code == CURLE_OK && follow(job)) return;
        const bool transient = code == CURLE_COULDNT_CONNECT || code == CURLE_COULDNT_RESOLVE_HOST ||
                               code == CURLE_RECV_ERROR || code == CURLE_SEND_ERROR || code == CURLE_GOT_NOTHING;
        const bool retry_status = code == CURLE_OK &&
            (job.status == 429 || job.status == 502 || job.status == 503 || job.status == 504);
        if (job.failure.empty() && job.attempt <= static_cast<unsigned>(job.request.retries) &&
            job.request.can_retry() && (transient || retry_status)) {
            auto delay = (100ms * (1U << (job.attempt - 1)));
            auto field = job.response_headers.find("retry-after");
            if (field != job.response_headers.end()) {
                auto seconds = number(field->get_ref<const std::string&>());
                if (seconds) delay = std::chrono::milliseconds(std::min<uint64_t>(seconds, 60) * 1000);
            }
            job.reset_result();
            job.redirects = 0;
            job.due = Clock::now() + delay;
            return;
        }
        if (job.failure.empty() && code != CURLE_OK) {
            if (code == CURLE_PEER_FAILED_VERIFICATION) job.failure = "tls_certificate";
            else if (code == CURLE_OPERATION_TIMEDOUT) job.failure = "timeout";
            else if (code == CURLE_BAD_CONTENT_ENCODING) job.failure = "content_encoding";
            else job.failure = "connection";
        }
        finish(job);
    }

    void submit(Transfer& job) {
        if (!job.following) {
            ++job.attempt;
            ++job.session->attempts;
        }
        job.following = false;
        job.configure();
        if (curl_multi_add_handle(multi.get(), job.easy) != CURLM_OK) throw RequestError("transport_queue");
        job.attached = true;
    }

    void run() {
        std::unique_lock guard(mutex);
        while (!stopping) {
            auto now = Clock::now();
            auto pause = 200ms;
            for (auto& item : transfers) {
                auto& job = *item.second;
                if (job.done) continue;
                try {
                    if (job.canceled || job.abandoned) {
                        job.failure = "canceled";
                        finish(job);
                    } else if (!job.attached && now >= job.start + std::chrono::milliseconds(job.request.timeout)) {
                        job.failure = "timeout";
                        finish(job);
                    } else if (!job.attached && now >= job.due) {
                        submit(job);
                    } else if (!job.attached) {
                        auto next_check = std::min(job.due, job.start + std::chrono::milliseconds(job.request.timeout));
                        pause = std::min(pause, std::chrono::duration_cast<std::chrono::milliseconds>(next_check - now) + 1ms);
                    }
                } catch (const RequestError& e) {
                    job.failure = e.what();
                    finish(job);
                } catch (const std::exception&) {
                    job.failure = "transport_resource";
                    finish(job);
                }
            }
            int running = 0;
            const auto performed = curl_multi_perform(multi.get(), &running);
            int remaining = 0;
            while (const auto* msg = curl_multi_info_read(multi.get(), &remaining)) {
                if (msg->msg != CURLMSG_DONE) continue;
                Transfer* job = nullptr;
                curl_easy_getinfo(msg->easy_handle, CURLINFO_PRIVATE, &job);
                if (!job) continue;
                try {
                    complete(*job, msg->data.result);
                } catch (const RequestError& e) {
                    job->failure = e.what();
                    finish(*job);
                } catch (const std::exception&) {
                    job->failure = "transport_resource";
                    finish(*job);
                }
                if (!job->done) {
                    const auto delay = std::chrono::duration_cast<std::chrono::milliseconds>(job->due - Clock::now());
                    pause = std::clamp(delay, 0ms, pause);
                }
            }
            if (performed != CURLM_OK) {
                for (auto& item : transfers) {
                    auto& job = *item.second;
                    if (!job.done) {
                        job.failure = "transport_queue";
                        finish(job);
                    }
                }
            }
            bool delayed = false;
            for (auto it = transfers.begin(); it != transfers.end();) {
                if (it->second->abandoned && it->second->done) it = transfers.erase(it);
                else {
                    delayed = delayed || !it->second->done;
                    ++it;
                }
            }
            if (running == 0) {
                if (delayed) changed.wait_for(guard, pause);
                else changed.wait(guard);
            } else {
                guard.unlock();
                curl_multi_poll(multi.get(), nullptr, 0, static_cast<int>(pause.count()), nullptr);
                guard.lock();
            }
        }
        for (auto& item : transfers) detach(*item.second);
        transfers.clear();
    }

    static Json decode(std::string_view payload) {
        size_t depth = 0;
        bool inside_string = false, slash = false;
        for (char byte : payload) {
            if (inside_string) {
                if (slash) slash = false;
                else if (byte == '\\') slash = true;
                else if (byte == '"') inside_string = false;
            } else if (byte == '"') {
                inside_string = true;
            } else if (byte == '{' || byte == '[') {
                if (++depth > 32) throw RequestError("invalid_request");
            } else if (byte == '}' || byte == ']') {
                if (depth == 0) throw RequestError("invalid_request");
                --depth;
            }
        }
        return Json::parse(payload);
    }

    std::string handle(std::string_view action, std::string_view payload) {
        std::unique_lock guard(mutex);
        if (action == "get2" || action == "send2" || action == "send" || action == "startget" || action == "start") {
            if (transfers.size() >= 16) return error("task_limit");
            const bool plain = action == "get2" || action == "startget";
            Request request(plain ? Json{{"method", "GET"}, {"url", payload}} : decode(payload));
            auto session = sessions.find(request.session);
            if (request.session && session == sessions.end()) return error("client_closed");
            auto job = std::make_unique<Transfer>(std::move(request), session == sessions.end() ? anonymous : session->second);
            auto id = ++next;
            auto& item = *transfers.emplace(id, std::move(job)).first->second;
            ++item.session->in_flight;
            wake();
            if (action == "start" || action == "startget") return std::to_string(id);
            changed.wait(guard, [&] { return item.done; });
            auto answer = item.result(action != "send");
            transfers.erase(id);
            return answer;
        }

        if (action == "open") {
            if (sessions.size() == 32) return error("client_limit");
            auto settings = decode(payload);
            if (settings.is_object() && !settings.value("path", "").empty()) return error("cookie_store_unsupported");
            auto id = ++next;
            sessions.emplace(id, std::make_shared<Session>(settings.is_boolean() ? settings.get<bool>() :
                                                            settings.value("cookies", false)));
            return std::to_string(id);
        }
        auto id = number(payload);
        if (action == "close" || action == "metrics") {
            auto session = sessions.find(id);
            if (action == "metrics") return session == sessions.end() ? error("client_closed") : session->second->metrics();
            if (session == sessions.end()) return "0";
            for (auto& item : transfers) if (item.second->request.session == id) item.second->canceled = true;
            sessions.erase(session);
            wake();
            return "1";
        }

        if (action != "abandon" && action != "cancel" && action != "progress" &&
            action != "await" && action != "poll" && action != "await2" && action != "poll2") {
            return error("unsupported_operation");
        }
        auto found = transfers.find(id);
        if (found == transfers.end()) return error("unknown_task");
        auto& item = *found->second;
        if (action == "abandon" || action == "cancel") {
            item.canceled = true;
            if (action == "abandon") item.abandoned = true;
            wake();
            return "1";
        }
        if (action == "progress") {
            return Json{{"bytes", item.bytes}, {"total", item.total}, {"uploaded", item.uploaded},
                        {"upload_total", item.upload_total}}.dump();
        }
        if (action == "poll" || action == "poll2") {
            if (!item.done) return "0";
        } else {
            changed.wait(guard, [&] { return item.done; });
        }
        auto answer = item.result(action == "poll2" || action == "await2");
        transfers.erase(found);
        return answer;
    }
};

HttpService::HttpService() : state(std::make_unique<State>()) {}
HttpService::~HttpService() = default;

std::string HttpService::handle(std::string_view action, std::string_view payload) {
    try {
        return state->handle(action, payload);
    } catch (const RequestError& e) {
        return error(e.what());
    } catch (const Json::exception&) {
        return error("invalid_request");
    } catch (const std::exception&) {
        return error("transport_resource");
    }
}

} // namespace tripol
