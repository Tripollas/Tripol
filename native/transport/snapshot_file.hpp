#pragma once

#include "staged_file.hpp"

#include <array>
#include <cstdint>
#include <memory>
#include <optional>
#include <string_view>

#ifndef _WIN32
#include <sys/file.h>
#include <sys/stat.h>
#endif

namespace tripol {

template <class Error>
class SnapshotLock {
public:
    explicit SnapshotLock(const fs::path& path, const char* error) {
#ifdef _WIN32
        handle = CreateFileW(path.c_str(), GENERIC_READ | GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE,
                             nullptr, OPEN_ALWAYS, FILE_FLAG_OPEN_REPARSE_POINT, nullptr);
        if (handle == INVALID_HANDLE_VALUE) throw Error(error);
        BY_HANDLE_FILE_INFORMATION info{};
        OVERLAPPED at{};
        if (!GetFileInformationByHandle(handle, &info) ||
            (info.dwFileAttributes & (FILE_ATTRIBUTE_DIRECTORY | FILE_ATTRIBUTE_REPARSE_POINT)) ||
            !LockFileEx(handle, LOCKFILE_FAIL_IMMEDIATELY | LOCKFILE_EXCLUSIVE_LOCK, 0, 1, 0, &at)) {
            CloseHandle(handle);
            throw Error(error);
        }
#else
        handle = open(path.c_str(), O_RDWR | O_CREAT | O_NOFOLLOW | O_CLOEXEC | O_NONBLOCK, 0600);
        if (handle < 0) throw Error(error);
        struct stat info{};
        if (fstat(handle, &info) != 0 || !S_ISREG(info.st_mode) || flock(handle, LOCK_EX | LOCK_NB) != 0) {
            close(handle);
            throw Error(error);
        }
#endif
    }

    ~SnapshotLock() {
#ifdef _WIN32
        CloseHandle(handle);
#else
        close(handle);
#endif
    }

    SnapshotLock(const SnapshotLock&) = delete;
    SnapshotLock& operator=(const SnapshotLock&) = delete;

private:
#ifdef _WIN32
    HANDLE handle = INVALID_HANDLE_VALUE;
#else
    int handle = -1;
#endif
};

template <class Error>
fs::path snapshot_path(const std::string& raw, const char* error) {
    if (raw.empty() || raw.find('\0') != std::string::npos) throw Error(error);
    std::error_code problem;
    auto path = fs::absolute(fs::u8path(raw), problem);
    if (problem || path.filename().empty()) throw Error(error);
#ifdef _WIN32
    if (!fs::is_directory(path.parent_path(), problem)) throw Error(error);
#else
    struct stat parent{};
    if (stat(path.parent_path().c_str(), &parent) != 0 || !S_ISDIR(parent.st_mode) ||
        (parent.st_mode & 0022) != 0) throw Error(error);
#endif
    return path;
}

template <class Error>
std::optional<std::string> read_snapshot(const fs::path& path, size_t max_file, const char* error) {
    std::FILE* input = nullptr;
#ifdef _WIN32
    HANDLE handle = CreateFileW(path.c_str(), GENERIC_READ, FILE_SHARE_READ, nullptr, OPEN_EXISTING,
                                FILE_FLAG_OPEN_REPARSE_POINT, nullptr);
    if (handle == INVALID_HANDLE_VALUE) {
        if (GetLastError() == ERROR_FILE_NOT_FOUND) return std::nullopt;
        throw Error(error);
    }
    BY_HANDLE_FILE_INFORMATION info{};
    if (GetFileType(handle) != FILE_TYPE_DISK || !GetFileInformationByHandle(handle, &info) ||
        (info.dwFileAttributes & (FILE_ATTRIBUTE_REPARSE_POINT | FILE_ATTRIBUTE_DIRECTORY)) ||
        info.nFileSizeHigh != 0 || info.nFileSizeLow > max_file) {
        CloseHandle(handle);
        throw Error(error);
    }
    const auto descriptor = _open_osfhandle(reinterpret_cast<intptr_t>(handle), _O_RDONLY | _O_BINARY);
    if (descriptor < 0) CloseHandle(handle);
    else {
        input = _fdopen(descriptor, "rb");
        if (!input) _close(descriptor);
    }
#else
    int descriptor = open(path.c_str(), O_RDONLY | O_NOFOLLOW | O_CLOEXEC | O_NONBLOCK);
    if (descriptor < 0) {
        if (errno == ENOENT) return std::nullopt;
        throw Error(error);
    }
    struct stat info{};
    if (fstat(descriptor, &info) == 0 && S_ISREG(info.st_mode) && (info.st_mode & 0077) == 0 &&
        info.st_size >= 0 && static_cast<uint64_t>(info.st_size) <= max_file) input = fdopen(descriptor, "rb");
    if (!input) close(descriptor);
#endif
    if (!input) throw Error(error);
    auto close_file = [](std::FILE* file) { std::fclose(file); };
    std::unique_ptr<std::FILE, decltype(close_file)> stream(input, close_file);
    std::string contents;
    std::array<char, 4096> chunk;
    while (auto count = std::fread(chunk.data(), 1, chunk.size(), stream.get())) {
        if (count > max_file - contents.size()) throw Error(error);
        contents.append(chunk.data(), count);
    }
    if (std::ferror(stream.get())) throw Error(error);
    return contents;
}

inline bool write_snapshot(const fs::path& path, std::string_view data) {
    StagedFile file(path, true);
    return file.open() && std::fwrite(data.data(), 1, data.size(), file.stream) == data.size() && file.publish();
}
}
