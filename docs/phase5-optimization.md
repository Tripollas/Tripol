# TRIPOL v0.31 · Optimización final / Final optimization

Base de comparación / Comparison baseline · `0308fb1`. Todas las mediciones de esta página se hicieron en Linux x86-64 en un AMD EPYC 7763. / All measurements on this page were taken on Linux x86-64 on an AMD EPYC 7763.

## Compilador / Compiler

La carga y el análisis del proyecto de 24.000 funciones usaban aproximadamente 84 MB de arena en la base. La validación añadía 27 MB y la generación y el enlace añadían otros 84 MB. El lexer ahora salta los comentarios por bloques acotados, estima la capacidad de los tokens a partir de la densidad observada y evita crecimientos repetidos del AST. Las tablas locales se reutilizan al terminar cada función. El compilador conserva los slots que necesitan las capturas y evita repetir búsquedas al registrar símbolos en el ámbito exterior. La generación reserva el buffer de código de los proyectos grandes en `debug` y comparte el destino de las comprobaciones aritméticas.

On the baseline, loading and parsing the 24,000-function project used about 84 MB of arena, validation added 27 MB, and emission and linking added another 84 MB. The lexer now skips comments in bounded chunks, estimates token capacity from observed density, and avoids repeated AST growth. Function analysis recycles local symbol tables after nested inference completes, preserving the slots held by captures. Outer-scope binding avoids a redundant search. Emission preallocates the large-project `debug` code buffer and shares the failure branch for checked arithmetic.

| Perfil / Profile | Tiempo anterior → Fase 5 / Before → Phase 5 | Pico RSS anterior → Fase 5 / Peak RSS before → Phase 5 | Imagen anterior → Fase 5 / Image before → Phase 5 |
| --- | ---: | ---: | ---: |
| `check` | 276,877 → 227,279 ms | 108.720 → 63.268 KiB | — |
| `debug` | 363,219 → 293,294 ms | 190.896 → 96.292 KiB | 2.112.747 → 1.632.737 B |
| `compact` | 279,456 → 235,012 ms | 112.048 → 66.596 KiB | 120.996 → 120.926 B |
| `balanced` | 286,543 → 231,810 ms | 112.048 → 66.596 KiB | 120.996 → 120.902 B |
| `fast` | 282,193 → 267,387 ms | 112.048 → 66.596 KiB | 120.984 → 120.902 B |

Las medianas de etapas en `debug` fueron 225,33 → 198,39 ms para carga y análisis, 42,08 → 26,60 ms para validación y 73,46 → 45,88 ms para generar y enlazar. La mediana de `debug` quedó por encima de 250 ms y el pico RSS bajó de 100 MiB. / The `debug` stage medians were 225,33 → 198,39 ms for loading and parsing, 42,08 → 26,60 ms for validation, and 73,46 → 45,88 ms for emission and linking. The `debug` median remained above 250 ms and peak RSS fell below 100 MiB. [Mediciones y huellas / Samples and hashes](../benchmarks/results/phase5/compiler-linux.json)

El perfil `compact` elimina cuerpos inalcanzables. `balanced` también pliega árboles constantes seguros y usa operandos inmediatos cortos. `fast` añade operandos de 32 bits y sustitución selectiva de funciones escalares de un argumento. El valor del argumento se evalúa una vez y las comprobaciones se conservan, incluso al multiplicar por cero. `debug` conserva todos los cuerpos y comparte la ruta de error aritmético. El mismo kernel pequeño puede producir imágenes idénticas en dos perfiles.

`compact` removes unreachable function bodies. `balanced` also folds safe constant subtrees and uses short immediate operands. `fast` adds 32-bit immediates and selectively inlines one-argument scalar wrappers. It evaluates the argument once and retains checks, including for multiplication by zero. `debug` emits all bodies and shares the arithmetic error path. Two profiles can emit identical images for a small kernel.

Stage 2 y Stage 3 en Linux miden 437.596 B, la CLI portátil 602.552 B y el compilador del navegador 114.917 B. Las medidas de la base eran 445.110, 614.840 y 114.177 B, respectivamente. El navegador comprobó que su propio compilador se reconstruye byte por byte. / Linux Stages 2 and 3 are 437,596 B, the portable CLI is 602,552 B, and the browser compiler is 114,917 B. The baseline sizes were 445,110, 614,840 and 114,177 B, respectively. Chromium verified byte-identical browser self-bootstrap. [Bootstrap y sondas / Bootstrap and probes](../benchmarks/results/phase5/bootstrap-linux.json)

