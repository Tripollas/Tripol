"use strict";

const { spawn } = require("node:child_process");

function startLanguageServer(executable, onNotification, onLog, env = process.env, prefix = []) {
  const child = spawn(executable, [...prefix, "lsp"], {
    windowsHide: true,
    stdio: ["pipe", "pipe", "pipe"],
    env,
  });
  const pending = new Map();
  let buffer = Buffer.alloc(0);
  let width = 0;
  let nextId = 0;
  let disposed = false;

  function dispose(reason) {
    if (disposed) return;
    disposed = true;
    for (const finish of pending.values()) finish(undefined);
    pending.clear();
    child.kill();
    if (reason) onLog(reason);
  }

  function send(message) {
    if (disposed || !child.stdin.writable) return;
    const body = Buffer.from(JSON.stringify({ jsonrpc: "2.0", ...message }), "utf8");
    if (body.length > 1048576) return;
    child.stdin.write(Buffer.concat([Buffer.from(`Content-Length: ${body.length}\r\n\r\n`), body]));
  }

  function request(method, params, token) {
    if (disposed || token?.isCancellationRequested) return Promise.resolve(undefined);
    const id = ++nextId;
    return new Promise(resolve => {
      let subscription;
      const finish = value => {
        clearTimeout(timeout);
        subscription?.dispose();
        pending.delete(id);
        resolve(value);
      };
      const timeout = setTimeout(() => finish(undefined), 10000);
      pending.set(id, finish);
      subscription = token?.onCancellationRequested(() => {
        send({ method: "$/cancelRequest", params: { id } });
        finish(undefined);
      });
      send({ id, method, params });
    });
  }

  function onData(chunk) {
    if (disposed) return;
    buffer = Buffer.concat([buffer, chunk]);
    try {
      while (buffer.length) {
        if (!width) {
          const boundary = buffer.indexOf("\r\n\r\n");
          if (boundary < 0 && buffer.length <= 8192) return;
          if (boundary < 0 || boundary > 8192) throw Error("Invalid LSP response header");
          const match = /^Content-Length: ([0-9]+)$/i.exec(buffer.subarray(0, boundary).toString("ascii"));
          width = Number(match?.[1]);
          if (!width || width > 4 * 1048576) throw Error("Invalid LSP response size");
          buffer = buffer.subarray(boundary + 4);
        }
        if (buffer.length < width) return;
        const message = JSON.parse(buffer.subarray(0, width).toString("utf8"));
        buffer = buffer.subarray(width);
        width = 0;
        if (message.jsonrpc !== "2.0") throw Error("Invalid JSON-RPC response");
        if (message.method) onNotification(message.method, message.params);
        else pending.get(message.id)?.(message.result);
      }
    } catch (error) {
      dispose(error.message);
    }
  }

  child.stdout.on("data", onData);
  child.stderr.on("data", data => onLog(data.toString("utf8")));
  child.stdin.on("error", error => dispose(error.message));
  child.on("error", error => dispose(error.message));
  child.on("exit", code => dispose(`TRIPOL LSP exited (${code})`));
  const ready = request("initialize", {
    processId: process.pid,
    capabilities: { general: { positionEncodings: ["utf-16"] } },
  }).then(result => {
    if (!result) { dispose("TRIPOL LSP failed to initialize"); return false; }
    send({ method: "initialized", params: {} });
    return true;
  });
  return {
    ready,
    request,
    notify(method, params) { send({ method, params }); },
    dispose() { dispose(); },
  };
}

module.exports = { startLanguageServer };
