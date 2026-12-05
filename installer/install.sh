#!/bin/sh
# Install a checksum-verified Linux x86-64 distribution for the current user.
set -eu

die() { printf '%s\n' "$*" >&2; exit 1; }
[ "$#" -ge 2 ] && [ "$#" -le 3 ] || die "Usage: install.sh ARCHIVE SHA256 [PREFIX]"
archive=$(realpath -- "$1")
digest=$2
prefix=${3:-"$HOME/.local"}
case "$digest" in *[!0-9a-f]*|'') die "Expected a lowercase SHA-256 digest";; esac
[ "${#digest}" -eq 64 ] || die "Expected a lowercase SHA-256 digest"
[ "$(uname -s)" = Linux ] && [ "$(uname -m)" = x86_64 ] || die "This distribution requires Linux x86-64"
[ -f "$archive" ] || die "Archive not found"
mkdir -p -- "$prefix"
prefix=$(realpath -- "$prefix")
root=$prefix/lib/tripol
bin=$prefix/bin
mkdir -p -- "$root" "$bin"
[ ! -L "$root" ] && [ ! -L "$bin" ] || die "Choose a prefix with ordinary lib/tripol and bin directories"
lock=$root/.install-lock
mkdir -- "$lock" || die "Another installation is active"
stage=
created=
links=
installed=false
cleanup() {
    if [ "$installed" = false ]; then
        for exe in $links; do rm -f -- "$bin/$exe"; done
        if [ -n "$created" ]; then rm -rf -- "$created"; fi
    fi
    if [ -n "$stage" ]; then rm -rf -- "$stage"; fi
    rmdir -- "$lock"
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
stage=$(mktemp -d -- "$root/.stage.XXXXXXXX")
# Hash the private copy so a concurrent change to the input cannot affect extraction.
cp -- "$archive" "$stage/package"
actual=$(sha256sum -- "$stage/package")
[ "${actual%% *}" = "$digest" ] || die "Archive SHA-256 does not match"
mkdir -- "$stage/tree" "$stage/smoke"
tar -xzf "$stage/package" -C "$stage/tree" --no-same-owner --no-same-permissions
version=$(cd "$stage/smoke" && env PATH= TRIPOL_NO_UPDATE=1 "$stage/tree/tripol-net-run" --tripc --version)
[ "$version" = "TRIPOL 0.33.0" ] || die "The candidate compiler version is incorrect"
printf '%s\n' 'import tripol.math' 'show math.square(7)' > "$stage/smoke/main.tri"
(
    cd "$stage/smoke"
    env PATH= TRIPOL_STDLIB="$stage/tree/stdlib" "$stage/tree/tripc" build main.tri -o smoke
    [ "$(./smoke)" = 49 ] || die "The installed compiler failed its smoke test"
)
destination=$root/0.33.0
for exe in tripc tripol-net-run; do
    target=$bin/$exe
    expected=../lib/tripol/current/$exe
    if [ -e "$target" ] || [ -L "$target" ]; then
        [ -L "$target" ] && [ "$(readlink -- "$target")" = "$expected" ] ||
            die "Choose another prefix. Existing command is not managed by this installer: $target"
    fi
done
if [ -L "$root/current" ]; then
    previous=$(readlink -- "$root/current")
    case "$previous" in ''|*[!0-9.]*) die "Unrecognized installation selector";; esac
elif [ -e "$root/current" ]; then
    die "Existing installation selector is not a symbolic link"
fi
if [ -e "$destination" ] || [ -L "$destination" ]; then
    [ ! -L "$destination" ] && [ -d "$destination" ] &&
        diff -qr -- "$stage/tree" "$destination" >/dev/null ||
        die "Version 0.33.0 differs from the managed package. Choose a fresh prefix."
else
    mv -T -- "$stage/tree" "$destination"
    created=$destination
fi
for exe in tripc tripol-net-run; do
    if [ ! -L "$bin/$exe" ]; then
        ln -s -- "../lib/tripol/current/$exe" "$bin/$exe"
        links="$links $exe"
    fi
done
ln -s -- 0.33.0 "$stage/current"
mv -Tf -- "$stage/current" "$root/current"
installed=true
printf '%s\n' "Installed TRIPOL 0.33.0 at $destination" "Add $bin to PATH if your shell does not already search it."
