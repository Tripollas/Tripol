#!/bin/sh
set -eu
[ "$(uname -s)" = Linux ] && [ "$(uname -m)" = x86_64 ] || { echo 'TRIPOL requires Linux x86-64' >&2; exit 1; }
name='TRIPOL-v0.32-Linux-x64.tar.gz'
expected='f266cfb5cdd6dea9ce16800fb8eb38db82d6f71c05dc42ae443e8efc36052d85'
installer_hash='748d2b7e21e2c5e71df19db9e6cb262d3bc3d443c5a37a33c5fdee726996a2a6'
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT HUP INT TERM
curl --fail --location --proto '=https' -o "$tmp/$name" "https://github.com/tripollang/Tripol/releases/download/v0.32.0/$name"
curl --fail --location --proto '=https' -o "$tmp/install.sh" "https://github.com/tripollang/Tripol/releases/download/v0.32.0/install.sh"
printf '%s  %s\n' "$expected" "$tmp/$name" "$installer_hash" "$tmp/install.sh" | sha256sum -c -
sh "$tmp/install.sh" "$tmp/$name" "$expected" "${1:-$HOME/.local}"
