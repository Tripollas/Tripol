"""Measure standalone native compilers on the same 24,000-function project."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "compiler"))
from test_scale import generate_project

FIELDS = ("wall_ms", "user_ms", "system_ms", "peak_rss_kib")
STAGES = ("load_ns", "validation_ns", "code_and_link_ns")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def measure(compiler, command, source, profile, directory, timer, env):
    output = directory / "project"
    output.unlink(missing_ok=True)
    report = directory / "time"
    args = [timer, "-f", "%U %S %M", "-o", report, compiler, command, source]
    if command == "build":
        args += ["--profile", profile, "-o", output]
    if command == "compile-report":
        args += ["--profile", "debug", "--json"]
    start = time.perf_counter_ns()
    process = subprocess.run(args, cwd=directory, env=env, check=True, capture_output=True, timeout=30)
    elapsed = (time.perf_counter_ns() - start) / 1e6
    user, system, rss = report.read_text().split()
    sample = dict(zip(FIELDS, (round(elapsed, 3), float(user) * 1000, float(system) * 1000, int(rss))))
    if command == "compile-report":
        stages = json.loads(process.stdout)
        sample.update({stage: stages[stage] for stage in STAGES})
    if command == "build":
        assert subprocess.check_output([output], cwd=directory, env=env).strip() == b"36029"
        sample.update(image_bytes=output.stat().st_size, image_sha256=digest(output))
    return sample


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--runs", type=int, default=9)
    parser.add_argument("--time", type=Path, default=Path("/usr/bin/time"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    paths = [args.before.resolve(), args.after.resolve()]
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0, {cpu})
    model = next(line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines()
                 if line.startswith("model name"))
    env = dict(os.environ, PATH="", TRIPOL_NO_UPDATE="1")
    with tempfile.TemporaryDirectory(prefix="tripol-compiler-bench-") as folder:
        directory = Path(folder)
        source, count, size = generate_project(directory)
        revisions = [{"compiler_sha256": digest(path), "compiler_bytes": path.stat().st_size, "cases": {}}
                     for path in paths]
        for command, profile in (("check", ""), ("compile-report", ""), *(("build", profile) for profile in ("debug", "compact", "balanced", "fast"))):
            samples = [[], []]
            for index in range(args.runs + 2):
                for offset in (index % 2, 1 - index % 2):
                    row = measure(paths[offset], command, source, profile, directory, args.time.resolve(), env)
                    if index >= 2:
                        samples[offset].append(row)
            for revision, rows in zip(revisions, samples):
                aggregate = {field: statistics.median(row[field] for row in rows) for field in rows[0] if field in FIELDS + STAGES}
                if command == "build":
                    assert len({row["image_sha256"] for row in rows}) == 1
                    aggregate["image_bytes"] = rows[0]["image_bytes"]
                    aggregate["image_sha256"] = rows[0]["image_sha256"]
                revision["cases"][profile or command] = {"median": aggregate, "samples": rows}
        print(json.dumps({case: [revision["cases"][case]["median"] for revision in revisions]
                          for case in revisions[0]["cases"]}, indent=2))
        report = {"cpu": model, "affinity_cpu": cpu, "platform": platform.platform(), "functions": count,
                  "source_bytes": size, "output": 36029, "warmups_per_case": 2,
                  "before": revisions[0], "after": revisions[1]}
        args.out.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
