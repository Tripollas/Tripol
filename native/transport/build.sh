#!/usr/bin/env bash
set -euo pipefail
directory=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
if [[ $# != 1 ]]; then
    echo 'Usage: build.sh OUTPUT' >&2
    exit 2
fi
pkg-config --atleast-version=7.87.0 libcurl
pkg_flags=()
if [[ ${TRIPOL_CURL_STATIC:-0} == 1 ]]; then
    pkg_flags+=(--static)
fi
read -r -a dependency_flags <<<"$(pkg-config "${pkg_flags[@]}" --cflags --libs libcurl zlib openssl libpcre2-8)"
system_flags=()
if [[ $(uname -s) == MINGW* || $(uname -s) == MSYS* || $(uname -s) == UCRT* ]]; then
    system_flags+=(-municode)
    dependency_flags+=(-lws2_32 -ladvapi32 -lpsapi)
fi
"${CXX:-c++}" -std=c++17 -O2 -Wall -Wextra -Wpedantic -pthread "${system_flags[@]}" \
    "$directory/main.cpp" "$directory/http.cpp" "$directory/cookies.cpp" "$directory/discord.cpp" \
    "$directory/sockets.cpp" "$directory/process.cpp" "$directory/system.cpp" "$directory/crypto.cpp" "$directory/regex.cpp" "${dependency_flags[@]}" -o "$1"
