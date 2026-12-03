#!/usr/bin/env bash
# Copy the UCRT64 DLL dependency closure next to a portable launcher.
set -euo pipefail
executable=$1
shift
directory=$(dirname -- "$executable")
declare -A seen contains_package
queue=("$executable")
for extra in "$@"; do
    dll=$(basename -- "$extra")
    cp -- "$extra" "$directory/"
    seen["$dll"]=1
    queue+=("$directory/$dll")
    package=$(pacman -Qoq "$extra")
    contains_package["$package"]=1
done
for ((index=0; index<${#queue[@]}; index++)); do
    while IFS= read -r dll; do
        dll=${dll,,}
        [[ -n "$dll" && -f /ucrt64/bin/"$dll" && -z "${seen[$dll]:-}" ]] || continue
        seen[$dll]=1
        cp -- /ucrt64/bin/"$dll" "$directory/"
        queue+=("$directory/$dll")
        package=$(pacman -Qoq /ucrt64/bin/"$dll")
        contains_package["$package"]=1
    done < <(objdump -p "${queue[index]}" | sed -n 's/.*DLL Name: //p')
done
for package in "${!contains_package[@]}"; do
    pacman -Q "$package"
    while IFS= read -r license; do
        [[ -f "$license" ]] || continue
        install -D -m 644 "$license" "$directory/licenses/${license#/ucrt64/share/licenses/}"
    done < <(pacman -Qlq "$package" | sed -n '/^\/ucrt64\/share\/licenses\//p')
done | sort > "$directory/DEPENDENCIES.txt"
