#!/usr/bin/env python3
"""Verify the native self bootstrap, with differential execution across stages."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import random
import subprocess
import tempfile


def invoke(argv, data=None, *, cwd=None, isolated=False):
    env = dict(os.environ, TRIPOL_NO_UPDATE="1")
    if isolated:
        env["PATH"] = ""
    return subprocess.run(
        argv, input=data, text=True, encoding="utf-8", errors="replace",
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120, cwd=cwd, env=env,
    )


def run(argv, data=None, *, cwd=None, isolated=False):
    result = invoke(argv, data, cwd=cwd, isolated=isolated)
    if result.returncode:
        raise SystemExit(result.stdout.rstrip() or f"{argv[0]} exited with {result.returncode}")
    return result.stdout


def native_build(compiler, source, output, target, library):
    run([compiler], f"{target}\n{source}\n{output}\n{library}\n",
        cwd=output.parent, isolated=True)
    if target == "linux":
        output.chmod(0o755)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_fixtures(directory):
    smoke = directory / "smoke.tri"
    smoke.write_text(
        'func twice(x:int) {x*2}\nshow twice(21), true, "tripc", 0.25\n',
        encoding="utf-8",
    )
    (directory / "aggregate.tri").write_text(
        """struct Counter {value:int;children:list[Counter]}
func Counter.add(self:Counter,item:Counter)->void {
    rows=self.children
    rows.add(item)
}
func counter(state:Counter,base:int)->func(int)->int {
    return func(by) {state.value+=by;base+state.value}
}
""", encoding="utf-8",
    )
    project = directory / "project.tri"
    project.write_text(
        r"""import "aggregate.tri"
import tripol.json
import tripol.validate
import tripol.dictionary
root=Counter(2,list())
other=Counter(4,list())
root.add(other)
action=counter(root,10)
let item:Counter?=some(root)
let absent:int?=null
show action(3), item.unwrap().value, absent.or_else(9)
show root.children[0].value, json.unquote("\"été\""), validate.integer("-42")
table=dictionary.create(8)
dictionary.set(table,"data",21)
show dictionary.get(table,"data")
d={"id":1,"active":true}
d["id"]+=4
show d
try {
    scratch {
        temp=ints(4096)
        temp[0]=1
        throw 183
    }
} catch code {show code}
""",
        encoding="utf-8",
    )
    native = directory / "platform.tri"
    native.write_text(
        """import tripol.arrays
