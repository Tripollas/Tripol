# TRIPOL v0.31.0 en desarrollo / Development status

## Fase 5 · Optimización final / Final optimization

El compilador reutiliza tablas locales, reserva buffers según la carga y comparte la ruta de error aritmético. Discord evita repetir la proyección de una interacción al elegir el callback y construir su contexto. La comparativa incluye builds de 24.000 funciones, cuatro perfiles, siete lenguajes y un banco de botones con Gateway y REST locales. / The compiler reuses local tables, reserves buffers by workload and shares the arithmetic failure path. Discord reuses one interaction projection to select the callback and build its context. The measurements cover 24,000-function builds, four profiles, seven other languages and button replies through a local Gateway and REST server. [Informe / Report](phase5-optimization.md)

## Fase 4.5.1 · Compilador web propio / Self-hosted browser compiler

| Componente / Component | Estado de desarrollo / Development status |
| --- | --- |
| Navegador / Browser | El compilador escrito en TRIPOL se ejecuta como WASM y emite módulos dentro de un Web Worker. Chromium verifica que puede reconstruir su propio módulo byte por byte. / The TRIPOL-written compiler runs as WASM and emits modules in a Web Worker. Chromium verifies that it can rebuild its own module byte for byte. [Prueba / Test](../compiler/test_wasm_browser.py) |
| Playground | 321 ejecuciones coinciden con el motor público, incluidos los fotogramas gráficos. Los otros 10 ejemplos compilan para su plataforma nativa. / 321 executions match the public engine, including graphics frames. The other 10 examples compile for their native platform. [Auditoría / Audit](../benchmarks/self-v0.31-phase451-wasm.json) |
| Actualizador / Updater | El lanzador `--tripc` activa el paquete firmado tras una comprobación de arranque y permite restaurar la selección anterior. El despliegue de la fuente oficial requiere una clave de producción autorizada. / The `--tripc` launcher activates signed packages after a startup check and restores the previous selection. Deploying the official feed requires an authorized production key. [Guía / Guide](update.md) |
| Editor / Editor | El servidor propio añade ayuda de parámetros en funciones locales, importadas y de bibliotecas estándar. / The native server adds signature help for local functions, imported functions and standard libraries. [LSP](lsp.md) |

`core/` conserva **180 archivos Go**, de los que **94 son pruebas**. `core/web_engine.go` y `cmd/tripol-web/` mantienen el Playground público v0.30 y suministran el oráculo diferencial. `core/lsp*.go` y `core/update*.go` mantienen las herramientas de instalaciones v0.30. El resto del compilador Go suministra el bootstrap de referencia y las pruebas de compatibilidad. `compiler/` contiene la implementación de desarrollo para aplicaciones nativas y para el navegador. Mover el paquete Go completo a `bootstrap/reference/` cambiaría las rutas importadas por la CLI de referencia, el motor público y sus pruebas. Se conservaron las rutas y los archivos Go.

`core/` retains **180 Go files**, including **94 tests**. `core/web_engine.go` and `cmd/tripol-web/` keep the v0.30 public Playground available and provide the differential oracle. `core/lsp*.go` and `core/update*.go` retain tooling for existing v0.30 installs. The rest of the Go compiler provides the reference bootstrap and compatibility tests. `compiler/` contains the native and browser development implementations. Moving the whole Go package to `bootstrap/reference/` would change the paths imported by the reference CLI, public engine and their tests. The Go files and paths remain in place.

Nueve muestras intercaladas por compilador, con afinidad a una CPU, midieron el proyecto de 24.000 funciones. Las medianas de compilación fueron 366,577 ms (`20b83f8`), 392,428 ms (`f33009b`) y 374,360 ms (Fase 4.5.1). La CLI produjo la misma imagen de 2.112.747 B. La prueba de Discord usó dos adaptadores idénticos byte por byte. La variación de sus medianas no aporta evidencia de una mejora del despachador. [Muestras / Samples](../benchmarks/self-v0.31-phase451-linux.json)

Nine interleaved samples per compiler, pinned to one CPU, measured the 24,000-function project. Median build times were 366.577 ms (`20b83f8`), 392.428 ms (`f33009b`) and 374.360 ms (Phase 4.5.1). Each CLI produced the same 2,112,747-byte image. The Discord test used two byte-identical adapters. Variation between their medians does not establish a dispatcher improvement.

## Fase 4.5 · Independencia operativa / Phase 4.5 · Operational independence