## Discord y bibliotecas / Discord and libraries

El Gateway entrega a los callbacks una sola proyección de la interacción. La proyección de JSON sigue validando toda la entrada después de encontrar las claves solicitadas y compara las claves en su posición original. La repetición de texto concatena bloques de longitud creciente y la creación de rangos usa una fórmula comprobada cuando la distancia cabe en un entero con signo. Los rangos extremos conservan el recorrido comprobado. / The Gateway delivers one interaction projection to its callbacks. JSON projection still validates the entire input after finding the requested keys and compares keys in place. Text repetition concatenates growing chunks. Range construction uses a checked formula when the signed span fits, and retains the checked walk for extreme ranges.

| Microbenchmark / Microbenchmark | Base / Baseline | Fase 5 / Phase 5 |
| --- | ---: | ---: |
| JSON lookup, 50.000 | 91,1 ms | 85,6 ms |
| `text.repeat_text`, 4.000 × 4 KiB | 1.505,8 ms | 15,5 ms |
| `arrays.range`, 200 × 40.000 | 71,2 ms | 32,1 ms |

Se usó la misma CLI con ambas revisiones de la biblioteca. Los números corresponden a cargas concretas. / Both library revisions used the same CLI. Numbers apply to the specific workloads. [Scripts](../benchmarks/discord_json.py) · [Muestras / Samples](../benchmarks/results/phase5/)

| Adaptador / Adapter | Eventos/s / Events/s | p95 | p99 | Embeds + botón/s / Embeds + button/s | Components V2/s |
| --- | ---: | ---: | ---: | ---: | ---: |
| TRIPOL `0308fb1` | 265.930 | 3,045 µs | 3,777 µs | 311.759 | 1.356.782 |
| TRIPOL Fase 5 | 289.789 | 2,945 µs | 3,577 µs | 286.275 | 1.640.026 |
| discord.js | 482.684 | 1,362 µs | 1,453 µs | 31.753 | 115.504 |
| TypeScript + discord.js | 598.265 | 1,363 µs | 1,443 µs | 31.751 | 123.623 |

El adaptador mide un despacho local de `GUILD_CREATE` y construcciones concretas de mensajes. Components V2 superó 1,5 millones/s. El despacho quedó por debajo de 300.000 eventos/s y la ruta de embed tradicional con botón perdió rendimiento. / The adapter measures local `GUILD_CREATE` dispatch and specific message builds. Components V2 exceeded 1.5 million/s. Dispatch remained below 300,000 events/s and the traditional embed and button case regressed. [Resultados y muestras / Results and samples](../benchmarks/results/phase5/discord-adapters.json)

## Botones con Gateway y HTTP locales / Buttons with local Gateway and HTTP

| Adaptador / Adapter | p50 total | p95 total | p99 total | RSS combinado / Combined KiB | Arranque / Startup | CPU por ronda / CPU per run |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| TRIPOL `0308fb1` | 0,656 ms | 0,948 ms | 4,350 ms | 8.216 | 17,7 ms | 53,3 ms |
| TRIPOL Fase 5 | 0,518 ms | 0,750 ms | 1,958 ms | 8.196 | 16,8 ms | 40,6 ms |
| Python + discord.py | 0,776 ms | 1,021 ms | 1,278 ms | 38.728 | 204,0 ms | 287,4 ms |
| JavaScript + discord.js | 1,353 ms | 4,860 ms | 6,224 ms | 97.820 | 464,5 ms | 591,7 ms |
| TypeScript + discord.js | 1,289 ms | 4,790 ms | 6,468 ms | 97.452 | 497,7 ms | 605,8 ms |

