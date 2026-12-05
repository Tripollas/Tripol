"""Exercise the standalone CLI with no reference executable on PATH."""

import json
import os
import shutil
from pathlib import Path
import struct
import subprocess
from unittest.mock import patch

from bootstrap import invoke, native_build, run


def verify_pe_relocation(compiler, directory, library):
    source = directory / "base.tri"
    source.write_text("show native_image_base()\n", encoding="utf-8")
    output = directory / "relocated.exe"
    run([compiler, "build", source, "-o", output, "--stdlib", library],
        cwd=directory, isolated=True)
    pe = bytearray(output.read_bytes())
    optional = struct.unpack_from("<I", pe, 60)[0] + 24
    assert struct.unpack_from("<H", pe, optional + 70)[0] & 0x160 == 0x160
    reloc_rva, size = struct.unpack_from("<II", pe, optional + 152)
    assert size == 12

    def file_offset(rva):
        sections = struct.unpack_from("<H", pe, optional - 18)[0]
        for section in range(sections):
            offset = optional + 240 + section * 40 + 8
            _, base, raw_size, raw = struct.unpack_from("<IIII", pe, offset)
            if base <= rva < base + raw_size:
                return raw + rva - base
        raise AssertionError(f"Unmapped RVA {rva:#x}")

    page, block, fix, padding = struct.unpack_from("<IIHH", pe, file_offset(reloc_rva))
    assert block == 12 and fix >> 12 == 10 and padding == 0
    anchor = file_offset(page + (fix & 0xfff))
    assert struct.unpack_from("<Q", pe, anchor)[0] == 0x140000000
    # Windows permanently maps KUSER_SHARED_DATA at this address. A runnable
    # image that reports another aligned base requires a loader-applied fixup.
    occupied = 0x7ffe0000
    struct.pack_into("<Q", pe, optional + 24, occupied)
    struct.pack_into("<Q", pe, anchor, occupied)
    output.write_bytes(pe)
    actual = int(run([output], cwd=directory, isolated=True))
    assert actual > 0 and actual != occupied and actual % 65536 == 0
    return {"occupied_preferred_base": hex(occupied), "loaded_base": hex(actual)}


def verify_project_runner(compiler, sandbox, library, target):
    projects = sandbox / "Project tests"
    projects.mkdir()
    temp = sandbox / "Test scratch"
    temp.mkdir()
    cases = {
        "a.test.tri": (
            'import tripol.files\nassert input()==""\n'
            'assert files.write("child-only.txt","written")==7\nshow "successful output"\n'
        ),
        "b.test.tri": (
            'import tripol.process\nshow "failure detail"\n'
            'repeat 4000 {show "flood0123456789abcdefghijklmnopqrstuvwxyz"}\n'
            'process.exit(19)\n'
        ),
        "c.test.tri": 'func broken()->int {return false}\n',
        "d.test.tri": 'show "waiting"\nwhile true {}\n',
        "e.test.tri": 'assert 6*7==42\n',
        "ignored.tri": 'this is not a project test\n',
    }
    for name, fixture in cases.items():
        (projects / name).write_text(fixture, encoding="utf-8")
    if target == "linux":
        (projects / "symlink.test.tri").symlink_to(projects / "ignored.tri")
    with patch.dict(os.environ, TRIPOL_STDLIB=str(library), TMPDIR=str(temp), TEMP=str(temp)):
        single = run([compiler, "test", projects / "a.test.tri"], data="parent stdin\n",
                     cwd=sandbox, isolated=True)
        assert "1 passed, 0 failed" in single and "successful output" not in single
        result = invoke([compiler, "test", projects], data="parent stdin\n",
                        cwd=sandbox, isolated=True)
        assert result.returncode == 1 and "2 passed, 3 failed" in result.stdout
        assert "successful output" not in result.stdout
        assert result.stdout.index("a.test.tri") < result.stdout.index("b.test.tri")
        assert "exit status 19" in result.stdout and "failure detail" in result.stdout
        assert "[output truncated]" in result.stdout
        assert "c.test.tri:1:" in result.stdout and "compilation failed" in result.stdout
        assert "test timed out" in result.stdout and "waiting" in result.stdout
        assert "PASS" in result.stdout.split("test timed out", 1)[1]
        assert "ignored.tri" not in result.stdout and "symlink.test.tri" not in result.stdout
    assert not (projects / "child-only.txt").exists()
    assert not any(temp.iterdir())



