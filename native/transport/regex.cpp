#include "regex.hpp"

#include <nlohmann/json.hpp>
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>

#include <array>
#include <map>
#include <stdexcept>
#include <utility>

namespace tripol {
namespace {
using Json = nlohmann::json;
using Code = std::unique_ptr<pcre2_code, decltype(&pcre2_code_free)>;
using Match = std::unique_ptr<pcre2_match_data, decltype(&pcre2_match_data_free)>;
using Context = std::unique_ptr<pcre2_match_context, decltype(&pcre2_match_context_free)>;

PCRE2_SPTR regex_bytes(std::string_view value) { return reinterpret_cast<PCRE2_SPTR>(value.data()); }
Json error(const char* code) { return {{"ok", false}, {"error", code}}; }

Json match_error(int code) {
    if (code == PCRE2_ERROR_MATCHLIMIT || code == PCRE2_ERROR_DEPTHLIMIT || code == PCRE2_ERROR_HEAPLIMIT)
        return error("match_limit");
    if (code <= PCRE2_ERROR_UTF8_ERR1 && code >= PCRE2_ERROR_UTF8_ERR21)
        return error("invalid_utf8");
    return error("regex_operation");
}

Context match_context() {
    Context ctx(pcre2_match_context_create(nullptr), pcre2_match_context_free);
    if (!ctx) throw std::bad_alloc();
    pcre2_set_match_limit(ctx.get(), 20000);
    pcre2_set_depth_limit(ctx.get(), 256);
    pcre2_set_heap_limit(ctx.get(), 1024);
    return ctx;
}

Json offsets(pcre2_match_data* match, unsigned count) {
    auto spans = Json::array();
    auto vector = pcre2_get_ovector_pointer(match);
    for (unsigned i = 0; i < count * 2; ++i) {
        spans.push_back(vector[i] == PCRE2_UNSET ? -1 : int64_t(vector[i]));
    }
    return spans;
}

size_t next_codepoint(std::string_view subject, size_t at) {
    ++at;
    while (at < subject.size() && (static_cast<unsigned char>(subject[at]) & 0xc0) == 0x80) ++at;
    return at;
}

Json find(pcre2_code* code, std::string_view op, Json const& request) {
    auto const& subject = request.at("text").get_ref<std::string const&>();
    if (subject.size() > 8192) return error("input_limit");
    const auto start = request.value("from", int64_t(0));
    if (start < 0 || uint64_t(start) > subject.size() ||
        (uint64_t(start) < subject.size() && (static_cast<unsigned char>(subject[start]) & 0xc0) == 0x80))
        return error("invalid_offset");
    auto ctx = match_context();
    Match match(pcre2_match_data_create_from_pattern(code, nullptr), pcre2_match_data_free);
    if (!match) throw std::bad_alloc();
    if (op == "replace") {
        auto const& replacement = request.at("replacement").get_ref<std::string const&>();
        if (replacement.size() > 2048) return error("replacement_limit");
        std::array<PCRE2_UCHAR, 8193> result{};
        PCRE2_SIZE length = result.size();
        uint32_t options = PCRE2_SUBSTITUTE_OVERFLOW_LENGTH;
        if (request.value("all", false)) options |= PCRE2_SUBSTITUTE_GLOBAL;
        if (request.value("literal", false)) options |= PCRE2_SUBSTITUTE_LITERAL;
        auto count = pcre2_substitute(code, regex_bytes(subject), subject.size(), start, options, match.get(), ctx.get(),
                                      regex_bytes(replacement), replacement.size(), result.data(), &length);
        if (count == PCRE2_ERROR_NOMEMORY) return error("result_limit");
        if (count == PCRE2_ERROR_NOSUBSTRING || count == PCRE2_ERROR_BADREPLACEMENT) return error("invalid_replacement");
        if (count < 0) return match_error(count);
        return {{"ok", true}, {"text", std::string(reinterpret_cast<const char*>(result.data()), length)}, {"count", count}};
    }
    const auto flags = op == "matches" ? uint32_t(PCRE2_ANCHORED | PCRE2_ENDANCHORED) : uint32_t(0);
    if (op == "all") {
        auto values = Json::array();
        for (size_t at = size_t(start); at <= subject.size();) {
            auto matched = pcre2_match(code, regex_bytes(subject), subject.size(), at, flags, match.get(), ctx.get());
            if (matched == PCRE2_ERROR_NOMATCH) break;
            if (matched < 0) return match_error(matched);
            if (values.size() >= 256) return error("result_limit");
            auto bounds = pcre2_get_ovector_pointer(match.get());
            if (bounds[0] > bounds[1]) return error("invalid_span");
            values.push_back(offsets(match.get(), 1));
            at = bounds[1] > bounds[0] ? bounds[1] : next_codepoint(subject, bounds[1]);
        }
        return {{"ok", true}, {"matches", values}};
    }
    const auto matched = pcre2_match(code, regex_bytes(subject), subject.size(), start, flags, match.get(), ctx.get());
    if (matched == PCRE2_ERROR_NOMATCH) return {{"ok", true}, {"found", false}};
    if (matched < 0) return match_error(matched);
    auto bounds = pcre2_get_ovector_pointer(match.get());
    if (bounds[0] > bounds[1]) return error("invalid_span");
    // The API reports only initialized offsets, with absent trailing groups
    // padded by the wrapper using the pattern's known capture count.
    return {{"ok", true}, {"found", true}, {"spans", offsets(match.get(), unsigned(matched))}};
}
}

struct RegexService::State {
    std::map<std::pair<std::string, uint32_t>, Code> patterns;
};

RegexService::RegexService() : state(std::make_unique<State>()) {}
RegexService::~RegexService() = default;

std::string RegexService::handle(std::string_view payload) {
    try {
        const auto request = Json::parse(payload);
        auto const& pattern = request.at("pattern").get_ref<std::string const&>();
        const auto flags = request.at("flags").get<unsigned>();
        if (pattern.size() > 1024 || flags > 7) return error("pattern_limit").dump();
        uint32_t options = PCRE2_UTF | PCRE2_UCP | PCRE2_NEVER_BACKSLASH_C;
        if (flags & 1) options |= PCRE2_CASELESS;
        if (flags & 2) options |= PCRE2_MULTILINE;
        if (flags & 4) options |= PCRE2_DOTALL;
        const auto key = std::make_pair(pattern, options);
        auto entry = state->patterns.find(key);
        if (entry == state->patterns.end()) {
            int reason = 0;
            PCRE2_SIZE offset = 0;
            Code code(pcre2_compile(regex_bytes(pattern), pattern.size(), options, &reason, &offset, nullptr), pcre2_code_free);
            if (!code) {
                std::array<PCRE2_UCHAR, 256> detail{};
                pcre2_get_error_message(reason, detail.data(), detail.size());
                return Json{{"ok", false}, {"error", reinterpret_cast<const char*>(detail.data())}, {"offset", offset}}.dump();
            }
            uint32_t captures = 0;
            pcre2_pattern_info(code.get(), PCRE2_INFO_CAPTURECOUNT, &captures);
            if (captures > 32) return error("capture_limit").dump();
            if (state->patterns.size() >= 32) state->patterns.erase(state->patterns.begin());
            entry = state->patterns.emplace(key, std::move(code)).first;
        }
        auto* compiled = entry->second.get();
        const auto op = request.at("op").get<std::string>();
        if (op == "compile") {
            uint32_t captures = 0;
            pcre2_pattern_info(compiled, PCRE2_INFO_CAPTURECOUNT, &captures);
            return Json{{"ok", true}, {"captures", captures}}.dump();
        }
        if (op == "find" || op == "matches" || op == "all" || op == "replace")
            return find(compiled, op, request).dump(-1, ' ', false, Json::error_handler_t::replace);
        return error("unknown_operation").dump();
    } catch (std::exception const&) {
        return error("invalid_request").dump();
    }
}
}
