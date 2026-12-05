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
            compiler_wasm = directory / "compiler.wasm"
            stdlib = files.parent / "stdlib"
            run([compiler, "build", files / "web_driver.tri", "--target", "wasm", "--stdlib", stdlib,
                 "-o", compiler_wasm], cwd=directory, isolated=True)
            source_text = ('import tripol.math\nimport "module.tri"\n'
                           'show f"Raíz {answer()}: {math.square(12)}"\n'
                           'try {throw 207} catch code {show code} finally {show "finally"}\n')
            (directory / "module.tri").write_text("func answer()=>2\n", encoding="utf-8")
            program = directory / "main.tri"
            program.write_text(source_text, encoding="utf-8")
            reference = directory / "reference.wasm"
            run([compiler, "build", program, "--target", "wasm", "--stdlib", stdlib, "-o", reference],
                cwd=directory, isolated=True)
            browser_compilation = page.evaluate(
                """async ({ driver, source, libraries, expected }) => {
                    const { compile, run } = TripolNativeWasmWorker;
                    const url = new URL('wasm-worker.js', location.href);
                    const bytes = Uint8Array.from(driver);
                    const imports = WebAssembly.Module.imports(new WebAssembly.Module(bytes));
                    const options = { modules: [['module.tri', 'func answer()=>2\\n']], libraries };
                    const checked = await compile(url, bytes, source, { ...options, mode: 'check' });
                    const built = await compile(url, bytes, source, options);
                    const output = await run(url, built.bytes);
                    const bad = await compile(url, bytes, 'show missing\\n', { mode: 'check' });
                    const outside = await compile(url, bytes, 'import "../stdlib/math.tri"\\n', options);
                    const controller = new AbortController();
                    const pending = compile(url, bytes, source, { ...options, signal: controller.signal });
                    controller.abort();
                    const aborted = await pending.then(() => false, error => error.name === 'AbortError');
                    return {
                        imports: imports.map(item => item.module + '.' + item.name),
                        checked: checked.ok, built: built.ok, output,
                        exactBytes: built.bytes.length === expected.length && built.bytes.every((v, i) => v === expected[i]),
                        diagnostic: bad.output, rejected: !bad.ok && !outside.ok, aborted,
                    };
                }""",
                {"driver": list(compiler_wasm.read_bytes()), "source": source_text,
                 "libraries": [["math.tri", (stdlib / "math.tri").read_text(encoding="utf-8")]],
                 "expected": list(reference.read_bytes())},
            )
            assert browser_compilation["imports"] == ["tripol.print", "tripol.read_line", "tripol.operation"]
            assert browser_compilation["checked"] and browser_compilation["built"] and browser_compilation["exactBytes"]
            assert browser_compilation["output"] == "Raíz 2: 144\n207\nfinally\n"
            assert browser_compilation["rejected"] and "Unknown variable missing" in browser_compilation["diagnostic"]
            assert browser_compilation["aborted"]
            syntax_example = files.parent / "examples" / "syntax_r4.tri"
            browser_syntax = page.evaluate(
                """async ({ driver, source }) => {
                    const { compile, run } = TripolNativeWasmWorker;
                    const url = new URL('wasm-worker.js', location.href);
                    const compiled = await compile(url, Uint8Array.from(driver), source);
                    if (!compiled.ok) throw Error(compiled.output);
                    return run(url, compiled.bytes);
                }""",
                {"driver": list(compiler_wasm.read_bytes()), "source": syntax_example.read_text(encoding="utf-8")},
            )
            assert browser_syntax == "[60, 80]\nAna Ana Luz\nAna\nEmail: Not set\n96 88\n"
            browser_bootstrap = page.evaluate(
                """async ({ driver, source, modules, libraries }) => {
                    const { compile } = TripolNativeWasmWorker;
                    const bytes = Uint8Array.from(driver);
                    const rebuilt = await compile(new URL('wasm-worker.js', location.href), bytes, source,
                                                  { modules, libraries, timeoutMs: 30000 });
                    if (!rebuilt.ok) throw Error(rebuilt.output);
                    return rebuilt.bytes.length === bytes.length && rebuilt.bytes.every((value, i) => value === bytes[i]);
                }""",
                {"driver": list(compiler_wasm.read_bytes()),
                 "source": (files / "web_driver.tri").read_text(encoding="utf-8"),
                 "modules": [[module.name, module.read_text(encoding="utf-8")] for module in files.glob("*.tri")
                             if module.name != "main.tri"],
                 "libraries": [[module.name, module.read_text(encoding="utf-8")] for module in stdlib.glob("*.tri")]},
            )
            assert browser_bootstrap
            print(json.dumps({"chromium": browser.version, "native_target": host,
                              "exact_output_bytes": len(native.stdout), "worker_cancellation": True,
                              "worker_timeout": True, "browser_compilation": True,
                              "browser_bootstrap_identical": browser_bootstrap, "syntax_r4": True,
                              "compiler_bytes": compiler_wasm.stat().st_size}))
            browser.close()


if __name__ == "__main__":
    main()
