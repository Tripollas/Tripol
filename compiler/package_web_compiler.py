"""Build the browser compiler and bundle the matching standard libraries."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil

from bootstrap import run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("revision")
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", args.revision):
        parser.error("expected a full Git commit SHA")
    source_dir = Path(__file__).resolve().parent
    stdlib = source_dir.parent / "stdlib"
    destination = args.destination.resolve()
    destination.mkdir(parents=True)
    driver = destination / "tripol-compiler.wasm"
    run([args.compiler.resolve(), "build", source_dir / "web_driver.tri", "--stdlib", stdlib,
         "--target", "wasm", "-o", driver], cwd=destination, isolated=True)
    libraries = {file.name: file.read_text(encoding="utf-8") for file in sorted(stdlib.glob("*.tri"))}
    if len(libraries) != 56:
        raise SystemExit(f"Expected 56 standard libraries, found {len(libraries)}")
    (destination / "libraries.json").write_bytes((json.dumps(libraries, ensure_ascii=False) + "\n").encode())
    for name in ("wasm-host.js", "wasm-worker.js", "wasm-worker-host.js"):
        shutil.copyfile(source_dir / name, destination / name)
    files = {file.name: hashlib.sha256(file.read_bytes()).hexdigest() for file in sorted(destination.iterdir())}
    (destination / "manifest.json").write_text(json.dumps({"abi": 1, "engine": "tripol-development",
                                                           "commit": args.revision, "library_count": len(libraries),
                                                           "features": {"syntaxR4": True}, "files": files}) + "\n",
                                                encoding="ascii", newline="\n")


if __name__ == "__main__":
    main()
