'use strict';

// Host for modules emitted by the TRIPOL-written compiler. Programs start
// explicitly so imported print calls can read the instance's exported memory.
async function runTripolWasm(bytes, write, { readLine } = {}) {
  const output = [];
  const decoder = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true });
  const decimal = new DataView(new ArrayBuffer(8));
  let memory;
  let pendingLine;

  function print(kind, value, delimiter) {
    let text;
    if (kind === 1) text = value.toString();
    else if (kind === 2) text = value === 0n ? 'false' : 'true';
    else if (kind === 5) {
      decimal.setBigInt64(0, value, true);
      const scaled = decimal.getFloat64(0, true) * 1000000;
      if (!Number.isFinite(scaled)) throw RangeError('Decimal cannot be printed');
      const truncated = Math.trunc(scaled);
      const fraction = Math.abs(scaled - truncated);
      const rounded = fraction > 0.5 || (fraction === 0.5 && truncated % 2 !== 0)
        ? truncated + Math.sign(scaled) : truncated;
      if (rounded <= -9223372036854775808 || rounded >= 9223372036854775808) {
        throw RangeError('Decimal cannot be printed');
      }
      const digits = BigInt(Math.abs(rounded)).toString().padStart(7, '0');
      text = (rounded < 0 ? '-' : '') + digits.slice(0, -6) + '.' + digits.slice(-6);
    } else {
      const view = new DataView(memory.buffer);
      if (value < 0n || value > BigInt(view.byteLength - 8)) throw RangeError('Invalid memory reference');
      const pointer = Number(value);
      const length = view.getBigUint64(pointer, true);
      const available = BigInt(view.byteLength - pointer - 8);
      if (kind === 3 && length <= available) {
        text = decoder.decode(new Uint8Array(memory.buffer, pointer + 8, Number(length)));
      } else if ((kind === 6 || kind === 7) && length <= available / 8n) {
        const entries = [];
        for (let i = 0; i < Number(length); i++) entries.push(view.getBigInt64(pointer + 8 + i * 8, true));
        text = '[' + entries.join(', ') + ']';
      } else throw RangeError('Invalid printable value');
    }
    const chunk = text + String.fromCharCode(delimiter);
    if (write) write(chunk);
    else output.push(chunk);
  }

  // The first call measures one line. The second copies the same bytes into
  // the module's allocation. The callback returns a line without LF or null
  // at EOF. With no input callback, input() behaves like an empty stream.
  function read_line(destination, length) {
    if (destination === 0 && length === 0) {
      const line = readLine ? readLine() ?? '' : '';
      if (typeof line !== 'string' || /[\0\n\uD800-\uDFFF]/u.test(line)) {
        throw TypeError('readLine must return one Unicode line or null');
      }
      if (line.length > 4097) throw RangeError('Input exceeds 4096 UTF-8 bytes');
      pendingLine = new TextEncoder().encode(line.endsWith('\r') ? line.slice(0, -1) : line);
      if (pendingLine.length > 4096) throw RangeError('Input exceeds 4096 UTF-8 bytes');
      return pendingLine.length;
    }
    if (!pendingLine || length !== pendingLine.length || destination < 0 ||
        destination > memory.buffer.byteLength - length) throw RangeError('Invalid input buffer');
    new Uint8Array(memory.buffer, destination, length).set(pendingLine);
    pendingLine = undefined;
    return length;
  }

  const { instance } = await WebAssembly.instantiate(bytes, { tripol: { print, read_line } });
  memory = instance.exports.memory;
  instance.exports._start();
  return output.join('');
}

if (typeof module !== 'undefined') module.exports = { runTripolWasm };
else globalThis.TripolNativeWasm = { run: runTripolWasm };