import tripol.simd
import tripol.time
import tripol.datetime
import tripol.io
import tripol.files
import tripol.memory
import tripol.math
before=time.now_ns()
a=arrays.range(1,5)
show arrays.total(a),simd.equal(a,arrays.copy(a)),sqrt(9.0)
show time.now_ns()>=before, unix_seconds()>0, memory.used()>0
bytes=ints(2)
bytes[0]=65
bytes[1]=90
show io.write("fixture.bin",bytes),io.read("fixture.bin")
show files.write("fixture.txt","abc"),files.read("fixture.txt")
""", encoding="utf-8")
    rng = random.Random(0x545249)
    randomized = directory / "generated.tri"
    lines = [
        "func combine(a:int,b:int)->int {return a*17-b}",
        "func side(n:int)->int {show n;return n}",
        "value=0", "values=list(0)",
    ]
    for _ in range(64):
        left = rng.randint(-10000, 10000)
        right = rng.randint(1, 100)
        op = rng.choice(("+", "-", "*", "/", "%"))
        lines.append(f"value=combine({left},{right}){op}{rng.randint(1, 100)}")
        lines.append("values.add(value)")
        lines.append(f"show value,{left}<{right} and false or value==0")
    lines.extend([
        "show values.size(),values[0],values[63]",
        "show side(11),side(12)",
        "try {values[99]=1} catch code {show code}",
        "try {show 9223372036854775807+side(1)} catch code {show code}",
        "try {show -9223372036854775807-1} catch code {show code}",
    ])
    randomized.write_text("\n".join(lines) + "\n", encoding="utf-8")

    invalid = []
    for i in range(16):
        wrong = rng.randint(-900, 900)
        variants = (
            f'show {wrong}\nx={wrong};x="bad"\n',
            f'show {wrong}\nvalues=list([{wrong}]);values.add("bad")\n',
            f'func work(a:int)->int {{return a+{wrong}}}\nshow work(false)\n',
            f'show {wrong}\nshow (1+\n',
        )
        source = directory / f"invalid-{i}.tri"
        source.write_text(variants[i % len(variants)], encoding="utf-8")
        invalid.append(source)
    wide = directory / "wide-frame.tri"
    slots = "\n".join(f"local_{i}={i}" for i in range(1000))
    wide.write_text(slots + "\nshow local_0+local_999\n"
                     + "repeat 500 {scratch {temp=ints(100000);temp[0]=1;assert temp[0]==1}}\n"
                     + "show 42\n", encoding="utf-8")
    return [smoke, project, randomized, native], invalid, {wide: "999\n42\n"}


def verify(compiler, expected, invalid, differential_count, directory, extension, target, library, name):
    for source in expected:
        image = directory / (name + "-" + source.stem + extension)
        native_build(compiler, source, image, target, library)
        result = run([image], cwd=directory, isolated=True)
        if result != expected[source]:
            raise SystemExit(f"{name} changed {source.name}: {result!r}")
    for source in invalid:
        outcome = invoke([compiler], f"check\n{source}\n{library}\n",
                         cwd=directory, isolated=True)
        if outcome.returncode != 101 or source.name not in outcome.stdout:
            raise SystemExit(f"{name} did not give a source diagnostic for {source.name}: {outcome.stdout}")
    print(f"{name} passed {differential_count} differential programs, "
          f"{len(expected) - differential_count} native stress case and "
          f"{len(invalid)} rejection cases", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tripc", type=Path, help="path to the Stage 0 executable")
    parser.add_argument("--require-self-hosting", action="store_true")
    parser.add_argument("--report", type=Path, help="write verified hashes and fixture counts as JSON")
    parser.add_argument("--native-cli", type=Path, help="export the verified standalone CLI")
    parser.add_argument("--library-report", type=Path, help="audit standard modules with Stage 2")
    options = parser.parse_args()
    if (options.library_report or options.native_cli) and not options.require_self_hosting:
        parser.error("--library-report and --native-cli require --require-self-hosting")
    target = platform.system().lower()
    if target not in {"linux", "windows"} or platform.machine().lower() not in {"x86_64", "amd64"}:
        parser.error("requires a Linux or Windows x86-64 host")
    stage0 = options.tripc.resolve()
    extension = ".exe" if target == "windows" else ""
    source = Path(__file__).resolve().with_name("self.tri")
    library = source.parent.parent / "stdlib"
    report = {"target": target, "stage0": {"version": run([stage0, "--version"]).strip(), "sha256": sha256(stage0)}}
    with tempfile.TemporaryDirectory(prefix="tripol-bootstrap-") as work:
        directory = Path(work).resolve()
        stage1 = directory / ("stage1" + extension)
        stage2 = directory / ("stage2" + extension)
        stage3 = directory / ("stage3" + extension)
        print("Stage 0", report["stage0"]["version"], flush=True)
        run([stage0, "build", source, "--target", target, "--profile", "fast", "-o", stage1])

        fixtures, invalid, stress = build_fixtures(directory)
        expected = {fixture: run([stage0, "run", fixture, "--profile", "fast"], cwd=directory)
                    for fixture in fixtures}
        expected.update(stress)
        for fixture in invalid:
            if invoke([stage0, "check", fixture]).returncode == 0:
                raise SystemExit(f"Stage 0 accepted invalid fixture {fixture.name}")

        def validate(compiler, number):
            name = f"Stage {number}"
            digest = sha256(compiler)
            print(f"{name} SHA-256 {digest}", flush=True)
            verify(compiler, expected, invalid, len(fixtures), directory, extension, target, library, name)
            report[f"stage{number}"] = {
                "sha256": digest, "bytes": compiler.stat().st_size,
                "differential_programs": len(fixtures), "invalid_programs": len(invalid),
                "native_stress_programs": len(stress),
            }

        validate(stage1, 1)
        if options.require_self_hosting:
            # Both steps compile the exact checked-in TRIPOL source tree.
            print("Stage 2 compiling the source of self", flush=True)
            native_build(stage1, source, stage2, target, library)
            validate(stage2, 2)
            print("Stage 3 compiling the source of self", flush=True)
            native_build(stage2, source, stage3, target, library)
            validate(stage3, 3)
            if report["stage2"]["sha256"] != report["stage3"]["sha256"]:
                raise SystemExit("Stage 2 and Stage 3 are not byte-for-byte identical")
            from native_cli_test import verify_cli
            report["native_cli"], executable = verify_cli(stage0, stage2, directory, extension, target, library)
            print("Standalone CLI passed with PATH empty", flush=True)
            from test_vault import verify_vault
            report["vault"] = verify_vault(stage0, executable, directory, library)
            print("Native Vault verified the package graph and rejected tampered content", flush=True)
            from test_scratch import verify_scratch
            report["scratch_lifetimes"] = verify_scratch(stage2, directory, extension, target, library)
            print("Scratch promoted live references and reclaimed transient allocations", flush=True)
            from test_tasks import verify_tasks
            report["native_tasks"] = verify_tasks(stage2, directory, extension, target, library)
            print("Native tasks passed ordered joins, nested awaits, cancellation and scratch isolation", flush=True)
            from native_api_test import verify_apis
            report["native_apis"] = verify_apis(stage0, stage2, directory, extension, target, library)
            from test_discord_adapter import verify_discord_adapter, verify_discord_library
            report["discord_adapter"] = verify_discord_adapter(stage2, directory, extension, target, library)
            print("Discord bridge adapter exchanged 7 local frames", flush=True)
            report["discord_library"] = verify_discord_library(stage2, directory, extension, target, library)
            print("Discord library passed its simulated session", flush=True)
            print(f"Verified {report['native_apis']['unique_signatures']} selected API signatures", flush=True)
            if options.native_cli:
                from shutil import copy2
                options.native_cli.parent.mkdir(parents=True, exist_ok=True)
                copy2(executable, options.native_cli)
            if options.library_report:
                from library_audit import audit
                audited = audit(stage2, library)
                options.library_report.parent.mkdir(parents=True, exist_ok=True)
                options.library_report.write_text(json.dumps(audited, indent=2) + "\n", encoding="utf-8")
                print(f"Stage 2 verified {audited['verified']}/{audited['total']} standard imports", flush=True)
    if options.report:
        options.report.parent.mkdir(parents=True, exist_ok=True)
        options.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
