"""Exercise the standalone CLI with no reference executable on PATH."""

import json
import os
import shutil
from pathlib import Path
import struct
import subprocess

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
    assert cli("fmt", "--stdin") == ""
    cli("new", "New project", "--template", "basic")
    assert cli("run", "New project/main.tri").strip() == "Hello, TRIPOL!"
    assert invoke([compiler, "new", "New project"], cwd=sandbox, isolated=True).returncode != 0

    program = sandbox / "main.tri"
    program.write_text(
        'import tripol.math\n'
        'func unused()->string {return "unreachable routine"}\n'
        'func inc(n:int)->int {return n+1}\n'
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
        "try {show 9223372036854775807+1} catch code {show code}\n"
        "value=9223372036854775807\ntry {show value+1} catch code {show code}\n",
        encoding="utf-8",
    )
    for profile in ("balanced", "fast"):
        assert cli("run", "--profile", profile) == "10\n10\n"

    program.write_text("show 42\n", encoding="utf-8")
    assert "Runs: 2" in cli("bench", "--runs", "2")
    program.write_text("import tripol.process\nprocess.exit(37)\n", encoding="utf-8")
    assert invoke([compiler, "run", "--stdlib", library], cwd=sandbox, isolated=True).returncode == 37
    for args in (("build", "--target", "wasm"), ("build", "--profile", "unknown"),
                 ("build", "--output"), ("bench", "--runs", "abc"), ("lsp",)):
        assert invoke([compiler, *args], cwd=sandbox, isolated=True).returncode == 101
    program.write_text("func dead()->int {return false}\nshow 42\n", encoding="utf-8")
    outcome = invoke([compiler, "build"], cwd=sandbox, isolated=True)
    assert outcome.returncode == 101 and "main.tri:1:" in outcome.stdout
    result = {
        "commands": ["build", "check", "run", "compile-report", "bench", "new basic", "libs", "docs", "fmt"],
        "profiles": {name: len(data) for name, data in images.items()},
        "bytes": compiler.stat().st_size,
    }
    if target == "windows":
        result["relocation"] = verify_pe_relocation(compiler, sandbox, library)
    return result, compiler
