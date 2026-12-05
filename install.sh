#!/bin/sh
set -eu
[ "$(uname -s)" = Linux ] && [ "$(uname -m)" = x86_64 ] || { echo 'TRIPOL requires Linux x86-64' >&2; exit 1; }
name='TRIPOL-v0.32.1-Linux-x64.tar.gz'
expected='ee5820516e2480f9951032bd99a05bde14ef3a7591ca379364c33bbcc1908670'
installer_hash='2a76b932dd408bc378e7ed59213bcd6bd088ccbd4c690c370e9239ea10fe6bbb'
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT HUP INT TERM
curl --fail --location --proto '=https' -o "$tmp/$name" "https://github.com/tripollang/Tripol/releases/download/v0.32.1/$name"
curl --fail --location --proto '=https' -o "$tmp/install.sh" "https://github.com/tripollang/Tripol/releases/download/v0.32.1/install.sh"
printf '%s  %s\n' "$expected" "$tmp/$name" "$installer_hash" "$tmp/install.sh" | sha256sum -c -
sh "$tmp/install.sh" "$tmp/$name" "$expected" "${1:-$HOME/.local}"
