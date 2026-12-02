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
    parser.add_argument("--reference", type=Path, help="optional baseline using the self.tri protocol")
    parser.add_argument("--reference-source", type=Path, help="self.tri from the revision of --reference")
    parser.add_argument("--reference-library", type=Path, help="standard library from the revision of --reference")
    parser.add_argument("--native-cli", type=Path, help="standalone tripc with the compact profile")
    parser.add_argument("--stage2", type=Path, help="compiler produced by Stage 1")
    parser.add_argument("--samples", type=int, default=7)
    options = parser.parse_args()
    if options.samples < 1:
        parser.error("--samples must be positive")
    if (options.reference_source or options.reference_library) and not options.reference:
        parser.error("--reference-source and --reference-library require --reference")
    tripc = options.tripc.resolve()
    reference_source = options.reference_source.resolve() if options.reference_source else None
    reference_library = options.reference_library.resolve() if options.reference_library else None
    native_cli = options.native_cli.resolve() if options.native_cli else None
    stage1 = options.stage1.resolve()
    legacy = options.legacy.resolve() if options.legacy else None
    reference = options.reference.resolve() if options.reference else None
    stage2 = options.stage2.resolve() if options.stage2 else None
    target = platform.system().lower()
    extension = ".exe" if target == "windows" else ""
    report = {"platform": platform.platform(), "samples": options.samples, "cases": {}}
    with tempfile.TemporaryDirectory(prefix="tripol-self-bench-") as folder:
        directory = Path(folder).resolve()
        library = Path(__file__).resolve().parent.parent / "stdlib"
        projects = [("small", 24), ("medium", 250), ("large", 1500)]
        compilers = {"stage1": stage1}
        if reference:
            compilers["reference"] = reference
        if stage2:
            compilers["stage2"] = stage2
            projects.append(("bootstrap", 0))
        for name, count in projects:
            if count:
                source = directory / (name + ".tri")
                workload(source, count)
            else:
                source = Path(__file__).resolve().with_name("self.tri")
            results = {"tripc": []}
            results.update({label: [] for label in compilers if count or label != "reference" or reference_source})
            if native_cli:
                results["native_cli_compact"] = []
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
                    elif compiler == "native_cli_compact":
                        elapsed, peak = measure([native_cli, "build", source, "--target", target,
                                                "--profile", "compact", "--stdlib", library, "-o", output])
                    elif compiler in compilers:
                        selected = reference_source if not count and compiler == "reference" else source
                        stdlib = reference_library if compiler == "reference" and reference_library else library
                        elapsed, peak = measure([compilers[compiler]], f"{target}\n{selected}\n{output}\n{stdlib}\n")
                    else:
                        elapsed, peak = measure([legacy], f"{source}\n{output}\n")
                    if target == "linux":
                        output.chmod(0o755)
                    if count:
                        actual = subprocess.check_output([output], text=True, timeout=10).strip()
                        expected = str(count * (count - 1))
                    else:
                        fixture = directory / "test.tri"
                        fixture.write_text("show 42\n", encoding="utf-8")
                        executable = directory / ("test" + extension)
                        subprocess.run([output], input=f"{target}\n{fixture}\n{executable}\n",
                                       text=True, check=True, capture_output=True, timeout=10)
                        if target == "linux":
                            executable.chmod(0o755)
                        actual = subprocess.check_output([executable], text=True, timeout=10).strip()
                        expected = "42"
                        executable.unlink()
                    if actual != expected:
                        raise SystemExit(f"{compiler} produced incorrect output: {actual}")
                    results[compiler].append((elapsed, peak, output.stat().st_size))
                    output.unlink()
            report["cases"][name] = ({"source_bytes": source.stat().st_size, "functions": count}
                                     if count else {"source": "compiler/self.tri and imports"})
            if not count and reference_source:
                report["cases"][name]["reference_source"] = "compiler/self.tri from the reference revision"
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