def verify_build_progress(compiler, sandbox, library, extension, target):
    source = sandbox / "progress.tri"
    source.write_text("show 42\n", encoding="utf-8")
    env = dict(os.environ, PATH="", TERM="xterm")
    for name in ("CI", "NO_COLOR", "TRIPOL_STDLIB"):
        env.pop(name, None)

    def build(name, *flags, environment=env):
        output = sandbox / (name + extension)
        result = subprocess.run(
            [compiler, "build", source, "-o", output, "--stdlib", library, *flags],
            cwd=sandbox, env=environment, capture_output=True, timeout=30,
        )
        return result, output

    plain, first = build("progress-plain")
    assert plain.returncode == 0 and plain.stdout.decode().strip() == (
        f"Built {first} ({first.stat().st_size} bytes)"
    ), plain
    verbose, second = build("progress-verbose", "--verbose")
    assert verbose.returncode == 0 and b"\x1b" not in verbose.stdout, verbose
    phases = [b"[1/4]", b"[2/4]", b"[3/4]", b"[4/4]", b"Built ", b"Finished in "]
    positions = [verbose.stdout.index(phase) for phase in phases]
    assert positions == sorted(positions)
    quiet, third = build("progress-quiet", "--quiet")
    assert quiet.returncode == 0 and quiet.stdout == b"" and quiet.stderr == b"", quiet
    assert first.read_bytes() == second.read_bytes() == third.read_bytes()
    ci, _ = build("progress-ci", environment=dict(env, CI="true"))
    assert ci.returncode == 0 and b"[1/4]" not in ci.stdout and b"\x1b" not in ci.stdout
    conflict, _ = build("progress-conflict", "--quiet", "--verbose")
    assert conflict.returncode == 101 and b"cannot be combined" in conflict.stdout
    if target == "linux":
        import errno
        import pty
        import select
        import time

        def terminal(name, flags=(), environment=env):
            master, slave = pty.openpty()
            try:
                output = sandbox / name
                child = subprocess.Popen(
                    [compiler, "build", source, "-o", output, "--stdlib", library, *flags],
                    cwd=sandbox, env=environment, stdout=slave, stderr=slave,
                )
                os.close(slave)
                slave = -1
                result = bytearray()
                deadline = time.monotonic() + 30
                try:
                    while True:
                        remaining = deadline - time.monotonic()
                        assert remaining > 0, "PTY build timed out"
                        ready, _, _ = select.select([master], [], [], remaining)
                        assert ready, "PTY build timed out"
                        try:
                            chunk = os.read(master, 4096)
                        except OSError as error:
                            if error.errno != errno.EIO:
                                raise
                            break
                        if not chunk:
                            break
                        result.extend(chunk)
                    assert child.wait(timeout=5) == 0, result
                finally:
                    if child.poll() is None:
                        child.kill()
                        child.wait()
                return bytes(result)
            finally:
                os.close(master)
                if slave != -1:
                    os.close(slave)

        interactive = terminal("progress-terminal")
        assert b"\x1b[90m[1/4]" in interactive and b"\x1b[0m" in interactive, interactive
        no_color = terminal("progress-no-color", ("--no-color",))
        assert b"[1/4]" in no_color and b"\x1b" not in no_color, no_color
        env_no_color = terminal("progress-env-no-color", environment=dict(env, NO_COLOR="1"))
        assert b"[1/4]" in env_no_color and b"\x1b" not in env_no_color, env_no_color
    source.write_text("func broken()->int {return false}\n", encoding="utf-8")
    failed, missing = build("progress-failed", "--quiet")
    assert failed.returncode == 101 and b"progress.tri:1:" in failed.stdout and not missing.exists(), failed
    assert b"Built " not in failed.stdout and b"Finished in " not in failed.stdout


