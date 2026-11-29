#!/usr/bin/env python3
"""Build native self and, when requested, require a three-generation bootstrap."""

import argparse
import hashlib
from pathlib import Path
import platform
import subprocess
import tempfile


def run(argv, data=None):
    try:
        return subprocess.run(
            argv, input=data, text=True, check=True, encoding="utf-8",
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120,
        ).stdout
    except subprocess.CalledProcessError as exc:
        raise SystemExit(exc.stdout.rstrip() or str(exc)) from exc


def native_build(compiler, source, output, target):
    run([compiler], f"{target}\n{source}\n{output}\n")
    if target == "linux":
        output.chmod(0o755)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def smoke(compiler, directory, extension, target, expected, stage):
    source = directory / "smoke.tri"
    image = directory / (stage + "-smoke" + extension)
    native_build(compiler, source, image, target)
    result = run([image])
    if result != expected:
        raise SystemExit(f"{stage} changed the test output: {result!r}")
    print(f"{stage} emitted a working executable", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tripc", type=Path, help="path to the Stage 0 executable")
    parser.add_argument("--require-self-hosting", action="store_true")
    options = parser.parse_args()
    target = platform.system().lower()
    if target not in {"linux", "windows"} or platform.machine().lower() not in {"x86_64", "amd64"}:
        parser.error("requires a Linux or Windows x86-64 host")
    stage0 = options.tripc.resolve()
    extension = ".exe" if target == "windows" else ""
    source = Path(__file__).resolve().with_name("self.tri")
    with tempfile.TemporaryDirectory(prefix="tripol-bootstrap-") as work:
        directory = Path(work).resolve()
        stage1 = directory / ("stage1" + extension)
        stage2 = directory / ("stage2" + extension)
        stage3 = directory / ("stage3" + extension)
        print("Stage 0", run([stage0, "--version"]).strip(), flush=True)
        run([stage0, "build", source, "--target", target, "--profile", "fast", "-o", stage1])
        print("Stage 1", sha256(stage1), flush=True)

        smoke_source = directory / "smoke.tri"
        smoke_source.write_text(
            'func twice(x:int) {x*2}\nshow twice(21), true, "tripc", 0.25\n',
            encoding="utf-8",
        )
        expected = run([stage0, "run", smoke_source, "--profile", "fast"])
        smoke(stage1, directory, extension, target, expected, "Stage 1")
        if not options.require_self_hosting:
            return

        # Both commands below compile the exact checked-in compiler entry point.
        # No transpiler, fallback, generated stand-in or Stage 0 subprocess.
        print("Stage 2 compiling the source of self", flush=True)
        native_build(stage1, source, stage2, target)
        smoke(stage2, directory, extension, target, expected, "Stage 2")
        print("Stage 3 compiling the source of self", flush=True)
        native_build(stage2, source, stage3, target)
        smoke(stage3, directory, extension, target, expected, "Stage 3")
        left, right = sha256(stage2), sha256(stage3)
        print(f"Stage 2 SHA-256 {left}\nStage 3 SHA-256 {right}", flush=True)
        if left != right:
            raise SystemExit("Stage 2 and Stage 3 are not byte-for-byte identical")


if __name__ == "__main__":
    main()
