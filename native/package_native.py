#!/usr/bin/env python3
"""Assemble an unsigned native distribution from native CI outputs."""

import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tarfile
import zipfile


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "compiler"))
from development_stdlib import stage


def assemble(compiler, launcher, target, version, destination, public_key=None):
    extension = ".exe" if target == "windows" else ""
    destination.mkdir()
    library = destination / "stdlib"
    stage(library, published_only_layout=True)
    # Keep the old opt-in launcher path as a compatibility alias.
    shutil.copytree(library, destination / "stdlib-development")
    shutil.copy2(compiler, destination / ("tripc" + extension))
    for asset in sorted(launcher.iterdir()):
        if asset.is_file() and (asset.name in ("tripol-net-run" + extension, "libtripol-cli.so") or
                                asset.suffix.lower() in (".dll", ".txt", ".md") or asset.name == "LICENSE"):
            shutil.copy2(asset, destination / asset.name)
    for license_path in sorted((launcher / "licenses").rglob("*")):
        if license_path.is_file():
            relative = license_path.relative_to(launcher / "licenses")
            safe = "".join(c if c.isascii() and (c.isalnum() or c in "-._") else "-"
                           for c in "-".join(relative.parts))
            fingerprint = hashlib.sha256(relative.as_posix().encode()).hexdigest()[:12]
            shutil.copy2(license_path, destination / f"license-{fingerprint}-{safe[:60]}.txt")
    for source in ("LICENSE", "THIRD_PARTY_NOTICES.md", "docs/genesis.md", "docs/update.md",
                   "docs/lsp.md", "native/transport/nlohmann-json-LICENSE.txt", "compiler/wasm-host.js", "compiler/wasm-worker.js", "compiler/wasm-worker-host.js"):
        filename = ROOT / source
        shutil.copy2(filename, destination / filename.name)
    required = [destination / ("tripc" + extension), destination / ("tripol-net-run" + extension),
                destination / ("tripol-cli.dll" if target == "windows" else "libtripol-cli.so")]
    missing = [file.name for file in required if not file.is_file()]
    if missing:
        raise ValueError("The distribution is missing " + ", ".join(missing))
    if target == "windows" and not any((destination / f"libcrypto-{abi}-x64.dll").is_file() for abi in (3, 4)):
        raise ValueError("The distribution is missing the OpenSSL libcrypto DLL for the updater")
    if len(list(library.glob("*.tri"))) != 56:
        raise ValueError("The distribution must contain all standard libraries")
    if public_key is not None:
        pem = public_key.read_bytes()
        lines = pem.splitlines()
        if len(lines) != 3 or lines[0] != b"-----BEGIN PUBLIC KEY-----" or lines[2] != b"-----END PUBLIC KEY-----":
            raise ValueError("Expected one PEM-encoded Ed25519 public key")
        der = base64.b64decode(lines[1], validate=True)
        if len(der) != 44 or not der.startswith(bytes.fromhex("302a300506032b6570032100")):
            raise ValueError("Expected an Ed25519 public key")
        (destination / "tripol-update.pub").write_bytes(pem)
    entries = {}
    for file in sorted(destination.rglob("*")):
        if file.is_file():
            data = file.read_bytes()
            entries[file.relative_to(destination).as_posix()] = {
                "size": len(data), "sha256": hashlib.sha256(data).hexdigest(),
            }
    payload = {"format": 1, "version": version, "platform": target, "arch": "x86_64", "files": entries}
    (destination / "manifest.json").write_text(
        json.dumps(payload, sort_keys=True, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return payload


def archive_package(tree, target, output):
    files = sorted(file for file in tree.rglob("*") if file.is_file())
    if target == "windows":
        with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for file in files:
                info = zipfile.ZipInfo(file.relative_to(tree).as_posix())
                info.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(info, file.read_bytes(), compresslevel=9)
    else:
        with output.open("wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as stream:
            with tarfile.open(fileobj=stream, mode="w") as archive:
                for file in files:
                    info = archive.gettarinfo(file, arcname=file.relative_to(tree).as_posix())
                    info.uid = info.gid = 0
                    info.uname = info.gname = ""
                    info.mtime = 0
                    info.mode = 0o755 if file.name in ("tripc", "tripol-net-run") else 0o644
                    with file.open("rb") as data:
                        archive.addfile(info, data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=Path)
    parser.add_argument("transport", type=Path)
    parser.add_argument("tree", type=Path)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--target", choices=("linux", "windows"), required=True)
    parser.add_argument("--version", default="0.33.0")
    parser.add_argument("--public-key", type=Path, help="trusted Ed25519 public key for the distribution")
    args = parser.parse_args()
    report = assemble(args.compiler, args.transport, args.target, args.version, args.tree, args.public_key)
    archive_package(args.tree, args.target, args.archive)
    print(json.dumps({"target": args.target, "files": len(report["files"]), "archive_bytes": args.archive.stat().st_size,
                      "archive_sha256": hashlib.sha256(args.archive.read_bytes()).hexdigest()}))


if __name__ == "__main__":
    main()
