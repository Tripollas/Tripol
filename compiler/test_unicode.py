"""Exercise both native backends with an empty PATH and byte-exact output."""

import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile


TEXTS = ["Hello, TRIPOL!", "¡Hola, TRIPOL!", "áéíóú", "Español, niño, corazón",
         "Português, ação", "你好", "日本語", "العربية", "Привет", "🚀", "👩🏽‍💻", "e\u0301", "",
         "a" * 1023 + "🚀" + "é" * 1300]
ERROR = "¡Error Unicode! Niño 🚀"
CONSOLE_TEXT = "Niño e\u0301 🚀"
PROFILES = ("compact", "balanced", "fast", "debug")
ENV = dict(os.environ, PATH="", TRIPOL_NO_UPDATE="1")


def run(argv, *, data=None, check=True, **kwargs):
    result = subprocess.run(argv, input=data, env=ENV, timeout=30, capture_output=True, **kwargs)
    if check:
        assert result.returncode == 0, (argv, result.returncode, result.stdout, result.stderr)
    return result


def build(compiler, source, output, target, profile):
    run([compiler, "build", source, "--target", target, "--profile", profile, "-o", output])
    return output


def source_file(directory, name, source, *, bom=False, crlf=False):
    path = directory / (name + ".tri")
    if crlf:
        source = source.replace("\n", "\r\n")
    path.write_bytes(source.encode("utf-8-sig" if bom else "utf-8"))
    return path


def check_redirected(image, output, data, expected, error=None):
    status = 12 if error else 0
    result = run([image], data=data, check=False)
    assert result.returncode == status and result.stdout == expected, (image, result)
    if error:
        assert result.stderr.endswith((": " + error + "\n").encode()), result.stderr
    else:
        assert result.stderr == b"", result.stderr
    data_file = output.with_suffix(".input")
    data_file.write_bytes(data)
    stderr = output.with_suffix(".error")
    with data_file.open("rb") as stdin, output.open("wb") as stdout, stderr.open("wb") as err:
        observed = subprocess.run([image], stdin=stdin, stdout=stdout, stderr=err, env=ENV, timeout=30)
    assert observed.returncode == status and output.read_bytes() == expected
    assert stderr.read_bytes() == result.stderr


def main(reference, native):
    host = platform.system().lower()
    cross = "windows" if host == "linux" else "linux"
    ext = ".exe" if host == "windows" else ""
    cross_ext = ".exe" if cross == "windows" else ".elf"
    with tempfile.TemporaryDirectory(prefix="tripol-unicode-") as folder:
        root = Path(folder).resolve()
        text = "// Português 你好 👩🏽‍💻\n" + "".join('show ' + json.dumps(s, ensure_ascii=False) + '\n' for s in TEXTS)
        source = source_file(root, "unicode", text, bom=True, crlf=True)
        echo = source_file(root, "input", 'show input()\nshow input()\n')
        diagnostic = source_file(root, "diagnostic", 'assert false,' + json.dumps(ERROR, ensure_ascii=False) + '\n')
        greeting = source_file(root, "greeting", 'show "¡Hola, TRIPOL!"\nshow "Español, niño, corazón"\nshow "你好"\nshow "🚀"\n')
        hello = source_file(root, "hello", 'show "Hello, TRIPOL!"\n')
        expected = ("\n".join(TEXTS) + "\n").encode()
        echo_texts = [CONSOLE_TEXT, "a" * 4092 + "🚀"]
        input_bytes = ("\r\n".join(echo_texts) + "\r\n").encode()
        echo_expected = ("\n".join(echo_texts) + "\n").encode()
        invalid = {
            "bad-lead": b'\xef\xbb\xbf// \xff\nshow "text"\n',
            "overlong": b'//\xc0\x80\nshow 1\n',
            "surrogate": b'show "\xed\xa0\x80"\n',
            "out-of-range": b'show "\xf4\x90\x80\x80"\n',
            "truncated": b'// \xf0\x9f',
            "utf16": b'\xff\xfe' + 'show 7\n'.encode('utf-16-le'),
            "embedded-nul": b'show "x\0y"\n',
        }
        report = {"host": host, "cross_target": cross, "profiles": list(PROFILES), "compilers": {}}
        for name, compiler in (("reference", reference), ("self", native)):
            measurements = {}
            for profile in PROFILES:
                binary = build(compiler, source, root / f"{name}-{profile}{ext}", host, profile)
                check_redirected(binary, root / f"{name}-{profile}.output", b"", expected)
                foreign = build(compiler, source, root / f"{name}-{profile}-cross{cross_ext}", cross, profile)
                payload = foreign.read_bytes()
                assert payload.startswith(b"MZ" if cross == "windows" else b"\x7fELF")
                assert "👩🏽‍💻".encode() in payload
                measurements[profile] = {"native_bytes": binary.stat().st_size, "cross_bytes": len(payload)}
            messages = build(compiler, diagnostic, root / f"{name}-stderr{ext}", host, "compact")
            check_redirected(messages, root / f"{name}-stderr.output", b"", b"", ERROR)
            reader = build(compiler, echo, root / f"{name}-input{ext}", host, "compact")
            check_redirected(reader, root / f"{name}-input.output", input_bytes, echo_expected)
            win_reader = reader if host == "windows" else build(
                compiler, echo, root / f"{name}-input-cross.exe", "windows", "compact")
            image = win_reader.read_bytes()
            assert b"WideCharToMultiByte\0" in image and b"GetACP\0" not in image, win_reader
            for case, payload in invalid.items():
                bad = root / f"{case}.tri"
                bad.write_bytes(payload)
                rejected = run([compiler, "check", bad], check=False)
                output = (rejected.stdout + rejected.stderr).decode("utf-8")
                assert rejected.returncode != 0 and bad.name in output and "UTF-8" in output, (name, case, output)
                if case == "bad-lead":
                    assert ':1:4' in output, output
            for target in ("linux", "windows"):
                binary = build(compiler, hello, root / f"{name}-hello-{target}.bin", target, "compact")
                measurements[f"hello_{target}_bytes"] = binary.stat().st_size
            if host == "windows":
                writer = build(compiler, greeting, root / f"{name}-console.exe", host, "compact")
                result = root / (name + "-console.json")
                helper = Path(__file__).with_name("windows_console_test.py").resolve()
                subprocess.run([sys.executable, helper, writer, reader, messages, result], env=ENV, timeout=60,
                               creationflags=subprocess.CREATE_NEW_CONSOLE, check=False)
                assert result.is_file(), "Private Windows console produced no report"
                console = json.loads(result.read_text(encoding="utf-8"))
                assert "error" not in console, console
                measurements["windows_console"] = console
            report["compilers"][name] = measurements
        print(json.dumps(report, ensure_ascii=True))


if __name__ == "__main__":
    main(*(Path(arg).resolve() for arg in sys.argv[1:]))
