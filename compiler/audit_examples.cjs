'use strict';

// Exercise the documented examples through the native compiler and the
// reference compiler. Native-only samples are compiled for the host but
// require independent runtime evidence.
const fs = require('node:fs');
const subprocess = require('node:child_process');
const os = require('node:os');
const path = require('node:path');
const vm = require('node:vm');
const { publicSignatures } = require('../cmd/tripol-web/api-signatures.cjs');

const [candidatePath, referencePath, sitePath, siteRevision, reportPath] = process.argv.slice(2);
if (!candidatePath || !referencePath || !sitePath || !siteRevision || !reportPath) {
  console.error('Usage: node compiler/audit_examples.cjs NATIVE REFERENCE SITE SITE_COMMIT REPORT.json');
  process.exit(2);
}
if (process.arch !== 'x64' || !['linux', 'win32'].includes(process.platform)) {
  throw Error('The example audit requires an x86-64 Linux or Windows host');
}

function invoke(program, args, cwd, env, input) {
  return subprocess.spawnSync(program, args, {
    cwd, env, input, encoding: 'utf8', timeout: 5000, maxBuffer: 512 * 1024, windowsHide: true,
  });
}

function shortDiagnostic(result) {
  return String(result.stdout || result.stderr || result.error || result.signal || '')
    .trim().split(/\r?\n/, 1)[0].slice(0, 512);
}

function normalize(output) {
  return output.replace(/\r\n/g, '\n');
}

function counter(output) {
  const value = normalize(output).trim();
  return /^[0-9]+$/.test(value) ? BigInt(value) : null;
}

function elapsed(output) {
  const lines = normalize(output).trimEnd().split('\n');
  return lines.length === 2 && lines[0] === '4950' && counter(lines[1]) !== null;
}

// The catalog still supplies the same programs. For runtime measurements
// compare their contracts and preserve the actual observations in the report.
const properties = new Map([
  ['time.now_ms', ['nonnegative monotonic clock reading', output => counter(output) !== null]],
  ['time.now_ns', ['nonnegative monotonic clock reading', output => counter(output) !== null]],
  ['profiler.elapsed', ['unchanged workload result and nonnegative duration', elapsed]],
  ['memory.used', ['positive live allocations within the arena capacity', output => {
    const value = counter(output);
    return value !== null && value > 0n && value <= 268435456n;
  }]],
]);

const native = path.resolve(candidatePath);
const reference = path.resolve(referencePath);
const library = path.join(__dirname, '..', 'stdlib');
const target = process.platform === 'win32' ? 'windows' : 'linux';
const extension = target === 'windows' ? '.exe' : '';
const context = vm.createContext({});
for (const filename of ['examples-r3.js', 'library-catalog-r6.1.js']) {
  const data = fs.readFileSync(path.join(sitePath, 'playground', filename), 'utf8');
  vm.runInContext(data, context, { filename, timeout: 5000 });
}

const workspace = fs.mkdtempSync(path.join(os.tmpdir(), 'tripol-api-examples-'));
const cleanEnv = {
  PATH: '', TRIPOL_NO_UPDATE: '1', TRIPOL_STDLIB: library,
  TEMP: workspace, TMP: workspace, TMPDIR: workspace,
};
if (target === 'windows') cleanEnv.SystemRoot = process.env.SystemRoot;
const rows = [];
const retired = new Set(["game","physics","particles","sprite","camera","animation","canvas"]);
const retiredExamples = [];
try {
  for (const module of context.TripolLibraries) {
    if (retired.has(module.name)) { retiredExamples.push({module:module.name,reason:'removed from standard library'}); continue; }
    const declared = publicSignatures(fs.readFileSync(path.join(library, module.name + '.tri'), 'utf8'), module.name);
    for (const example of [...module.functions, ...(module.methods || [])]) {
      const name = [module.name, example.receiver, example.name].filter(Boolean).join('.');
      const missingImport = [...String(example.source).matchAll(/\bimport\s+tripol\.(\w+)/g)].map(m=>m[1]).find(n=>retired.has(n));
      if (missingImport) { retiredExamples.push({name,reason:'uses removed '+missingImport}); continue; }
      const signatures=declared.get(name);
      if (!signatures) { retiredExamples.push({name,reason:'signature changed; website migration pending'}); continue; }
      const row = { name, declared_signatures: signatures.length };
      rows.push(row);
      const caseDir = fs.mkdtempSync(path.join(workspace, 'case-'));
      try {
        const source = path.join(caseDir, 'example.tri');
        const image = path.join(caseDir, 'native' + extension);
        const oracle = path.join(caseDir, 'reference' + extension);
        fs.writeFileSync(source, example.source);
        const emitted = invoke(native, ['build', source, '--profile', 'compact', '-o', image], caseDir, cleanEnv);
        row.build = emitted.status === 0 ? 'passed' : 'failed';
        if (row.build === 'failed') {
          row.diagnostic = shortDiagnostic(emitted).replace(caseDir, '<case>').replace(library, '<stdlib>');
          row.execution = 'not-built';
          continue;
        }
        if (example.native) {
          row.execution = 'native-only';
          continue;
        }
        const referenceBuild = invoke(reference, ['build', source, '--profile', 'compact', '-o', oracle], caseDir, cleanEnv);
        if (referenceBuild.status !== 0) {
          row.execution = 'reference-build-failed';
          row.diagnostic = shortDiagnostic(referenceBuild);
          continue;
        }
        const candidateDir = path.join(caseDir, 'candidate-run');
        const referenceDir = path.join(caseDir, 'reference-run');
        fs.mkdirSync(candidateDir);
        fs.mkdirSync(referenceDir);
        const input = example.input == null ? '' : String(example.input) + '\n';
        const actual = invoke(image, [], candidateDir, cleanEnv, input);
        const expected = invoke(oracle, [], referenceDir, cleanEnv, input);
        if (expected.status !== 0) {
          row.execution = 'reference-execution-failed';
          row.reference_status = expected.status;
          row.diagnostic = shortDiagnostic(expected);
        } else if (actual.status !== 0) {
          row.execution = 'execution-failed';
          row.exit_status = actual.status;
          row.diagnostic = shortDiagnostic(actual);
        } else if (properties.has(name)) {
          const [description, verify] = properties.get(name);
          row.property = description;
          row.output = actual.stdout.slice(0, 512);
          row.reference_output = expected.stdout.slice(0, 512);
          row.execution = verify(actual.stdout) && verify(expected.stdout) ? 'matched-property' : 'property-failed';
        } else if (normalize(actual.stdout) !== normalize(expected.stdout)) {
          row.execution = 'output-mismatch';
          row.output = actual.stdout.slice(0, 512);
          row.expected = expected.stdout.slice(0, 512);
        } else {
          row.execution = 'matched-reference';
        }
      } finally {
        fs.rmSync(caseDir, { recursive: true, force: true });
      }
    }
  }
} finally {
  fs.rmSync(workspace, { recursive: true, force: true });
}

const summary = { builds_passed: 0 };
for (const row of rows) {
  if (row.build === 'passed') summary.builds_passed++;
  summary[row.execution] = (summary[row.execution] || 0) + 1;
}
const report = { target, site_revision: siteRevision, examples: rows.length, summary, retired_examples: retiredExamples, rows };
fs.writeFileSync(reportPath, JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify({ target, examples: rows.length, ...summary }));
