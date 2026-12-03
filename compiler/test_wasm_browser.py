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
            infinite = directory / "infinite.tri"
            infinite.write_text("while true {}\n", encoding="utf-8")
            spin = directory / "infinite.wasm"
            run([compiler, "build", infinite, "-o", spin, "--target", "wasm"], cwd=directory, isolated=True)
            files = Path(__file__).parent
            routes = {"wasm-host.js", "wasm-worker.js", "wasm-worker-host.js"}

            def serve(route):
                name = route.request.url.rsplit("/", 1)[-1]
                if name in routes:
                    route.fulfill(path=str(files / name), content_type="application/javascript")
                elif name == "":
                    route.fulfill(body="<script src='/wasm-worker-host.js'></script>", content_type="text/html")
                else:
                    route.abort()

            page.route("http://tripol.test/**", serve)
            page.goto("http://tripol.test/")
            worker = page.evaluate(
                """async ({ bytes, spin, lines }) => {
                    const { run } = TripolNativeWasmWorker;
                    const url = new URL('wasm-worker.js', location.href);
                    const complete = await run(url, Uint8Array.from(bytes), { lines });
                    const timedOut = await run(url, Uint8Array.from(spin), { timeoutMs: 100 })
                        .then(() => false, err => err.message.includes("timed out"));
                    const controller = new AbortController();
                    const request = run(url, Uint8Array.from(spin), { signal: controller.signal });
                    controller.abort();
                    const aborted = await request.then(() => false, err => err.name === "AbortError");
                    return { complete, timedOut, aborted };
                }""",
                {"bytes": list(wasm.read_bytes()), "spin": list(spin.read_bytes()), "lines": lines},
            )
            assert worker["complete"].encode() == native.stdout and worker["timedOut"] and worker["aborted"]
            print(json.dumps({"chromium": browser.version, "native_target": host,
                              "exact_output_bytes": len(native.stdout), "worker_cancellation": True,
                              "worker_timeout": True}))
            browser.close()


if __name__ == "__main__":
    main()
