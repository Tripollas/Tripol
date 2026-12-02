"""Compare the independent WASM backend with a native run in Chromium."""

import argparse
import json
from pathlib import Path
import platform
import subprocess
import tempfile

from playwright.sync_api import sync_playwright

from bootstrap import run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=Path)
    parser.add_argument("--chromium", type=Path, help="use a system Chromium executable")
    args = parser.parse_args()
    compiler = args.compiler.resolve()
    host = platform.system().lower()
    with tempfile.TemporaryDirectory(prefix="tripol-browser-wasm-") as work:
        directory = Path(work)
        source = directory / "reader.tri"
        source.write_text(
            'struct Box {value:string}\n'
            'func read_line(){input("¿Texto?")}\n'
            'func apply(callback:func()->string){Box(callback())}\n'
            'value=apply(&read_line)\n'
            'let saved:Box?=some(value)\n'
            'show saved.unwrap().value, len(input()), input()\n',
            encoding="utf-8",
        )
        wasm = directory / "reader.wasm"
        executable = directory / ("reader.exe" if host == "windows" else "reader")
        for target, output in (("wasm", wasm), (host, executable)):
            run([compiler, "build", source, "-o", output, "--target", target], cwd=directory, isolated=True)
        lines = ["\ufeffNiño e\u0301 你好 👩🏽‍💻", "a" * 4092 + "🚀"]
        native = subprocess.run([executable], input=("\r\n".join(lines) + "\r\n").encode(),
                                cwd=directory, capture_output=True, timeout=10, check=True)

        with sync_playwright() as playwright:
            options = {"executable_path": str(args.chromium.resolve())} if args.chromium else {}
            browser = playwright.chromium.launch(**options)
            page = browser.new_page()
            page.add_script_tag(path=Path(__file__).with_name("wasm-host.js"))
            output = page.evaluate(
                """async ({ bytes, lines }) => {
                    const log = [];
                    const wasm = Uint8Array.from(bytes);
                    if (!WebAssembly.validate(wasm)) throw Error('Invalid module');
                    await TripolNativeWasm.run(wasm, text => log.push(text), {
                        readLine() {
                            if (!log.length) throw Error('The prompt must precede input');
                            return lines.shift();
                        }
                    });
                    return log.join('');
                }""",
                {"bytes": list(wasm.read_bytes()), "lines": lines},
            )
            assert output.encode() == native.stdout
            print(json.dumps({"chromium": browser.version, "native_target": host, "exact_output_bytes": len(native.stdout)}))
            browser.close()


if __name__ == "__main__":
    main()
