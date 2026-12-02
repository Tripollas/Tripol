#pragma once

#include <array>
#include <cstdint>
#include <memory>
#include <string>
#include <string_view>

namespace tripol {

class HttpService;

class DiscordService {
public:
    explicit DiscordService(HttpService& http);
    ~DiscordService();

    DiscordService(const DiscordService&) = delete;
    DiscordService& operator=(const DiscordService&) = delete;

    std::string handle(uint32_t operation, const std::array<std::string, 3>& args);
    std::string continuation(std::string_view action, std::string_view payload);

private:
    struct State;
    std::unique_ptr<State> state;
};

}
