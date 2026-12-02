#pragma once

#include <atomic>
#include <cerrno>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <string>
#include <utility>

#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <fcntl.h>
#include <io.h>
#else
#include <fcntl.h>
#include <unistd.h>
#endif

namespace tripol {

namespace fs = std::filesystem;

// A temporary file in the destination directory, published only after fsync
// and close. Used by both downloads and persistent cookie snapshots.
struct StagedFile {
    fs::path temporary;
    fs::path destination;
    std::FILE* stream = nullptr;
    const char* error = "file_error";

    const bool replace;

    explicit StagedFile(fs::path path, bool may_replace = false)
        : destination(std::move(path)), replace(may_replace) {}

    StagedFile(const StagedFile&) = delete;
    StagedFile& operator=(const StagedFile&) = delete;

    ~StagedFile() { reset(); }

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
        if (!replace && fs::exists(fs::symlink_status(destination, issue))) {
            error = "file_exists";
            return false;
        }
#ifdef _WIN32
        static std::atomic<uint64_t> serial{0};
        for (int attempt = 0; attempt < 16; ++attempt) {
            auto candidate = destination.parent_path() / (std::string(replace ? "tripol-cookies-" : "tripol-download-") +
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
        auto pattern = (destination.parent_path() / (replace ? ".tripol-cookies-XXXXXX" : ".tripol-download-XXXXXX")).string();
        int fd = mkostemp(pattern.data(), O_CLOEXEC);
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
        DWORD flags = MOVEFILE_WRITE_THROUGH | (replace ? MOVEFILE_REPLACE_EXISTING : 0);
        if (MoveFileExW(temporary.c_str(), destination.c_str(), flags)) return true;
        auto issue = GetLastError();
        if (issue == ERROR_FILE_EXISTS || issue == ERROR_ALREADY_EXISTS) error = "file_exists";
#else
        if (replace ? rename(temporary.c_str(), destination.c_str()) == 0 :
                      link(temporary.c_str(), destination.c_str()) == 0) return true;
        if (errno == EEXIST) error = "file_exists";
#endif
        return false;
    }
};

} // namespace tripol
