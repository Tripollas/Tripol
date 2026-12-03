"use strict";
importScripts("wasm-host.js");

self.onmessage = async ({ data }) => {
  try {
    const { bytes, lines = [], request } = data;
    const chunks = [];
    let units = 0;
    let currentLine = 0;
    function print(chunk) {
      units += chunk.length;
      if (units > 1048576) throw RangeError("TRIPOL output exceeds the worker limit");
      chunks.push(chunk);
    }
    if (request) {
      const { mode, entries } = request;
      let emitted;
      await TripolNativeWasm.run(bytes, print, {
        readLine: () => mode,
        files: new Map(entries),
        writeFile(name, output) {
          if (mode !== "build" || name !== "/output/program.wasm" || emitted) throw Error("Unexpected compiler output");
          if (!WebAssembly.validate(output)) throw Error("Compiler emitted an invalid module");
          emitted = output;
        },
      });
      const output = chunks.join("");
      self.postMessage({ ok: mode === "check" ? output === "OK\n" : !!emitted, output, bytes: emitted },
        emitted ? [emitted.buffer] : []);
      return;
    }
    const frames = [];
    await TripolNativeWasm.run(bytes, print, {
      readLine: () => lines[currentLine++] ?? null,
      renderFrame: frame => frames.push(frame),
    });
    self.postMessage({ output: chunks.join(""), frames }, frames.map(frame => (frame.rgba ?? frame.vertices).buffer));
  } catch (error) {
    self.postMessage({ error: String(error.message || error) });
  }
};
