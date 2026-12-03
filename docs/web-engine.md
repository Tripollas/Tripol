# web — compatibility contract

## Fase 4.5.1 · Compilación en el navegador / In-browser compilation

Selecciona **TRIPOL v0.31 (desarrollo)** en el Playground. Un Web Worker carga el compilador escrito en TRIPOL y las 64 fuentes de la biblioteca estándar. El compilador analiza el programa, resuelve importaciones en un sistema de archivos virtual y emite otro módulo WASM. La ejecución usa memoria separada y el botón de detención puede interrumpirla. [Playground de desarrollo](https://tripollang.github.io/Tripol/playground/?engine=independent&lang=es)

Select **TRIPOL v0.31 (development)** in the Playground. A Web Worker loads the TRIPOL-written compiler and all 64 standard library sources. The compiler analyzes the program, resolves imports in a virtual filesystem and emits another WASM module. Execution uses separate memory and the stop button can terminate it. [Development Playground](https://tripollang.github.io/Tripol/playground/?engine=independent)

La auditoría comprueba **321 ejecuciones WebAssembly** frente al motor público, incluidos píxeles, vértices y retardos de los fotogramas gráficos. Los **10 casos nativos** se compilan en su plataforma. El navegador admite interpolación escalar, listas tipadas, JSON tipado y `throw` explícito con `try`, `catch` y `finally`. Los traps de WebAssembly, las tareas `async` nativas y los servicios de red del sistema conservan sus límites de plataforma. [Resultados / Results](../benchmarks/self-v0.31-phase451-wasm.json)

The audit checks **321 WebAssembly executions** against the public engine, including graphics pixels, vertices and frame delays. The **10 native-only cases** compile for their respective platforms. The browser supports scalar interpolation, typed lists, typed JSON and explicit `throw` with `try`, `catch` and `finally`. WebAssembly traps, native `async` tasks and OS network services retain their platform limits.

Chromium verifica los diagnósticos, las importaciones, la cancelación y la emisión de bytes idénticos a los de la CLI. Después reconstruye el propio módulo compilador dentro del navegador. Empaqueta los recursos con `compiler/package_web_compiler.py` y sírvelos por HTTP(S). Para integrar este flujo en otra página, usa `TripolNativeWasmWorker.compile` y `TripolNativeWasmWorker.execute`. [Prueba / Test](../compiler/test_wasm_browser.py)

Chromium checks diagnostics, imports, cancellation and byte-for-byte output matching the native CLI. It then rebuilds the compiler module itself inside the browser. Package the assets with `compiler/package_web_compiler.py` and serve them over HTTP(S). For custom integrations, use `TripolNativeWasmWorker.compile` and `TripolNativeWasmWorker.execute`. [Worker host](../compiler/wasm-worker-host.js)

The web backend reuses the native parser and x86 validation pass, then emits WebAssembly with an explicit browser host ABI. It is not yet a universal shared IR or a full replacement for the native backend. The existing educational interpreter remains available.

## Implemented in source (subject to CI validation)
- int64, bool, string and float scalar lowering; string interpolation, concatenation and equality.
- Scalar functions, defaults, recursion, control flow.
- Fixed and dynamic integer arrays, indexed reads and writes, iteration, sum and length.
- Typed growable lists, collection methods and indexed access.
- Record constructors, defaults, typed field reads/writes; shaped dictionaries with literal-key reads/writes and len.
- Console input; selected pure math functions.
- Bounded browser host handles; checked integer arithmetic, array bounds, step and output limits.

## Remaining parity work
- Exceptions: native try/catch/finally/throw and recoverable faults across calls.
- Scratch memory, allocation frontier, native memory metrics, and identical lifetime behavior.
- Complete aggregate display, full library intrinsic coverage, precise float/UTF-8 behavior, and alias/lifetime edge cases.
- Virtual project files, package imports, virtual filesystem, permitted browser networking, graphics and audio adapters.
- Shared whole-program typed IR; native-equivalent optimization, SIMD and incremental cache.
- Windows differential testing and full platform-specific capability matrix.

## Verification
The workflow builds the Go compiler for wasm, runs actual generated WASM modules, and compares the 100 Playground sources to Linux native executables. The parity-report.json records matches, differences, and rejections. Required smoke tests and all 100 native differential cases gate subsequent publication. Earlier R3 builds may have a partial parity report. No claim of full language compatibility is made. The browser discovers the highest verified ABI and preserves explicit engine selection; it does not silently replace a WASM failure with the interpreter.

Generated modules require the matching host ABI. The browser is sandboxed; native OS access, arbitrary filesystem paths and raw sockets cannot be provided directly. Unsupported features must produce explicit diagnostics rather than fabricated output.

## WEB LIBRARIES — portable expansion
The R3 ABI now has source implementations for byte-oriented strings, byte slicing and search, integer conversion, input, array equality/fill/range fill, checked u32 operations and monotonic clocks. Library imports use the original embedded TRIPOL sources rather than JavaScript reimplementations of library algorithms.

The browser import allowlist includes 50 candidate modules: math, arrays, collections, datetime, bits, bitset, binary, buffer, checksum, colors, compression, console, convert, dictionary, encoding, geometry, json, matrix, path, physics, random, search, sequences, simd, sort, stats, text, validate, vector, stack, queue, animation, camera, particles, canvas, sprite, testing, errors, network, http, image, time, profiler, heap, utf8, csv, stream, regex, cli, crypto.

Allowlisted is not equivalent to fully compatible. Required smoke tests for datetime, text and JSON run before publication. A separate library-parity-report.json compares one real program per candidate module against native Linux; passing a probe does not certify every function. Browser limits remain intentionally smaller than native limits. Native-only operations such as TCP exchange, image file export, sleep and native device access may still be rejected even if their containing module is allowed. Unsupported modules require dedicated capability adapters. No simulated successful output.

## WEB ADAPTERS R1 (source implementation, CI pending)
- files / io: per-execution in-memory virtual filesystem (64 files, 64 KiB/file, 512 KiB total), relative paths only, no host filesystem access. Text and binary I/O reuse standard library wrappers. Files are returned on successful execution and downloadable by explicit user action in the Playground and Docs Live. No persistence across runs, no automatic uploads.
- system: browser target metadata (web / wasm32 / actual compiler version). is_windows and is_linux return false.
- memory: logical reserved collection slots and interned byte payloads, not actual browser process memory. Logical capacity 6 MiB; used and committed report the same logical charged bytes. Allocation caps still apply separately.
- atomic: load, exchange, add and compare_exchange within a single isolated execution; no shared memory/thread-safety claim.
- audio: portable PCM/WAV generation and virtual export only. Native playback/tone requests reject explicitly.
- time/thread: bounded sleep (<=1000 ms) requires an isolated worker with SharedArrayBuffer and Atomics.wait; no native worker sum or general parallel thread implementation.
- Remaining adapters: live game/window/input, native dialogs, browser-authorized HTTPS, Discord server-side credentials, shared-memory atomics and parallel workers. No raw TCP or secret-bearing Discord bot in a public static page. Browser-specific semantics must be tested separately from native parity.

## WEB GRAPHICS PREVIEW R1 (experimental, CI gated)
- The real browser compiler lowers game.window, game.running, game.present, game.close and game.gl_frame to host operations 82–86. Framebuffer values and triangle vertices originate in generated WASM, not a source-code simulation.
- Preview is bounded to 512×512 pixels, 120 frames, 16 MiB of frame data and 1000 triangles per frame. During an open preview window, sleep_ms records frame playback delay (up to 1000 ms), rather than blocking. Frames are replayed after execution; this is not a real-time interactive game loop. Use finite loops and explicit close. No native window or device access is exposed.
- Keyboard/mouse/controller polling deliberately fails with a diagnostic until a live input protocol is implemented. Graphics operations outside the supported contract may fail. WebGPU presentation is optional; a software Canvas 2D renderer handles devices without WebGPU. Native behavior is unchanged.
- Required smoke checks compile and execute real pixel and triangle programs and verify exact frame payloads. Existing 100-example native differential tests remain mandatory.

## Fase 4.5 · Backend propio y auditoría / Phase 4.5 · Self-hosted backend audit

`tripc build archivo.tri --target wasm` emite módulos desde la CLI escrita en TRIPOL. El host de desarrollo ejecuta módulos ya compilados en un Web Worker nuevo y permite terminar la ejecución por plazo o mediante `AbortSignal`. Cada ejecución crea su propia memoria, limita la entrada y la salida y ofrece únicamente las funciones de entrada y salida del ABI. El motor público del Playground sigue compilando en el navegador mediante su motor Go.

`tripc build file.tri --target wasm` emits modules from the TRIPOL-written CLI. The development host runs compiled modules in a fresh Web Worker and can terminate execution on a deadline or with an `AbortSignal`. Each run gets its own memory, bounded input and output, and only the ABI's input and output imports. The public Playground still compiles in the browser with its Go engine.

El arnés compara los **331 ejemplos** con la salida del motor público cuando este puede ejecutarlos. La medición local de esta fase registró **259 coincidencias y 72 rechazos de compilación**. Cada fila conserva el primer diagnóstico. Los rechazos incluyen excepciones, operaciones de colecciones y operaciones del host o de bibliotecas todavía fuera del backend experimental. La compilación del propio compilador a WebAssembly sigue pendiente.

The harness checks all **331 examples** and uses the public engine's actual output for the examples it can execute. This phase's local run recorded **259 matches and 72 compile rejections**. Each row records the first diagnostic. Rejections include exceptions, collection operations and host or library features still outside the experimental backend. Compiling the self-hosted compiler to WebAssembly remains pending. [Auditoría / Audit](../compiler/audit_wasm_examples.cjs) · [Resultados / Results](../benchmarks/self-v0.31-phase45-wasm.json)
