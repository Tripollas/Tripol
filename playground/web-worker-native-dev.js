'use strict';

let assets;

async function loadCompiler() {
  if (!crypto.subtle) throw Error('The development compiler requires HTTPS or localhost');
  const base = new URL('engine-native-dev/', self.location.href);
  const manifestResponse = await fetch(new URL('manifest.json', base), { cache: 'no-store' });
  if (!manifestResponse.ok) throw Error('Development compiler unavailable');
  const manifest = await manifestResponse.json();
  if (manifest.engine !== 'tripol-development' || manifest.abi !== 1 || !/^[a-f0-9]{40}$/.test(manifest.commit)) {
    throw Error('Invalid development compiler manifest');
  }
  function asset(name) { return new URL(name + '?v=' + manifest.commit, base); }
  async function read(name, limit) {
    const response = await fetch(asset(name));
    if (!response.ok) throw Error('Missing compiler asset ' + name);
    const bytes = new Uint8Array(await response.arrayBuffer());
    if (bytes.length > limit) throw Error('Development compiler asset exceeds its limit');
    const digest = await crypto.subtle.digest('SHA-256', bytes);
    const sha256 = Array.from(new Uint8Array(digest), value => value.toString(16).padStart(2, '0')).join('');
    if (sha256 !== manifest.files?.[name]) throw Error('Development compiler asset mismatch');
    return bytes;
  }
  const [compiler, stdlib] = await Promise.all([read('tripol-compiler.wasm', 1048576), read('libraries.json', 4 * 1048576)]);
  const libraries = Object.entries(JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(stdlib)));
  const count = manifest.library_count ?? 64;
  if (!Number.isInteger(count) || count < 1 || count > 64 ||
      libraries.length !== count || libraries.some(([name, source]) => !/^\w+\.tri$/.test(name) || typeof source !== 'string')) {
    throw Error('Invalid development standard libraries');
  }
  importScripts(asset('wasm-host.js').href);
  return { compiler, libraries, build: manifest.commit };
}

self.onmessage = async ({ data }) => {
  let output = '';
  const frames = [];
  function print(chunk) {
    if (output.length + chunk.length > 1048576) throw RangeError('TRIPOL output exceeds the worker limit');
    output += chunk;
  }
  try {
    const { compiler, libraries, build } = await (assets ??= loadCompiler());
    if (typeof data.source !== 'string' || data.source.length > 32768 || /[\0\uD800-\uDFFF]/u.test(data.source)) {
      throw TypeError('Invalid TRIPOL source');
    }
    const files = new Map(libraries.map(([name, source]) => ['/stdlib/' + name, source]));
    files.set('/project/main.tri', data.source);
    let binary;
    const started = performance.now();
    await TripolNativeWasm.run(compiler, print, {
      readLine: () => 'build', files,
      writeFile(name, bytes) {
        if (name !== '/output/program.wasm' || binary) throw Error('Unexpected compiler output');
        binary = bytes;
      },
    });
    const compileMs = performance.now() - started;
    if (!binary) throw Error(output.trim() || 'The development compiler produced no module');
    if (!WebAssembly.validate(binary)) throw Error('The development compiler produced an invalid module');
    output = '';
    const runStarted = performance.now();
    if (data.compileOnly) output = 'WebAssembly compiled: ' + binary.length + ' bytes\n';
    else {
      const lines = String(data.input ?? '').split(/\r?\n/);
      let input = 0;
      await TripolNativeWasm.run(binary, print, {
        readLine: () => lines[input++] ?? null,
        renderFrame: frame => frames.push(frame),
      });
    }
    const runMs = data.compileOnly ? 0 : performance.now() - runStarted;
    self.postMessage({ ok: true, output, frames, binary, compileMs, runMs, build },
      [binary.buffer, ...frames.map(frame => (frame.rgba ?? frame.vertices).buffer)]);
  } catch (error) {
    const message = String(error.message || error);
    self.postMessage({ ok: false, output: message === output.trim() ? '' : output, error: message });
  }
};
