"""Compile and execute a project larger than the original source/image limits."""

import argparse
import json
from pathlib import Path
import platform
import tempfile

from bootstrap import run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=Path)
    args = parser.parse_args()
    compiler = args.compiler.resolve()
    with tempfile.TemporaryDirectory(prefix="tripol-scale-") as work:
        root = Path(work).resolve()
        modules = 8
        functions = 24000
        per_module = functions // modules
        for part in range(modules):
            start = part * per_module
            with (root / f"part{part}.tri").open("w", encoding="utf-8", newline="\n") as source:
                for i in range(start, start + per_module):
                    source.write(f"func calc_{i}(x:int)->int {{ offset={i}; return x*2+offset }}\n")
                    source.write("// Source padding exercises multiple input blocks.\n")
        source = root / "main.tri"
        with source.open("w", encoding="utf-8", newline="\n") as file:
            # Test one source file over the old 1 MiB reader limit as well.
            for _ in range(20000):
                file.write("// " + "input block boundary " * 4 + "\n")
            for part in range(modules):
                file.write(f'import "part{part}.tri"\n')
            file.write("show calc_0(5)+calc_12000(5)+calc_23999(5)\n")
        size = sum(file.stat().st_size for file in root.glob("*.tri"))
        assert source.stat().st_size > (1 << 20) and size > (4 << 20)
        target = platform.system().lower()
        image = root / ("scale.exe" if target == "windows" else "scale")
        run([compiler, "build", source, "--profile", "debug", "-o", image],
            cwd=root, isolated=True)
        assert image.stat().st_size > (1 << 20)
        assert run([image], cwd=root, isolated=True).strip() == "36029"
        print(json.dumps({"target": target, "functions": functions, "source_bytes": size,
                          "image_bytes": image.stat().st_size, "output": 36029}))


if __name__ == "__main__":
    main()
