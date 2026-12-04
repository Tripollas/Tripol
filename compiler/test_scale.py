"""Compile and execute a project larger than the original source/image limits."""

import argparse
import json
from pathlib import Path
import platform
import tempfile
import time

from bootstrap import run


def generate_project(root):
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
    return source, functions, size


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=Path)
    parser.add_argument("--rss-tool", type=Path, help="optional GNU time executable to sample compiler RSS")
    args = parser.parse_args()
    compiler = args.compiler.resolve()
    with tempfile.TemporaryDirectory(prefix="tripol-scale-") as work:
        root = Path(work).resolve()
        source, functions, size = generate_project(root)
        target = platform.system().lower()
        image = root / ("scale.exe" if target == "windows" else "scale")
        build = [compiler, "build", source, "--profile", "debug", "-o", image]
        rss = root / "peak-rss.txt"
        if args.rss_tool:
            build = [args.rss_tool.resolve(), "-f", "%M", "-o", rss, *build]
        started = time.perf_counter_ns()
        run(build, cwd=root, isolated=True)
        compile_ms = (time.perf_counter_ns() - started) / 1_000_000
        assert image.stat().st_size > (1 << 20)
        assert run([image], cwd=root, isolated=True).strip() == "36029"
        print(json.dumps({"target": target, "functions": functions, "source_bytes": size,
                          "image_bytes": image.stat().st_size, "output": 36029,
                          "compile_wall_ms": round(compile_ms, 3),
                          "compiler_peak_rss_kib": int(rss.read_text()) if args.rss_tool else None}))


if __name__ == "__main__":
    main()
