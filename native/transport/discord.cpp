#include "discord.hpp"
#include "http.hpp"
#include "snapshot_file.hpp"

#include <curl/curl.h>
#include <nlohmann/json.hpp>
#include <zlib.h>

#include <algorithm>
#include <atomic>
#include <chrono>
#include <charconv>
#include <cmath>
#include <condition_variable>
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <filesystem>
#include <mutex>
#include <optional>
#include <random>
#include <set>
#include <stdexcept>
#include <thread>
#include <unordered_map>
#include <utility>
#include <vector>

namespace tripol {
namespace {
using Json = nlohmann::json;
using Clock = std::chrono::steady_clock;
using namespace std::chrono_literals;

constexpr size_t frame_limit = 65535;
constexpr size_t continuation_state_limit = 65000;
constexpr auto user_agent = "DiscordBot (https://github.com/tripollang/Tripol, 0.32.1)";
constexpr std::string_view api_prefix = "/api/v10/";

struct Failure : std::runtime_error {
    using std::runtime_error::runtime_error;
};

bool starts(std::string_view value, std::string_view prefix) {
    return value.substr(0, prefix.size()) == prefix;
}

bool ends(std::string_view value, std::string_view suffix) {
    return value.size() >= suffix.size() && value.substr(value.size() - suffix.size()) == suffix;
}

Json decode(std::string_view data) {
    return Json::parse(data, [](int depth, Json::parse_event_t, Json&) {
        if (depth > 32) throw Failure("Discord JSON exceeds the nesting limit");
        return true;
    });
}

std::optional<int64_t> nonnegative(const Json& value) {
    if (value.is_number_unsigned() && value.get<uint64_t>() > INT64_MAX) return {};
    if (!value.is_number_integer()) return {};
    const auto result = value.get<int64_t>();
    return result >= 0 ? std::optional<int64_t>(result) : std::nullopt;
}

std::optional<uint64_t> unsigned_decimal(std::string_view value) {
    uint64_t number = 0;
    auto result = std::from_chars(value.data(), value.data() + value.size(), number);
    if (result.ec != std::errc() || result.ptr != value.data() + value.size()) return {};
    return number;
}

bool token_character(unsigned char c) {
    return (c >= '0' && c <= '9') || (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') ||
           c == '-' || c == '_' || c == '.';
}

bool token(std::string_view value) {
    return !value.empty() && value.size() <= 512 && value != "." && value != ".." &&
           std::all_of(value.begin(), value.end(), token_character);
}

std::optional<int64_t> positive(std::string_view value) {
    int64_t number = 0;
    auto result = std::from_chars(value.data(), value.data() + value.size(), number);
    if (result.ec != std::errc() || result.ptr != value.data() + value.size() || number <= 0) return {};
    return number;
}

bool snowflake(std::string_view value) {
    return !value.empty() && value.size() <= 20 &&
           std::all_of(value.begin(), value.end(), [](char c) { return c >= '0' && c <= '9'; });
}

std::vector<std::string_view> segments(std::string_view path) {
    if (!starts(path, api_prefix) || path.size() > 1024) throw Failure("Invalid Discord API path");
    for (unsigned char c : path) {
        if (c <= 32 || c >= 127 || c == '#' || c == '\\') throw Failure("Invalid Discord API path");
    }
    path = path.substr(api_prefix.size());
    path = path.substr(0, path.find('?'));
    std::vector<std::string_view> fields;
    while (true) {
        auto part = path.substr(0, path.find('/'));
        if (part.empty() || part == "." || part == "..") throw Failure("Invalid Discord API path");
        for (size_t i = 0; i < part.size(); ++i) {
            if (part[i] != '%') continue;
            if (i + 2 >= part.size()) throw Failure("Invalid Discord API path");
            auto hex = [](char c) {
                if (c >= '0' && c <= '9') return c - '0';
                if (c >= 'a' && c <= 'f') return c - 'a' + 10;
                if (c >= 'A' && c <= 'F') return c - 'A' + 10;
                return -1;
            };
            auto hi = hex(part[i + 1]);
            auto lo = hex(part[i + 2]);
            if (hi < 0 || lo < 0) throw Failure("Invalid Discord API path");
            const int byte = hi * 16 + lo;
            if (byte == 0 || byte == '/' || byte == '\\' || byte == '.') throw Failure("Invalid Discord API path");
            i += 2;
        }
        fields.push_back(part);
        if (path.size() == part.size()) return fields;
        path.remove_prefix(part.size() + 1);
    }
}

bool interaction_path(std::string_view method, const std::string& path) {
    auto fields = segments(path);
    if (path.find('?') != std::string::npos || fields.size() < 3 ||
        !snowflake(fields[1]) || !token(fields[2])) throw Failure("Invalid Discord interaction path");
    if (fields[0] == "interactions" && fields.size() == 4 && fields[3] == "callback" && method == "POST") return true;
    if (fields[0] == "webhooks") {
        if (fields.size() == 3 && method == "POST") return false;
        if (fields.size() == 5 && fields[3] == "messages" &&
            ((method == "PATCH" && (fields[4] == "@original" || snowflake(fields[4]))) ||
             (method == "DELETE" && snowflake(fields[4])))) return false;
    }
    throw Failure("Invalid Discord interaction path");
}

struct Route {
    std::string key, major;
};

Route route_key(std::string_view method, const std::string& path) {
    auto fields = segments(path);
    Route route{std::string(method), {}};
    if (fields.size() > 1 && (fields[0] == "channels" || fields[0] == "guilds" || fields[0] == "webhooks")) {
        route.major = std::string(fields[0]) + "/" + std::string(fields[1]);
    }
    if (fields.size() > 2 && (fields[0] == "webhooks" || fields[0] == "interactions")) fields[2] = ":token";
    for (auto part : fields) {
        route.key += '/';
        route.key += snowflake(part) ? ":id" : part;
    }
    route.key += ' ' + route.major;
    return route;
}

std::chrono::milliseconds seconds(const Json& value) {
    double number = 0;
    if (value.is_number()) number = value.get<double>();
    if (value.is_string()) {
        const auto& input = value.get_ref<const std::string&>();
        char* end = nullptr;
        number = std::strtod(input.c_str(), &end);
        if (end != input.c_str() + input.size()) return 0ms;
    }
    if (!std::isfinite(number) || number <= 0) return 0ms;
    return std::chrono::milliseconds(static_cast<int64_t>(std::ceil(std::min(number, 86400.0) * 1000)));
}

struct Response {
    int status = 0;
    std::string body;
};

struct UploadParts {
    Json form, files;
    int64_t max_file_bytes;
};

UploadParts attachments(std::string_view body, bool initial) {
    auto envelope = decode(body);
    auto payload = envelope.at("payload");
    const auto& requested = envelope.at("files");
    if (!payload.is_object() || payload.contains("attachments") || !requested.is_array() ||
        requested.empty() || requested.size() > 10) throw Failure("Invalid Discord attachment payload");
    if (initial && (nonnegative(payload.at("type")) != 4 || !payload.at("data").is_object() ||
                    payload.at("data").contains("attachments"))) throw Failure("Invalid Discord attachment callback");

    auto metadata = Json::array();
    auto files = Json::array();
    std::set<std::string> seen;
    for (const auto& entry : requested) {
        auto name = entry.get<std::string>();
        if (name.empty() || name.find('\0') != std::string::npos) throw Failure("Invalid Discord attachment path");
        const auto filename = std::filesystem::u8path(name).filename().u8string();
        if (filename.size() > 255 || !token(filename) || !seen.insert(filename).second) {
            throw Failure("Discord attachment names must be distinct and use letters, digits, hyphens, underscores or dots");
        }
        const auto id = files.size();
        files.push_back({{"name", "files[" + std::to_string(id) + "]"}, {"path", name}});
        metadata.push_back({{"id", id}, {"filename", filename}});
    }
    (initial ? payload["data"] : payload)["attachments"] = std::move(metadata);
    auto encoded = payload.dump();
    // Reserve enough bytes for MIME boundaries, disposition fields and filenames.
    const auto budget = 25 * 1024 * 1024 - static_cast<int64_t>(encoded.size()) -
                        1024 * static_cast<int64_t>(files.size() + 1);
    return {Json::array({{{"name", "payload_json"}, {"value", std::move(encoded)}, {"type", "application/json"}}}),
            std::move(files), budget};
}

class Rest {
public:
    explicit Rest(HttpService& transport) : http(transport) {}

    Response request(std::string_view method, const std::string& path, std::string_view auth,
                     std::string_view body, Clock::time_point deadline, const std::atomic<bool>* canceled = nullptr,
                     const UploadParts* upload = nullptr) {
        auto route = route_key(method, path);
        if (!auth.empty() && !token(auth)) throw Failure("Invalid Discord bot token");
        if (!body.empty()) (void) decode(body);

        Json headers = Json::array({{{"name", "User-Agent"}, {"value", user_agent}}});
        if (!auth.empty()) headers.push_back({{"name", "Authorization"}, {"value", "Bot " + std::string(auth)}});
        Json request{{"url", "https://discord.com" + path}, {"method", method}, {"headers", std::move(headers)}, {"secure", true}};
        if (upload) {
            request["form"] = upload->form;
            request["files"] = upload->files;
            request["upload_max"] = upload->max_file_bytes;
        } else if (!body.empty()) {
            request["encoding"] = "json";
            request["body"] = body;
        }

        // Bound waiting, including contention with the Gateway discovery request.
        std::unique_lock<std::timed_mutex> guard(mutex, std::defer_lock);
        while (!guard.try_lock_for(20ms)) {
            if (Clock::now() >= deadline || (canceled && *canceled)) return {};
        }
        for (int i = 0; i < 3; ++i) {
            auto wait_until = global;
            auto named = aliases.find(route.key);
            auto blocked = limits.find(named == aliases.end() ? route.key : named->second);
            if (blocked != limits.end()) wait_until = std::max(wait_until, blocked->second);
            if (wait_until >= deadline) return {429, {}};
            while (wait_until > Clock::now()) {
                if (canceled && *canceled) return {};
                std::this_thread::sleep_until(std::min(wait_until, Clock::now() + 20ms));
            }
            auto remaining = std::chrono::ceil<std::chrono::milliseconds>(deadline - Clock::now()).count();
            if (remaining <= 0 || (canceled && *canceled)) return {};
            request["timeout"] = remaining;
            const auto serialized = request.dump();
            std::string reply;
            if (canceled) {
                auto id = http.handle("start", serialized);
                if (!positive(id)) return {};
                while (true) {
                    if (*canceled || Clock::now() >= deadline) {
                        http.handle("abandon", id);
                        return {};
                    }
                    reply = http.handle("poll", id);
                    if (reply != "0") break;
                    std::this_thread::sleep_for(5ms);
                }
            } else {
                reply = http.handle("send", serialized);
            }
            auto result = decode(reply);
            const auto status = result.value("status", 0);
            if (!result.value("error", "").empty()) return {};
            auto data = result.value("text", "");
            auto res_headers = result.value("headers", Json::object());
            update(route, status, res_headers, data);
            if (status == 429 && i < 2 && !upload) continue;
            if (status >= 200 && status < 300) {
                if (data.empty()) data = "{}";
                (void) decode(data);
            }
            return {status, std::move(data)};
        }
        return {429, {}};
    }

private:
    HttpService& http;
    std::timed_mutex mutex;
    Clock::time_point global{};
    std::unordered_map<std::string, std::string> aliases;
    std::unordered_map<std::string, Clock::time_point> limits;

    void update(const Route& route, int status, const Json& headers, const std::string& body) {
        auto reset = seconds(headers.value("x-ratelimit-reset-after", Json()));
        auto bucket = headers.value("x-ratelimit-bucket", "");
        const bool shared = !bucket.empty() && bucket.size() <= 128;
        const auto key = shared ? bucket + " " + route.major : route.key;
        if (shared && (aliases.size() < 4096 || aliases.count(route.key))) aliases[route.key] = key;
        if (status != 429 && headers.value("x-ratelimit-remaining", "") != "0") return;
        bool global_limit = false;
        if (status == 429) {
            global_limit = headers.value("x-ratelimit-global", "") == "true";
            reset = std::max(reset, seconds(headers.value("retry-after", Json())));
            try {
                auto error = decode(body);
                global_limit = global_limit || error.value("global", false);
                reset = std::max(reset, seconds(error.value("retry_after", Json())));
            } catch (const Json::exception&) {}
            if (reset == 0ms) reset = 1s;
        }
        if (reset == 0ms) return;
        const auto now = Clock::now();
        if (global_limit) {
            global = std::max(global, now + reset);
            return;
        }
        for (auto it = limits.begin(); it != limits.end();) {
            if (it->second <= now) it = limits.erase(it);
            else ++it;
        }
        if (limits.size() >= 4096 && !limits.count(key)) global = std::max(global, now + reset);
        else limits[key] = now + reset;
        if (shared && !aliases.count(route.key)) global = std::max(global, now + reset);
    }
};

class Cooldowns {
public:
    void prune(int64_t now) {
        const auto observed = Clock::now();
        if (entries.empty() || observed < next_prune) return;
        for (auto it = entries.begin(); it != entries.end();) {
            if (it->second <= now) it = entries.erase(it);
            else ++it;
        }
        next_prune = observed + 1min;
    }

    static int64_t now() {
        return std::chrono::duration_cast<std::chrono::milliseconds>(
            std::chrono::system_clock::now().time_since_epoch()).count();
    }

    std::string change(std::string_view action, std::string_view payload) {
        if (action.size() > 9 || payload.empty() || payload.size() > 16384) throw Failure("Invalid Discord cooldown request");
        const auto request = decode(payload);
        const int64_t current = now();
        if (action == "load") {
            load(request.get<std::string>(), current);
            return "0";
        }
        const auto command = request.value("command", "");
        const auto scope = request.value("scope", "");
        const auto subject = request.value("subject", "");
        auto key = bucket(command, scope, subject);
        if (key.empty()) throw Failure("Invalid Discord cooldown bucket");
        prune(current);
        const auto old = entries.find(key);
        const bool exists = old != entries.end();
        const int64_t expiry = exists ? old->second : 0;
        const auto left = expiry > current && current >= 0 ? expiry - current : 0;
        const auto remaining = left / 1000 + (left % 1000 != 0);
        if (action == "remaining") return std::to_string(remaining);
        if (action == "reset") {
            if (!exists) return "0";
            entries.erase(old);
        } else if (action == "use") {
            constexpr int64_t max_seconds = 365 * 24 * 60 * 60;
            const auto seconds = nonnegative(request.at("seconds"));
            if (!seconds || *seconds == 0 || *seconds > max_seconds || current > INT64_MAX - *seconds * 1000) {
                throw Failure("Invalid Discord cooldown duration");
            }
            if (remaining) return std::to_string(remaining);
            if (entries.size() >= max_entries && !exists) throw Failure("Discord cooldown store is full");
            entries[key] = current + *seconds * 1000;
        } else throw Failure("Unsupported Discord cooldown operation");

        try {
            save();
        } catch (...) {
            if (exists) entries[key] = expiry;
            else entries.erase(key);
            throw;
        }
        return "0";
    }

private:
    static constexpr size_t max_entries = 200000, max_file = 32 * 1024 * 1024;
    std::unordered_map<std::string, int64_t> entries;
    std::filesystem::path path;
    std::unique_ptr<SnapshotLock<Failure>> lock;
    Clock::time_point next_prune{};

    static std::string bucket(std::string_view command, std::string_view scope, std::string_view subject) {
        const auto separator = command.find('/');
        if (separator == std::string_view::npos || separator < 2 || separator > 33 || command.front() != 's') return {};
        const auto name = command.substr(1, separator - 1);
        const auto guild = command.substr(separator + 1);
        if ((!guild.empty() && !snowflake(guild)) || !std::all_of(name.begin(), name.end(), [](char c) {
            return (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '-' || c == '_';
        })) return {};
        if (scope == "global") {
            if (!subject.empty()) return {};
        } else if ((scope != "user" && scope != "channel" && scope != "guild") ||
                   !snowflake(subject) || subject == "0") return {};
        return std::string(command) + ":" + std::string(scope) + ":" + std::string(subject);
    }

    void load(const std::string& name, int64_t now) {
        auto candidate = snapshot_path<Failure>(name, "Invalid Discord cooldown store path");
        if (lock && path == candidate) return;
        if (lock || !entries.empty()) throw Failure("Discord cooldown storage cannot be changed after use");
        auto held = std::make_unique<SnapshotLock<Failure>>(fs::path(candidate).concat(".lock"), "Discord cooldown store is in use");
        auto raw = read_snapshot<Failure>(candidate, max_file, "Invalid Discord cooldown store file");
        std::unordered_map<std::string, int64_t> restored;
        if (raw) {
            auto document = Json::parse(*raw, [](int depth, Json::parse_event_t, Json&) {
                if (depth > 3) throw Failure("Invalid Discord cooldown store format");
                return true;
            });
            const auto& values = document.at("Entries");
            if (nonnegative(document.at("Version")) != 1 || !values.is_object() || values.size() > max_entries) {
                throw Failure("Invalid Discord cooldown store format");
            }
            for (auto it = values.begin(); it != values.end(); ++it) {
                const auto& key = it.key();
                const auto first = key.find(':');
                const auto second = first == std::string::npos ? first : key.find(':', first + 1);
                if (second == std::string::npos || bucket(std::string_view(key).substr(0, first),
                        std::string_view(key).substr(first + 1, second - first - 1),
                        std::string_view(key).substr(second + 1)).empty()) throw Failure("Invalid Discord cooldown store key");
                const auto expiry = nonnegative(it.value());
                if (!expiry) throw Failure("Invalid Discord cooldown store expiry");
                if (*expiry > now) restored.try_emplace(key, *expiry);
            }
        }
        entries = std::move(restored);
        path = std::move(candidate);
        lock = std::move(held);
    }

    void save() {
        if (!lock) return;
        const auto data = Json{{"Version", 1}, {"Entries", entries}}.dump();
        if (data.size() > max_file || !write_snapshot(path, data)) throw Failure("Could not persist Discord cooldown");
    }
};

struct Overwrite {
    std::string id, allow, deny;
    bool operator==(const Overwrite& other) const {
        return id == other.id && allow == other.allow && deny == other.deny;
    }
    Json payload() const { return {{"type", 0}, {"allow", allow}, {"deny", deny}}; }
};

bool success(const Response& response) { return response.status >= 200 && response.status < 300; }

class ChannelLocks {
public:
    bool change(Rest& rest, const std::string& channel, const std::string& auth, std::string_view action) {
        if (!snowflake(channel) || !token(auth) || (action != "lock" && action != "unlock")) {
            throw Failure("Invalid Discord channel lock request");
        }
        auto known = snapshots.find(channel);
        if (action == "unlock" && known == snapshots.end()) throw Failure("No native channel lock snapshot exists");
        if (known != snapshots.end() && known->second.auth != auth) throw Failure("Channel lock belongs to a different bot");
        const auto deadline = Clock::now() + 15s;
        const auto path = "/api/v10/channels/" + channel;
        auto fetched = rest.request("GET", path, auth, "", deadline);
        if (!success(fetched)) return false;
        const auto data = decode(fetched.body);
        const auto guild = data.value("guild_id", "");
        const auto type = nonnegative(data.at("type"));
        const auto& overwrites = data.at("permission_overwrites");
        if (!snowflake(guild) || !type || !overwrites.is_array() ||
            (*type != 0 && *type != 2 && *type != 5 && *type != 13 && *type != 15 && *type != 16)) {
            throw Failure("Channel type or permission overwrites do not support a lock");
        }
        auto current = Overwrite{};
        for (const auto& item : overwrites) {
            if (item.value("id", "") == guild && nonnegative(item.at("type")) == 0) {
                current = {guild, item.at("allow").get<std::string>(), item.at("deny").get<std::string>()};
                break;
            }
        }
        const auto route = path + "/permissions/" + guild;
        if (known != snapshots.end() && known->second.after.id != guild) throw Failure("Channel lock belongs to another guild");
        if (action == "unlock") {
            const auto& saved = known->second;
            if (!(current == saved.before)) {
                if (!(current == saved.after)) throw Failure("Channel permissions changed after lock");
                const bool had_overwrite = !saved.before.id.empty();
                auto response = rest.request(had_overwrite ? "PUT" : "DELETE", route, auth,
                                             had_overwrite ? saved.before.payload().dump() : "", deadline);
                if (!success(response)) return false;
            }
            snapshots.erase(known);
            return true;
        }
        if (known != snapshots.end()) {
            if (current == known->second.after) return true;
            if (!(current == known->second.before)) throw Failure("Channel permissions changed after lock");
        } else {
            const auto allow = current.id.empty() ? std::optional<uint64_t>(0) : unsigned_decimal(current.allow);
            const auto deny = current.id.empty() ? std::optional<uint64_t>(0) : unsigned_decimal(current.deny);
            if (!allow || !deny) throw Failure("Invalid Discord channel permission bits");
            constexpr uint64_t send_messages = 1 << 11;
            Overwrite after{guild, std::to_string(*allow & ~send_messages), std::to_string(*deny | send_messages)};
            if (current == after) return true; // A lock that another bot or an administrator already set.
            if (snapshots.size() >= max_snapshots) throw Failure("Channel lock snapshot store is full");
            // Preserve the snapshot across an ambiguous REST write.
            known = snapshots.try_emplace(channel, Snapshot{std::move(current), std::move(after), auth}).first;
        }
        return success(rest.request("PUT", route, auth, known->second.after.payload().dump(), deadline));
    }

private:
    struct Snapshot { Overwrite before, after; std::string auth; };
    static constexpr size_t max_snapshots = 4096;
    std::unordered_map<std::string, Snapshot> snapshots;
};

struct ModerationRole {
    uint64_t id, permissions;
    int64_t position;
};

bool above(const ModerationRole& left, const ModerationRole& right, uint64_t everyone) {
    if (left.id == right.id || left.id == everyone) return false;
    if (right.id == everyone) return true;
    if (left.position != right.position) return left.position > right.position;
    return left.id < right.id;
}

std::string authorize_moderation(Rest& rest, const std::string& auth, std::string_view payload, Clock::time_point deadline) {
    if (!token(auth) || payload.empty() || payload.size() > 4096) return "unavailable";
    const auto request = decode(payload);
    const auto guild = request.value("guild", "");
    const auto actor = request.value("actor", "");
    const auto target = request.value("target", "");
    const auto permission = nonnegative(request.at("permission"));
    if (!snowflake(guild) || !snowflake(actor) || !snowflake(target) || !permission ||
        (*permission != 1 && *permission != 2 && *permission != 28 && *permission != 40)) return "unavailable";
    if (actor == target) return "self";
    const auto get = [&](const std::string& route) {
        auto response = rest.request("GET", route, auth, "", deadline);
        if (!success(response)) throw Failure("Discord moderation lookup failed");
        auto data = decode(response.body);
        if (!data.is_object()) throw Failure("Invalid Discord moderation response");
        return data;
    };
    const auto prefix = "/api/v10/guilds/" + guild;
    const auto server = get(prefix);
    const auto owner = server.value("owner_id", "");
    if (!snowflake(owner)) return "unavailable";
    if (target == owner) return "owner";
    const auto bot = get("/api/v10/users/@me").value("id", "");
    if (!snowflake(bot)) return "unavailable";
    if (target == bot) return "self";

    const auto& discord_roles = server.at("roles");
    if (!discord_roles.is_array()) return "unavailable";
    std::unordered_map<std::string, ModerationRole> roles;
    for (const auto& role : discord_roles) {
        const auto name = role.value("id", "");
        const auto id = unsigned_decimal(name);
        const auto position = nonnegative(role.at("position"));
        const auto permissions = unsigned_decimal(role.value("permissions", ""));
        if (!snowflake(name) || !id || !position || !permissions ||
            !roles.try_emplace(name, ModerationRole{*id, *permissions, *position}).second) return "unavailable";
    }
    const auto baseline = roles.find(guild);
    if (baseline == roles.end()) return "unavailable";
    const auto everyone = baseline->second;

    const auto membership = [&](const std::string& user) {
        auto member = get(prefix + "/members/" + user);
        const auto& assigned = member.at("roles");
        if (!assigned.is_array()) throw Failure("Invalid Discord member roles");
        auto highest = everyone;
        uint64_t permissions = everyone.permissions;
        for (const auto& id : assigned) {
            const auto role = roles.find(id.get<std::string>());
            if (role == roles.end()) throw Failure("Unknown Discord member role");
            permissions |= role->second.permissions;
            if (above(role->second, highest, everyone.id)) highest = role->second;
        }
        return std::make_pair(highest, permissions);
    };
    const auto [actor_role, actor_permissions] = membership(actor);
    const auto [bot_role, bot_permissions] = membership(bot);
    const auto [target_role, target_permissions] = membership(target);
    constexpr uint64_t administrator = 1 << 3;
    const auto needed = (uint64_t{1} << *permission) | administrator;
    if (actor != owner && !(actor_permissions & needed)) return "actor_permission";
    if (!(bot_permissions & needed)) return "bot_permission";
    if (*permission == 40 && (target_permissions & administrator)) return "target_admin";
    if (actor != owner && !above(actor_role, target_role, everyone.id)) return "actor_role";
    if (!above(bot_role, target_role, everyone.id)) return "bot_role";
    return "1";
}

std::string gateway_url(const std::string& raw) {
    if (!starts(raw, "wss://") || raw.size() > 512) throw Failure("Invalid Discord Gateway endpoint");
    auto host = std::string_view(raw).substr(6);
    if (ends(host, "/")) host.remove_suffix(1);
    if (ends(host, ":443")) host.remove_suffix(4);
    auto official = [](std::string_view name) {
        return name == "gateway.discord.gg" ||
            (name.size() > 19 && starts(name, "gateway-") && ends(name, ".discord.gg") &&
             std::all_of(name.begin() + 8, name.end() - 11, [](char c) {
                 return (c >= '0' && c <= '9') || (c >= 'a' && c <= 'z') || c == '-';
             }));
    };
    if (host.size() < 18 || !official(host)) throw Failure("Invalid Discord Gateway endpoint");
    return "wss://" + std::string(host) + "/?v=10&encoding=json&compress=zlib-stream";
}

class WebSocket {
public:
    WebSocket(const std::string& endpoint, const std::atomic<bool>& stopping)
        : stopping(stopping) {
        if (!easy || !poller) throw std::bad_alloc();
        option(CURLOPT_PROTOCOLS_STR, "wss");
        option(CURLOPT_URL, endpoint.c_str());
        option(CURLOPT_USERAGENT, user_agent);
        option(CURLOPT_CONNECT_ONLY, 2L);
        option(CURLOPT_HTTP_VERSION, static_cast<long>(CURL_HTTP_VERSION_1_1));
        option(CURLOPT_TIMEOUT_MS, 12000L);
        option(CURLOPT_NOSIGNAL, 1L);
        option(CURLOPT_SSL_VERIFYPEER, 1L);
        option(CURLOPT_SSL_VERIFYHOST, 2L);
        option(CURLOPT_SSLVERSION, static_cast<long>(CURL_SSLVERSION_TLSv1_2));
#ifdef _WIN32
        option(CURLOPT_SSL_OPTIONS, static_cast<long>(CURLSSLOPT_NATIVE_CA));
#endif
        if (const char* ca = std::getenv("TRIPOL_CA_BUNDLE"); ca && *ca) option(CURLOPT_CAINFO, ca);
        option(CURLOPT_NOPROGRESS, 0L);
        option(CURLOPT_XFERINFOFUNCTION, &WebSocket::interrupt);
        option(CURLOPT_XFERINFODATA, this);
    }

    bool connect() { return curl_easy_perform(easy.get()) == CURLE_OK; }

    void wait(short events, int ms) {
        curl_socket_t fd = CURL_SOCKET_BAD;
        curl_easy_getinfo(easy.get(), CURLINFO_ACTIVESOCKET, &fd);
        curl_waitfd descriptor{fd, events, 0};
        if (fd != CURL_SOCKET_BAD) curl_multi_poll(poller.get(), &descriptor, 1, ms, nullptr);
    }

    void send(const std::string& payload) {
        size_t offset = 0;
        auto deadline = Clock::now() + 5s;
        while (offset < payload.size() && !stopping && Clock::now() < deadline) {
            size_t sent = 0;
            auto code = curl_ws_send(easy.get(), payload.data() + offset, payload.size() - offset, &sent,
                                     offset == 0 ? static_cast<curl_off_t>(payload.size()) : 0,
                                     offset == 0 ? CURLWS_TEXT | CURLWS_OFFSET : CURLWS_OFFSET);
            offset += sent;
            if (code == CURLE_AGAIN) wait(CURL_WAIT_POLLOUT, 50);
            else if (code != CURLE_OK) break;
        }
        if (offset != payload.size()) throw Failure("Discord Gateway write failed");
    }

    struct Frame {
        std::string_view data;
        int flags;
        bool complete;
    };

    std::optional<Frame> receive() {
        size_t size = 0;
        const curl_ws_frame* meta = nullptr;
        auto code = curl_ws_recv(easy.get(), buffer.data(), buffer.size(), &size, &meta);
        if (code == CURLE_AGAIN) return {};
        if (code != CURLE_OK || !meta) throw Failure("Discord Gateway disconnected");
        return Frame{std::string_view(buffer.data(), size), meta->flags, meta->bytesleft == 0 && !(meta->flags & CURLWS_CONT)};
    }

private:
    std::unique_ptr<CURL, decltype(&curl_easy_cleanup)> easy{curl_easy_init(), curl_easy_cleanup};
    std::unique_ptr<CURLM, decltype(&curl_multi_cleanup)> poller{curl_multi_init(), curl_multi_cleanup};
    std::array<char, 8192> buffer{};
    const std::atomic<bool>& stopping;

    template <typename T>
    void option(CURLoption name, T value) {
        if (curl_easy_setopt(easy.get(), name, value) != CURLE_OK) throw Failure("Discord WebSocket configuration failed");
    }

    static int interrupt(void* self, curl_off_t, curl_off_t, curl_off_t, curl_off_t) {
        return static_cast<WebSocket*>(self)->stopping;
    }
};

class WireMessage {
public:
    WireMessage() {
        if (inflateInit(&zlib) != Z_OK) throw Failure("Discord Gateway zlib initialization failed");
    }
    ~WireMessage() { inflateEnd(&zlib); }
    WireMessage(const WireMessage&) = delete;
    WireMessage& operator=(const WireMessage&) = delete;

    std::optional<std::string> receive(WebSocket::Frame frame) {
        if (frame.flags & (CURLWS_PING | CURLWS_PONG)) return {};
        if (frame.flags & CURLWS_BINARY) binary = true;
        if (frame.flags & CURLWS_TEXT) {
            if (binary && !pending.empty()) throw Failure("Discord Gateway mixed message encoding");
            binary = false;
        }
        if (frame.data.size() > frame_limit + 1024 - pending.size()) throw Failure("Discord Gateway frame exceeds limit");
        pending.append(frame.data);
        if (!frame.complete) return {};
        if (!binary) {
            if (pending.size() > frame_limit) throw Failure("Discord Gateway message exceeds limit");
            return std::exchange(pending, {});
        }
        if (!ends(pending, std::string_view("\0\0\xff\xff", 4))) return {};
        zlib.avail_in = static_cast<uInt>(pending.size());
        zlib.next_in = reinterpret_cast<Bytef*>(pending.data());
        std::string decoded;
        do {
            zlib.avail_out = static_cast<uInt>(output.size());
            zlib.next_out = output.data();
            auto status = inflate(&zlib, Z_SYNC_FLUSH);
            if (status != Z_OK && status != Z_BUF_ERROR) throw Failure("Invalid Discord Gateway zlib stream");
            const auto written = output.size() - zlib.avail_out;
            if (written > frame_limit - decoded.size() || (zlib.avail_in && written == 0 && status == Z_BUF_ERROR)) {
                throw Failure("Discord Gateway decompressed message exceeds limit");
            }
            decoded.append(reinterpret_cast<const char*>(output.data()), written);
        } while (zlib.avail_in || !zlib.avail_out);
        pending.clear();
        if (decoded.empty()) throw Failure("Empty Discord Gateway compressed message");
        return decoded;
    }

private:
    z_stream zlib{};
    std::array<Bytef, 8192> output{};
    std::string pending;
    bool binary = false;
};

struct Session {
    std::string id, endpoint;
    std::optional<int64_t> sequence;
    bool resumable() const { return !id.empty() && !endpoint.empty() && sequence.has_value(); }
};

struct Event {
    std::string raw;
    Clock::time_point deadline{};
};

struct Delivery {
    std::string path, body;
    Clock::time_point deadline;
    std::atomic<bool> canceled{false};
    std::atomic<int> result{-1};
};

class DeliveryQueue {
public:
    explicit DeliveryQueue(Rest& rest) : rest(rest), worker([this] { run(); }) {}

    ~DeliveryQueue() {
        {
            std::lock_guard guard(mutex);
            stopping = true;
            if (active) active->canceled = true;
            jobs.clear();
        }
        changed.notify_one();
        worker.join();
    }

    void push(std::shared_ptr<Delivery> job) {
        {
            std::lock_guard guard(mutex);
            jobs.push_back(std::move(job));
        }
        changed.notify_one();
    }

private:
    Rest& rest;
    std::mutex mutex;
    std::condition_variable changed;
    std::deque<std::shared_ptr<Delivery>> jobs;
    std::shared_ptr<Delivery> active;
    bool stopping = false;
    std::thread worker;

    void run() {
        std::unique_lock guard(mutex);
        while (true) {
            changed.wait(guard, [&] { return stopping || !jobs.empty(); });
            if (stopping) return;
            active = std::move(jobs.front());
            jobs.pop_front();
            guard.unlock();
            try {
                auto response = rest.request("PATCH", active->path, "", active->body,
                                             std::min(active->deadline, Clock::now() + 15s), &active->canceled);
                active->result = response.status >= 200 && response.status < 300 ? 1 : 0;
            } catch (const std::exception&) {
                active->result = 0;
            }
            guard.lock();
            active.reset();
        }
    }
};

class Gateway {
public:
    Gateway(Rest& rest, std::string payload, std::string secret)
        : rest(rest), identify(std::move(payload)), auth(std::move(secret)), worker([this] { run(); }) {}

    ~Gateway() {
        stopping = true;
        changed.notify_all();
        worker.join();
    }

    Event poll(std::chrono::milliseconds wait) {
        std::unique_lock guard(mutex);
        changed.wait_for(guard, wait, [&] { return finished || !events.empty(); });
        if (events.empty()) return {finished ? "!" : "", {}};
        auto event = std::move(events.front());
        events.pop_front();
        return event;
    }

private:
    Rest& rest;
    const std::string identify, auth;
    std::atomic<bool> stopping{false};
    std::mutex mutex;
    std::condition_variable changed;
    std::deque<Event> events;
    bool finished = false;
    Session session;
    Clock::time_point last_identify{};
    std::mt19937 random{std::random_device{}()};
    std::thread worker;

    void delay(std::chrono::milliseconds time) {
        std::unique_lock guard(mutex);
        changed.wait_for(guard, time, [&] { return stopping.load(); });
    }

    bool enqueue(Event event) {
        std::lock_guard guard(mutex);
        if (events.size() == 32) return false;
        events.push_back(std::move(event));
        changed.notify_all();
        return true;
    }

    std::string discover() {
        auto reply = rest.request("GET", "/api/v10/gateway/bot", auth, "", Clock::now() + 5s, &stopping);
        if (reply.status == 401 || reply.status == 403) throw Failure("Discord rejected Gateway credentials");
        if (reply.status != 200) return {};
        auto config = decode(reply.body);
        auto quota = nonnegative(config.at("session_start_limit").at("remaining"));
        if (!quota || *quota == 0) throw Failure("Discord Gateway session start quota exhausted");
        return gateway_url(config.at("url").get<std::string>());
    }

    void connect(const std::string& endpoint) {
        WebSocket socket(endpoint, stopping);
        if (!socket.connect()) return;
        WireMessage wire;
        auto deadline = Clock::now() + 15s;
        Clock::time_point next_beat{};
        std::chrono::milliseconds interval{};
        bool awaiting = false, ready = false;
        const auto resumable = session.resumable();
        const auto beat = [&] {
            Json number = session.sequence ? Json(*session.sequence) : Json(nullptr);
            socket.send(Json{{"op", 1}, {"d", number}}.dump());
            awaiting = true;
        };
        while (!stopping) {
            const auto now = Clock::now();
            if (!ready && now >= deadline) return;
            if (interval > 0ms && now >= next_beat) {
                if (awaiting) return;
                beat();
                next_beat = now + interval;
            }
            auto frame = socket.receive();
            if (!frame) {
                socket.wait(CURL_WAIT_POLLIN, 50);
                continue;
            }
            if (frame->flags & CURLWS_CLOSE) {
                int code = 0;
                if (frame->data.size() >= 2) {
                    code = static_cast<unsigned char>(frame->data[0]) * 256 + static_cast<unsigned char>(frame->data[1]);
                }
                if (code == 4007 || code == 4009) session = {};
                if (code == 4004 || (code >= 4010 && code <= 4014)) throw Failure("Discord Gateway rejected authentication or configuration");
                return;
            }
            auto payload = wire.receive(*frame);
            if (!payload) continue;
            auto message = decode(*payload);
            auto op = nonnegative(message.at("op"));
            if (!op) return;
            if (interval == 0ms) {
                if (*op != 10) return;
                auto heartbeat = nonnegative(message.at("d").at("heartbeat_interval"));
                if (!heartbeat || *heartbeat < 1000 || *heartbeat > 300000) return;
                interval = std::chrono::milliseconds(*heartbeat);
                deadline = now + 30s;
                next_beat = now + std::chrono::milliseconds(std::uniform_int_distribution<int64_t>(0, *heartbeat - 1)(random));
                if (resumable) {
                    socket.send(Json{{"op", 6}, {"d", {{"token", auth}, {"session_id", session.id}, {"seq", *session.sequence}}}}.dump());
                } else {
                    last_identify = now;
                    socket.send(identify);
                }
                continue;
            }
            if (*op == 1) beat();
            else if (*op == 11) awaiting = false;
            else if (*op == 7) return;
            else if (*op == 9) {
                if (message.at("d") != true) session = {};
                delay(std::chrono::milliseconds(std::uniform_int_distribution<int>(1000, 5000)(random)));
                return;
            } else if (*op == 0) {
                auto sequence = nonnegative(message.at("s"));
                if (!sequence) return;
                if (session.sequence && *sequence <= *session.sequence) continue;
                auto type = message.at("t").get<std::string>();
                auto next = session;
                if (type == "READY") {
                    next.id = message.at("d").at("session_id").get<std::string>();
                    if (next.id.empty() || next.id.size() > 512) return;
                    next.endpoint = gateway_url(message.at("d").at("resume_gateway_url").get<std::string>());
                }
                if (type == "READY" || type == "RESUMED") ready = true;
                if (!ready && !resumable) return;
                const auto response_deadline = type == "INTERACTION_CREATE" ? now + 3s : Clock::time_point{};
                if (!enqueue({std::move(*payload), response_deadline})) return;
                next.sequence = sequence;
                session = std::move(next);
            }
        }
    }

    void supervise() {
        for (int failures = 0; !stopping && failures < 8; ++failures) {
            if (failures > 0) {
                auto cap = 1 << std::min(failures - 1, 5);
                delay(std::chrono::milliseconds(std::uniform_int_distribution<int>(500 * cap, 1000 * cap)(random)));
            }
            if (stopping) return;
            const auto begin = Clock::now();
            const auto identify_after = last_identify + 5s;
            if (!session.resumable() && identify_after > begin) {
                delay(std::chrono::ceil<std::chrono::milliseconds>(identify_after - begin));
            }
            if (stopping) return;
            auto endpoint = session.resumable() ? session.endpoint : discover();
            if (!endpoint.empty()) {
                try {
                    connect(endpoint);
                } catch (const Json::exception&) {
                    // Invalid Gateway input is handled as a reconnect with the last admitted sequence.
                } catch (const Failure& error) {
                    const std::string_view message(error.what());
                    if (starts(message, "Discord Gateway rejected") || starts(message, "Invalid Discord Gateway endpoint")) throw;
                }
            }
            if (Clock::now() - begin >= 1min && session.resumable()) failures = 0;
        }
        if (!stopping) throw Failure("Discord Gateway reconnect budget exhausted");
    }

    void run() {
        try {
            supervise();
        } catch (const Failure& failure) {
            if (!stopping) std::fprintf(stderr, "tripol-net-run: %s\n", failure.what());
        } catch (const std::exception&) {
            if (!stopping) std::fputs("tripol-net-run: Discord Gateway failed\n", stderr);
        }
        std::lock_guard guard(mutex);
        finished = true;
        changed.notify_all();
    }
};

} // namespace

struct DiscordService::State {
    explicit State(HttpService& http) : http(http), rest(http) {}
    ~State() { clear_continuations(); }

    HttpService& http;
    Rest rest;
    Cooldowns cooldowns;
    ChannelLocks channel_locks;
    std::unique_ptr<Gateway> gateway;
    Clock::time_point callback_deadline{};
    Clock::time_point terminal_grace{};
    struct Continuation {
        std::string name, path;
        Clock::time_point deadline;
        bool delivered = false;
        std::shared_ptr<Delivery> edit;
        Json state;
    };
    std::unordered_map<int64_t, Continuation> continuations;
    std::unique_ptr<DeliveryQueue> deliveries;
    bool served_http = false;

    void dispose(int64_t id, const Continuation& entry) {
        if (entry.edit) entry.edit->canceled = true;
        if (!entry.delivered) http.handle("abandon", std::to_string(id));
    }

    void clear_continuations() {
        for (const auto& [id, entry] : continuations) dispose(id, entry);
        continuations.clear();
        deliveries.reset();
        served_http = false;
        terminal_grace = {};
    }

    void prune() {
        const auto now = Clock::now();
        for (auto it = continuations.begin(); it != continuations.end();) {
            if (now >= it->second.deadline) {
                dispose(it->first, it->second);
                it = continuations.erase(it);
            } else ++it;
        }
    }

    static bool continuation_name(const std::string& name) {
        return !name.empty() && name.size() <= 32 && std::all_of(name.begin(), name.end(), [](char c) {
            return (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '_' || c == '-';
        });
    }

    std::string continuation(std::string_view action, std::string_view payload) {
        if (!gateway) return "0";
        prune();
        if (action == "cancelcb") {
            auto id = positive(payload);
            if (!id) return "0";
            auto item = continuations.find(*id);
            if (item == continuations.end() || item->second.delivered) return "0";
            return http.handle("cancel", std::to_string(*id)) == "1" ? "1" : "0";
        }
        auto request = decode(payload);
        auto id = nonnegative(request.at("id"));
        if (!id || *id == 0) return "0";
        if (action == "route") {
            auto name = request.at("name").get<std::string>();
            auto path = request.at("path").get<std::string>();
            if (!continuation_name(name) || continuations.size() >= 16 || continuations.count(*id) ||
                !ends(path, "/messages/@original") || interaction_path("PATCH", path)) return "0";
            for (const auto& entry : continuations) if (entry.second.path == path) return "0";
            if (decode(http.handle("progress", std::to_string(*id))).contains("error")) return "0";
            continuations.emplace(*id, Continuation{std::move(name), std::move(path), Clock::now() + 14min, false, {}, {}});
            return "1";
        }
        auto item = continuations.find(*id);
        if (action == "next") {
            if (item == continuations.end() || !item->second.delivered || item->second.edit) return "0";
            auto next = nonnegative(request.at("next"));
            auto name = request.at("name").get<std::string>();
            auto state = request.at("state");
            if (!next || *next == 0 || continuations.count(*next) || !continuation_name(name) ||
                !state.is_object() || state.dump().size() > continuation_state_limit ||
                decode(http.handle("progress", std::to_string(*next))).contains("error")) return "0";
            // Keep the original interaction target and absolute deadline.
            auto carried = continuations.extract(item);
            carried.key() = *next;
            carried.mapped().name = std::move(name);
            carried.mapped().state = std::move(state);
            carried.mapped().delivered = false;
            continuations.insert(std::move(carried));
            return "1";
        }
        if (item == continuations.end() || !item->second.delivered || item->second.edit ||
            !request.at("body").is_object()) return "0";
        auto& entry = item->second;
        auto body = request.at("body").dump();
        if (action == "queue") {
            if (!deliveries) deliveries = std::make_unique<DeliveryQueue>(rest);
            auto job = std::make_shared<Delivery>();
            job->path = entry.path;
            job->body = std::move(body);
            job->deadline = entry.deadline;
            deliveries->push(job);
            entry.edit = std::move(job);
            return "1";
        }
        if (action != "complete") return "0";
        auto deadline = std::min(entry.deadline, Clock::now() + 15s);
        auto path = std::move(entry.path);
        continuations.erase(item);
        auto response = rest.request("PATCH", path, "", body, deadline);
        return response.status >= 200 && response.status < 300 ? "1" : "0";
    }

    std::string next_continuation() {
        prune();
        for (auto it = continuations.begin(); it != continuations.end(); ++it) {
            auto& entry = it->second;
            if (entry.edit) {
                const int result = entry.edit->result;
                if (result < 0) continue;
                auto raw = Json{{"op", 0}, {"t", "TRIPOL_HTTP_DELIVERY:" + entry.name},
                                {"d", {{"receipt", it->first}, {"ok", result == 1}}}}.dump();
                continuations.erase(it);
                return raw;
            }
            if (entry.delivered) continue;
            auto job = http.handle("poll", std::to_string(it->first));
            if (job == "0") continue;
            Json envelope{{"op", 0}, {"t", "TRIPOL_HTTP:" + entry.name},
                          {"d", {{"receipt", it->first}, {"result", decode(job)}}}};
            if (!entry.state.is_null()) envelope["d"]["state"] = entry.state;
            auto raw = envelope.dump();
            if (raw.size() > frame_limit) {
                envelope["d"]["result"] = Json{{"status", 0}, {"error", "response_too_large"}};
                raw = envelope.dump();
            }
            entry.delivered = true;
            return raw;
        }
        return "";
    }

    std::string handle(uint32_t operation, const std::array<std::string, 3>& args) {
        const auto& [first, second, payload] = args;
        if (operation == 14) {
            if (!second.empty()) throw Failure("Invalid Discord cooldown frame");
            return cooldowns.change(first, payload);
        }
        if (operation == 15) {
            if (!first.empty()) throw Failure("Invalid Discord moderation frame");
            auto deadline = Clock::now() + 15s;
            if (callback_deadline != Clock::time_point{}) deadline = std::min(deadline, callback_deadline - 250ms);
            try {
                return authorize_moderation(rest, second, payload, deadline);
            } catch (const std::exception&) {
                return "unavailable";
            }
        }
        if (operation == 16) return channel_locks.change(rest, first, second, payload) ? "1" : "";
        if (operation == 1) {
            if (gateway || first.empty() || first.size() > 4096 || !second.empty() || !payload.empty()) {
                throw Failure("Invalid Discord Gateway start");
            }
            auto identify = decode(first);
            auto auth = identify.at("d").at("token").get<std::string>();
            if (nonnegative(identify.at("op")) != 2 || !token(auth) || !nonnegative(identify.at("d").at("intents"))) {
                throw Failure("Invalid Discord Gateway Identify");
            }
            const auto version = curl_version_info(CURLVERSION_NOW);
            if (!version || !version->protocols) throw Failure("Discord Gateway requires libcurl with WSS support");
            const char* const* protocols = version->protocols;
            while (*protocols && std::string_view(*protocols) != "wss") ++protocols;
            if (!*protocols) throw Failure("Discord Gateway requires libcurl with WSS support");
            gateway = std::make_unique<Gateway>(rest, first, std::move(auth));
            return "1";
        }
        if (operation == 2 || operation == 3) {
            if (!first.empty() || !second.empty() || !payload.empty()) throw Failure("Invalid Discord Gateway command");
            if (operation == 3) {
                gateway.reset();
                clear_continuations();
                callback_deadline = {};
                return "1";
            }
            if (!gateway) return "!";
            cooldowns.prune(Cooldowns::now());
            if (served_http) {
                auto event = gateway->poll(0ms);
                if (!event.raw.empty() && event.raw != "!") {
                    callback_deadline = event.deadline;
                    served_http = false;
                    return event.raw;
                }
            }
            auto continuation = next_continuation();
            if (!continuation.empty()) {
                callback_deadline = {};
                served_http = true;
                return continuation;
            }
            served_http = false;
            auto event = gateway->poll(100ms);
            if (event.raw == "!" && !continuations.empty()) {
                if (terminal_grace == Clock::time_point{}) terminal_grace = Clock::now() + 500ms;
                if (Clock::now() < terminal_grace) {
                    std::this_thread::sleep_for(5ms);
                    return "";
                }
            }
            if (!event.raw.empty()) callback_deadline = event.deadline;
            return event.raw;
        }
        const auto now = Clock::now();
        auto deadline = now + 15s;
        std::string path;
        std::string_view method, auth;
        std::optional<UploadParts> upload;
        if (operation == 5 || operation == 6 || operation == 13) {
            method = operation == 6 ? (payload.empty() ? "DELETE" : "PATCH") : "POST";
            if ((method != "DELETE" && payload.empty()) || !second.empty()) throw Failure("Invalid Discord interaction command");
            const bool initial = interaction_path(method, first);
            if (initial) {
                deadline = now + 3s;
                if (callback_deadline != Clock::time_point{}) deadline = std::min(deadline, callback_deadline);
            }
            if (operation == 13) {
                if (!initial) throw Failure("Discord interaction uploads require an initial response");
                upload = attachments(payload, true);
            }
            path = first;
        } else if (operation == 17 || operation == 18) {
            if (!snowflake(first) || !token(second) || payload.empty()) throw Failure("Invalid Discord webhook command");
            path = "/api/v10/webhooks/" + first + "/" + second + "?wait=true&with_components=true";
            method = "POST";
            if (operation == 18) upload = attachments(payload, false);
        } else if (operation == 12) {
            auto fields = segments(first);
            if (fields.size() != 3 || fields[0] != "channels" || !snowflake(fields[1]) || fields[2] != "messages" ||
                first.find('?') != std::string::npos || !token(second)) throw Failure("Invalid Discord attachment destination");
            method = "POST";
            path = first;
            auth = second;
            upload = attachments(payload, false);
        } else {
            constexpr std::array<std::string_view, 5> methods{"GET", "POST", "PUT", "PATCH", "DELETE"};
            if (operation != 4 && (operation < 7 || operation > 11)) {
                throw Failure("Discord operation is unavailable in the native launcher");
            }
            if (!token(second)) throw Failure("Invalid Discord bot token");
            method = operation == 4 ? (payload.empty() ? "GET" : "POST") : methods[operation - 7];
            path = first;
            auth = second;
        }
        auto response = rest.request(method, path, auth, upload ? std::string_view{} : payload, deadline, nullptr,
                                     upload ? &*upload : nullptr);
        if (response.status >= 200 && response.status < 300) return response.body;
        if (response.status) std::fprintf(stderr, "tripol-net-run: Discord HTTP status %d\n", response.status);
        else std::fputs("tripol-net-run: Discord request failed or expired\n", stderr);
        return "";
    }
};

DiscordService::DiscordService(HttpService& http) : state(std::make_unique<State>(http)) {}
DiscordService::~DiscordService() = default;

std::string DiscordService::handle(uint32_t operation, const std::array<std::string, 3>& args) {
    try {
        return state->handle(operation, args);
    } catch (const Failure& failure) {
        std::fprintf(stderr, "tripol-net-run: %s\n", failure.what());
    } catch (const std::exception&) {
        std::fputs("tripol-net-run: invalid Discord request\n", stderr);
    }
    return "";
}

std::string DiscordService::continuation(std::string_view action, std::string_view payload) {
    try {
        return state->continuation(action, payload);
    } catch (const std::exception&) {
        return "0";
    }
}

}
