#!/usr/bin/env bash
set -euo pipefail
directory=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
if [[ $# != 1 ]]; then
    echo 'Usage: build.sh OUTPUT' >&2
    exit 2
fi
pkg-config --atleast-version=7.87.0 libcurl
read -r -a curl_flags <<<"$(pkg-config --cflags --libs libcurl)"
system_flags=()
if [[ $(uname -s) == MINGW* || $(uname -s) == MSYS* || $(uname -s) == UCRT* ]]; then
    system_flags+=(-municode)
fi
"${CXX:-c++}" -std=c++17 -O2 -Wall -Wextra -Wpedantic -pthread "${system_flags[@]}" \
    "$directory/main.cpp" "$directory/http.cpp" "$directory/cookies.cpp" "${curl_flags[@]}" -o "$1"
