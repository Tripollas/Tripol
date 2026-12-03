# Serialización local de SDK de Discord / Local Discord SDK serialization

## Reproducción / Reproduction

Linux x86-64, AMD EPYC 7763 con tres CPU visibles, kernel 6.18.57 y glibc 2.41. TRIPOL 0.28 del commit `185f061` compilado con Go 1.23.12 y perfil `turbo`. Discord.py 2.6.4 con CPython 3.12.14, Discord.js 14.25.1 con Node 24.22.3 y Serenity 0.12.5 con Rust 1.85.0 en modo release.

The recorded run used Linux x86-64 and an AMD EPYC 7763 with three visible CPUs. The pinned Python, npm and Cargo dependencies are included. Build the TRIPOL compiler from the checkout being evaluated, then run the commands below in this directory.

```sh
npm ci --ignore-scripts
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cargo build --manifest-path serenity/Cargo.toml --release --locked
tripol build serialize.tri --target linux --profile turbo -o tripol-serializer
python3 run.py --runs 7 --count 20000
```

Cada muestra crea y serializa 20.000 veces el mismo embed y una fila con un botón. El segundo caso usa un Container V2 con Text Display. La prueba verifica datos, colores, flags y estructura de cada salida después de medir. Se rotó el orden de los programas en las siete muestras y se publica la mediana. El arranque se mide hasta que el proceso puede recibir trabajo. Se lee RSS en reposo y el pico de RSS en `/proc`. El tiempo de CPU incluye el arranque. La tasa representa payloads serializados por segundo.

Each run builds and serializes the same embed and button row 20,000 times. The second workload is a V2 Container with Text Display. The harness validates the equivalent output fields, rotates process order and records the median of seven samples. Startup ends when the process accepts work. Idle and peak resident memory come from `/proc`. CPU time includes startup. Payload throughput measures serialization.

## Resultados / Results

| Carga / Workload | SDK | Arranque / Startup ms | RSS reposo / Idle KiB | RSS pico / Peak KiB | CPU ms | Serialización / Serialization ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Embed + botón | TRIPOL | 0.341 | 52 | 60 | 70.540 | 71.640 |
| Embed + botón | Discord.js | 397.736 | 76,032 | 99,300 | 1,025.284 | 549.675 |
| Embed + botón | Discord.py | 199.594 | 36,556 | 36,728 | 638.676 | 417.022 |
| Embed + botón | Serenity | 1.319 | 1,116 | 1,124 | 13.396 | 12.247 |
| Components V2 | TRIPOL | 0.393 | 52 | 60 | 14.213 | 13.850 |
| Components V2 | Discord.js | 344.214 | 75,768 | 96,440 | 627.236 | 118.191 |
| Components V2 | Discord.py | 187.608 | 36,548 | 36,792 | 424.027 | 194.822 |

Serenity 0.12.5 aporta el caso común de embed y botón. Su API de construcción publicada carece del Container V2 tipado usado por las otras tres implementaciones. En TRIPOL se eliminaron validaciones UTF-8 redundantes del código que ya contaba caracteres con validación. Las dos cargas pasaron de 85.129 a 71.640 ms y de 19.021 a 13.850 ms. [Antes](results-before-utf8.json) · [Después](results.json)

The Serenity 0.12.5 builder contributes to the common embed and button case. Its released builder lacks the typed V2 Container used by the other three implementations. TRIPOL removed redundant UTF-8 checks from paths that already validated when counting characters. The two workloads went from 85.129 to 71.640 ms and from 19.021 to 13.850 ms. [Before](results-before-utf8.json) · [After](results.json)

El adaptador ELF de TRIPOL ocupa 38.082 B y el ejecutable de Serenity 552.368 B. La instalación de `node_modules` para la prueba ocupa 19.556.278 B y `site-packages` del entorno de pruebas de Python ocupa 32.537.691 B. Estos son componentes medidos individualmente. El tamaño desplegado de un bot incluye los lanzadores, intérpretes y demás dependencias de ejecución, y requiere una comparación separada.

The TRIPOL ELF adapter is 38,082 B and the Serenity executable is 552,368 B. The installed Node dependencies are 19,556,278 B and Python's test environment site packages are 32,537,691 B. These measurements cover individual components. Deployed bot size includes launchers, interpreters and other runtime dependencies and needs a separate test.

Las pruebas conectadas, la latencia de comandos, el rendimiento del Gateway y la estabilidad prolongada requieren otra carga. / Connected tests, command latency, Gateway throughput and long-run stability require a separate workload. [Validación conectada / Live validation](../../docs/discord-validation.md)

## Fase 4.3 · JavaScript y TypeScript

Compila ambas implementaciones con la misma biblioteca discord.js. La variante TypeScript usa `serialize.cts` y se ejecuta como JavaScript en el mismo Node. El despliegue de la variante compilada excluye TypeScript y demás dependencias de compilación. La opción `--dispatch` verifica el mismo paquete Gateway `GUILD_CREATE` y el mismo acumulador en todos los adaptadores. Cada intervalo incluye el parseo de JSON, la proyección del mensaje, el despacho y el callback. Se ordenan las muestras fuera del intervalo de medición para obtener percentiles.

