#pragma once

#include <curl/curl.h>
#include <memory>
#include <stdexcept>
#include <string>
#include <string_view>

namespace tripol {

struct CookieError : std::runtime_error {
    using std::runtime_error::runtime_error;
};

class CookieStore {
public:
    CookieStore(const std::string& path, std::string origin, std::string host, bool secure);
    ~CookieStore();

    bool allows(std::string_view origin) const;
    void load(CURLSH* share) const;
    bool save(const curl_slist* cookies);
    bool flush();

private:
    struct Storage;
    std::unique_ptr<Storage> storage;
};

} // namespace tripol
