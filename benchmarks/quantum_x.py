#!/usr/bin/env python3
"""Linux language benchmarks with common input and verified results."""
import argparse
import json
import math
import os
from pathlib import Path
import platform
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

import phase5_workload as mixed

TRI='''import tripol.time
func fib(n:int)->int {if n<=1 {return n};return fib(n-1)+fib(n-2)}
n=input_int()
assert n>=0 and n<=35
start=time.now_ns()
answer=fib(n)
ns=time.elapsed_ns(start)
show answer
show "TRIPOL_NS:",ns
'''
C=r'''#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
static int64_t fib(int64_t n){if(n<=1)return n;int64_t a=fib(n-1),b=fib(n-2),v;if(__builtin_add_overflow(a,b,&v))abort();return v;}
static int64_t ns(void){struct timespec t;if(clock_gettime(CLOCK_MONOTONIC,&t))abort();return (int64_t)t.tv_sec*1000000000+t.tv_nsec;}
int main(void){int64_t n;if(scanf("%" SCNd64,&n)!=1||n<0||n>35)return 1;int64_t s=ns(),v=fib(n),e=ns()-s;printf("%" PRId64 "\nTRIPOL_NS: %" PRId64 "\n",v,e);}
'''
RUST=r'''use std::io;
use std::time::Instant;
fn fib(n:i64)->i64{if n<=1{return n;}fib(n-1).checked_add(fib(n-2)).unwrap()}
fn main(){let mut s=String::new();io::stdin().read_line(&mut s).unwrap();let n:i64=s.trim().parse().unwrap();assert!((0..=35).contains(&n));let t=Instant::now();let v=fib(n);let ns=t.elapsed().as_nanos();println!("{}\nTRIPOL_NS: {}",v,ns);}
'''
GO=r'''package main
import("fmt";"time";"math")
func fib(n int64)int64{if n<=1{return n};a,b:=fib(n-1),fib(n-2);if a>math.MaxInt64-b{panic("overflow")};return a+b}
func main(){var n int64;if _,e:=fmt.Scan(&n);e!=nil||n<0||n>35{panic("input")};t:=time.Now();v:=fib(n);ns:=time.Since(t).Nanoseconds();fmt.Printf("%d\nTRIPOL_NS: %d\n",v,ns)}
'''
PYTHON='''import time
def fib(n):
    if n<=1:return n
    v=fib(n-1)+fib(n-2)
    if v>9223372036854775807:raise OverflowError()
    return v
n=int(input())
assert 0<=n<=35
start=time.perf_counter_ns()
v=fib(n)
elapsed=time.perf_counter_ns()-start
print(v)
print("TRIPOL_NS:",elapsed)
'''
ZIG=r'''extern "c" fn scanf([*:0]const u8, ...) c_int;
extern "c" fn printf([*:0]const u8, ...) c_int;
const Timespec=extern struct{sec:i64,nsec:i64};
extern "c" fn clock_gettime(c_int,*Timespec)c_int;
fn now()i64{var t:Timespec=undefined;if(clock_gettime(1,&t)!=0)@panic("clock");return t.sec*1000000000+t.nsec;}
fn fib(n:i64)i64{if(n<=1)return n;return fib(n-1)+fib(n-2);}
pub fn main()void{var n:i64=0;if(scanf("%lld",&n)!=1 or n<0 or n>35)@panic("input");const t=now();const v=fib(n);const ns=now()-t;_=printf("%lld\nTRIPOL_NS: %lld\n",v,ns);}
'''
JAVASCRIPT = """
const input = require("node:fs").readFileSync(0, "utf8").trim();
const n = BigInt(input);
if (n < 0n || n > 35n) throw Error("input");
function fib(n) {
    if (n <= 1n) return n;
    const result = fib(n - 1n) + fib(n - 2n);
    if (result > 9223372036854775807n) throw Error("overflow");
    return result;
}
const start = process.hrtime.bigint();
const result = fib(n);
const duration = process.hrtime.bigint() - start;
console.log(result.toString());
console.log("TRIPOL_NS:", duration.toString());
"""
TYPESCRIPT = JAVASCRIPT.replace(
    'const input = require("node:fs").readFileSync(0, "utf8").trim();',
    'declare const require: (name: string) => {readFileSync: (fd: number, encoding: string) => string};\n'
    'declare const process: {hrtime: {bigint: () => bigint}};\n'
    'const input = require("node:fs").readFileSync(0, "utf8").trim();',
).replace("function fib(n)", "function fib(n: bigint): bigint")


