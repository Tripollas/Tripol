#!/usr/bin/env python3
"""Measure matched SYNTAX R4 workloads before and after an optimization."""

import argparse
import json
import os
from pathlib import Path
import platform
from statistics import median
import subprocess
import tempfile

from benchmark import measure, workload


SETUP = """let source:list[int]=list()
for i in range(5000) {source.add(i)}
checksum=0
repeat 200 {
"""
PIPELINE = "    result=source.filter(n => n%2==0).map(n => n*2)\n"
EXPLICIT = """    filtered=list(len(source))
    for n in source {if even(n) {filtered.add(n)}}
    result=list(len(filtered))
    for n in filtered {result.add(double(n))}
"""
ONE_PASS = """    result=list(len(source))
    for n in source {if n%2==0 {result.add(n*2)}}
"""
FINISH = """    checksum+=result[result.size()-1]
}
show checksum
"""
DEFINITIONS = """func even(n:int)->bool => n%2==0
func double(n:int)->int => n*2
"""
EXPECTED = "1999200"


def rotated(items, index):
    shift = index % len(items)
    return items[shift:] + items[:shift]


def summarize(rows):
    elapsed, rss = zip(*rows)
    return {
        "median_ms": round(median(elapsed), 3),
        "median_peak_rss_kib": None if rss[0] is None else median(rss),
    }


def cpu_description():
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.is_file():
        for line in cpuinfo.read_text().splitlines():
            key, _, value = line.partition(":")
            if key.strip() == "model name":
                return value.strip()
    return platform.processor()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    library = Path(__file__).resolve().parents[1] / "stdlib"
    parser.add_argument("--baseline-stdlib", type=Path, default=library)
    parser.add_argument("--candidate-stdlib", type=Path, default=library)
    parser.add_argument("--samples", type=int, default=21)
    parser.add_argument("--gnu-time", type=Path, help="measure Linux peak RSS in separate runs with GNU time")
    options = parser.parse_args()
    if options.samples < 3:
        parser.error("--samples must be at least 3")
    compilers = {
        "baseline": (options.baseline.resolve(), options.baseline_stdlib.resolve()),
        "candidate": (options.candidate.resolve(), options.candidate_stdlib.resolve()),
    }
    extension = ".exe" if os.name == "nt" else ""
    cases = {"filter_map": PIPELINE, "explicit_two_pass": EXPLICIT, "explicit_one_pass": ONE_PASS}
    report = {
        "platform": platform.platform(), "cpu": cpu_description(), "profile": "fast",
        "samples": options.samples, "items": 5000, "iterations": 200, "checksum": EXPECTED,
        "compiler_bytes": {name: bin_path.stat().st_size for name, (bin_path, _) in compilers.items()},
        "compilation": {}, "execution": {},
    }

    def command(variant, source, target):
        executable, stdlib = compilers[variant]
        return [executable, "build", source, "--profile", "fast", "--stdlib", stdlib, "-o", target]

    def output(executable):
        return subprocess.check_output([executable], text=True, timeout=30).splitlines()

    with tempfile.TemporaryDirectory(prefix="tripol-r4-benchmark-") as folder:
        directory = Path(folder)
        source = directory / "source.tri"
        rss_file = directory / "rss.txt"

        def sample_command(argv, target=None):
            elapsed, _ = measure(argv)
            rss = None
            if options.gnu_time:
                # A separate process gives GNU time a small child before exec.
                # wait4 from Python can report its own inherited RSS as a floor.
                if target is not None:
                    target.unlink()
                subprocess.run([options.gnu_time.resolve(), "-f", "%M", "-o", rss_file, *argv],
                               stdout=subprocess.DEVNULL, check=True, timeout=30)
                rss = int(rss_file.read_text().strip())
            return elapsed, rss

        for case, body in cases.items():
            code = DEFINITIONS + SETUP + body + FINISH
            source.write_text(code, encoding="utf-8")
            builds = {name: directory / (name + extension) for name in compilers}
            for name, target in builds.items():
                measure(command(name, source, target))
                assert output(target) == [EXPECTED]
            runs = {name: [] for name in compilers}
            for sample in range(options.samples):
                for name in rotated(list(compilers), sample):
                    runs[name].append(sample_command([builds[name]]))
            report["execution"][case] = {}
            for name, target in builds.items():
                size = target.stat().st_size
                target.unlink()
                source.write_text("start=arena_used()\n" + code + "show arena_used()-start\n", encoding="utf-8")
                measure(command(name, source, target))
                checksum, arena = output(target)
                assert checksum == EXPECTED
                report["execution"][case][name] = {
                    **summarize(runs[name]), "executable_bytes": size, "arena_bytes": int(arena),
                }
                target.unlink()

        for case in ("filter_map", "250_composed_chains", "2500_functions"):
            if case == "filter_map":
                source.write_text(SETUP + PIPELINE + FINISH, encoding="utf-8")
            elif case == "250_composed_chains":
                chains = ["values=list([1,2,3,4,5,6])\n"]
                chains.extend(f"answer{i}=values.filter(n => n%2==0).map(n => n*2+{i})\n" for i in range(250))
                chains.append("show answer249[2]\n")
                source.write_text("".join(chains), encoding="utf-8")
            else:
                workload(source, 2500)
            rows = {name: [] for name in compilers}
            targets = {name: directory / (name + extension) for name in compilers}
            for sample in range(options.samples):
                for name in rotated(list(compilers), sample):
                    targets[name].unlink(missing_ok=True)
                    target = targets[name]
                    rows[name].append(sample_command(command(name, source, target), target))
            report["compilation"][case] = {
                name: {**summarize(rows[name]), "executable_bytes": targets[name].stat().st_size}
                for name in compilers
            }
            if case == "250_composed_chains":
                for target in targets.values():
                    assert output(target) == ["261"]
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
