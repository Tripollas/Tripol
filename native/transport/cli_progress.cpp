// TRIPOL CLI presentation only. This worker never calls the language runtime.
#include <algorithm>
#include <chrono>
#include <condition_variable>
#include <cstdio>
#include <mutex>
#include <string>
#include <thread>
#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#define CLI_EXPORT extern "C" __declspec(dllexport)
#else
#include <sys/ioctl.h>
#include <unistd.h>
#define CLI_EXPORT extern "C" __attribute__((visibility("default")))
#endif

namespace {
std::mutex mutex;
std::condition_variable wake;
std::thread worker;
bool active = false, painted = false, colored = true;
int phase = 1, phases = 4;
unsigned frame = 0;
std::string label;
#ifdef _WIN32
HANDLE terminal = INVALID_HANDLE_VALUE;
DWORD original_mode = 0;
#endif

bool open_terminal() {
#ifdef _WIN32
    terminal = GetStdHandle(STD_OUTPUT_HANDLE);
    DWORD error_mode = 0;
    if (!GetConsoleMode(terminal, &original_mode) ||
        !GetConsoleMode(GetStdHandle(STD_ERROR_HANDLE), &error_mode)) return false;
    return SetConsoleMode(terminal, original_mode | ENABLE_VIRTUAL_TERMINAL_PROCESSING) != 0;
#else
    return isatty(STDOUT_FILENO) && isatty(STDERR_FILENO);
#endif
}

void emit(const std::string& bytes) {
#ifdef _WIN32
    int count = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, bytes.data(),
                                    static_cast<int>(bytes.size()), nullptr, 0);
    if (count <= 0) return;
    std::wstring wide(static_cast<size_t>(count), L'\0');
    if (!MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, bytes.data(),
                             static_cast<int>(bytes.size()), wide.data(), count)) return;
    DWORD written = 0;
    WriteConsoleW(terminal, wide.data(), static_cast<DWORD>(wide.size()), &written, nullptr);
#else
    (void)std::fwrite(bytes.data(), 1, bytes.size(), stdout);
    std::fflush(stdout);
#endif
}

int width() {
#ifdef _WIN32
    CONSOLE_SCREEN_BUFFER_INFO info{};
    if (GetConsoleScreenBufferInfo(terminal, &info))
        return info.srWindow.Right - info.srWindow.Left + 1;
#else
    winsize size{};
    if (ioctl(STDOUT_FILENO, TIOCGWINSZ, &size) == 0 && size.ws_col) return size.ws_col;
#endif
    return 80;
}

void clear() {
    if (painted) emit("\r\x1b[2K\n\r\x1b[2K\x1b[1A\r");
    painted = false;
}

void render() {
    static constexpr const char* frames[] = {
        u8"⠋", u8"⠙", u8"⠹", u8"⠸", u8"⠼", u8"⠴", u8"⠦", u8"⠧", u8"⠇", u8"⠏"
    };
    const int columns = std::max(1, width());
    std::string text = label;
    const size_t limit = static_cast<size_t>(std::max(0, columns - 4));
    if (text.size() > limit) {
        size_t end = limit;
        while (end && (static_cast<unsigned char>(text[end]) & 0xc0) == 0x80) --end;
        text.resize(end);
    }
    const int bar_width = std::min(24, std::max(0, columns - 2));
    std::string line = "\r\x1b[2K";
    if (colored) line += "\x1b[90m";
    line += frames[frame++ % 10];
    if (columns > 3) line += " " + text;
    if (colored) line += "\x1b[0m";
    line += "\n\r\x1b[2K";
    if (colored) line += "\x1b[90m";
    if (phases > 1) {
        const int completed = bar_width * (phase - 1) / phases;
        for (int i = 0; i < bar_width; ++i) line += i < completed ? u8"━" : u8"─";
    }
    if (colored) line += "\x1b[0m";
    line += "\x1b[1A\r";
    emit(line);
    painted = true;
}

void loop() noexcept {
    try {
        std::unique_lock<std::mutex> lock(mutex);
        while (active) {
            wake.wait_for(lock, std::chrono::milliseconds(85));
            if (active) render();
        }
    } catch (...) { /* Presentation must not terminate compilation. */ }
}
} // namespace

CLI_EXPORT int tripol_cli_stage(const char* message, int current, int total, int color) noexcept {
    try {
        std::lock_guard<std::mutex> lock(mutex);
        if (!message || current < 1 || total < current || total > 64) return 0;
        label.assign(message);
        for (char& c : label) if (static_cast<unsigned char>(c) < 32 || c == 127) c = ' ';
        phase = current;
        phases = total;
        colored = color != 0;
        if (!active) {
            if (!open_terminal()) return 0;
            active = true;
            frame = 0;
            try { worker = std::thread(loop); }
            catch (...) {
                active = false;
#ifdef _WIN32
                SetConsoleMode(terminal, original_mode);
#endif
                return 0;
            }
        }
        render();
        wake.notify_all();
        return 1;
    } catch (...) { return 0; }
}

CLI_EXPORT int tripol_cli_stop() noexcept {
    try {
        {
            std::lock_guard<std::mutex> lock(mutex);
            if (!active) return 1;
            active = false;
            wake.notify_all();
        }
        if (worker.joinable()) worker.join();
        std::lock_guard<std::mutex> lock(mutex);
        clear();
#ifdef _WIN32
        SetConsoleMode(terminal, original_mode);
#endif
        return 1;
    } catch (...) { return 0; }
}
