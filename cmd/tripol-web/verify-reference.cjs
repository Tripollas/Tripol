'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const cp = require('node:child_process');
const os = require('node:os');
const path = require('node:path');
const vm = require('node:vm');
require('./wasm_exec.js');
const host = require('./host-r3.js');

const [catalogPath, compilerPath, examplesPath, siteRef] = process.argv.slice(2);
const signatures = require('./api-signatures.cjs');
const compiler = path.resolve(compilerPath);
const environment = { ...process.env, TRIPOL_NO_UPDATE: '1' };

function native(args, cwd, options = {}) {
  return cp.spawnSync(compiler, args, {
    encoding: 'utf8', cwd, env: environment, timeout: 10000, ...options,
  });
}

function error(result) {
  return String(result.stderr || result.error || result.signal || '').trim().slice(0, 500);
}

async function main() {
  const context = vm.createContext({});
  if (examplesPath) {
    vm.runInContext(fs.readFileSync(examplesPath, 'utf8'), context, { timeout: 2000 });
  }
  vm.runInContext(fs.readFileSync(catalogPath, 'utf8'), context, { timeout: 2000 });
  const catalog = context.TripolCandidateLibraries || context.TripolLibraries;
  const go = new Go();
  const { instance } = await WebAssembly.instantiate(
    fs.readFileSync(path.join(__dirname, 'tripol-compiler.wasm')), go.importObject,
  );
  go.run(instance);
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'tripol-reference-'));
  const rows = [];
  const methods = [];
  const examples = [];
  function web(row, source, input, expected) {
    try {
      const result = tripolCompileWeb(source);
      if (!result.ok) throw Error(result.error);
      assert.ok(WebAssembly.validate(result.wasm), 'invalid WebAssembly');
      const actual = host.execute(result.wasm, { input: input || '' });
      row.web = 'executed';
      row.output = actual.output;
      if (expected != null && actual.output !== expected) row.web = 'output-mismatch';
    } catch (err) {
      row.web = 'error';
      row.webDiagnostic = String(err.message);
    }
  }
  try {
    const inventory = native(['libs'], dir);
    assert.equal(inventory.status, 0, error(inventory));
    const expectedCounts = new Map([...inventory.stdout.matchAll(/^tripol\.(\w+) \((\d+) functions\)$/gm)]
      .map(([, name, count]) => [name, Number(count)]));
    assert.equal(catalog.length, expectedCounts.size, 'catalog modules and compiler inventory differ');
    let signatureCount = 0;
    let developmentCount = 0;
    const development = JSON.parse(fs.readFileSync('docs/development-api.json','utf8'));
    const version = native(['--version'],dir);
    assert.equal(version.status,0,error(version));
    // A patch under development need not be the currently published release.
    // Keep checking the exact compiler version and all documented API signatures.
    const expectedVersion = development.candidate || development.published;
    assert.match(expectedVersion, /^\d+\.\d+\.\d+$/);
    assert.equal(version.stdout.trim(), 'TRIPOL ' + expectedVersion, 'Compiler version and development manifest disagree');
    const readSite = file => cp.execFileSync('git', ['show', `${siteRef}:${file}`], { encoding: 'utf8', maxBuffer: 4 * 1024 * 1024 });
    const reference = siteRef ? readSite('TRIPOL-AI.md') : null;
    if (reference !== null) assert.equal(reference, fs.readFileSync('TRIPOL-AI.md', 'utf8'), 'TRIPOL-AI.md differs between branches');
    const ai = reference !== null ? signatures.referenceSignatures(reference) : null;
    for (const lib of catalog) {
      const candidate = development.modules[lib.name];
      if (!candidate) assert.equal(lib.functions.length, expectedCounts.get(lib.name), lib.name);
      const module = native(['docs', lib.name], dir);
      assert.equal(module.status, 0, error(module));
      const names = [...new Set([...module.stdout.matchAll(/^func\s+(\w+)\s*\(/gm)]
        .map(m => m[1]).filter(name => !name.startsWith('__')))].sort();
      const publishedNames=Array.from(lib.functions,f=>f.name).sort();
      if (!candidate) assert.deepEqual(publishedNames,names,lib.name);
      else for (const name of publishedNames) assert.ok(names.includes(name), `Removed published function ${lib.name}.${name}`);
      const methodNames = [...new Set([...module.stdout.matchAll(/^func\s+(\w+)\.(\w+)\s*\(/gm)]
        .filter(m => !m[2].startsWith('__')).map(m => m[1] + '.' + m[2]))].sort();
      const documentedMethods = Array.from(lib.methods || [], f => f.receiver + '.' + f.name).sort();
      if (!candidate) assert.deepEqual(documentedMethods, methodNames, lib.name);
      else for (const name of documentedMethods) assert.ok(methodNames.includes(name), `Removed published method ${lib.name}.${name}`);
      const currentAPI = signatures.publicSignatures(module.stdout, lib.name);
      // The published reference is checked against its tagged source when
      // the active module already contains new development overloads.
      const publicAPI = candidate?.published_ref
        ? signatures.publicSignatures(cp.execFileSync(
          'git', ['show', candidate.published_ref + ':stdlib/' + lib.name + '.tri'], { encoding: 'utf8' }), lib.name)
        : currentAPI;
      if (candidate) {
        assert.equal(names.length,expectedCounts.get(lib.name),lib.name+' CLI function count');
        const referenceSource = candidate.source ? fs.readFileSync(candidate.source, 'utf8') : module.stdout;
        const developmentSource = candidate.extends_published ? module.stdout + '\n' + referenceSource : referenceSource;
        const developmentAPI = signatures.publicSignatures(developmentSource, lib.name);
        if (candidate.published_ref) {
          assert.deepEqual([...currentAPI.keys()].sort(), [...developmentAPI.keys()].sort(), lib.name + ' compiler inventory');
          for (const [name, variants] of currentAPI) {
            signatures.verifySignature(variants, developmentAPI.get(name).join('\n'), name, 'development compiler');
          }
        }
        for (const [name, variants] of publicAPI) {
          const available = developmentAPI.get(name);
          assert.ok(available, 'Removed published signature ' + name);
          const spellings = signatures.normalized(available.join('\n'));
          for (const variant of signatures.normalized(variants.join('\n'))) {
            assert.ok(spellings.includes(variant), 'Removed published overload ' + variant);
          }
        }
        const doc = fs.readFileSync(candidate.reference,'utf8');
        const declared = [...doc.matchAll(/^- `(func [^`]+)`$/gm)].map(m=>m[1]+' {}').join('\n');
        const candidateAPI=signatures.publicSignatures(declared,lib.name);
        assert.deepEqual([...candidateAPI.keys()].sort(),[...developmentAPI.keys()].sort(),lib.name+' development documentation inventory');
        const decode=s=>s.replace(/&(?:amp|lt|gt|quot|#39|#x27);/g,m=>({'&amp;':'&','&lt;':'<','&gt;':'>','&quot;':'"','&#39;':"'",'&#x27;':"'"})[m]);
        const preview=siteRef ? readSite(candidate.preview) : null;
        const previewSigs=preview===null ? null : signatures.publicSignatures([...preview.matchAll(/data-copy="(func [^"]+)"/g)].map(m=>decode(m[1])+' {}').join('\n'),lib.name);
        if(previewSigs!==null)assert.deepEqual([...previewSigs.keys()].sort(),[...developmentAPI.keys()].sort(),lib.name+' development preview inventory');
        for(const [name,expected] of developmentAPI){
          signatures.verifySignature(expected,candidateAPI.get(name).join('\n'),name,'development reference');
          if(previewSigs!==null)signatures.verifySignature(expected,previewSigs.get(name).join('\n'),name,'development preview');
          developmentCount+=expected.length;
        }
      }
      const html = siteRef ? signatures.htmlSignatures(readSite(`docs/libraries/${context.TripolCandidateLibraries && lib.name === "discord" ? "discord-v031" : lib.name}.html`), lib.name) : null;
      for (const f of [...lib.functions, ...(lib.methods || [])]) {
        const name = [lib.name, f.receiver, f.name].filter(Boolean).join('.');
        assert.ok(f.en && f.es && f.signature && f.source, `missing documentation: ${name}`);
        const expected = publicAPI.get(name);
        assert.ok(expected, `missing compiler signature for ${name}`);
        signatures.verifySignature(expected, f.signature, name, 'Playground');
        if (ai !== null) signatures.verifySignature(expected, ai.get(name), name, 'TRIPOL-AI.md');
        if (html !== null) signatures.verifySignature(expected, html.get(name), name, 'website');
        signatureCount += expected.length;
        const row = { name };
        const caseDir = fs.mkdtempSync(path.join(dir, 'case-'));
        const source = path.join(caseDir, 'example.tri');
        const output = path.join(caseDir, 'program');
        fs.writeFileSync(source, f.source);
        const target = f.native && f.target !== 'native' ? 'windows' : 'linux';
        const built = native(['build', source, '--target', target, '-o', output], caseDir);
        row.native = built.status === 0 ? 'compiled' : 'compile-error';
        if (built.status !== 0) row.nativeDiagnostic = error(built);
        fs.rmSync(caseDir, { recursive: true, force: true });
        if (f.native) row.web = 'native-only';
        else web(row, f.source, f.input, f.expected);
        (f.receiver ? methods : rows).push(row);
      }
    }
    for (const [index, example] of (context.TripolCandidateExamples || context.TripolExamples || []).entries()) {
      const [name, , source, expected, input] = example;
      const row = { index, name };
      if ((context.TripolCandidateExampleMeta || context.TripolExampleMeta)[index].native) row.web = 'native-only';
      else web(row, source, input, expected);
      examples.push(row);
    }
    console.log(`DEVELOPMENT API SIGNATURES ${developmentCount} verified variations`);
    console.log(`API SIGNATURES ${signatureCount} verified variations across ${rows.length + methods.length} entries`);
    const allRows = [...rows, ...methods];
    const summary = allRows.reduce((counts, row) => {
      for (const [kind, status] of Object.entries({ native: row.native, web: row.web })) {
        const key = kind + ' ' + status;
        counts[key] = (counts[key] || 0) + 1;
      }
      return counts;
    }, {});
    fs.writeFileSync(path.join(__dirname, 'reference-report.json'), JSON.stringify({
      developmentSignatures: developmentCount, modules: catalog.length, functions: rows.length, methods: methods.length, summary, rows, methodRows: methods, examples,
    }, null, 2));
    console.log('REFERENCE', `${rows.length} functions, ${methods.length} methods`, summary);
    const webOK = row => ['executed', 'native-only'].includes(row.web);
    console.log('PLAYGROUND', examples.filter(webOK).length + '/' + examples.length);
    return allRows.some(row => row.native !== 'compiled' || !webOK(row)) || !examples.every(webOK) ? 1 : 0;
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
}

main().then(code => process.exit(code), err => { console.error(err); process.exit(1); });
