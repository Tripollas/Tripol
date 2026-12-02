#pragma once

#include <memory>
#include <string>
#include <string_view>

namespace tripol {

class SocketService {
public:
    SocketService();
    ~SocketService();
    SocketService(const SocketService&) = delete;
    SocketService& operator=(const SocketService&) = delete;

    std::string handle(std::string_view action, std::string_view payload);

private:
    struct State;
    std::unique_ptr<State> state;
};

}
