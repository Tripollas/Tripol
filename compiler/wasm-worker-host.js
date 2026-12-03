"use strict";

async function runTripolWasmIsolated(workerURL, bytes, options = {}) {
  const { lines = [], timeoutMs = 5000, signal } = options;
  if (!Number.isInteger(timeoutMs) || timeoutMs < 1 || timeoutMs > 60000) throw RangeError("Invalid execution timeout");
  if (!(bytes instanceof Uint8Array) || bytes.byteLength > 8 * 1048576) throw RangeError("Invalid WebAssembly module size");
  if (!Array.isArray(lines) || lines.length > 1024 || lines.some(line => typeof line !== "string" || line.length > 4097)) {
    throw RangeError("Invalid WebAssembly input");
  }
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
    worker.onmessage = ({ data }) => finish(data.error ? new Error(data.error) : null, data.output);
    worker.onerror = event => finish(new Error(event.message || "TRIPOL worker failed"));
    try { worker.postMessage({ bytes, lines }); }
    catch (error) { finish(error); }
  });
}
globalThis.TripolNativeWasmWorker = { run: runTripolWasmIsolated };
