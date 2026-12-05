#!/bin/sh
set -eu
[ "$(uname -s)" = Linux ] && [ "$(uname -m)" = x86_64 ] || { echo 'TRIPOL requires Linux x86-64' >&2; exit 1; }
name='TRIPOL-v0.33.0-Linux-x64.tar.gz'
expected='7a70b59fa371e8ea90602273a072bf2f63ab0872a3860441aae9d9c5c81a1366'
installer_hash='bd17c8d8843367b41be59634d9256c5d272f8f9c8e45bfc3f5cf0f9e7a9f472e'
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT HUP INT TERM
curl --fail --location --proto '=https' -o "$tmp/$name" "https://github.com/tripollang/Tripol/releases/download/v0.33.0/$name"
curl --fail --location --proto '=https' -o "$tmp/install.sh" "https://github.com/tripollang/Tripol/releases/download/v0.33.0/install.sh"
printf '%s  %s\n' "$expected" "$tmp/$name" "$installer_hash" "$tmp/install.sh" | sha256sum -c -
sh "$tmp/install.sh" "$tmp/$name" "$expected" "${1:-$HOME/.local}"
