"""Verify an extracted native development package with explicit paths."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile
import zipfile

from test_lsp import verify_lsp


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
    return {"platform": manifest["platform"], "files": len(manifest["files"]), "path_empty": True, "lsp": lsp}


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