def verify_cli(stage0, stage2, directory, extension, target, library):
    compiler = directory / ("tripc-native" + extension)
    source = Path(__file__).with_name("tripc.tri")
    native_build(stage2, source, compiler, target, library)
    sandbox = directory / "CLI with spaces"
    sandbox.mkdir()

    def cli(*args):
        return run([compiler, *args], cwd=sandbox, isolated=True)

    assert cli("--version") == run([stage0, "--version"])
    assert cli("libs") == run([stage0, "libs"])
    sibling = compiler.parent / "stdlib"
    sibling.mkdir()
    shutil.copy2(library / "math.tri", sibling / "math.tri")
    env = dict(os.environ, PATH="")
    env.pop("TRIPOL_STDLIB", None)
    found = subprocess.check_output([compiler.name, "docs", "math"], executable=compiler,
                                    cwd=sandbox, env=env, timeout=10)
    assert found.decode("utf-8").replace("\r\n", "\n") == run([stage0, "docs", "math"])
    shutil.rmtree(sibling)
    for module in ("math", "discord"):
        assert cli("docs", f"tripol.{module}", "--stdlib", library) == run([stage0, "docs", module])
    assert invoke([compiler, "docs", "../math", "--stdlib", library], cwd=sandbox,
                  isolated=True).returncode != 0
    format_source = (b'\xef\xbb\xbfif true {\r\n  // keep } in the comment\r\n'
                     b'\tshow f"{{ {7} }}"\r\n \t\r\n  }')
    unformatted = sandbox / "unformatted.tri"
    unformatted.write_bytes(format_source)
    expected_format = subprocess.check_output([stage0, "fmt", unformatted], timeout=10)
    for arguments in (("fmt", unformatted), ("fmt", "--stdin")):
        output_format = subprocess.run([compiler, *arguments], input=format_source,
                                       check=True, stdout=subprocess.PIPE, timeout=10,
                                       cwd=sandbox, env=dict(os.environ, PATH="")).stdout
        assert output_format == expected_format
    assert unformatted.read_bytes() == format_source
    parity = sandbox / "parity.tri"
    parity.write_text(
        'import tripol.stats\nimport tripol.console\n'
        'values=[1,2,4,5]\ndecimals=list([1.0,3.0])\n'
        'show stats.mean(values),stats.mean(decimals)\n'
        'names=list(["é","Ana","Ana","zoe"])\n'
        'assert names.remove("Ana") and not names.remove("a")\n'
        'show names.sort(),names\n'
        'items=list([17,-2,0,17])\nshow items.sort(),items,items.remove(17),items\n'
        'show console.ask("Name:"),console.ask_int("Age:")\n', encoding="utf-8",
    )
    expected = run([stage0, "run", parity], "Ada\n17\n", cwd=sandbox, isolated=True)
    observed = run([compiler, "run", parity, "--stdlib", library], "Ada\n17\n",
                   cwd=sandbox, isolated=True)
    assert expected == observed, (expected, observed)
    assert "Name:\n" in observed and "Age:\n" in observed
    inspection = cli("ir", parity, "--stdlib", library)
    assert inspection.startswith("TRIPOL bound AST v1\n")
    assert "stats.mean(ints) -> float" in inspection
    assert "module 1" in inspection and "expression 1 kind" in inspection

    assert cli("fmt", "--stdin") == ""
    cli("new", "New project", "--template", "basic")
    assert cli("run", "New project/main.tri").strip() == "Hello, TRIPOL!"
    assert invoke([compiler, "new", "New project"], cwd=sandbox, isolated=True).returncode != 0

    program = sandbox / "main.tri"
    program.write_text(
        'import tripol.math\n'
        'func unused()->string {return "unreachable routine"}\n'
        'func inc(n:int)->int {return n+1}\n'
        'func different(n:int)->int {return n+2}\n'
        'func choose(value:int,callback:func(int)->int)->int {return callback(value)}\n'
        'func choose(value:string,callback:func(string)->int)->int {return callback(value)}\n'
        'assert choose(4,func(n) {n+2})==6\n'
        'assert choose(callback:func(s) {len(s)},value:"TRIPOL")==6\n'
        'func capture(amount:int)->func(int)->int {return func(n) {return n+amount}}\n'
        'first=capture(2)\nsecond=capture(2)\n'
        'assert first==first and first!=second and first(2)==second(2)\n'
        'assert &inc==&inc and &inc!=&different and &inc!=first\n'
        'assert 123*9==1107\n'
        'func object()->func(int)->int {return func(n) {inc(n)}}\n'
        'callback=object()\nshow "Answer",callback(math.square(6)),input()\n',
        encoding="utf-8",
    )
    assert cli("check", "--stdlib", library).strip() == "OK"
    assert run([compiler, "run", program, "--stdlib", library], "pipe\n",
               cwd=sandbox, isolated=True) == "Answer 37 pipe\n"
    images = {}
    for profile in ("compact", "balanced", "fast", "debug"):
        output = sandbox / (profile + extension)
        cli("build", program, "--stdlib", library, "--profile", profile, "-o", output)
        assert run([output], "pipe\n", cwd=sandbox, isolated=True) == "Answer 37 pipe\n"
        result = json.loads(cli("compile-report", "--profile", profile, "--json", "--stdlib", library))
        assert result["image_bytes"] == output.stat().st_size and result["source_files"] > 1
        for key in ("load_ns", "validation_ns", "code_and_link_ns"):
            assert result[key] >= 0
        images[profile] = output.read_bytes()
        before = images[profile]
        assert invoke([compiler, "build", program, "-o", output, "--stdlib", library],
                      cwd=sandbox, isolated=True).returncode != 0
        assert output.read_bytes() == before
        if os.name != "nt":
            assert os.access(output, os.X_OK)
    assert len(images["compact"]) < len(images["debug"])
    assert b"unreachable routine" not in images["compact"]
    assert b"unreachable routine" in images["debug"]
    assert len({images[p] for p in ("compact", "balanced", "fast", "debug")}) == 4
    program.write_text(
        "func scaled(n:int)->int {return n*(1+1)}\n"
        "func negated(n:int)->int {return n * -1}\n"
        "func zeroed(n:int)->int {return n*0}\n"
        "func traced(n:int)->int {show n;return n}\n"
        "func defaulted(n=5)->int {return n+2}\n"
        "value=9223372036854775807\n"
        "minimum=-9223372036854775807-1\n"
        "divisor=-1\n"
        "try {show 9223372036854775807+1} catch code {show code}\n"
        "try {show scaled(value)} catch code {show code}\n"
        "try {show negated(minimum)} catch code {show code}\n"
        "try {show minimum/divisor} catch code {show code}\n"
        "try {show minimum%divisor} catch code {show code}\n"
        "try {show value/(divisor+1)} catch code {show code}\n"
        "try {show zeroed(value+1)} catch code {show code}\n"
        "show zeroed(traced(27)),scaled(21),defaulted(),defaulted(6),value-500\n"
        "// " + "ñ" * 1025 + "\nshow 42\n// " + "x" * 1025,
        encoding="utf-8",
    )
    expected = "10\n" * 7 + "27\n0 42 7 8 9223372036854775307\n42\n"
    for profile in ("compact", "balanced", "fast", "debug"):
        assert cli("run", "--profile", profile) == expected

    program.write_text("show 42\n", encoding="utf-8")
    assert "Runs: 2" in cli("bench", "--runs", "2")
    program.write_text("import tripol.process\nprocess.exit(37)\n", encoding="utf-8")
    assert invoke([compiler, "run", "--stdlib", library], cwd=sandbox, isolated=True).returncode == 37
    for args in (("build", "--target", "unsupported"), ("build", "--profile", "unknown"),
                 ("build", "--output"), ("bench", "--runs", "abc"), ("lsp", "unexpected")):
        assert invoke([compiler, *args], cwd=sandbox, isolated=True).returncode == 101
    program.write_text("func dead()->int {return false}\nshow 42\n", encoding="utf-8")
    outcome = invoke([compiler, "build"], cwd=sandbox, isolated=True)
    assert outcome.returncode == 101 and "main.tri:1:" in outcome.stdout
    program.write_text(
        'func choose(callback:func(int)->int)->int {return callback(1)}\n'
        'func choose(callback:func(string)->int)->int {return callback("word")}\n'
        'show choose(func(value) {1})\n', encoding="utf-8",
    )
    outcome = invoke([compiler, "check"], cwd=sandbox, isolated=True)
    assert outcome.returncode == 101 and "Add explicit callback parameter types" in outcome.stdout
    optimization = Path(__file__).with_name("stdlib_optimization.tri")
    assert cli("run", optimization, "--stdlib", library) == "range and text verified\n"
    verify_build_progress(compiler, sandbox, library, extension, target)
    verify_project_runner(compiler, sandbox, library, target)
    result = {
        "commands": ["build", "check", "run", "compile-report", "bench", "new basic", "libs", "docs", "fmt",
                     "test", "ir (bound AST)", "pkg list", "pkg verify", "pkg add", "pkg remove", "pkg update", "pkg install", "lsp"],
        "profiles": {name: len(data) for name, data in images.items()},
        "bytes": compiler.stat().st_size,
    }
    from test_lsp import verify_lsp
    result["lsp"] = verify_lsp(compiler, sandbox, library)
    if target == "windows":
        result["relocation"] = verify_pe_relocation(compiler, sandbox, library)
    return result, compiler
