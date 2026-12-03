"use strict";

// Measure the self-hosted emitter against the current public Web Engine
// under the same input. Record each attempted example and diagnostic.
const fs = require("node:fs");
const path = require("node:path");
const os = require("node:os");
const cp = require("node:child_process");
const vm = require("node:vm");
const { Worker } = require("node:worker_threads");
const [compilerArg, siteArg, outputArg] = process.argv.slice(2);
if (!compilerArg || !siteArg || !outputArg) throw Error("Usage: audit_wasm_examples.cjs TRIPC GH_PAGES REPORT");
const compiler = path.resolve(compilerArg);
const site = path.resolve(siteArg);
const catalog = vm.createContext({});
for (const file of ["examples-r3.js", "library-catalog-r6.1.js"]) {
  vm.runInContext(fs.readFileSync(path.join(site, "playground", file), "utf8"), catalog, { filename: file, timeout: 2000 });
}
const examples = catalog.TripolExamples;
const engine = path.join(site, "playground/engine-r3");
require(path.join(engine, "wasm_exec.js"));
const reference = require(path.join(engine, "host-r3.js"));
const hostModule = path.join(__dirname, "wasm-host.js");
const env = { ...process.env, PATH: "", TRIPOL_STDLIB: path.join(__dirname, "../stdlib"), TRIPOL_NO_UPDATE: "1" };

function execute(bytes, input) {
  return new Promise(resolve => {
    const worker = new Worker(`
      const { parentPort, workerData } = require("node:worker_threads");
      const { runTripolWasm } = require(workerData.host);
      const chunks = [];
      let size = 0;
      runTripolWasm(workerData.bytes, text => {
        size += text.length;
        if (size > 1048576) throw Error("output limit");
        chunks.push(text);
      }, { readLine: () => workerData.lines.shift() }).then(
        () => parentPort.postMessage({ output: chunks.join("") }),
        error => parentPort.postMessage({ failure: error.message })
      );
    `, {
      eval: true,
      workerData: { host: hostModule, bytes, lines: String(input || "").split(/\r?\n/) },
    });
    function finish(result) {
      clearTimeout(timer);
      void worker.terminate();
      resolve(result);
    }
    const timer = setTimeout(() => finish({ failure: "execution timeout" }), 2500);
    worker.once("message", finish);
    worker.once("error", error => finish({ failure: error.message }));
  });
}

async function audit() {
  const go = new Go();
  const { instance } = await WebAssembly.instantiate(fs.readFileSync(path.join(engine, "tripol-compiler.wasm")), go.importObject);
  void go.run(instance);
  const work = fs.mkdtempSync(path.join(os.tmpdir(), "tripol-wasm-audit-"));
  const rows = [];
  try {
    for (const [index, [name, , source, expected, input, category]] of examples.entries()) {
      const row = { index, name, category };
      rows.push(row);
      const metadata = catalog.TripolExampleMeta[index];
      let previous;
      if (metadata.native) row.reference = "native-only";
      else try {
        const emitted = tripolCompileWeb(source);
        if (!emitted.ok) throw Error(emitted.error);
        previous = reference.execute(emitted.wasm, { input: input || "" }).output;
        row.reference = previous === expected ? "expected-output" : "catalog-mismatch";
      } catch (error) {
        row.reference = "rejected";
        row.reference_diagnostic = String(error.message).slice(0, 240);
      }
      const program = path.join(work, "case.tri");
      const binary = path.join(work, "case.wasm");
      fs.writeFileSync(program, source);
      fs.rmSync(binary, { force: true });
      const generated = cp.spawnSync(compiler, ["build", program, "--target", "wasm", "-o", binary], {
        env, cwd: work, encoding: "utf8", timeout: 5000,
      });
      if (generated.status !== 0) {
        row.candidate = "compile-rejected";
        row.diagnostic = String(generated.stdout || generated.stderr || generated.error)
          .replaceAll(work, "<case>").replaceAll(env.TRIPOL_STDLIB, "<stdlib>").trim().slice(0, 240);
        continue;
      }
      if (metadata.native) { row.candidate = "native-only"; continue; }
      const result = await execute(fs.readFileSync(binary), input);
      if (result.failure) {
        row.candidate = "runtime-rejected";
        row.diagnostic = result.failure;
      } else if (previous === undefined) {
        row.candidate = "reference-unavailable";
        row.output = result.output.slice(0, 240);
      } else if (result.output === previous) row.candidate = "matched";
      else {
        row.candidate = "different-output";
        row.output = result.output.slice(0, 240);
        row.reference_output = previous.slice(0, 240);
      }
    }
  } finally {
    fs.rmSync(work, { recursive: true, force: true });
  }
  const counts = {};
  for (const row of rows) counts[row.candidate] = (counts[row.candidate] || 0) + 1;
  fs.writeFileSync(outputArg, JSON.stringify({ total: rows.length, counts, rows }, null, 2) + "\n");
  console.log(JSON.stringify({ total: rows.length, counts }));
  if (rows.length !== 331) throw Error("Expected all 331 public Playground examples");
}

audit().catch(error => { console.error(error); process.exitCode = 1; });
