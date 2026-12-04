#pragma once

#include <memory>
#include <string>
#include <string_view>

namespace tripol {
class RegexService {
public:
    RegexService();
    ~RegexService();
    RegexService(RegexService const&) = delete;
    RegexService& operator=(RegexService const&) = delete;
    std::string handle(std::string_view payload);

private:
    struct State;
    std::unique_ptr<State> state;
};
}