def run(command, cwd, data=None):
    env = dict(os.environ, TRIPOL_NO_UPDATE="1")
    started = time.perf_counter_ns()
    result = subprocess.run(command, cwd=cwd, input=data, text=True, capture_output=True, timeout=180, env=env)
    elapsed = (time.perf_counter_ns() - started) / 1e6
    if result.returncode:
        raise RuntimeError(f"{command[0]}: {result.stdout[-1000:]} {result.stderr[-1000:]}")
    return result.stdout, elapsed


def measured_rss(command, cwd, data):
    # Keep the input pipe open briefly to observe even very short-lived
    # executables after exec. The child high-water mark can include the fork.
    peak = 0
    env = dict(os.environ, TRIPOL_NO_UPDATE="1")
    with subprocess.Popen(command, cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, env=env) as child:
        maps = Path(f"/proc/{child.pid}/smaps_rollup")
        launch = time.monotonic()
        fed = False
        while child.poll() is None:
            elapsed = time.monotonic() - launch
            if elapsed > 20:
                child.kill()
                raise TimeoutError(f"RSS probe timed out for {command[0]}")
            try:
                lines = maps.read_text().splitlines()
                resident = next(int(line.split()[1]) for line in lines if line.startswith("Rss:"))
                peak = max(peak, resident)
            except (OSError, StopIteration):
                pass
            if not fed and elapsed >= 0.004:
                child.stdin.write(data.encode())
                child.stdin.close()
                fed = True
            time.sleep(0.0005)
        if child.returncode:
            raise RuntimeError(f"RSS probe failed for {command[0]}")
    return peak or None