Se midieron 560 interacciones por adaptador en siete rondas intercaladas, con 12 interacciones de calentamiento por proceso. El p99 de Python fue menor que el de TRIPOL. El JSON incluye tiempos de recepción, callback, construcción, envío y confirmación. Se usaron TLS y los clientes REST reales de las bibliotecas con un servidor local. La conexión a la plataforma de Discord queda pendiente de una aplicación y un servidor autorizados. / We measured 560 interactions per adapter over seven interleaved rounds with 12 warmup interactions per process. Python had lower p99 than TRIPOL. The JSON contains reception, callback, construction, HTTP submission and acknowledgement timings. The SDKs used their real REST clients against the local TLS fixture. Connection to Discord requires an authorized application and server. [Código y reproducción / Source and reproduction](../benchmarks/discord_buttons/) · [Muestras comprimidas / Compressed samples](../benchmarks/results/phase5/discord-buttons.json.gz)

## Lenguajes / Languages

| Lenguaje / Language | Fibonacci (ms) | Carga mixta / Mixed (ms) | RSS Fibonacci (KiB) | ELF Fibonacci (B) |
| --- | ---: | ---: | ---: | ---: |
| TRIPOL | 7,762 | 4,344 | 24 | 1.969 |
| TRIPOL 0308fb1 | 7,840 | 4,802 | 28 | 2.003 |
| C | 0,022 | 1,212 | 604 | 16.240 |
| C++ | 0,022 | 1,228 | 600 | 16.264 |
| Rust | 4,818 | 1,361 | 1.084 | 375.264 |
| Go | 5,599 | 1,787 | 1.836 | 1.495.192 |
| Python | 145,311 | 191,612 | 6.596 | — |
| JavaScript | 46,558 | 20,690 | 33.428 | — |
| TypeScript | 46,075 | 20,418 | 33.460 | — |

Los compiladores de C, C++, Rust y Go obtuvieron los menores tiempos de ejecución en las dos cargas. Los informes conservan los tiempos de arranque, compilación, muestras de RSS y tamaños de runtime. Las cifras de RSS son picos observados y pueden subestimar los procesos más breves. / C, C++, Rust and Go had the shortest execution times in both workloads. Reports include startup and build times, RSS samples and runtime sizes. RSS is an observed peak and may underestimate the shortest processes.

Fibonacci verifica el resultado 832040 con suma comprobada. La carga mixta ejecuta 500.000 accesos a bytes ASCII y actualizaciones de un arreglo de 1.024 posiciones con aritmética modular. Se registraron siete muestras por programa con calentamiento, orden alterno y compilaciones repetidas con cachés calientes. La comparación JSON anterior mide las dos revisiones de TRIPOL. / Fibonacci checks the result 832040 with checked addition. The mixed workload performs 500,000 ASCII byte accesses and writes into a 1,024-slot array with modular arithmetic. Seven samples per program used warming, alternating order and repeated builds with warm caches. The JSON comparison above measures the two TRIPOL revisions. [Código / Source](../benchmarks/quantum_x.py) · [Fibonacci](../benchmarks/results/phase5/fibonacci.json) · [Carga mixta / Mixed workload](../benchmarks/results/phase5/mixed.json)

## Validación y límites / Validation and limits

- 64 bibliotecas, 1.086 ejemplos nativos compilados y 321 ejemplos WebAssembly equivalentes más 10 exclusivamente nativos. El oráculo de referencia no pudo ejecutar seis ejemplos, que se conservan en el informe diferencial. / 64 libraries, 1,086 compiled native examples, and 321 matching WebAssembly examples plus 10 native-only examples. The reference oracle could not execute six cases, which remain visible in the differential report.
- Un millón de esperas de propiedad exclusiva con cero bytes de crecimiento adicional en la arena. HTTP local reutilizó 1.998 de 2.000 solicitudes en dos conexiones, con cero crecimiento de arena en la prueba. / One million exclusive awaits added zero arena bytes. The local HTTP stress test reused 1,998 of 2,000 requests across two connections and added zero arena bytes.
- Las distribuciones de desarrollo se verifican en CI. La mejora de registros se limita a conservar operandos escalares en el acumulador de x86-64. Se conserva el SSE2 existente para JSON. La vectorización AVX2 general, el asignador global de registros, TIR y SSA universales, y la optimización específica de `math`, `random`, `http` y `async` quedan fuera de los cambios medidos. / CI verifies the development distributions. Register improvements keep scalar operands in the x86-64 accumulator. Existing JSON SSE2 remains in use. General AVX2 vectorization, a global register allocator, universal TIR and SSA, and dedicated `math`, `random`, `http` and `async` optimizations are outside the measured changes.
