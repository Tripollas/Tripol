"use strict";

// Measure the self-hosted emitter against the current public Web Engine
// under the same input. Record each attempted example and diagnostic.
const fs = require("node:fs");
const path = require("node:path");
const os = require("node:os");
const cp = require("node:child_process");
const vm = require("node:vm");
const { createHash } = require("node:crypto");
const { Worker } = require("node:worker_threads");
const [compilerArg, siteArg, outputArg, webCompilerArg] = process.argv.slice(2);
if (!compilerArg || !siteArg || !outputArg) throw Error("Usage: audit_wasm_examples.cjs TRIPC GH_PAGES REPORT [WEB_COMPILER.wasm]");
const compiler = path.resolve(compilerArg);
const site = path.resolve(siteArg);
const catalog = vm.createContext({});
for (const file of ["examples-r3.js", "library-catalog-r6.1.js", "examples-v031.js"]) {
  vm.runInContext(fs.readFileSync(path.join(site, "playground", file), "utf8"), catalog, { filename: file, timeout: 2000 });
}
const examples = catalog.TripolCandidateExamples;
const equivalent = new Map(require("../docs/phase6-equivalence.json").playground
  .filter(row => row.status !== "retired").map(row => [row.current, row.index]));
if (examples.length !== equivalent.size) throw Error("Playground equivalence matrix is incomplete");
const engine = path.join(site, "playground/engine-r3");
require(path.join(engine, "wasm_exec.js"));
const reference = require(path.join(engine, "host-r3.js"));
const hostModule = path.join(__dirname, "wasm-host.js");
const { runTripolWasm } = require(hostModule);
const env = { ...process.env, PATH: "", TRIPOL_STDLIB: path.join(__dirname, "../stdlib"), TRIPOL_NO_UPDATE: "1" };
const webCompiler = webCompilerArg && fs.readFileSync(webCompilerArg);
const libraries = new Map(fs.readdirSync(env.TRIPOL_STDLIB).filter(name => name.endsWith('.tri')).map(name =>
  [`/stdlib/${name}`, fs.readFileSync(path.join(env.TRIPOL_STDLIB, name), 'utf8')]
));

function execute(bytes, input) {
  return new Promise(resolve => {
    const worker = new Worker(`
      const { parentPort, workerData } = require("node:worker_threads");
      const { runTripolWasm } = require(workerData.host);
      const chunks = [];
      const frames = [];
      let size = 0;
      runTripolWasm(workerData.bytes, text => {
        size += text.length;
        if (size > 1048576) throw Error("output limit");
        chunks.push(text);
      }, { readLine: () => workerData.lines.shift(), renderFrame: frame => frames.push(frame) }).then(
        () => parentPort.postMessage({ output: chunks.join(""), frames }),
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

function graphicsDigest(frames) {
  return frames.map(frame => {
    const array = frame.rgba ?? frame.vertices;
    const data = Buffer.from(array.buffer, array.byteOffset, array.byteLength);
    return [frame.kind, frame.width, frame.height, frame.title, frame.delay, frame.background ?? null,
      createHash('sha256').update(data).digest('hex')];
  });
}

async function compileInWasm(source) {
  const files = new Map(libraries);
  files.set('/project/main.tri', source);
  let binary;
  const diagnostic = await runTripolWasm(webCompiler, null, {
    readLine: () => 'build', files,
    writeFile(name, bytes) {
      if (binary || name !== '/output/program.wasm') throw Error('Unexpected compiler output');
      binary = bytes;
    },
  });
  return { binary, diagnostic };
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
      const metadata = catalog.TripolCandidateExampleMeta[index];
      const referenceSource = catalog.TripolExamples[equivalent.get(index)][2];
      let previous;
      if (metadata.native) row.reference = "native-only";
      else try {
        const emitted = tripolCompileWeb(referenceSource);
        if (!emitted.ok) throw Error(emitted.error);
        previous = reference.execute(emitted.wasm, { input: input || "" });
        if (metadata.source === "graphics" && previous.frames.length) row.reference = "expected-graphics";
        else row.reference = previous.output === expected ? "expected-output" : "catalog-mismatch";
      } catch (error) {
        row.reference = "rejected";
        row.reference_diagnostic = String(error.message).slice(0, 240);
      }
      const program = path.join(work, "case.tri");
      const binary = path.join(work, "case.wasm");
      fs.writeFileSync(program, source);
      fs.rmSync(binary, { force: true });
      let compiled;
      let diagnostic = '';
      if (metadata.native) {
        const application = path.join(work, os.platform() === 'win32' ? 'case.exe' : 'case');
        fs.rmSync(application, { force: true });
        const native = cp.spawnSync(compiler, ['build', program, '-o', application], { env, cwd: work, encoding: 'utf8', timeout: 5000 });
        if (native.status === 0) { row.candidate = 'native-only'; continue; }
        diagnostic = native.stdout || native.stderr || native.error;
      } else if (webCompiler) {
        try { ({ binary: compiled, diagnostic } = await compileInWasm(source)); }
        catch (error) { diagnostic = error.message; }
      } else {
        const generated = cp.spawnSync(compiler, ["build", program, "--target", "wasm", "-o", binary], {
          env, cwd: work, encoding: "utf8", timeout: 5000,
        });
        if (generated.status === 0) compiled = fs.readFileSync(binary);
        else diagnostic = generated.stdout || generated.stderr || generated.error;
      }
      if (!compiled) {
        row.candidate = "compile-rejected";
        row.diagnostic = String(diagnostic).replaceAll(work, "<case>")
          .replaceAll(env.TRIPOL_STDLIB, "<stdlib>").replaceAll('/project/', '<case>/')
          .replaceAll('/stdlib/', '<stdlib>/').trim().slice(0, 240);
        continue;
      }
      const result = await execute(compiled, input);
      if (result.failure) {
        row.candidate = "runtime-rejected";
        row.diagnostic = result.failure;
      } else if (previous === undefined) {
        row.candidate = "reference-unavailable";
        row.output = result.output.slice(0, 240);
      } else if (result.output === previous.output && JSON.stringify(graphicsDigest(result.frames)) === JSON.stringify(graphicsDigest(previous.frames))) {
        row.candidate = "matched";
        if (result.frames.length) row.frames = result.frames.length;
      } else {
        row.candidate = "different-output";
        row.output = result.output.slice(0, 240);
        row.reference_output = previous.output.slice(0, 240);
        if (result.frames.length || previous.frames.length) {
          row.frames = result.frames.length;
          row.reference_frames = previous.frames.length;
        }
      }
    }
  } finally {
    fs.rmSync(work, { recursive: true, force: true });
  }
  const counts = {};
  for (const row of rows) counts[row.candidate] = (counts[row.candidate] || 0) + 1;
  fs.writeFileSync(outputArg, JSON.stringify({ total: rows.length, compiler: webCompiler ? 'wasm' : 'native', counts, rows }, null, 2) + "\n");
  console.log(JSON.stringify({ total: rows.length, counts }));
  if (rows.length !== equivalent.size) throw Error("Expected every in-scope Playground example");
}

audit().catch(error => { console.error(error); process.exitCode = 1; });
