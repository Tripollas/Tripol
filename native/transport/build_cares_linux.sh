#!/usr/bin/env bash
# Build a portable resolver archive even when the system package is shared-only.
set -euo pipefail
[[ $# == 1 && $1 == /* ]] || { echo 'Usage: build_cares_linux.sh ABSOLUTE-PREFIX' >&2; exit 2; }
prefix=$1
version=1.34.9
checksum=9364b70a12eb59a06830fb488d9357f90100dff0d98b23ea3593a183d43e6f2f
source_directory=$(mktemp -d)
trap 'rm -rf -- "$source_directory"' EXIT
cd "$source_directory"
archive=c-ares-$version.tar.gz
curl -fsSL --retry 3 "https://github.com/c-ares/c-ares/releases/download/v$version/$archive" -o "$archive"
sha256sum --check <<<"$checksum  $archive"
tar -xf "$archive"
cd "c-ares-$version"
./configure --prefix="$prefix" --libdir="$prefix/lib" --enable-static --disable-shared
make -j"${TRIPOL_BUILD_JOBS:-4}" -C src/lib
make -C include install
make -C src/lib install
make install-pkgconfigDATA
cp LICENSE.md "$prefix/LICENSE.md"
