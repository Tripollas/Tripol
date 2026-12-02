#pragma once

#include <memory>
#include <string>
#include <string_view>

namespace tripol {

class HttpService {
public:
    HttpService();
    ~HttpService();

    HttpService(const HttpService&) = delete;
    HttpService& operator=(const HttpService&) = delete;

    std::string handle(std::string_view action, std::string_view payload);

private:
    struct State;
    std::unique_ptr<State> state;
};

}
