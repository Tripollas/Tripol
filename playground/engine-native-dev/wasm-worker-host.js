"use strict";

async function runTripolWasmIsolated(workerURL, bytes, options = {}) {
  return (await executeTripolWasmIsolated(workerURL, bytes, options)).output;
}

async function executeTripolWasmIsolated(workerURL, bytes, options = {}) {
  const { lines = [] } = options;
  if (!Array.isArray(lines) || lines.length > 1024 || lines.some(line => typeof line !== "string" || line.length > 4097)) {
    throw RangeError("Invalid WebAssembly input");
  }
  return requestTripolWorker(workerURL, { bytes, lines }, options);
}

async function compileTripolWasmIsolated(workerURL, bytes, source, options = {}) {
  const { mode = "build", modules = [], libraries = [] } = options;
  if (mode !== "build" && mode !== "check") throw TypeError("Expected build or check");
  if (!Array.isArray(modules) || !Array.isArray(libraries) || modules.length + libraries.length >= 1024) {
    throw RangeError("Invalid browser workspace file count");
  }
  const entries = [];
  const names = new Set();
  const encoder = new TextEncoder();
  let size = 0;
  function file(root, name, content) {
    if (typeof name !== "string" || name.length > 4096 || !/^(?:[\w.-]+\/)*[\w.-]+\.tri$/.test(name) ||
        /(?:^|\/)\.{1,2}(?:\/|$)/.test(name) || typeof content !== "string" || /[\0\uD800-\uDFFF]/u.test(content)) {
      throw TypeError("Invalid browser workspace file");
    }
    const path = root + name;
    if (names.has(path) || content.length > 4 * 1048576) throw RangeError("Invalid browser workspace file size or duplicate path");
    const length = encoder.encode(content).length;
    size += length;
    if (length > 4 * 1048576 || size > 8 * 1048576) throw RangeError("Browser workspace exceeds its byte limit");
    names.add(path);
    entries.push([path, content]);
  }
  file("/project/", "main.tri", source);
  for (const [name, content] of modules) file("/project/", name, content);
  for (const [name, content] of libraries) file("/stdlib/", name, content);
  return requestTripolWorker(workerURL, { bytes, request: { mode, entries } }, options);
}

function requestTripolWorker(workerURL, request, { timeoutMs = 5000, signal } = {}) {
  if (!Number.isInteger(timeoutMs) || timeoutMs < 1 || timeoutMs > 60000) throw RangeError("Invalid execution timeout");
  if (!(request.bytes instanceof Uint8Array) || request.bytes.byteLength > 8 * 1048576) throw RangeError("Invalid WebAssembly module size");
  if (signal?.aborted) throw new DOMException("TRIPOL execution cancelled", "AbortError");
  const worker = new Worker(workerURL);
  return new Promise((resolve, reject) => {
    function finish(error, output) {
      clearTimeout(timer);
      signal?.removeEventListener("abort", cancel);
      worker.terminate();
      if (error) reject(error);
      else resolve(output);
    }
    function cancel() { finish(new DOMException("TRIPOL execution cancelled", "AbortError")); }
    const timer = setTimeout(() => finish(new Error("TRIPOL execution timed out")), timeoutMs);
    signal?.addEventListener("abort", cancel, { once: true });
    worker.onmessage = ({ data }) => finish(data.error ? new Error(data.error) : null, data);
    worker.onerror = event => finish(new Error(event.message || "TRIPOL worker failed"));
    try { worker.postMessage(request); }
    catch (error) { finish(error); }
  });
}
globalThis.TripolNativeWasmWorker = {
  run: runTripolWasmIsolated, execute: executeTripolWasmIsolated, compile: compileTripolWasmIsolated,
};
