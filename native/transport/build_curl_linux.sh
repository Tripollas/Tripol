#!/usr/bin/env bash
# Ubuntu 24.04's system libcurl does not enable WebSocket support.
set -euo pipefail
[[ $# == 1 && $1 == /* ]] || { echo 'Usage: build_curl_linux.sh ABSOLUTE-PREFIX' >&2; exit 2; }
prefix=$1
version=8.23.0
checksum=8dadd7d2536a314f982ad05a651b713f426bf7d02cc2c76cffb9796f2218e6c5
source_directory=$(mktemp -d)
trap 'rm -rf -- "$source_directory"' EXIT
cd "$source_directory"
archive=curl-$version.tar.xz
curl -fsSL --retry 3 "https://curl.se/download/$archive" -o "$archive"
sha256sum --check <<<"$checksum  $archive"
tar -xf "$archive"
cd "curl-$version"
./configure --prefix="$prefix" --libdir="$prefix/lib" \
    --enable-static --disable-shared --enable-websockets \
    --with-openssl --with-zlib --with-nghttp2 --without-brotli --without-zstd \
    --without-libpsl --without-libidn2 --without-libssh2 --without-librtmp --without-gssapi \
    --disable-docs --disable-manual --disable-ldap --disable-ldaps --disable-ftp --disable-file \
    --disable-telnet --disable-dict --disable-tftp --disable-pop3 --disable-imap --disable-smtp \
    --disable-rtsp --disable-gopher --disable-smb --disable-mqtt
make -j"${TRIPOL_BUILD_JOBS:-4}"
make install
cp COPYING "$prefix/COPYING"