| Componente / Component | Clasificación y evidencia / Classification and evidence |
| --- | --- |
| CLI y aplicaciones / CLI and applications | `tripc` escrito en TRIPOL emite y ejecuta programas nativos. La distribución de desarrollo y los dos estadios del bootstrap usan rutas explícitas. / TRIPOL-written `tripc` emits and runs native programs. The development distribution and both bootstrap stages support explicit paths. [Distribución / Package](native-distribution.md) |
| Vault local / Local Vault | `pkg install` restaura la caché desde el lock y `pkg update` comprueba la versión nueva antes de publicar el lock. / `pkg install` restores the cache from the lock and `pkg update` checks the new version before publishing the lock. [Vault](vault.md) |
| Actualización / Update | La CLI verifica Ed25519 con OpenSSL y publica una distribución versionada tras verificar tamaño y SHA-256. HTTPS usa el lanzador C++. Faltan el canal oficial firmado y la activación automática. / The CLI verifies Ed25519 through OpenSSL and installs a versioned distribution after size and SHA-256 checks. HTTPS uses the C++ launcher. An official signed feed and automatic activation remain pending. [Actualizador / Updater](update.md) |
| Editor / Editor | LSP nativo con diagnósticos, autocompletado, hover, definiciones, símbolos y formato. El VSIX de desarrollo lo activa por configuración. / Native LSP with diagnostics, completion, hover, definitions, symbols and formatting. The development VSIX enables it through configuration. [LSP](lsp.md) |
| Red / Network | `tripol-net-run` usa C++ y libcurl. Los casos locales verificados de HTTP, HTTPS, Discord y sockets funcionan con este lanzador. / `tripol-net-run` uses C++ and libcurl. Verified local HTTP, HTTPS, Discord and socket cases run with this launcher. [Transporte / Transport](native-transport.md) |
| Motor web / Web engine | El motor Go sigue siendo una dependencia del Playground que compila en el navegador. El CLI emite módulos con el backend experimental propio. / The Go engine remains an operational dependency of in-browser Playground compilation. The CLI emits modules with the independent experimental backend. [Auditoría / Audit](web-engine.md) |
| Bootstrap y pruebas / Bootstrap and tests | Go conserva el bootstrap inicial de referencia y las pruebas diferenciales. Una CLI nativa confiable puede reconstruir el compilador propio. / Go remains the reference bootstrap and differential oracle. A trusted native CLI can rebuild the self-hosted compiler. [Bootstrap](native-distribution.md#bootstrap-sin-go--bootstrap-without-go) |
| Herramientas históricas / Historical tools | La CLI `tripol`, el actualizador y el servidor Go siguen disponibles en el canal público v0.30.0 o como referencia de compatibilidad. / The `tripol` CLI, Go updater and Go language server remain available through the v0.30.0 public release or as compatibility references. |

La comparación local emparejada con `20b83f8` conserva cero bytes de arena adicional tras un millón de esperas exclusivas. En la misma ronda de Discord, las medianas fueron 296.678 y 297.935 eventos/s. La serialización de Components V2 pasó de 1.338.608 a 1.328.749 payloads/s. La compilación de 24.000 funciones pasó de 413,233 a 459,923 ms. Los resultados corresponden a muestras locales y registran los casos con regresión.

A paired local comparison with `20b83f8` retains zero additional arena bytes after one million exclusive awaits. Discord dispatch medians in the same round were 296,678 and 297,935 events/s. Components V2 serialization went from 1,338,608 to 1,328,749 payloads/s. The 24,000-function build went from 413.233 to 459.923 ms. The records include local samples and regressions. [Mediciones / Measurements](../benchmarks/self-v0.31-phase45-linux.json)

## Fase 4.4.1 · Propiedad y continuaciones / Phase 4.4.1 · Ownership and continuations

| Área / Area | Estado y evidencia / Status and evidence |
| --- | --- |
| Propiedad / Ownership | La procedencia interprocedimental permite reciclar identificadores de tareas nuevas consumidas por `await`. Los aliases conservan resultados y errores. Las capturas usan buffers reutilizables. / Interprocedural provenance recycles fresh task handles consumed by `await`. Aliases retain results and errors. Captures use reusable buffers. |
| Memoria / Memory | Un millón de esperas exclusivas dejó cero bytes de crecimiento tras calentar el pool. La prueba con identificadores duraderos conserva su semántica anterior. / One million exclusive awaits had zero arena growth after warming the pool. The durable-handle fixture preserves its prior semantics. [Pruebas / Tests](../compiler/test_tasks.py) |
| Cancelación / Cancellation | `join()` conserva el fallo original, retira hermanos pendientes y señala tareas activas. Los checkpoints de la tarea cooperativa entregan la cancelación. / `join()` preserves the original failure, removes queued siblings and signals running siblings. Cooperative checkpoints deliver cancellation. |
| Discord | El fixture verifica tres esperas sucesivas, estado escalar, método y cuerpo de una petición configurada, una confirmación y una edición. El plazo original sobrevive al cambio de recibo. / The fixture covers three successive awaits, scalar state, a configured request's method and body, one acknowledgement and one edit. The original deadline survives receipt renewal. [Fixture](../compiler/test_native_discord.py) |
| JSON | Discord usa esquemas de claves ya entrecomilladas. La comparación nativa comprueba ambos rangos antes de leer y conserva el orden observable de errores. / Discord uses pre-quoted key schemas. Native key comparison checks both ranges before reading and preserves the visible error order. [Pruebas / Tests](../compiler/test_json_projection.py) |

Persisten las limitaciones de análisis general y transporte. / General lifetime analysis and transport limitations remain. [Memoria / Memory](memory-async.md) · [Datos / Data](../benchmarks/self-v0.31-phase441-linux.json)

## Fase 4.4 · Memoria y asincronía / Phase 4.4 · Memory and async

| Área / Area | Estado y evidencia / Status and evidence |
| --- | --- |
| Cadenas / Strings | Caché de longitud con dos entradas e invalidación a la salida de `scratch` y en las fronteras C. El ABI interno conserva punteros terminados en NUL. / Two-entry length cache with scratch and C boundary invalidation. The internal ABI keeps NUL-terminated pointers. [Vida útil / Lifetime](../compiler/test_scratch.py) |
| Memoria y trabajo / Memory and jobs | Los bloques de trabajo vuelven a la lista libre con identificadores duraderos. Un millón de tareas retuvo 32.000.064 B frente a 64.000.000 B. Se verificaron alias, saturación sin asignar capturas y resultados anteriores tras 5.000 reutilizaciones. / Job blocks return to the free list while handles remain durable. One million tasks retained 32,000,064 B against 64,000,000 B. Tests cover aliasing, allocation-free rejection on saturation and previous results after 5,000 reuses. [Tareas / Tasks](../compiler/test_tasks.py) |
| JSON | El escáner SSE2 acotado salta ASCII y conserva validación escalar para escapes y Unicode. Pasó 448 casos diferenciales de cadenas. / The bounded SSE2 scanner skips ASCII and keeps scalar validation for escapes and Unicode. It passed 448 differential string cases. [JSON](json.md) |
| Discord | El compilador propio acepta una petición configurada con `.send()` en la continuación automática. El fixture TLS valida POST, cabecera, cuerpo, Resume y edición. / The self-hosted compiler accepts a configured `.send()` in one automatic continuation. The TLS fixture verifies POST, header, body, Resume and edit. [Fixture](../compiler/test_native_discord.py) |
| Compilador / Compiler | ELF y PE usan la misma lista de código emitida. La carga de 24.000 funciones redujo el RSS pico mediano de 206.472 a 189.960 KiB y produjo una imagen de 2.112.747 B en Linux. / ELF and PE reuse the emitted code list. The 24,000-function workload reduced median peak RSS from 206,472 to 189,960 KiB and produced a 2,112,747 B Linux image. [Mediciones / Measurements](../benchmarks/self-v0.31-phase44-linux.json) |

Consulta las mediciones y los límites de propiedad, paralelismo y transporte. / See measurements and the limits of ownership, parallelism and transport. [Memoria y asincronía / Memory and async](memory-async.md)

## Fase 4.3.1 · Registro histórico

`tripol-net-run` ejecuta HTTP, HTTPS, Gateway WSS de Discord, REST compatible y tareas TCP/UDP a través de pipes privados. Se conservaron el bootstrap de referencia y la distribución pública v0.30.0. / `tripol-net-run` runs HTTP, HTTPS, Discord WSS Gateway, supported REST and TCP/UDP tasks over private pipes. The reference bootstrap and the public v0.30.0 distribution remain available. [Transporte / Transport](native-transport.md)

| Área / Area | Estado y evidencia / Status and evidence |
| --- | --- |
| Discord | El fixture simula Gateway TLS, fragmentación, zlib-stream, Resume con descarte de un duplicado, dos heartbeats durante una pausa y un 429 global. También verifica el reconocimiento de una interacción, la continuación de una petición HTTP, una única edición diferida, un webhook Components V2 y un archivo multipart binario. / The fixture exercises TLS Gateway, fragmentation, zlib-stream, Resume with a discarded duplicate, two heartbeats during a pause, a global 429, an interaction acknowledgement, one deferred edit, a Components V2 webhook and a binary multipart upload. [Fixture](../compiler/test_native_discord.py) |
| HTTP/HTTPS | Se conservaron ALPN, cookies persistentes e interoperabilidad con el formato Go, cancelación, certificados y descargas seguras. En Linux se completaron 100.000 peticiones con dos conexiones, un pico combinado observado de 6.068 KiB y cero crecimiento de la arena al usar `scratch`. / The fixture retains ALPN, cross-launcher persistent cookies, cancellation, certificate checks and safe downloads. The Linux loopback run completed 100,000 requests using two connections, with 6,068 KiB observed combined peak RSS and zero arena growth with `scratch`. [Fixture](../compiler/test_native_transport.py) |
| Sockets | Se verificaron datagramas de texto y binarios, IPv4 e IPv6, TCP hasta EOF, pérdida simulada, tiempo de espera, cancelación y espera cooperativa. La prueba local de Linux completó 20.000 datagramas. / Tests cover text and binary datagrams, IPv4 and IPv6, TCP to EOF, simulated packet loss, timeouts, cancellation and cooperative waits. The Linux loopback run completed 20,000 datagrams. [API](network.md) |
| FFI | Se verificaron argumentos UTF-16LE y buffers de retorno de longitud explícita en bibliotecas C. La conversión admite pares sustitutos válidos y rechaza secuencias truncadas, NUL internos y punteros nulos con longitud positiva. / C fixtures cover UTF-16LE arguments and explicitly bounded return buffers, including valid surrogate pairs and rejection of truncated sequences, embedded NUL and null pointers with positive length. [ABI](ffi.md) |
| JSON | La proyección conserva rangos y analiza cada objeto una vez. El despachador reutiliza el resultado. Se mantiene la validación integral, los límites de profundidad, las claves duplicadas de primera aparición y el valor nulo. / Field projection stores ranges from one parse per object. Dispatch reuses the projection. Full validation, depth limits, first-key matching and JSON null are preserved. [API](json.md) · [Fixture](../compiler/test_json_projection.py) |

La continuación desde `a1ce336` trasladó al lanzador nativo los cooldowns, la autorización de moderación y la restauración de permisos. Se reutiliza el bloqueo de archivos de cookies y la escritura atómica. El fixture comprueba el almacén v1 desde ambos lanzadores, la exclusión entre procesos, los permisos del operador y del bot, la jerarquía y los cambios de permisos observados antes de restaurar. Los callbacks automáticos de `http.get` y `https.get` compilados por `tripc` editan la respuesta diferida mediante el lanzador nativo. El fixture también compara la ruta de referencia `--external-transport`. El ejecutable empaquetado con Go se rechaza en Linux.

The work after `a1ce336` moved cooldowns, moderation authorization and permission restoration into the native launcher. It reuses cookie file locking and atomic writes. The fixture covers the v1 cooldown store in both launchers, concurrent-writer exclusion, operator and bot permissions, role hierarchy and channel changes observed before restoration. Automatic `http.get` and `https.get` callbacks built with `tripc` edit the deferred response under the native launcher. The fixture also compares the `--external-transport` build from the reference compiler. Linux rejects the Go-bundled executable. [Fixture](../compiler/test_native_discord.py)

La FFI admite estructuras planas con alineación natural. Ocho diseños prueban registros mixtos, argumentos que pasan a la pila y retornos indirectos. Quedan pendientes los formatos empaquetados y anidados, uniones, arrays internos, bit fields y callbacks C con capturas o desde hilos externos. En Discord, múltiples puntos de suspensión y la continuación automática de un `.send()` configurado quedan fuera del compilador propio. Los sockets persistentes, DNS general y las pruebas contra un servidor Discord autorizado siguen pendientes.

The FFI supports flat, naturally aligned C records. Eight layouts test mixed registers, stack-passed arguments and indirect returns. Packed and nested layouts, unions, array fields, bit fields and captured or foreign-thread C callbacks remain pending. Multiple Discord suspension points and automatic continuations for a configured `.send()` are outside the self-hosted compiler’s supported cases. Persistent sockets, general DNS and authorized live Discord tests remain pending. [ABI C](ffi.md)

## Rendimiento local en `c8ff98e` / Local performance in `c8ff98e`

Siete muestras rotadas de 20.000 operaciones, con un proceso de calentamiento por adaptador y carga. Los intervalos de despacho incluyen validación JSON, proyección y callback. TRIPOL usa `GatewayEvents.preview()`. Los adaptadores Node.js usan `EventEmitter` en el mismo Node 24.22.3 y discord.js 14.25.1. TypeScript 5.9.3 ejecuta su salida JavaScript. La carga de transporte local se registra por separado. / Seven rotated samples of 20,000 operations, with one unrecorded process per adapter and workload. Dispatch includes JSON validation, field projection and the callback. The TRIPOL and Node adapters call `GatewayEvents.preview()` and `EventEmitter` respectively. Loopback transport runs are recorded separately. [Muestras y recursos / Samples and resources](../benchmarks/self-v0.31-phase431-linux.json)

| Adaptador / Adapter | Eventos/s | p95 (µs) | Components V2/s | Embed + botón/s |
| --- | ---: | ---: | ---: | ---: |
| TRIPOL 4988aff | 26.956 | 52,068 | 941.743 | 263.482 |
| TRIPOL Fase 4.3.1 | 119.715 | 7,704 | 1.212.226 | 257.215 |
| JavaScript y discord.js | 621.404 | 1,482 | 167.834 | 37.885 |
| TypeScript compilado y discord.js | 619.131 | 1,503 | 137.809 | 36.858 |

El código previo validaba varias veces el sobre y el cuerpo para buscar campos. Cada `byte_at` aún comprueba el límite mediante la longitud de la cadena. La proyección reduce repeticiones. Quedan por medir una representación de cadenas con longitud disponible, tokenización SIMD y una comparación equivalente de bots conectados. / The previous path validated the envelope and body repeatedly. Each `byte_at` still checks the string length for bounds. Field projection reduces repeated scans. Length-aware strings, SIMD tokenization and equivalent connected bot measurements remain to be measured.

| Compilador en Linux / Compiler on Linux | 4988aff | Fase 4.3.1 |
| --- | ---: | ---: |
| Compilar 1.500 funciones / Build 1,500 functions | 26,801 ms | 25,648 ms |
| Autocompilar Stage 2 / Rebuild Stage 2 | 70,809 ms | 71,136 ms |
| Compilar 24.000 funciones / Build 24,000 functions | 523,595 ms | 558,284 ms |
| RSS pico en 24.000 funciones / Peak RSS at 24,000 functions | 206.384 KiB | 206.392 KiB |
| Stage 2 | 380.934 B | 387.371 B |
| CLI Linux | 442.302 B | 448.754 B |
| Hola Mundo ELF / PE | 710 / 2.560 B | 710 / 2.560 B |

El compilador propio contiene 7.296 líneas en `compiler/*.tri`. El adaptador ELF de Discord mide 48.195 B y el lanzador Linux con libcurl estático mide 1.438.752 B, más sus dependencias dinámicas. Se registran arranque, p50/p95/p99, CPU, RSS y tamaños del intérprete Node y de las dependencias. / Self contains 7,296 lines in `compiler/*.tri`. The Discord fixture ELF is 48,195 B, and the Linux launcher with static libcurl is 1,438,752 B plus dynamic dependencies. The data includes startup, p50/p95/p99, CPU, RSS and Node runtime and dependency sizes.

El proceso separado conserva el aislamiento y reutiliza el pool HTTP. No se midió una alternativa directa mediante FFI. Las opciones variádicas de libcurl, los callbacks de escritura y la vida útil de los buffers requieren una interfaz C explícita. Tampoco se compararon IOCP y epoll. Windows usa `select` de Winsock con una cola acotada y Linux usa `curl_multi_poll`. / The separate process provides isolation and reuses the HTTP pool. A direct FFI architecture was not benchmarked. Variadic curl options, write callbacks and buffer lifetimes require an explicit C interface. IOCP and epoll were not compared. Windows uses bounded Winsock `select` and Linux uses `curl_multi_poll`.

## Medición posterior a la FFI por valor / Measurements after by-value FFI

Nueve muestras por compilador con `compiler/benchmark.py` y cinco pares con `compiler/test_scale.py --rss-tool` en el mismo host Linux x86-64. La referencia usa Stage 2 de `a1ce336`. Cada versión se autocompila con su propio código. El caso de 24.000 funciones usa la misma fuente y produce 2.112.764 B con ambas CLI portátiles. / Nine samples per compiler with `compiler/benchmark.py` and five pairs with `compiler/test_scale.py --rss-tool` on the same Linux x86-64 host. The baseline uses Stage 2 at `a1ce336`. Each version rebuilds its own source. The 24,000-function case uses the same source and both portable CLIs output 2,112,764 B. [Datos y muestras / Data and samples](../benchmarks/self-v0.31-phase431-followup-linux.json)

| Mediana o tamaño / Median or size | a1ce336 | 6bbcad8 |
| --- | ---: | ---: |
| 1.500 funciones con Stage 2 / Stage 2, 1,500 functions | 24,613 ms | 24,543 ms |
| Autocompilación con Stage 2 / Stage 2 rebuild | 68,029 ms | 70,808 ms |
| 24.000 funciones con CLI portátil / Portable CLI, 24,000 functions | 546,358 ms | 524,883 ms |
| RSS pico en 24.000 funciones / Peak RSS at 24,000 functions | 206.392 KiB | 206.468 KiB |
| Stage 2 y Stage 3 / Stage 2 and Stage 3 | 387.371 B | 398.037 B |
| CLI portátil / Portable CLI | 448.754 B | 459.435 B |
| Líneas de `compiler/*.tri` / Lines in `compiler/*.tri` | 7.296 | 7.553 |
| Hola Mundo ELF / PE | 710 / 2.560 B | 710 / 2.560 B |

La compilación de continuaciones automáticas elevó Stage 2 a 405.307 B, la CLI a 466.749 B y `compiler/*.tri` a 7.697 líneas. En una nueva tanda de nueve muestras, 1.500 funciones tardaron 24,583 ms frente a 24,442 ms en `a1ce336`. La autocompilación tardó 72,324 ms frente a 68,124 ms. / Automatic continuations brought Stage 2 to 405,307 B, the CLI to 466,749 B and `compiler/*.tri` to 7,697 lines. In nine new samples, 1,500 functions took 24.583 ms against 24.442 ms at `a1ce336`. The self-build took 72.324 ms against 68.124 ms. [Datos / Data](../benchmarks/self-v0.31-phase431-followup-linux.json)

## Validación / Validation

Los registros de Compiler CI incluyen las sondas de las 64 bibliotecas, la auditoría de ejemplos, los hashes de Stage 2 y Stage 3, los perfiles, Unicode, Vault, FFI y las pruebas de transporte. La validación local de WebAssembly se ejecutó con Node y Chromium 156. El detector de carreras de Go cubre las suites de referencia. / Compiler CI records all 64 library probes, the example audit, Stage 2 and 3 hashes, profiles, Unicode, Vault, FFI and transport tests. Local WebAssembly validation ran in Node and Chromium 156. The Go race detector covers the reference suites. [Compiler CI](https://github.com/tripollang/Tripol/actions/workflows/ci.yml) · [Web Engine](https://github.com/tripollang/Tripol/actions/workflows/web-engine.yml) · [Public ecosystem](https://github.com/tripollang/Tripol/actions/workflows/public-ecosystem.yml) · [QUANTUM X](https://github.com/tripollang/Tripol/actions/workflows/quantum-benchmarks.yml)

## Fase 4.3 · Registro histórico

El compilador propio incorpora llamadas C escalares, callbacks C síncronos y los programas HTTP pueden usar un lanzador nativo basado en libcurl. Las distribuciones de referencia y el bootstrap siguen disponibles. La v0.30.0 es la última versión publicada. [Implementación del transporte](native-transport.md) · [Referencia FFI](ffi.md)

## Matriz histórica de la Fase 4.3

| Área | Estado y evidencia |
| --- | --- |
| ABI C | Verificado con una biblioteca C en Linux y Windows x86-64, incluida compilación cruzada. La prueba usa 17 argumentos mixtos, paso por registros y pila, estrechamiento, `float`, `double`, booleanos, UTF-8, punteros a estructuras de C, error de carga, búsqueda de símbolos y cierre. Linux enlaza con glibc únicamente al invocar el cargador. Windows importa las funciones necesarias de Kernel32. También se verifican callbacks con parámetros mixtos, llamadas FFI anidadas, propagación de excepciones tras regresar de C y rechazo de callbacks desde un hilo extranjero. Quedan pendientes estructuras por valor, callbacks con capturas y parámetros de texto UTF-16. [Prueba](../compiler/test_ffi.py) |
| HTTP/HTTPS | `tripol-net-run` eliminó el proceso Go para operaciones compatibles. Se verificaron HTTP/1.1, HTTP/2 mediante ALPN, IPv4/IPv6 según el host, certificados y nombres inválidos, autorización, redirección local, bloqueo de redirección de credenciales a otro origen, cookies de sesión, compresión gzip, JSON, multipart, cancelación, timeout, reintentos y descargas que preservan un destino existente. Las cookies persistentes usan un formato v1 con lectura y escritura cruzadas entre lanzadores. Las pruebas verifican reinicio, expiración, aislamiento por origen y bloqueo entre procesos. [Prueba](../compiler/test_native_transport.py) |
| Transporte y memoria | Un trabajador multiplexa solicitudes con libcurl, conserva un pool compartido y acota conexiones, respuestas y tareas. Cierra archivos multipart cuando termina la transferencia, elimina temporales al fallar o cancelar y recicla ranuras al recoger. La API independiente de sockets UDP, E/S de sockets desde el planificador general y la validación prolongada del Gateway siguen pendientes. |
| Discord | El despachador reutiliza el tipo de evento ya identificado. El Gateway administrado conserva el lanzador Go. Una prueba TLS simulada verifica dos latidos aun cuando el consumidor suspende la lectura. Permanecen las pruebas de Resume, zlib-stream, fragmentos, cierre y límites del transporte de referencia. Faltan un transporte WebSocket independiente en Linux, paridad de REST y continuaciones automáticas. La validación real requiere una aplicación y un servidor autorizados. [Regresiones](../internal/discordtransport/transport_test.go) · [Estado Discord](discord-status.md) |
| Otras dependencias | Producción, actualización, LSP y Playground conservan su implementación de referencia. Las tareas generales de TRIPOL conservan el comportamiento de la Fase 4.2. El análisis interprocedimental de escape y alias está fuera del alcance de esta fase. |

## Perfiles, pruebas de estrés y tamaño

La ejecución de las pruebas de HTTP y FFI usa `PATH` vacío y rutas explícitas al ejecutable y a sus componentes nativos. El lanzador no busca el compilador ni un proceso Go. Los programas ordinarios no enlazan libcurl ni los cargadores FFI. En la muestra local de **100.000 peticiones**, el transporte usó dos conexiones y registró 99.998 reutilizaciones. El RSS combinado máximo observado fue de 7.588 KiB. La arena de la aplicación retuvo cero bytes adicionales con `scratch`. La medición incluyó compilación local y duró 19.051 ms. [Resultados y dependencias efectivas](../benchmarks/self-v0.31-phase43-linux.json)

| Medición local Linux | Fase 4.2 reejecutada | Fase 4.3 |
| --- | ---: | ---: |
| 1.500 funciones, Stage 2 | 27,312 ms | 27,502 ms |
| Autocompilación, Stage 2 | 69,694 ms | 77,723 ms |
| Proyecto de 24.000 funciones | 565,150 ms | 532,168 ms |
| RSS pico mediano del proyecto grande | 206.360 KiB | 206.384 KiB |
| Stage 2 | 354.890 B | 380.934 B |
| CLI portátil `tripc` | 416.258 B | 442.302 B |
| Hola Mundo ELF / PE | 710 / 2.560 B | 710 / 2.560 B |

Las compilaciones usan 15 muestras rotadas, excepto el proyecto grande, con cinco muestras por versión. La FFI de prueba con callbacks ocupa 12.704 B en ELF y 13.312 B en PE. El lanzador HTTP local es un componente opcional de 423.536 B, más sus dependencias dinámicas. El árbol `compiler/*.tri` tiene 7.290 líneas. [Arnés de compilación](../compiler/benchmark.py) · [Arnés de escala](../compiler/test_scale.py)

## HTTP local contra el lanzador de referencia

El mismo ELF ejecutó 5.000 GET de loopback por muestra, de dos en dos, con los dos lanzadores. Las nueve muestras alternaron el orden. La mediana de pared, con arranque, fue de 1.066,645 ms con libcurl y 1.401,070 ms con el lanzador Go. Las medianas de CPU consumida por los procesos esperados fueron 845,529 y 1.311,479 ms respectivamente. El servidor de prueba local verificó los cuerpos de respuesta. [Arnés](../benchmarks/native_http.py) · [Mediciones](../benchmarks/self-v0.31-phase43-linux.json)

## Discord local

La carga de evento local analiza el mismo paquete `GUILD_CREATE`, convierte los identificadores y llama a un callback. TRIPOL usa `GatewayEvents.preview`. Los adaptadores Node usan `EventEmitter` y cargan discord.js para las pruebas de Components V2 y embeds. La comparación de despacho mide el código local con JSON y callbacks. La latencia de Discord real, el Gateway, la compresión y la ejecución prolongada de bots requieren cargas separadas.

| Adaptador | Eventos/s | p50 / p95 / p99 (µs) | Components V2/s | RSS reposo del caso de eventos |
| --- | ---: | ---: | ---: | ---: |
| TRIPOL Fase 4.2 | 23.384 | 41,297 / 72,866 / 143,898 | 978.948 | 56 KiB |
| TRIPOL Fase 4.3 | 26.511 | 34,895 / 62,937 / 131,075 | 906.433 | 56 KiB |
| JavaScript y discord.js | 701.934 | 0,932 / 1,973 / 2,585 | 150.222 | 75.596 KiB |
| TypeScript compilado y discord.js | 630.867 | 0,932 / 2,084 / 2,675 | 143.767 | 75.308 KiB |

El despacho TRIPOL mejoró en la muestra y fue más lento que ambos adaptadores Node. Components V2 tuvo una mediana menor en la versión anterior de TRIPOL para el tiempo de serialización. Los resultados registran arranque, CPU, RSS pico y tamaños de los adaptadores. [Metodología](../benchmarks/discord_sdks/README.md) · [Datos](../benchmarks/self-v0.31-phase43-linux.json)

## Fase 4.2 · Registro histórico

La base `e91d395` incluye los cambios de la migración a `tripollang/Tripol`. Antes de cambiar el compilador, la compilación estricta confirmó 64 sondas, 1.076 ejemplos compilables y Stage 2 y Stage 3 idénticos. La última versión distribuida sigue siendo la vista previa v0.30.0. [Base de validación](https://github.com/tripollang/Tripol/actions/runs/46700797814) · [Versión distribuida](https://github.com/tripollang/Tripol/releases/tag/v0.30.0)

## Estado histórico de las tecnologías en la Fase 4.2

| Área | Estado y evidencia |
| --- | --- |
| Unicode nativo y fuentes | Los dos emisores imprimen UTF-16 en las consolas mediante `WriteConsoleW`, leen mediante `ReadConsoleW` y conservan los bytes UTF-8 al redirigir. Las pruebas abarcan stdout, stderr, archivos, pipes, las páginas 437, 850, 1252 y 65001, literales extensos, siete entradas inválidas y compilación cruzada en los cuatro perfiles. Se aceptan BOM inicial, LF y CRLF. La captura UTF-8 de ConPTY confirmó el emoji suplementario en stdout y stderr. La lectura del búfer de celdas de la consola clásica no reprodujo ese emoji, aunque la entrada por consola y las redirecciones lo conservaron. [Pruebas Unicode](../compiler/test_unicode.py) · [Compiler CI](https://github.com/tripollang/Tripol/actions/runs/46908343510) |
| Vault local | `pkg add`, `pkg remove`, `pkg verify` e importaciones nativas funcionan con `PATH` vacío. Ambos compiladores consumen el mismo formato de lock. La prueba comprueba el SHA-256 de los bytes, rechaza cambios a una versión fijada, rechaza quitar una dependencia usada y conserva el lock anterior ante cuatro fallos de validación o contención. Un archivo temporal dejado tras una interrupción no afecta la siguiente operación. Siguen pendientes las versiones remotas y la recolección de caché. [Pruebas de transacciones](../compiler/test_vault.py) |
| WebAssembly independiente | El emisor añade entrada al conjunto que admite estructuras, opcionales y cierres. Node y Chromium 156 compararon la entrada UTF-8 y la salida con un ejecutable nativo. Node comprobó 12 traps, fallos del lector, una línea de 4.096 bytes, EOF y preservación de BOM en cadenas. Los programas que solo imprimen conservan la única importación `tripol.print`. Faltan más colecciones y bibliotecas, excepciones y paridad de la interfaz del Playground. [Node](../compiler/test_wasm.cjs) · [Chromium](../compiler/test_wasm_browser.py) |
| CLI, actualización y LSP | La CLI portátil cubre compilación, ejecución, pruebas de proyecto, formateo, inspección del AST, biblioteca estándar y Vault local. El actualizador de referencia ya consulta el repositorio oficial y conserva sus reglas de redirección y SHA-256. La API anterior responde con 301. Las versiones que rechazan esa redirección pueden actualizarse con los instaladores fijados. El actualizador nativo y el servidor de lenguaje siguen pendientes. [Referencia de la CLI](genesis.md) · [Migración del actualizador](update.md) |
| HTTP y HTTPS | Se comprueba HTTP plano de bajo nivel directamente contra loopback. El TLS de bajo nivel disponible en Windows usa WinHTTP. El cliente administrado usa `tripc-go net-run`. Contra un servidor TLS local se rechazó un certificado no confiable y se aceptó la CA configurada explícitamente. Para sustituir el lanzador falta un motor auditado en Linux y la paridad de HTTP/2, conexiones persistentes, cookies, autenticación, compresión, concurrencia, descargas, cancelación y multipart. [Pruebas de API](../compiler/native_api_test.py) |
| Discord | La biblioteca y el cliente de pipes compilan nativamente. Se verificaron siete tramas del puente y una sesión simulada con interacciones, Components V2, formularios, embeds, moderación y una continuación explícita que edita la respuesta. El Gateway administrado de Linux y las continuaciones automáticas siguen dependiendo de Go. Falta completar el transporte WebSocket independiente con TLS, Gateway con Resume, zlib-stream, reconexión y límites del API. La validación en Discord real requiere una aplicación y un servidor autorizados. [Pruebas del puente](../compiler/test_discord_adapter.py) |
| Memoria y tareas | El planificador cooperativo superó joins, esperas anidadas, errores, cancelación y expiración. En el estrés local completó 40.000 tareas y retuvo 2.560.000 bytes en la arena. `scratch` recupera asignaciones temporales y promueve alias persistentes al salir. La recuperación automática de tareas, el análisis interprocedimental de escape y alias y las garantías de objetos compartidos entre trabajadores siguen pendientes. [Tareas](../compiler/test_tasks.py) · [Promoción](../compiler/test_scratch.py) |
| FFI | Pendiente. Los emisores llaman a APIs de sistema con rutinas internas. Para exponer FFI a programas TRIPOL falta definir declaraciones, validar firmas y probar ABI Microsoft x64 y System V AMD64 contra DLL y SO escritas en C, incluida la propiedad de la memoria externa. [Arquitectura](genesis.md#implementación-y-alcance--implementation-and-scope) |
| Migración, publicación y documentación | Los workflows históricos v0.27.1 a v0.30 se ejecutan por solicitud y verifican si ya existe la release antes de publicar. v0.30 se fija a la revisión publicada. CI del ecosistema valida sus artefactos sin crear una release. La web comprueba versiones, enlaces oficiales y los ejemplos marcados de CLI y perfiles. `TRIPOL-AI.md` se sincroniza con `gh-pages`. [Validación web](https://github.com/tripollang/Tripol/actions/workflows/documentation-versions.yml) |

## Reproducibilidad y ejemplos

| Plataforma | Sondas | Ejemplos compilados | Ejemplos ejecutados | Comparaciones exactas | Comparaciones de propiedades |
| --- | ---: | ---: | ---: | ---: | ---: |
| Windows x86-64 | 64 | 1.076 | 894 | 890 | 4 |
| Linux x86-64 | 64 | 1.076 | 888 | 884 | 4 |

En ambos hosts, 182 ejemplos se compilaron y necesitan condiciones adicionales para ejecutarse. Seis ejemplos de gráficos que se ejecutaron en Windows quedan sin comparación en Linux por fallo de la referencia en esa plataforma. Las suites Go, `go vet` y `go test -race` pasaron en Linux. El detector de carreras instrumenta el código Go. La salida nativa se validó con pruebas funcionales y de estrés. [Auditoría reproducible](../compiler/audit_examples.cjs)

Stage 2 y Stage 3 produjeron los siguientes SHA-256 por plataforma con las mismas fuentes. El árbol `compiler/*.tri` contiene 6.816 líneas, incluidas 207 del archivo de plantillas generadas.

| Plataforma | SHA-256 compartido por Stage 2 y Stage 3 |
| --- | --- |
| Linux | `d427a35b8139bd9559bf1478fb34bc2be95efa61d598b8e88967dd62251a05d0` |
| Windows | `2a9f50cc342eb33dcb2a71cd1e9975010f8e57a429ec96bbf27313284baff050` |

El bootstrap inicial conserva Go como referencia. Una vez generado Stage 1, las siguientes generaciones, la CLI portátil, Vault local y el emisor WebAssembly se ejecutan sin el lanzador. Producción, el Playground público, transporte administrado, actualización y LSP conservan las dependencias indicadas arriba. [Guía del bootstrap](genesis.md#bootstrap-estricto--strict-bootstrap)

## Tamaño y rendimiento

Tamaños en bytes de `show "Hello, TRIPOL!"`, perfil `compact`.

| Emisor y destino | Base `e91d395` | Fase 4.2 |
| --- | ---: | ---: |
| Go, PE32+ | 1.536 | 2.048 |
| Go, ELF64 | 372 | 372 |
| TRIPOL, PE32+ | 2.560 | 2.560 |
| TRIPOL, ELF64 | 710 | 710 |

Medianas de 15 mediciones alternadas en Linux x86-64, AMD EPYC 7763 con una cuota de dos CPU. Se verificó la salida de cada programa. Cada Stage 2 recompiló sus propias fuentes. Para la carga de 4.497.975 bytes de fuente, se hicieron cinco compilaciones por revisión con GNU `time`.

| Carga | Base | Fase 4.2 |
| --- | ---: | ---: |
| 1.500 funciones, Stage 2 | 27,074 ms | 29,188 ms |
| Autocompilación, Stage 2 | 67,442 ms | 67,538 ms |
| 24.000 funciones, CLI nativa | 541,521 ms | 522,810 ms |
| RSS pico mediano, 24.000 funciones | 206.476 KiB | 206.360 KiB |
| Tamaño de Stage 2 | 347.235 B | 354.890 B |
| Tamaño de la CLI portátil de Linux | 402.012 B | 416.258 B |
| Stdout UTF-8 redirigido de 10,76 MB, CLI nativa | 15,059 ms | 11,792 ms |

La muestra de 1.500 funciones fue más lenta y la autocompilación tuvo un tiempo similar. La prueba Unicode mide escritura a un archivo temporal en Linux e incluye arranque. El coste de convertir a UTF-16 en una consola Windows queda por medir con cargas repetidas. Tampoco se midió un motor HTTP o Discord independiente ni la futura ABI de FFI. Los valores individuales, el RSS, los hashes y las condiciones de prueba se conservan en el informe. [Resultados](../benchmarks/self-v0.31-phase42-linux.json) · [Compilación](../compiler/benchmark.py) · [Ejecución](../compiler/benchmark_runtime.py) · [Proyecto grande](../compiler/test_scale.py)

## Validación continua

- [Compiler CI y artefactos descargables de desarrollo](https://github.com/tripollang/Tripol/actions/runs/46908343510)
- [TRIPOL Web Engine](https://github.com/tripollang/Tripol/actions/runs/46908366015)
- [Public ecosystem](https://github.com/tripollang/Tripol/actions/runs/46908343547)
- [QUANTUM X benchmarks](https://github.com/tripollang/Tripol/actions/runs/46908343554)
