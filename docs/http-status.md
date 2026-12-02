# Estado de HTTP / HTTP status

La v0.31 en desarrollo incorpora un lanzador HTTP/HTTPS nativo optativo basado en libcurl. La guía documenta los dos protocolos, el soporte verificado, las dependencias y las diferencias con el lanzador de referencia. / The v0.31 development build adds an optional native HTTP/HTTPS launcher based on libcurl. The guide describes both protocols, verified coverage, dependencies and differences from the reference launcher. [Fase 4.3](native-transport.md)

| Área | Estado | Evidencia |
| --- | --- | --- |
| HTTP y HTTPS | Verificados siete verbos, autenticación, encabezados, JSON, formularios, certificados inválidos, HTTP/2 y compresión Gzip, Brotli y Zstd | [Transporte local](../internal/httptransport/http_test.go), [ejemplo nativo](../core/http_transport_test.go) |
| Persistencia de cookies | Verificada en la reapertura, con aislamiento, bloqueo, dominio, ruta, caducidad y eliminación de valores de sesión | [Pruebas de cookies y métricas](../internal/httptransport/cookies_test.go), [guía bilingüe](http.md#persistencia-y-telemetría--persistence-and-telemetry) |
| Telemetría de cliente | Peticiones, errores, cancelaciones, intentos, reutilización, bytes y latencia acumulada. CPU y RAM se miden para el proceso completo en el benchmark | [Métricas](../internal/httptransport/metrics.go) |
| Archivos y tareas HTTP | Verificadas carga multipart y descarga incremental, cancelación, destino intacto en fallos y recolección de trabajos | [Pruebas de transferencia y cancelación](../internal/httptransport/http_test.go) |
| Continuaciones de Discord | Verificadas localmente la cancelación y la edición única, encolada, de un panel. Validación conectada pendiente | [Prueba TLS local](../internal/discordtransport/http_continuation_test.go), [reconexión y Resume simulados](../internal/discordtransport/transport_test.go), [guía](discord.md#http-diferido-con-paneles--deferred-http-panels) |
| Diez comandos de ejemplo | Código verificado por el compilador. Pendientes las respuestas de proveedores y las interacciones reales en Discord | [Aplicaciones](../examples/discord_http_apps.tri), [servicios](../examples/discord_http_services.tri), [pruebas manuales](http.md#pruebas-manuales-de-discord--manual-discord-checks) |
| Colecciones de syntax | Verificadas listas de objetos, listas anidadas, alias tipados, comprobación de tipos y protección de la arena temporal | [Pruebas nativas y WebAssembly](../core/object_lists_test.go), [guía del lenguaje](language.md#simple-r3-collection-and-json-types--colecciones-y-tipos-json) |
| Decodificación tipada | Verificados structs, listas, cadenas, booleanos, enteros, claves duplicadas y entradas malformadas. Incluye decimales y valores nulos | [Pruebas](../core/object_lists_test.go), [ejemplo](../examples/simple_r3_objects.tri) |
| Callbacks generales | Verificadas las capturas de escalares, estructuras y listas. Sigue pendiente el paralelismo general de callbacks TRIPOL | [Guía del lenguaje](language.md) |
| Rendimiento y estabilidad | Mediciones locales de seis clientes y la base 08063b3. Prueba sostenida de 150.000 peticiones. Medición Windows y Linux en GitHub Actions | [Metodología y datos](../benchmarks/http_r2/) |
| Validación conectada | Pendiente con acceso autorizado a Discord y proveedores. Las pruebas con servidores locales cubren fallos controlados | [Pasos de validación](http.md#pruebas-manuales-de-discord--manual-discord-checks) |

## Final Polish

| Área / Area | Estado / Status | Evidencia / Evidence |
| --- | --- | --- |
| Endpoints and HTTP transport | Verified private response format and grouped I/O. The native fixture verifies newlines, quotes, headers and Unicode round-trip. Legacy frame actions remain available. | [Native transport test](../core/http_transport_test.go), [performance data](../benchmarks/http_r2/) |
| Named arguments and nullables | Verified named arguments on functions, overloads, methods and struct constructors. Tests check source-order evaluation, optional defaults and fallback. | [Compiler tests](../core/final_polish_test.go) |
| Scalar closures | Verified independent snapshots, nested captures, returning callbacks, and protection against retaining a closure allocated in a temporary arena. See Final Completion for shared aggregate captures. | [Lifetime tests](../core/final_polish_test.go) |
| Typed JSON | Verified defaults, optional values, nested lists and records, field validation and exact finite binary64 round trips. | [Decimal and typed JSON tests](../core/final_polish_test.go), [official example](../examples/simple_r3_polish.tri) |
| Async task protocol | Verified `async` and `await` on launcher-backed HTTP, task grouping and response collection. See Final Completion for cooperative native tasks and supported Discord awaits. | [Native task test](../core/http_transport_test.go), [HTTP group example](../examples/http_async_group.tri) |
| Sustained workloads | One million real local GETs in about 208 seconds. Multi-hour runs and live Discord validation remain pending. | [One million results](../benchmarks/http_r2/results-polish-million-linux.json), [manual validation](http.md#pruebas-manuales-de-discord--manual-discord-checks) |

## Final Completion

| Área / Area | Estado / Status | Evidencia / Evidence |
| --- | --- | --- |
| async | Verificados los bloques, funciones, retornos, espera de una lista, cancelación en cola, plazos y propagación de excepciones. El planificador coopera en un hilo y acota tareas activas y profundidad. | [Pruebas de compilador y ejecutables](../core/completion_test.go), [guía](language.md#async-core-r1--tareas-nativas) |
| Parallel workers and task memory | Pendientes los trabajadores para ejecutar código TRIPOL arbitrario en paralelo, la cancelación a mitad de un cálculo y la recuperación de registros de tareas completadas. | [Runtime](../native/liberty.S), [alcance](language.md#async-core-r1--tareas-nativas) |
| syntax | Verificados los closures salientes con estructuras y listas compartidas, los snapshots de escalares, los argumentos nombrados, las listas tipadas y los opcionales. Se protege la frontera de memoria temporal. | [Capturas y tareas](../core/completion_test.go), [regresiones](../core/final_polish_test.go), [JSON tipado](../core/object_lists_test.go) |
| Discord await | Comandos, botones, selectores y formularios verificados en una integración local con resultados HTTP fuera de orden. Un botón actualiza el mensaje original mediante un ACK de componente. El ejemplo completo compila para Windows y Linux. Se admite un único punto de espera con el patrón documentado. | [Prueba de Gateway y puente](../core/discord_bridge_linux_test.go), [bot de ejemplo](../examples/discord_async_dashboard.tri) |
| Live Discord | Pendiente en Windows y Linux con credenciales y servidor autorizados. La reconexión, Resume, cancelación y edición se prueban con servidores locales. Quedan pendientes las pruebas conectadas y durante varias horas. | [Pruebas locales](../internal/discordtransport/transport_test.go), [validación manual](http.md#validación-del-panel-asíncrono--async-dashboard-validation) |
| HTTP optimization | Perfil local, mediciones emparejadas con `ab69048` y comparativas con cinco clientes. El objetivo de 6.000 GET/s concurrentes sigue pendiente en la comparación local emparejada. | [Metodología y resultados](../benchmarks/http_r2/#final-completion) |
| Ecosistema / Ecosystem | El catálogo conserva sus 64 bibliotecas. El Playground distingue las tareas nativas de los closures compatibles con WebAssembly. La publicación del motor y los artefactos se verifican en CI. | [Auditoría de firmas](../cmd/tripol-web/verify-reference.cjs), [GitHub Actions](https://github.com/tripollang/Tripol/actions) |
