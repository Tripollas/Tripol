# TRIPOL v0.31 · Estabilidad final / Final stability

La base del compilador es `0bfcca1`. La integración de `9f8ebc4` se limita al instalador que vive en `installer/desktop` y a la consolidación del catálogo. El transporte, el compilador y las bibliotecas que se conservan proceden de `main`. / The compiler baseline is `0bfcca1`. Integration from `9f8ebc4` covers the installer in `installer/desktop` and the catalog consolidation. The transport, compiler and retained library implementations come from `main`.

| Inventario / Inventory | v0.30/previous | v0.31 RC |
| --- | ---: | ---: |
| Bibliotecas oficiales / Official libraries | 64 | 56 |
| Funciones únicas / Unique functions | 779 | 733 |
| Métodos únicos / Unique methods | 307 | 307 |
| Variantes de firmas / Signature variants | 1.252 | 1.206 |
| Ejemplos web equivalentes / Equivalent web examples | 321 | 287 |
| Ejemplos nativos del Playground / Native Playground examples | 10 | 10 |

La matriz conserva el índice y el resultado de migración de los 331 ejemplos anteriores. Identifica 290 conservados, siete migrados y 34 retirados. En los 1.086 casos de referencia registra 968 conservados, 74 migrados y 44 retirados. Los alias HTTPS confluyen con operaciones seguras del nuevo módulo. / The matrix retains the index and migration status of the 331 previous Playground examples. It identifies 290 retained, seven migrated and 34 retired. Of the 1,086 reference cases, it records 968 retained, 74 migrated and 44 retired. The HTTPS aliases converge on secure operations in the new module. [Matriz / Matrix](phase6-equivalence.json)

El bootstrap ejecuta pruebas diferenciales, límites, excepciones y un millón de esperas exclusivas. La prueba determinista de estabilidad comprueba 400 operaciones enteras y 67 entradas mal formadas en la CLI nativa. Los cuatro perfiles generan imágenes reproducibles. Las pruebas históricas de gráficos siguen compilando contra su árbol de bibliotecas de regresión. / The bootstrap runs differential, bounds, exception and one-million-exclusive-await tests. The deterministic stability test checks 400 integer operations and 67 malformed inputs in the native CLI. All four profiles emit reproducible images. Historical graphics tests still compile against their regression library tree. [Prueba / Test](../compiler/test_stability.py)

El canal firmado incluye un procedimiento de firma fuera del repositorio y una prueba con claves desechables. La aceptación del canal oficial requiere que el propietario instale la clave pública autorizada, firme los manifiestos por plataforma y compruebe activación y rollback mediante HTTPS. / The signed channel has an offline signing procedure and a disposable-key test. Official channel acceptance requires the owner to install the authorized public key, sign both platform manifests and verify activation and rollback over HTTPS. [Procedimiento / Procedure](update.md#canal-firmado-de-producción--production-signed-channel)

[Notas / Notes](release-v031.md) · [Instalación / Installation](native-distribution.md) · [Web y HTTPS](web.md) · [Mediciones base / Baseline measurements](phase5-optimization.md)


## Prueba sostenida de Discord / Discord soak test

El candidato completó 60.000 respuestas privadas en una conexión Gateway local, después de 25 interacciones de calentamiento. El proceso duró 28,29 s. Las latencias p50, p95 y p99 fueron 0,492, 0,739 y 0,959 ms. El pico de memoria del árbol de procesos fue de 8.204 KiB y se mantuvo en ese valor desde el cuarto segundo hasta la última muestra. La comparación de estas colas de latencia con la Fase 5 requiere considerar las diferentes duraciones de las pruebas. / The candidate completed 60,000 private replies on one loopback Gateway connection, after 25 warmup interactions. The process ran for 28.29 s. The p50, p95 and p99 latencies were 0.492, 0.739 and 0.959 ms. The process tree peaked at 8,204 KiB and stayed at that value from the fourth second through the last sample. The Phase 5 run used a different workload length. [Banco y metodología / Harness and methodology](../benchmarks/discord_buttons)

La diferencia de la ruta de embeds clásicos se volvió a medir separando el cambio del compilador de las bibliotecas. Una repetición local en la Fase 5 midió 319.364 payloads/s en la base, 306.194 con solo el compilador actualizado y 312.573 con ambos cambios. El candidato conserva la ruta validada. La comprobación conectada queda pendiente de una aplicación y un servidor autorizados. / A follow-up measurement in Phase 5 isolated the reference library from compiler changes. It measured 319,364 payloads/s in the baseline, 306,194 after updating only the compiler and 312,573 with both updates. The candidate retains the validated path. Connected Discord validation requires an authorized application and server.

## Rendimiento del compilador / Compiler performance

Nueve mediciones intercaladas de las CLI de Fase 5 y Fase 6 con el mismo proyecto de 24.000 funciones dieron medianas de 304,647 y 304,103 ms en `balanced`. La referencia publicada de la Fase 5 fue 231,810 ms en otra sesión. El par intercalado mantuvo 66.596 KiB de RSS en `balanced` y 96.292 KiB en `debug`. Los cuatro perfiles emitieron binarios idénticos a los de la Fase 5 para esta carga. El Stage 2 de Linux mide 437.947 B, la CLI 602.552 B y el módulo del navegador 115.103 B. / Nine interleaved runs of the Phase 5 and Phase 6 CLIs on the same 24,000-function project gave medians of 304.647 and 304.103 ms in `balanced`. The published Phase 5 reference was 231.810 ms in a different session. The paired run retained 66,596 KiB RSS in `balanced` and 96,292 KiB in `debug`. All four profiles emitted byte-identical images to Phase 5 for this workload. Linux Stage 2 is 437,947 B, the CLI is 602,552 B, and the browser module is 115,103 B. [Muestras / Samples](../benchmarks/results/phase6/compiler-linux.json)
