#pragma once

#include <memory>
#include <string>
#include <string_view>

namespace tripol {

class ProcessService {
public:
    ProcessService();
    ~ProcessService();
    ProcessService(const ProcessService&) = delete;
    ProcessService& operator=(const ProcessService&) = delete;
    std::string handle(std::string_view payload);

private:
    struct State;
    std::unique_ptr<State> state;
};

}
