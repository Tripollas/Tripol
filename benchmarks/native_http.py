"""Compare the optional libcurl launcher with the reference launcher on loopback."""

import argparse
import json
import os
from pathlib import Path
import resource
from statistics import median
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "compiler"))
from test_native_transport import endpoint


def child_cpu_seconds():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=Path, help="native tripc compiler")
    parser.add_argument("native_launcher", type=Path)
    parser.add_argument("reference", type=Path, help="Go reference CLI for the control sample")
    parser.add_argument("--jobs", type=int, default=5000)
    parser.add_argument("--runs", type=int, default=9)
    options = parser.parse_args()
    if options.jobs < 2 or options.jobs % 2 or options.runs < 1:
        parser.error("--jobs must be a positive even number and --runs must be positive")

    env = dict(os.environ, PATH="", TRIPOL_NO_UPDATE="1", NO_PROXY="127.0.0.1", no_proxy="127.0.0.1")
    for name in ("TRIPOL_DISCORD_PIPE", "TRIPOL_DISCORD_READ", "TRIPOL_DISCORD_WRITE"):
        env.pop(name, None)
    with tempfile.TemporaryDirectory(prefix="tripol-http-comparison-") as folder, endpoint() as (origin, _):
        directory = Path(folder).resolve()
        source = directory / "bench.tri"
        image = directory / "bench"
        source.write_text(f'''
import tripol.http
client=http.client()
client.base_url("{origin}")
assert client.metrics().error==""
count=0
for i in range({options.jobs // 2}) {{
    scratch {{
        a=client.request("GET","/").start()
        b=client.request("GET","/").start()
        if a.await().text=="OK" {{count+=1}}
        if b.await().text=="OK" {{count+=1}}
    }}
}}
assert client.close()
show count
''', encoding="utf-8")
        subprocess.run([options.compiler.resolve(), "build", source, "--stdlib", ROOT / "stdlib",
                        "-o", image], stdout=subprocess.DEVNULL, env=env, check=True)
        commands = {
            "libcurl": [options.native_launcher.resolve(), image],
            "reference_go": [options.reference.resolve(), "net-run", image],
        }
        result = {name: [] for name in commands}
        for sample in range(options.runs):
            order = list(commands) if sample % 2 == 0 else list(reversed(commands))
            for name in order:
                cpu = child_cpu_seconds()
                start = time.perf_counter_ns()
                completed = subprocess.run(commands[name], env=env, cwd=directory, check=True,
                                           capture_output=True, timeout=120)
                wall_ms = (time.perf_counter_ns() - start) / 1e6
                cpu_ms = (child_cpu_seconds() - cpu) * 1000
                if completed.stdout.strip() != str(options.jobs).encode() or completed.stderr:
                    raise SystemExit(f"{name} failed to complete its HTTP workload")
                result[name].append([wall_ms, cpu_ms])

    report = {
        name: {"wall_ms": median(row[0] for row in rows), "cpu_ms": median(row[1] for row in rows),
               "jobs": options.jobs, "samples": rows}
        for name, rows in result.items()
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