def fixture(root, name, tool, ext, content, flags, runtime=None):
    source = root / ("source" + ext)
    source.write_text(content, encoding="utf8")
    if flags is None:
        build = None
        product = source
    elif ext == ".cts":
        build = [tool, *flags, str(source)]
        product = root / "source.cjs"
    else:
        product = root / "program"
        build = [tool, *flags, str(source), "-o", str(product)]
        if name.startswith("TRIPOL"):
            build = [tool, "build", str(source), *flags[1:], "-o", str(product)]
        elif name == "Go":
            build = [tool, *flags, "-o", str(product), str(source)]
        if name == "Zig":
            build = [tool, *flags, "-femit-bin=" + str(product), str(source)]
    command = [str(product)] if runtime is None else [runtime, str(product)]
    version, _ = run([tool, "version" if name in {"Go", "Zig"} else "--version"], root)
    result = {"name": name, "tool_version": version.splitlines()[0], "build_flags": flags,
              "source_bytes": source.stat().st_size, "build_samples_ms": [],
              "internal_samples_ms": [], "process_samples_ms": [], "peak_rss_samples_kib": [],
              "startup_with_input_samples_ms": []}
    if runtime:
        version, _ = run([runtime, "--version"], root)
        result["runtime_version"] = version.splitlines()[0]
        result["runtime_bytes_on_disk"] = Path(runtime).resolve().stat().st_size
    return build, product, command, result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiler", required=True)
    parser.add_argument("--runs", type=int, default=7)
    parser.add_argument("--workload", choices=("fibonacci", "mixed"), default="fibonacci")
    parser.add_argument("--out", required=True)
    parser.add_argument("--typescript", help="path to tsc or an executable in PATH")
    parser.add_argument("--baseline", action="append", default=[], metavar="LABEL=COMPILER")
    args = parser.parse_args()
    if platform.system() != "Linux" or not 1 <= args.runs <= 30:
        parser.error("Linux and 1..30 runs required")
    os.environ.setdefault("TRIPOL_STDLIB", str(Path(__file__).resolve().parents[1] / "stdlib"))

    def tripol(name, path):
        tool = str(Path(path).resolve())
        help_text = subprocess.check_output([tool, "--help"], text=True)
        profile = "fast" if "compact|balanced|fast|debug" in help_text else "turbo"
        return name, tool, ".tri", TRI, ["build", "--profile", profile]

    variants = [tripol("TRIPOL", args.compiler)]
    for item in args.baseline:
        label, separator, path = item.partition("=")
        if not separator or not label or not path:
            parser.error("--baseline requires LABEL=COMPILER")
        variants.append(tripol("TRIPOL " + label, path))
    node = shutil.which("node")
    tsc = shutil.which(args.typescript or "tsc")
    variants.extend((
        ("C", shutil.which("gcc"), ".c", C, ["-O3"]),
        ("C++", shutil.which("g++"), ".cpp", C, ["-O3"]),
        ("Rust", shutil.which("rustc"), ".rs", RUST, ["-C", "opt-level=3", "-C", "overflow-checks=yes", "-C", "strip=symbols"]),
        ("Go", shutil.which("go"), ".go", GO, ["build", "-trimpath", "-ldflags=-s -w"]),
        ("Zig", shutil.which("zig"), ".zig", ZIG, ["build-exe", "-O", "ReleaseSafe", "-lc"]),
        ("Python", sys.executable, ".py", PYTHON, None, sys.executable),
        ("JavaScript", node, ".cjs", JAVASCRIPT, None, node),
        ("TypeScript", tsc if node else None, ".cts", TYPESCRIPT,
         ["--target", "ES2022", "--module", "Node16", "--skipLibCheck"], node),
    ))
    expected, data, startup_data = "832040", "30\n", "0\n"
    method = "Checked Fibonacci(30), input before timer. Fibonacci(0) measures process startup and minimal I/O."
    if args.workload == "mixed":
        sources = {"C": mixed.C, "C++": mixed.C, "Rust": mixed.RUST, "Go": mixed.GO,
                   "Python": mixed.PYTHON, "JavaScript": mixed.JS, "TypeScript": mixed.TS}
        variants = [variant[:3] + (mixed.TRI if variant[0].startswith("TRIPOL") else sources[variant[0]],) + variant[4:]
                    for variant in variants if variant[0] != "Zig"]
        expected = mixed.checksum()
        data = f"{mixed.OPERATIONS}\n{mixed.INPUT}\n"
        startup_data = f"0\n{mixed.INPUT}\n"
        method = ("500,000 operations on a 1,024-slot array, ASCII lookup and exact modular arithmetic. "
                  "The array starts zeroed. The timed loop reads input-dependent bytes.")
    cpu = next(line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines()
               if line.startswith("model name"))
    skipped = []
    with tempfile.TemporaryDirectory(prefix="tripol-quantum-") as temporary:
        root = Path(temporary)
        cases = []
        for index, variant in enumerate(variants):
            if variant[1] is None:
                skipped.append({"name": variant[0], "reason": "required tool unavailable"})
                continue
            directory = root / str(index)
            directory.mkdir()
            cases.append(fixture(directory, *variant))

        def sample(command, record):
            out, wall = run(command, root, data)
            lines = out.strip().splitlines()
            if len(lines) != 2 or lines[0] != expected or not lines[1].startswith("TRIPOL_NS:"):
                raise ValueError(f"{command[0]} output mismatch: {out!r}")
            ns = int(lines[1].split(":")[1])
            if ns < 0:
                raise ValueError("negative internal time")
            if record:
                record["internal_samples_ms"].append(ns / 1e6)
                record["process_samples_ms"].append(wall)
                out, startup = run(command, root, startup_data)
                assert out.splitlines()[0] == "0"
                record["startup_with_input_samples_ms"].append(startup)

        for iteration in range(4):
            for build, product, _, result in cases[::1 if iteration % 2 == 0 else -1]:
                if build:
                    product.unlink(missing_ok=True)
                    _, elapsed = run(build, product.parent)
                    if iteration:
                        result["build_samples_ms"].append(elapsed)
        for _, _, command, _ in cases:
            sample(command, None)
        for iteration in range(args.runs):
            for _, _, command, result in cases[::1 if iteration % 2 == 0 else -1]:
                sample(command, result)

        results = []
        for _, product, command, result in cases:
            for _ in range(3):
                peak = measured_rss(command, root, data)
                if peak is not None:
                    result["peak_rss_samples_kib"].append(peak)
            result["bytes"] = product.stat().st_size if len(command) == 1 else None
            result["runtime_input_bytes"] = product.stat().st_size if len(command) > 1 else None
            for metric, field in (("internal", "internal_samples_ms"), ("process", "process_samples_ms"),
                                  ("build", "build_samples_ms"), ("startup_with_input", "startup_with_input_samples_ms"),
                                  ("peak_rss_kib", "peak_rss_samples_kib")):
                values = result[field]
                result[metric + ("_median" if metric == "peak_rss_kib" else "_median_ms")] = statistics.median(values) if values else None
            ordered = sorted(result["internal_samples_ms"])
            result["internal_p95_ms"] = ordered[math.ceil(len(ordered) * 0.95) - 1]
            results.append(result)
            print(f"LANG {result['name']} {result['internal_median_ms']:.6f}ms size={result['bytes']}")
        output = Path(args.out)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps({
            "workload": args.workload, "input": data, "expected": expected,
            "method": method + " Warm build caches and alternating launches. RSS measured separately using smaps_rollup after exec. "
                      "Runtime bytes exclude shared libraries and standard modules.",
            "host": platform.platform(), "cpu": cpu, "affinity": sorted(os.sched_getaffinity(0)),
            "runs": args.runs, "results": results, "skipped": skipped,
        }, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
