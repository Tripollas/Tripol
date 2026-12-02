# TRIPOL v0.31.0 en desarrollo · Fase 4.2

La base `e91d395` incluye los cambios de la migración a `tripollang/Tripol`. Antes de cambiar el compilador, la compilación estricta confirmó 64 sondas, 1.076 ejemplos compilables y Stage 2 y Stage 3 idénticos. La última versión distribuida sigue siendo la vista previa v0.30.0. [Base de validación](https://github.com/tripollang/Tripol/actions/runs/46700797814) · [Versión distribuida](https://github.com/tripollang/Tripol/releases/tag/v0.30.0)

## Estado de las tecnologías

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