Both Node adapters use the same discord.js version. TypeScript compiles `serialize.cts` to JavaScript and runs on the same Node. Runtime dependency size excludes the TypeScript compiler. The dispatch test validates the same `GUILD_CREATE` packet and callback result in every adapter. Each latency sample includes JSON parsing, message projection, dispatch and the callback. Samples are sorted outside the measured interval. The Node fixture uses `EventEmitter`. TRIPOL uses `GatewayEvents.preview`. Network timing and live Gateway internals are outside this fixture.

```sh
cd benchmarks/discord_sdks
npm ci --ignore-scripts
npx --no-install tsc serialize.cts --strict --module NodeNext --target ES2022 --skipLibCheck --outDir ts-build
tripc build serialize.tri --profile fast -o tripol-serializer
python3 run.py --js-only --typescript ts-build/serialize.cjs --dispatch --runs 7 --count 20000
```

El adaptador TRIPOL necesita la CLI nativa de la v0.31 con `stdlib` disponible. Para comparar contra la fase previa, compila el mismo `serialize.tri` con ese compilador y sus fuentes `stdlib`, y pásalo en `--tripol-before`. [Resultados / Results](../self-v0.31-phase43-linux.json)

## Fase 4.3.1 · Muestras completas / Full samples

Usa `--warmup 1 --raw-samples` para descartar una ejecución corta por carga y guardar cada muestra posterior, además de las medianas. La comparación emparejada usa la revisión `4988aff` y el mismo código de prueba. El arnés lanza un proceso fresco por muestra. La carga local de despacho conserva la validación de los identificadores y el resultado del callback. Las sesiones WebSocket simuladas se verifican por separado con `compiler/test_native_discord.py`.

Use `--warmup 1 --raw-samples` to discard a short run per workload and record every subsequent sample with its median. The paired comparison uses revision `4988aff` and the same fixture. Each sample runs in a fresh process. Dispatch checks the projected IDs and the callback result. The simulated WebSocket session has a separate test in `compiler/test_native_discord.py`. [Fase 4.3.1](../self-v0.31-phase431-linux.json)


## Fase 4.4 · Cadenas, JSON y despacho / Strings, JSON and dispatch

La carga conserva el paquete `GUILD_CREATE`, la verificación del callback, el mismo número de tandas y las validaciones de ambas cargas de serialización. Se volvió a ejecutar `0f1bc98` en la misma ronda. La prueba aislada de SSE2 usa `json.valid` con cadenas ASCII, comparando la versión nativa con la implementación escalar del mismo código fuente. Los resultados de esa prueba y los de Discord se guardan por separado.

The fixture retains the `GUILD_CREATE` packet, callback check, batch count and validation of both serialization workloads. The comparison reruns `0f1bc98` in the same round. A separate ASCII `json.valid` fixture compares native SSE2 with the scalar implementation from the same source. The scanner and Discord samples are recorded separately. [Datos / Data](../self-v0.31-phase44-linux.json) · [Metodología / Methodology](../../docs/memory-async.md)

## Fase 4.4.1 · Proyección de eventos / Event projection

Las siete tandas de 20.000 operaciones usan el mismo programa de prueba, un calentamiento y la rotación de adaptadores descritos arriba. Cada compilador TRIPOL usa la biblioteca estándar de su revisión. El resultado incluye latencias, CPU, memoria residente y arranque, además de la tasa de despacho y serialización. El registro también conserva tamaños, versiones y muestras individuales.

The seven batches of 20,000 operations use the same fixture, one warm-up and the adapter rotation described above. Each TRIPOL compiler uses the standard library from its revision. The results include latency, CPU, resident memory and startup as well as dispatch and serialization throughput. The record also contains sizes, versions and individual samples.

| Adaptador / Adapter | Eventos/s | p95 (µs) | p99 (µs) | Components V2/s | Embed + botón/s |
| --- | ---: | ---: | ---: | ---: | ---: |
| TRIPOL `752f30f` | 238.121 | 3,707 | 9,046 | 1.427.611 | 288.983 |
| TRIPOL Fase 4.4.1 | 289.675 | 3,046 | 6,311 | 1.298.016 | 299.638 |
| JavaScript + discord.js | 750.133 | 1,934 | 2,624 | 158.001 | 36.573 |
| TypeScript + discord.js | 774.125 | 1,313 | 2,474 | 153.943 | 37.393 |

La mejora local de despacho fue del 21,6 %. Components V2 bajó un 9,1 % en la misma ronda. La carga mide el despacho dentro del proceso. La prueba de transporte local con WSS y REST, y las pruebas conectadas contra Discord, usan metodologías distintas. / Local dispatch improved by 21.6%. Components V2 declined by 9.1% in the same round. The fixture measures in-process dispatch. The WSS and REST loopback test and connected Discord tests use separate methods. [Datos / Data](../self-v0.31-phase441-linux.json) · [Validación conectada / Live validation](../../docs/discord-validation.md)
