#!/usr/bin/env python3
"""Compare native string scans and task arena use on the same host."""

import argparse
import json
import os
from pathlib import Path
import platform
from statistics import median
import subprocess
import tempfile
from time import perf_counter_ns


ROOT = Path(__file__).resolve().parents[1]
STRING_LOOP = '''import tripol.time
source="{}"
length=len(source)
total=0
start=time.now_ns()
repeat {} {{
    for i in range(length) {{total+=byte_at(source,i)}}
}}
elapsed=time.now_ns()-start
assert total=={}
show elapsed
'''
TASK_LOOP = '''import tripol.memory
import tripol.time
assert task_limit(4)
count={}
start=time.now_ns()
initial=memory.used()
total=0
for i in range(count) {{
    first=async {{i+1}}
    second=async {{value=await first;value+1}}
    total+=await second
}}
assert total==count*(count-1)/2+2*count and not task_step()
show time.now_ns()-start,initial,memory.used(),memory.committed()
'''

EXCLUSIVE_LOOP = '''import tripol.memory
import tripol.time
func make(n:int)->task[int] {return async {n+1}}
func forward(n:int)->task[int] {return make(n)}
assert (await forward(0))==1
start=time.now_ns()
initial=memory.used()
total=0
for i in range(1000000) {total+=await forward(i)}
assert total==500000500000 and not task_step()
show time.now_ns()-start,initial,memory.used(),memory.committed()
'''


def measure(binary, directory, time_tool):
    memory = directory / (binary.name + ".rss")
    command = [binary]
    if time_tool:
        command = [time_tool, "-f", "%M", "-o", memory, *command]
    started = perf_counter_ns()
    result = subprocess.run(command, cwd=directory, env=dict(os.environ, PATH=""),
                            check=True, capture_output=True, text=True, timeout=120)
    elapsed = perf_counter_ns() - started
    values = list(map(int, result.stdout.split()))
    metrics = {"internal_ms": values[0] / 1e6, "wall_ms": elapsed / 1e6}
    if len(values) == 4:
        _, initial, used, committed = values
        metrics.update(arena_initial_bytes=initial, arena_used_bytes=used,
                       arena_retained_bytes=used-initial, arena_committed_bytes=committed)
    if time_tool:
        metrics["peak_rss_kib"] = int(memory.read_text())
    return metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--baseline-library", type=Path, default=ROOT / "stdlib")
    parser.add_argument("--samples", type=int, default=5)
    parser.add_argument("--rss-tool", type=Path, help="optional GNU time executable")
    args = parser.parse_args()
    if args.samples < 1:
        parser.error("--samples must be positive")
    compilers = {"baseline": (args.baseline.resolve(), args.baseline_library.resolve()),
                 "candidate": (args.candidate.resolve(), ROOT / "stdlib")}
    cases = {f"scan_{length}": STRING_LOOP.format("A"*length, 131072//length, 65*131072)
             for length in (64, 1024, 8192)}
    cases.update({f"tasks_{count}": TASK_LOOP.format(count//2) for count in (40000, 100000, 1000000)})
    cases["exclusive_tasks_1000000"] = EXCLUSIVE_LOOP
    report = {"platform": platform.platform(), "samples_per_case": args.samples, "cases": {}}
    suffix = ".exe" if os.name == "nt" else ""
    with tempfile.TemporaryDirectory(prefix="tripol-memory-benchmark-") as temporary:
        directory = Path(temporary)
        for name, program in cases.items():
            source = directory / f"{name}.tri"
            source.write_text(program, encoding="utf-8")
            binaries = {}
            for label, (compiler, library) in compilers.items():
                binary = directory / (name + "-" + label + suffix)
                subprocess.run([compiler, "build", source, "--profile", "fast", "--stdlib", library,
                                "-o", binary], cwd=directory, env=dict(os.environ, PATH=""),
                               check=True, capture_output=True, timeout=120)
                binaries[label] = binary
                measure(binary, directory, args.rss_tool)
            samples = {key: [] for key in binaries}
            for index in range(args.samples):
                order = list(binaries) if index % 2 == 0 else list(reversed(binaries))
                for key in order:
                    samples[key].append(measure(binaries[key], directory, args.rss_tool))
            report["cases"][name] = {
                key: {"image_bytes": binaries[key].stat().st_size,
                      "median": {field: median(scale[field] for scale in values) for field in values[0]},
                      "samples": values}
                for key, values in samples.items()}
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
