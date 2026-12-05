#!/usr/bin/env bash
set -euo pipefail
directory=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
if [[ $# != 1 ]]; then
    echo 'Usage: build.sh OUTPUT' >&2
    exit 2
fi
pkg-config --atleast-version=7.87.0 libcurl
if [[ ${TRIPOL_CURL_STATIC:-0} == 1 && $(uname -s) == Linux ]]; then
    read -r -a dependency_flags <<<"$(pkg-config --static --cflags --libs libcurl zlib openssl libpcre2-8)"
    read -r -a extra_flags <<<"$(pkg-config --cflags --libs-only-L libargon2 libcares)"
    dependency_flags+=("${extra_flags[@]}" -Wl,-Bstatic -largon2 -lcares -Wl,-Bdynamic)
else
    read -r -a dependency_flags <<<"$(pkg-config --cflags --libs libcurl zlib openssl libpcre2-8 libargon2 libcares)"
fi
system_flags=()
if [[ $(uname -s) == MINGW* || $(uname -s) == MSYS* || $(uname -s) == UCRT* ]]; then
    system_flags+=(-municode)
    dependency_flags+=(-lws2_32 -ladvapi32 -lpsapi)
fi
"${CXX:-c++}" -std=c++17 -O2 -Wall -Wextra -Wpedantic -pthread "${system_flags[@]}" \
    "$directory/main.cpp" "$directory/http.cpp" "$directory/cookies.cpp" "$directory/discord.cpp" \
    "$directory/sockets.cpp" "$directory/process.cpp" "$directory/system.cpp" "$directory/crypto.cpp" "$directory/regex.cpp" "${dependency_flags[@]}" -o "$1"

# Presentation helper, independent of compiler/runtime internals.
if [[ $(uname -s) == MINGW* || $(uname -s) == MSYS* || $(uname -s) == UCRT* ]]; then
    "${CXX:-c++}" -std=c++17 -O2 -Wall -Wextra -Wpedantic -pthread -shared -static-libgcc -static-libstdc++ \
        "$directory/cli_progress.cpp" -o "$(dirname -- "$1")/tripol-cli.dll"
else
    "${CXX:-c++}" -std=c++17 -O2 -Wall -Wextra -Wpedantic -pthread -shared -fPIC \
        "$directory/cli_progress.cpp" -o "$(dirname -- "$1")/libtripol-cli.so"
fi
