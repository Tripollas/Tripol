"""Measure emitted programs after verifying that their output agrees."""

import argparse
import hashlib
import json
from pathlib import Path
import platform
from statistics import median
import subprocess
import tempfile

from benchmark import measure
from bootstrap import run


WORKLOADS = {
    "checked_integer_loop": """x=0
for i in range(2000000) {x=(x*17+i)%1000003}
show x
""",
    "integer_array": """data=ints(1000000)
for i in range(len(data)) {data[i]=i%97}
show sum(data)
""",
    "unicode_stdout": 'for i in range(2500) {show ' +
                      json.dumps('a' * 1023 + '🚀 Español 你好 👩🏽‍💻 e\u0301 ' * 80, ensure_ascii=False) + '}\n',
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--base", type=Path, help="optional native compiler from an earlier revision")
    parser.add_argument("--samples", type=int, default=15)
    parser.add_argument("--rss-tool", type=Path, help="optional GNU time executable for separate peak RSS measurements")
    args = parser.parse_args()
    if args.samples < 1:
        parser.error("--samples must be positive")
    compilers = {"go_reference": args.reference.resolve(), "native_candidate": args.candidate.resolve()}
    if args.base:
        compilers["native_base"] = args.base.resolve()
    report = {"platform": platform.platform(), "samples": args.samples, "profile": "fast", "cases": {}}
    rss_tool = args.rss_tool.resolve() if args.rss_tool else None
    report["rss_method"] = "GNU time %M, separate runs" if rss_tool else None
    report["compiler_sha256"] = {name: hashlib.sha256(path.read_bytes()).hexdigest()
                                 for name, path in compilers.items()}
    with tempfile.TemporaryDirectory(prefix="tripol-runtime-benchmark-") as work:
        root = Path(work).resolve()
        extension = ".exe" if platform.system() == "Windows" else ""
        for name, program in WORKLOADS.items():
            source = root / f"{name}.tri"
            source.write_text(program, encoding="utf-8", newline="\n")
            images = {label: root / f"{name}-{label}{extension}" for label in compilers}
            observations = {}
            for label, compiler in compilers.items():
                run([compiler, "build", source, "--profile", "fast", "-o", images[label]],
                    cwd=root, isolated=True)
                observations[label] = run([images[label]], cwd=root, isolated=True)
            if len(set(observations.values())) != 1:
                raise SystemExit(f"{name}: output differs between compilers")
            cases = {label: [] for label in compilers}
            labels = list(cases)
            for sample in range(args.samples):
                rotate = sample % len(labels)
                for label in labels[rotate:] + labels[:rotate]:
                    cases[label].append(measure([str(images[label])]))
            observed = next(iter(observations.values())).encode("utf-8")
            result = {"compilers": {}}
            if len(observed) <= 256:
                result["output"] = observed.decode().strip()
            else:
                result["output_bytes"] = len(observed)
                result["output_sha256"] = hashlib.sha256(observed).hexdigest()
            for label, values in cases.items():
                durations, _ = zip(*values)
                peaks = []
                if rss_tool:
                    for _ in range(args.samples):
                        observed = subprocess.run([rss_tool, "-f", "%M", images[label]],
                                                  stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                                                  text=True, check=True, timeout=120)
                        peaks.append(int(observed.stderr))
                result["compilers"][label] = {
                    "median_ms": round(median(durations), 3),
                    "median_peak_rss_kib": median(peaks) if peaks else None,
                    "image_bytes": images[label].stat().st_size,
                }
            report["cases"][name] = result
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
