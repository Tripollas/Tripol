#!/usr/bin/env python3
"""Sign the exact update manifest produced by package_native.py."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile


REPO = Path(__file__).resolve().parents[1]


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate manifest member {key}")
        result[key] = value
    return result


def sign_bundle(bundle, key, openssl, require_trust_anchor=False):
    bundle = bundle.resolve(strict=True)
    key = key.resolve(strict=True)
    if key.is_relative_to(REPO):
        raise ValueError("Keep the private signing key outside the repository")
    manifest = bundle / "manifest.json"
    if manifest.is_symlink() or not manifest.is_file():
        raise ValueError("Expected a regular manifest.json")
    raw = manifest.read_bytes()
    data = json.loads(raw, object_pairs_hook=unique_object)
    files = data.get("files", {})
    if (len(raw) > 65535 or data.get("format") != 1 or data.get("arch") != "x86_64" or
            data.get("platform") not in ("linux", "windows") or not
            re.fullmatch(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)", data.get("version", "")) or
            not 1 <= len(files) <= 160):
        raise ValueError("Invalid update manifest")
    suffix = ".exe" if data["platform"] == "windows" else ""
    if not {"tripc" + suffix, "tripol-net-run" + suffix}.issubset(files):
        raise ValueError("Expected the compiler and native launcher")
    total = 0
    seen = set()
    for name, entry in files.items():
        if (len(name) > 96 or name.lower() in seen or not
                re.fullmatch(r"(?:stdlib/)?[a-zA-Z0-9_-][a-zA-Z0-9_.-]*", name)):
            raise ValueError(f"Unsafe or duplicate update path {name}")
        seen.add(name.lower())
        file = bundle / name
        if file.is_symlink() or not file.is_file() or file.resolve() != file:
            raise ValueError(f"Expected a regular update asset {name}")
        size = file.stat().st_size
        total += size
        if not 1 <= size <= 16777216 or size != entry.get("size") or total > 67108864:
            raise ValueError(f"Invalid asset size {name}")
        with file.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != entry.get("sha256"):
                raise ValueError(f"SHA-256 does not match {name}")

    def command(*options):
        return subprocess.run([openssl, *options], check=True, capture_output=True, timeout=20).stdout

    with tempfile.TemporaryDirectory(prefix="tripol-sign-update-") as work:
        temporary = Path(work)
        public = temporary / "public.pem"
        signing_input = temporary / "manifest.json"
        signature = temporary / "signature.bin"
        signing_input.write_bytes(raw)
        command("pkey", "-in", key, "-pubout", "-out", public)
        if b"ED25519" not in command("pkey", "-pubin", "-in", public, "-text_pub", "-noout"):
            raise ValueError("The signing key must be Ed25519")
        if require_trust_anchor:
            trust = bundle / "tripol-update.pub"
            if "tripol-update.pub" not in files:
                raise ValueError("The production manifest must include tripol-update.pub")
            expected = command("pkey", "-pubin", "-in", trust, "-outform", "DER")
            actual = command("pkey", "-pubin", "-in", public, "-outform", "DER")
            if expected != actual:
                raise ValueError("The signing key does not match the packaged trust anchor")
        command("pkeyutl", "-sign", "-rawin", "-inkey", key, "-in", signing_input, "-out", signature)
        command("pkeyutl", "-verify", "-rawin", "-pubin", "-inkey", public,
                "-in", signing_input, "-sigfile", signature)
        encoded = signature.read_bytes().hex().encode() + b"\n"
    if len(encoded) != 129 or manifest.read_bytes() != raw:
        raise ValueError("The manifest changed during signing")
    with tempfile.NamedTemporaryFile(dir=bundle, prefix=".signature-", delete=False) as stream:
        stream.write(encoded)
        written = Path(stream.name)
    try:
        os.replace(written, bundle / "manifest.sig")
    finally:
        written.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("key", type=Path)
    parser.add_argument("--openssl", default="openssl")
    parser.add_argument("--require-trust-anchor", action="store_true",
                        help="require the packaged Ed25519 trust anchor to match the signing key")
    args = parser.parse_args()
    try:
        sign_bundle(args.bundle, args.key, args.openssl, args.require_trust_anchor)
    except (ValueError, OSError, subprocess.SubprocessError) as problem:
        parser.exit(1, f"Unable to sign update: {problem}\n")
    print("Signed manifest.json with Ed25519")


if __name__ == "__main__":
    main()
