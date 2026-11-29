#!/usr/bin/env python3
"""Compare native self builds with tripc and an optional legacy self stage."""

import argparse
import json
import os
from pathlib import Path
import platform
from statistics import median
import subprocess
import tempfile
import time


def measure(argv, data=""):
    argv = [os.fspath(arg) for arg in argv]
    start = time.perf_counter_ns()
    peak = None
    if platform.system() == "Linux":
        with tempfile.TemporaryFile() as stdin, tempfile.TemporaryFile() as out:
            stdin.write(data.encode("utf-8"))
            stdin.seek(0)
            actions = [(os.POSIX_SPAWN_DUP2, file.fileno(), fd)
                       for fd, file in enumerate((stdin, out, out))]
            pid = os.posix_spawn(argv[0], argv, os.environ, file_actions=actions)
            _, status, usage = os.wait4(pid, 0)
            code = os.waitstatus_to_exitcode(status)
            peak = usage.ru_maxrss
            if code:
                out.seek(0)
                raise RuntimeError(out.read().decode("utf-8", errors="replace"))
    else:
        subprocess.run(argv, input=data, text=True, check=True, capture_output=True, timeout=120)
    return ((time.perf_counter_ns() - start) / 1_000_000, peak)


def workload(path, count):
    definitions = [f"func calc_{i}(n:int)->int {{return n+{i}}}\n" for i in range(count)]
    calls = ["total=0\n", *(f"total+=calc_{i}({i})\n" for i in range(count)), "show total\n"]
    path.write_text("".join(definitions + calls), encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tripc", type=Path)
    parser.add_argument("stage1", type=Path)
    parser.add_argument("--legacy", type=Path, help="optional baseline compiler/direct.tri executable")
    parser.add_argument("--samples", type=int, default=7)
    options = parser.parse_args()
    if options.samples < 1:
        parser.error("--samples must be positive")
    tripc = options.tripc.resolve()
    stage1 = options.stage1.resolve()
    legacy = options.legacy.resolve() if options.legacy else None
    target = platform.system().lower()
    extension = ".exe" if target == "windows" else ""
    report = {"platform": platform.platform(), "samples": options.samples, "cases": {}}
    with tempfile.TemporaryDirectory(prefix="tripol-self-bench-") as folder:
        directory = Path(folder).resolve()
        for name, count in (("small", 24), ("large", 1500)):
            source = directory / (name + ".tri")
            workload(source, count)
            results = {"tripc": [], "self": []}
            if legacy is not None and name == "small":
                results["legacy"] = []
            for sample in range(options.samples):
                names = list(results)
                shift = sample % len(names)
                for compiler in names[shift:] + names[:shift]:
                    output = directory / (compiler + extension)
                    if compiler == "tripc":
                        elapsed, peak = measure([tripc, "build", source, "--target", target,
                                                "--profile", "fast", "-o", output])
                    elif compiler == "self":
                        elapsed, peak = measure([stage1], f"{target}\n{source}\n{output}\n")
                    else:
                        elapsed, peak = measure([legacy], f"{source}\n{output}\n")
                    if target == "linux":
                        output.chmod(0o755)
                    actual = subprocess.check_output([output], text=True, timeout=10).strip()
                    if actual != str(count * (count - 1)):
                        raise SystemExit(f"{compiler} produced incorrect output: {actual}")
                    results[compiler].append((elapsed, peak, output.stat().st_size))
                    output.unlink()
            report["cases"][name] = {"source_bytes": source.stat().st_size, "functions": count}
            summary = report["cases"][name]["compilers"] = {}
            for compiler, rows in results.items():
                times, peaks, sizes = zip(*rows)
                summary[compiler] = {
                    "median_ms": round(median(times), 3),
                    "median_peak_rss_kib": median(peaks) if all(x is not None for x in peaks) else None,
                    "image_bytes": median(sizes),
                }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
