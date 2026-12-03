"use strict";
importScripts("wasm-host.js");

self.onmessage = async ({ data }) => {
  try {
    const { bytes, lines = [] } = data;
    const chunks = [];
    let units = 0;
    let currentLine = 0;
    await TripolNativeWasm.run(bytes, chunk => {
      units += chunk.length;
      if (units > 1048576) throw RangeError("TRIPOL output exceeds the worker limit");
      chunks.push(chunk);
    }, { readLine: () => lines[currentLine++] ?? null });
    self.postMessage({ output: chunks.join("") });
  } catch (error) {
    self.postMessage({ error: String(error.message || error) });
  }
};
