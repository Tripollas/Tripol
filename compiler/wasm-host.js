'use strict';

// Host for modules emitted by the TRIPOL-written compiler. Programs start
// explicitly so imported print calls can read the instance's exported memory.
async function runTripolWasm(bytes, write, { readLine, files, writeFile, renderFrame } = {}) {
  const output = [];
  const decoder = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true });
  const byteDecoder = new TextDecoder('windows-1252');
  const decimal = new DataView(new ArrayBuffer(8));
  const encoder = new TextEncoder();
  const maxArray = 4194304n;
  const maxSourceBytes = 4 * 1048576;
  let memory;
  let allocate;
  let pendingLine;
  let windowState;
  let frameBytes = 0;
  const frames = [];

  function span(pointer, stride) {
    const view = new DataView(memory.buffer);
    if (pointer < 0n || pointer > BigInt(view.byteLength - 8)) throw RangeError('Invalid memory reference');
    const header = Number(pointer);
    const start = header + 8;
    const length = view.getBigUint64(header, true);
    if (length > BigInt(Math.floor((view.byteLength - start) / stride))) throw RangeError('Invalid value length');
    return { view, start, length: Number(length) };
  }

  function bytesAt(pointer, limit = 65535) {
    const { view, start, length } = span(pointer, 1);
    if (length > limit) throw RangeError(`Byte string exceeds ${limit} bytes`);
    return new Uint8Array(view.buffer, start, length);
  }

  function storeText(text) {
    return storeBytes(encoder.encode(text));
  }

  function storeBytes(bytes, limit = 65535) {
    if (bytes.length > limit) throw RangeError(`Byte string exceeds ${limit} bytes`);
    const address = allocate(BigInt(bytes.length + 8));
    const { buffer } = memory;
    new DataView(buffer).setBigUint64(Number(address), BigInt(bytes.length), true);
    new Uint8Array(buffer, Number(address) + 8, bytes.length).set(bytes);
    return address;
  }

  function newList(capacity) {
    if (capacity < 0n || capacity > maxArray) throw RangeError('List capacity out of bounds');
    const handle = allocate(16n);
    const backing = allocate((capacity + 1n) * 8n);
    const view = new DataView(memory.buffer);
    view.setBigUint64(Number(handle), capacity, true);
    view.setBigUint64(Number(handle) + 8, backing, true);
    view.setBigUint64(Number(backing), 0n, true);
    return handle;
  }

  function listAt(handle) {
    const { view, start, length: capacity } = span(handle, 8);
    if (start + 8 > view.byteLength || capacity > Number(maxArray)) throw RangeError('Invalid list handle');
    const backing = view.getBigUint64(start, true);
    const array = span(backing, 8);
    if (array.length > capacity || capacity > Math.floor((view.byteLength - array.start) / 8)) {
      throw RangeError('Invalid list backing store');
    }
    return { ...array, capacity };
  }

  function appendList(handle, value) {
    const array = listAt(handle);
    let { view, start } = array;
    const { length, capacity } = array;
    if (length === capacity) {
      if (BigInt(capacity) >= maxArray) throw RangeError('List capacity out of bounds');
      const grown = Math.min(Number(maxArray), Math.max(1, capacity * 2));
      const next = allocate(BigInt(grown + 1) * 8n);
      const { buffer } = memory;
      new Uint8Array(buffer).copyWithin(Number(next) + 8, start, start + length * 8);
      start = Number(next) + 8;
      view = new DataView(buffer);
      view.setBigUint64(Number(handle), BigInt(grown), true);
      view.setBigUint64(Number(handle) + 8, next, true);
    }
    view.setBigInt64(start + length * 8, value, true);
    view.setBigUint64(start - 8, BigInt(length + 1), true);
    return BigInt(length + 1);
  }

  function compareText(left, right) {
    const a = bytesAt(left);
    const b = bytesAt(right);
    const size = Math.min(a.length, b.length);
    for (let i = 0; i < size; i++) if (a[i] !== b[i]) return a[i] - b[i];
    return a.length - b.length;
  }

  function listOperation(code, handle, arg, item, element) {
    if (code === 43) return appendList(handle, arg);
    const { view, start, length } = listAt(handle);
    const address = index => start + index * 8;
    const get = index => view.getBigInt64(address(index), true);
    const set = (index, value) => view.setBigInt64(address(index), value, true);
    const setLength = size => view.setBigUint64(start - 8, BigInt(size), true);
    function remove(index) {
      const value = get(index);
      new Uint8Array(view.buffer).copyWithin(address(index), address(index + 1), address(length));
      setLength(length - 1);
      return value;
    }
    if (code >= 42 && code <= 45) {
      if (arg < 0n || arg >= BigInt(length)) throw RangeError('List index out of bounds');
      const index = Number(arg);
      if (code === 42) return get(index);
      if (code === 44) { set(index, item); return item; }
      return remove(index);
    }
    if (code === 46) { setLength(0); return 0n; }
    if (code === 48) {
      if (length > 4096) throw RangeError('List sort exceeds 4096 entries');
      const values = Array.from({ length }, (_, index) => get(index));
      values.sort(element === 3n ? compareText : (a, b) => a < b ? -1 : a > b ? 1 : 0);
      values.forEach((value, index) => set(index, value));
      return BigInt(length);
    }
    for (let i = 0; i < length; i++) {
      const value = get(i);
      if (element === 3n ? compareText(value, arg) === 0 : value === arg) {
        if (code === 49) remove(i);
        return 1n;
      }
    }
    return 0n;
  }

  function parseInteger(text) {
    const match = /^([+-]?)(\d+)$/.exec(text);
    if (!match || match[0].length !== text.length) throw RangeError('Expected a signed decimal integer');
    const magnitude = match[2].replace(/^0+/, '');
    if (magnitude.length > 19) throw RangeError('Integer outside int64 range');
    const value = BigInt(match[1] + (magnitude || '0'));
    if (BigInt.asIntN(64, value) !== value) throw RangeError('Integer outside int64 range');
    return value;
  }

  function badUtf8(input) {
    for (let i = 0; i < input.length;) {
      const first = input[i];
      if (first !== 0 && first < 128) { i++; continue; }
      const width = first >= 194 && first <= 223 ? 2 : first >= 224 && first <= 239 ? 3 : first >= 240 && first <= 244 ? 4 : 0;
      if (!width || width > input.length - i) return i;
      const low = first === 224 ? 160 : first === 240 ? 144 : 128;
      const high = first === 237 ? 159 : first === 244 ? 143 : 191;
      if (input[i + 1] < low || input[i + 1] > high) return i;
      for (let j = 2; j < width; j++) if (input[i + j] < 128 || input[i + j] > 191) return i;
      i += width;
    }
    return -1;
  }

  function virtualPath(value) {
    const name = decoder.decode(bytesAt(value));
    if (!/^\/[A-Za-z0-9_./-]+$/.test(name) || name.length > 4096 || name.includes('//') || /(?:^|\/)\.{1,2}(?:\/|$)/.test(name)) {
      throw RangeError('Invalid virtual file path');
    }
    return name;
  }

  function fileOperation(code, path, payload) {
    const name = virtualPath(path);
    const source = files?.get(name);
    const directory = source === undefined && files && [...files.keys()].some(entry => entry.startsWith(name.replace(/\/$/, '') + '/'));
    if (code === 60) return storeText(source !== undefined || directory ? name : '');
    if (code === 61) {
      if (typeof source !== 'string') throw Error('File is absent from the browser workspace');
      return storeBytes(encoder.encode(source), maxSourceBytes);
    }
    if (code === 163) return source !== undefined ? 2n : directory ? 1n : 0n;
    if (!writeFile) throw Error('The host does not accept emitted files');
    const array = span(payload, 8);
    if (array.length > 1048576) throw RangeError('Emitted WebAssembly exceeds 1 MiB');
    const result = new Uint8Array(array.length);
    for (let i = 0; i < result.length; i++) {
      const item = array.view.getBigUint64(array.start + i * 8, true);
      if (item > 255n) throw RangeError('Expected an emitted byte');
      result[i] = Number(item);
    }
    writeFile(name, result);
    return BigInt(result.length);
  }

  function graphicsOperation(code, a, b, c) {
    if (code === 165) {
      if (windowState) return 0n;
      if (b < 1n || b > 512n || c < 1n || c > 512n) throw RangeError('Web graphics dimensions: 1–512 pixels');
      windowState = { title: decoder.decode(bytesAt(a)).slice(0, 128), width: Number(b), height: Number(c) };
      return 1n;
    }
    if (code === 166) return windowState ? 1n : 0n;
    if (code === 169) {
      const open = !!windowState;
      windowState = undefined;
      return open ? 1n : 0n;
    }
    if (!windowState) return 0n;
    const { title, width, height, mode } = windowState;
    const kind = code === 167 ? 'rgb' : 'triangles';
    if (mode && mode !== kind) throw RangeError('Do not mix graphics presenters');
    const { view, start, length } = span(a, 8);
    function value(index, minimum, maximum) {
      const value = view.getBigInt64(start + index * 8, true);
      if (value < minimum || value > maximum) throw RangeError('Invalid graphics value');
      return Number(value);
    }
    if (frames.length >= 120 || frameBytes + length * 4 > 16 * 1048576) throw RangeError('Graphics preview exceeds 120 frames or 16 MiB');
    const frame = { kind, width, height, title, delay: 16 };
    if (kind === 'rgb') {
      if (b !== BigInt(width) || c !== BigInt(height) || length !== width * height) throw RangeError('Invalid graphics framebuffer dimensions');
      frame.rgba = new Uint8Array(length * 4);
      for (let i = 0; i < length; i++) {
        const rgb = value(i, 0n, 0xffffffn);
        const pixel = i * 4;
        frame.rgba[pixel] = rgb >>> 16;
        frame.rgba[pixel + 1] = rgb >>> 8;
        frame.rgba[pixel + 2] = rgb;
        frame.rgba[pixel + 3] = 255;
      }
    } else {
      if (b < 0n || b > 0xffffffn || length % 9 || length > 9000) throw RangeError('Invalid triangle array or background');
      frame.background = Number(b);
      frame.vertices = Int32Array.from({ length }, (_, i) => i % 3 === 2 ? value(i, 0n, 0xffffffn) : value(i, -1000n, 1000n));
    }
    windowState.mode = kind;
    frames.push(frame);
    frameBytes += length * 4;
    return 1n;
  }

  function operation(code, a, b, c, d) {
    if (code === 30) return newList(a);
    if (code >= 42 && code <= 49) return listOperation(code, a, b, c, d);
    if (code === 51) return storeText(a.toString());
    if (code === 56 || code === 57 || code === 58) {
      // Windows-1252 maps each byte to one distinct code unit. String offsets
      // therefore remain byte offsets, even for slices through UTF-8 sequences.
      const source = byteDecoder.decode(bytesAt(a, maxSourceBytes));
      const needle = byteDecoder.decode(bytesAt(b));
      if (code === 56) return source.startsWith(needle) ? 1n : 0n;
      if (code === 57) return source.endsWith(needle) ? 1n : 0n;
      return BigInt(source.indexOf(needle));
    }
    if ((code >= 60 && code <= 62) || code === 145 || code === 163) return fileOperation(code, a, b);
    if (code === 64) {
      if (a <= 0n || a > 0x10ffffn || (a >= 0xd800n && a <= 0xdfffn)) throw RangeError('Invalid Unicode scalar');
      return storeText(String.fromCodePoint(Number(a)));
    }
    if (code === 65) return parseInteger(decoder.decode(bytesAt(a)));
    if (code === 66) {
      const input = decoder.decode(bytesAt(a));
      const escaped = input.replace(/["\\\x00-\x1f]/g, char => char < ' '
        ? '\\u00' + char.charCodeAt(0).toString(16).padStart(2, '0') : '\\' + char);
      return storeText('"' + escaped + '"');
    }
    if (code === 104 || code === 105) return BigInt(Math.trunc(performance.now() * (code === 104 ? 1 : 1e6)));
    if (code === 106) {
      if (a < 0n || a > 1000n) throw RangeError('Web sleep limit: 1000 ms');
      if (windowState) {
        if (frames.length) frames.at(-1).delay = Math.max(16, Number(a));
      } else if (a !== 0n) {
        if (typeof SharedArrayBuffer === 'undefined') throw Error('Blocking sleep requires an isolated worker');
        Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, Number(a));
      }
      return 0n;
    }
    if (code >= 165 && code <= 170 && code !== 168) return graphicsOperation(code, a, b, c);
    if (code === 153) {
      const raw = decoder.decode(bytesAt(b));
      if (raw.length % 2 || !/^[0-9a-f]*$/i.test(raw)) throw RangeError('Invalid hexadecimal bytes');
      for (let i = 0; i < raw.length; i += 2) appendList(a, BigInt(parseInt(raw.slice(i, i + 2), 16)));
      return 0n;
    }
    if (code === 175) {
      // Copy before any allocation can grow and detach linear memory.
      const source = bytesAt(a, maxSourceBytes).slice();
      const chunks = newList(BigInt(Math.ceil(source.length / 512)));
      for (let i = 0; i < source.length; i += 512) appendList(chunks, storeBytes(source.subarray(i, i + 512)));
      return chunks;
    }
    if (code === 193) return BigInt(badUtf8(bytesAt(a, maxSourceBytes)));
    if (code === 212) {
      const source = bytesAt(a);
      if (b < 0n || b > BigInt(source.length)) throw RangeError('Source offset out of bounds');
      const end = source.indexOf(10, Number(b));
      return BigInt(end < 0 ? source.length : end);
    }
    const array = span(a, 8);
    if (code === 110 || code === 111) {
      const offset = code === 110 ? 0n : b;
      const count = code === 110 ? BigInt(array.length) : c;
      const value = code === 110 ? b : d;
      if (offset < 0n || count < 0n || offset + count > BigInt(array.length)) throw RangeError('Array fill out of bounds');
      for (let i = 0; i < Number(count); i++) array.view.setBigInt64(array.start + (Number(offset) + i) * 8, value, true);
      return count;
    }
    if (code === 112 || code === 114) {
      const source = span(b, 8);
      if (source.length !== array.length) return 0n;
      const size = source.length * 8;
      const from = new Uint8Array(source.view.buffer, source.start, size);
      const to = new Uint8Array(array.view.buffer, array.start, size);
      if (code === 112) return to.every((byte, index) => byte === from[index]) ? 1n : 0n;
      to.set(from);
      return 1n;
    }
    if (code === 115) {
      for (let i = 0; i < array.length; i++) {
        if (array.view.getBigInt64(array.start + i * 8, true) === b) return BigInt(i);
      }
      return -1n;
    }
    throw RangeError('Unsupported WebAssembly host operation');
  }

  function scalarText(kind, value) {
    if (kind === 1) return value.toString();
    if (kind === 2) return value === 0n ? 'false' : 'true';
    if (kind === 3) return decoder.decode(bytesAt(value));
    if (kind === 5) {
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
      return (rounded < 0 ? '-' : '') + digits.slice(0, -6) + '.' + digits.slice(-6);
    }
    throw RangeError('Invalid printable value');
  }

  function collectionText(kind, value) {
    const array = kind < 20 ? span(value, 8) : listAt(value);
    const { view, start, length } = array;
    const element = kind < 20 ? 1 : kind - 20;
    let units = 2;
    const entries = [];
    for (let i = 0; i < length; i++) {
      const entry = scalarText(element, view.getBigInt64(start + i * 8, true));
      units += entry.length + (i === 0 ? 0 : 2);
      if (units > 1048576) throw RangeError('TRIPOL output exceeds the host limit');
      entries.push(entry);
    }
    return '[' + entries.join(', ') + ']';
  }

  function print(kind, value, delimiter) {
    const text = kind === 6 || kind === 7 || kind > 20 ? collectionText(kind, value) : scalarText(kind, value);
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
      pendingLine = encoder.encode(line.endsWith('\r') ? line.slice(0, -1) : line);
      if (pendingLine.length > 4096) throw RangeError('Input exceeds 4096 UTF-8 bytes');
      return pendingLine.length;
    }
    if (!pendingLine || length !== pendingLine.length || destination < 0 ||
        destination > memory.buffer.byteLength - length) throw RangeError('Invalid input buffer');
    new Uint8Array(memory.buffer, destination, length).set(pendingLine);
    pendingLine = undefined;
    return length;
  }

  const { instance } = await WebAssembly.instantiate(bytes, { tripol: { print, read_line, operation } });
  memory = instance.exports.memory;
  allocate = instance.exports.allocate;
  instance.exports._start();
  if (renderFrame) frames.forEach(renderFrame);
  return output.join('');
}

if (typeof module !== 'undefined') module.exports = { runTripolWasm };
else globalThis.TripolNativeWasm = { run: runTripolWasm };
