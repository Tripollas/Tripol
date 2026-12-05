"""Verify an extracted native development package with explicit paths."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import zipfile

from test_lsp import verify_lsp



def verify_terminal_presentation(compiler, helper, sandbox, env, platform):
    # On Windows a DLL remains mapped (including dependent DLLs) for the
    # lifetime of the Python process. Verify exports in a short-lived child so
    # the extracted package can always be removed after the child exits.
    probe = r"""
import ctypes
import sys
loaded = ctypes.CDLL(sys.argv[1])
stage = loaded.tripol_cli_stage
stage.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.c_int, ctypes.c_int]
stage.restype = ctypes.c_int
stop = loaded.tripol_cli_stop
stop.argtypes = []
stop.restype = ctypes.c_int
assert stop() == 1
assert stage(b"invalid", 0, 4, 1) == 0
"""
    result = subprocess.run(
        [sys.executable, "-c", probe, str(helper)],
        cwd=sandbox, env=env, capture_output=True, timeout=30,
    )
    assert result.returncode == 0, result

    if platform != "linux":
        return {"helper_loaded": True, "interactive": "not exercised on Windows CI"}
    import errno
    import pty
    import select
    import time

    def terminal(arguments):
        master, slave = pty.openpty()
        child = None
        result = bytearray()
        try:
            clean = dict(env, TERM="xterm")
            clean.pop("CI", None)
            clean.pop("NO_COLOR", None)
            child = subprocess.Popen([compiler, *arguments], cwd=sandbox, env=clean,
                                     stdout=slave, stderr=slave)
            os.close(slave)
            slave = -1
            deadline = time.monotonic() + 30
            while True:
                remaining = deadline - time.monotonic()
                assert remaining > 0, "terminal presentation timed out"
                ready, _, _ = select.select([master], [], [], remaining)
                assert ready, "terminal presentation timed out"
                try:
                    chunk = os.read(master, 8192)
                except OSError as error:
                    if error.errno != errno.EIO:
                        raise
                    break
                if not chunk:
                    break
                result.extend(chunk)
            return child.wait(timeout=5), bytes(result).decode("utf-8")
        finally:
            if child is not None and child.poll() is None:
                child.kill()
                child.wait()
            os.close(master)
            if slave != -1:
                os.close(slave)

    source = sandbox / "terminal.tri"
    source.write_text("show 42\n", encoding="utf-8")
    code, display = terminal(["build", source, "-o", sandbox / "terminal-bin"])
    assert code == 0, display
    assert "⠋" in display and "\x1b[90m" in display and "─" in display, display
    assert "✓ Build successful" in display and "Finished in " in display, display
    code, display = terminal(["check", source, "--no-animation"])
    assert code == 0 and "✓ No errors found" in display and "⠋" not in display, display
    code, display = terminal(["check", source, "--no-color"])
    assert code == 0 and "⠋" in display and "\x1b[90m" not in display and "\x1b[92m" not in display, display
    source.write_text("show missing_name\n", encoding="utf-8")
    code, display = terminal(["build", source, "-o", sandbox / "terminal-invalid"])
    assert code == 101 and "error:" in display and "missing_name" in display and "^" in display, display
    assert "\x1b[91m" in display and "✓ Build successful" not in display, display
    fixture = sandbox / "animation.test.tri"
    fixture.write_text("import tripol.time\ntime.sleep(350)\nassert 2+2==4\n", encoding="utf-8")
    code, display = terminal(["test", fixture])
    assert code == 0 and "1 passed, 0 failed" in display, display
    assert sum(symbol in display for symbol in "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏") >= 3, display
    return {"helper_loaded": True, "interactive": "verified on Linux PTY"}


def test_distribution(tree, sandbox):
    manifest = json.loads((tree / "manifest.json").read_bytes())
    for name, entry in manifest["files"].items():
        body = (tree / name).read_bytes()
        assert len(body) == entry["size"] and hashlib.sha256(body).hexdigest() == entry["sha256"], name
    extension = ".exe" if manifest["platform"] == "windows" else ""
    compiler = tree / ("tripc" + extension)
    launcher = tree / ("tripol-net-run" + extension)
    env = dict(os.environ, PATH="", TMPDIR=str(sandbox), TEMP=str(sandbox), TMP=str(sandbox))
    env.pop("TRIPOL_STDLIB", None)

    def run(program, *args):
        result = subprocess.run([program, *args], cwd=sandbox, env=env, capture_output=True, timeout=30)
        assert result.returncode == 0, result
        return result.stdout.decode().replace("\r\n", "\n")

    assert run(compiler, "--version").strip() == "TRIPOL " + manifest["version"]
    assert run(compiler, "libs").count("\ntripol.") == 56
    source = sandbox / "package demo Ω 🚀.tri"
    source.write_text("import tripol.math\nshow math.square(9)\n", encoding="utf-8")
    image = sandbox / ("compiled output Ω 🚀" + extension)
    assert run(compiler, "check", source).strip() == "OK"
    run(compiler, "build", source, "-o", image)
    assert run(image) == "81\n"
    assert run(launcher, image) == "81\n"
    assert run(compiler, "pkg", "list").strip() == "0 local packages"
    candidate = sandbox / "development.tri"
    candidate.write_text('import tripol.regex\npattern=regex.pattern()\npattern.digits(min:3,max:6)\nshow pattern.matches("12345")\n',
                         encoding="utf-8")
    assert run(compiler, "check", candidate).strip() == "OK"
    assert run(launcher, "--tripc", "check", candidate).strip() == "OK"
    assert run(launcher, "--tripc-dev", "check", candidate).strip() == "OK"
    image = sandbox / ("compiled development" + extension)
    run(compiler, "build", candidate, "-o", image)
    assert run(launcher, image) == "true\n"
    lsp = verify_lsp(compiler, sandbox, tree / "stdlib")
    helper = tree / ("tripol-cli.dll" if extension else "libtripol-cli.so")
    terminal = verify_terminal_presentation(compiler, helper, sandbox, env, manifest["platform"])
    return {"platform": manifest["platform"], "files": len(manifest["files"]), "path_empty": True, "lsp": lsp, "terminal": terminal}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path, help="native tree, .tar.gz or .zip")
    args = parser.parse_args()
    package = args.package.resolve()
    with tempfile.TemporaryDirectory(prefix="tripol-distribution-") as temp:
        sandbox = Path(temp)
        if package.is_dir():
            tree = package
        else:
            tree = sandbox / "unpacked development distribution"
            tree.mkdir()
            if package.suffix == ".zip":
                with zipfile.ZipFile(package) as archive:
                    archive.extractall(tree)
            else:
                with tarfile.open(package, "r:gz") as archive:
                    archive.extractall(tree, filter="data")
        print(json.dumps(test_distribution(tree, sandbox)))


if __name__ == "__main__":
    main()
