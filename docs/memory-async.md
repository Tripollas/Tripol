# Memoria, cadenas y tareas / Memory, strings and tasks

TRIPOL v0.31.0 en desarrollo. Compilador escrito en TRIPOL para Windows y Linux x86-64. / TRIPOL v0.31.0 development. TRIPOL-written compiler for Windows and Linux x86-64.

## Fase 4.4.1 · Propiedad y cancelación / Phase 4.4.1 · Ownership and cancellation

El compilador propio identifica tareas recién creadas en un `await` directo y sigue retornos directos a través de funciones que crean o reenvían una tarea nueva. Una prueba de procedencia con resultado incierto conserva el identificador duradero. Si la prueba es concluyente, el runtime recicla los 16 bytes del identificador después de entregar el resultado o propagar el error. Si la espera falla antes de ejecutar la tarea, primero la retira de la cola. Esta optimización conserva el orden FIFO.

The self-hosted compiler recognizes fresh tasks in a direct `await` and follows direct returns across functions that create or forward a new task. Unproven provenance keeps a durable handle. With proven exclusive ownership the runtime recycles the 16-byte handle after delivering the result or raising the error. If the wait fails before dispatch, the task is first removed from the queue. The optimization preserves FIFO order.

Las capturas generadas por `async` ahora usan buffers del planificador reutilizables. Se copian los valores de las capturas antes de ejecutar el trabajo. La devolución de un objeto conserva sus referencias subyacentes aunque se recicle el buffer o el identificador. Los identificadores almacenados, prestados o con alias conservan su resultado. El compilador rechaza crear, esperar o unir tareas locales directamente dentro de `scratch`. La comprobación dinámica cubre las llamadas indirectas.

Compiler-generated `async` captures now use reusable scheduler buffers. Capture values are copied before dispatch. A returned object retains its underlying references when the buffer or handle is recycled. Stored, borrowed and aliased handles keep their result. The compiler rejects directly spawning, awaiting or joining local tasks within `scratch`. The runtime guard covers indirect calls. [Pruebas de propiedad y alias / Ownership and alias tests](../compiler/test_tasks.py)

`jobs.join()` toma una instantánea de un `list[task[T]]`, devuelve los resultados en el orden de la lista y conserva el primer error que observa. Ante un fallo retira hermanos pendientes y solicita cancelación a los activos. `job.request_cancel()` señala una tarea activa y `task_checkpoint()` propaga el error 125 en el hilo cooperativo. Una espera que hace avanzar la cola también comprueba la señal. `job.cancel()` mantiene su contrato para tareas pendientes y `await jobs` mantiene la espera ordenada anterior.

`jobs.join()` snapshots membership in a `list[task[T]]`, returns results in list order and preserves the first observed error. On failure it removes queued siblings and requests cancellation of active siblings. `job.request_cancel()` signals a running task and `task_checkpoint()` raises error 125 on the cooperative thread. An await that drives the queue also checks the signal. `job.cancel()` retains its queued-task contract and `await jobs` keeps the previous ordered wait. [Referencia del planificador / Scheduler reference](genesis.md#tareas-y-paquetes--tasks-and-packages)

En Discord se pueden encadenar esperas HTTP de nivel superior tras el reconocimiento inicial. Los valores locales `int`, `bool` y `string` usados en las etapas siguientes se copian en el mensaje de continuación. El lanzador conserva la ruta y el plazo originales durante la cadena. Las referencias a objetos, las capturas iniciales y las suspensiones automáticas dentro de ramas o bucles tienen un alcance diferente del planificador general y siguen pendientes en Discord.

Discord supports chained top-level HTTP awaits after the initial acknowledgement. Local `int`, `bool` and `string` values used by later stages are copied into the continuation message. The launcher retains the original route and deadline through the chain. Discord object references, initial captures and automatic suspension inside branches or loops are outside the supported callback pattern. [Guía de Discord / Discord guide](discord.md#espera-http-en-callbacks--awaiting-http-in-callbacks)

### Mediciones de la Fase 4.4.1 / Phase 4.4.1 measurements

Linux x86-64, AMD EPYC 7763, con dos CPU de cuota. Las cifras comparan la base `752f30f` recompilada con el código de esta fase, en el mismo entorno. Cada caso de tareas usa siete muestras alternadas. La carga exclusiva espera una tarea nueva a través de dos funciones. El programa de estabilidad repite esa carga en 50 tandas de 20.000 tareas, comprueba que la cola se vacía en cada tanda y conserva 88 B de arena usada de principio a fin durante 60,06 s.

Linux x86-64 on an AMD EPYC 7763 with a two-CPU quota. The figures compare a rebuilt `752f30f` with this phase's code in the same environment. Each task case uses seven alternating samples. The exclusive case awaits a fresh task through two functions. The stability program repeats the case in 50 batches of 20,000 tasks, checks that the queue drains in every batch and holds arena use at 88 B throughout 60.06 s. [Arnés / Harness](../compiler/benchmark_memory.py) · [Muestras y código de la prueba de estabilidad / Samples and stability source](../benchmarks/self-v0.31-phase441-linux.json)

| Carga / Workload | Base `752f30f` | Fase 4.4.1 |
| --- | ---: | ---: |
| 40.000 tareas, arena retenida / 40,000 tasks, retained arena | 1.280.064 B | 640.144 B |
| 100.000 tareas, arena retenida / 100,000 tasks, retained arena | 3.200.064 B | 1.600.144 B |
| 1.000.000 tareas, arena retenida / 1,000,000 tasks, retained arena | 32.000.064 B | 16.000.144 B |
| 1.000.000 tareas, RSS pico / 1,000,000 tasks, peak RSS | 31.232 KiB | 15.616 KiB |
| 1.000.000 tareas, tiempo interno / 1,000,000 tasks, internal time | 44,168 ms | 41,577 ms |
| 1.000.000 esperas exclusivas, arena adicional / 1,000,000 exclusive awaits, additional arena | 32.000.000 B | 0 B |
| 1.000.000 esperas exclusivas, tiempo interno / 1,000,000 exclusive awaits, internal time | 46,153 ms | 37,847 ms |
| 24.000 funciones, tiempo / 24,000 functions, time | 486,276 ms | 429,239 ms |
| 24.000 funciones, RSS pico / 24,000 functions, peak RSS | 189.960 KiB | 189.972 KiB |
| Autocompilación Stage 2 / Stage 2 rebuild | 61,989 ms | 58,920 ms |

El despacho local pasó de 238.121 a 289.675 eventos/s (p95 de 3,707 a 3,046 µs y p99 de 9,046 a 6,311 µs). La serialización de embeds con botón pasó de 288.983 a 299.638 payloads/s. Components V2 bajó de 1.427.611 a 1.298.016 payloads/s.

Local dispatch went from 238,121 to 289,675 events/s (p95 from 3.707 to 3.046 µs and p99 from 9.046 to 6.311 µs). Embed and button serialization went from 288,983 to 299,638 payloads/s. Components V2 dropped from 1,427,611 to 1,298,016 payloads/s. [Metodología y comparadores / Methodology and comparators](../benchmarks/discord_sdks/README.md)

## Fase 4.4 · Registro técnico / Phase 4.4 · Technical record

## Cadenas y JSON / Strings and JSON

El ABI sigue pasando punteros a bytes terminados en NUL. El compilador propio comparte una caché de dos direcciones y longitudes entre `len` y `byte_at`. La primera consulta a una dirección recorre la cadena. Un acierto posterior devuelve la longitud en tiempo constante. `byte_at` conserva la comprobación de límites para índices negativos y fuera del rango. Las entradas se invalidan al rebobinar `scratch`, incluso tras una excepción, y al cruzar las llamadas y callbacks de C. El texto prestado a C sigue siendo de solo lectura.

The ABI passes pointers to NUL-terminated bytes. The self-hosted compiler shares a two-entry address and length cache between `len` and `byte_at`. The first lookup scans the string. A cache hit returns its length in constant time. `byte_at` checks negative and out-of-range indices. Scratch rewinds, including exception exits, and C call and callback boundaries invalidate the entries. Text borrowed by C remains read-only. [Pruebas de vida útil / Lifetime tests](../compiler/test_scratch.py) · [FFI](ffi.md)

El escáner JSON nativo recorre tramos ASCII sin escapes en bloques SSE2 de 16 bytes que caben completos en el rango validado. Los escapes, UTF-8, el tramo final y el escáner portable usan rutas escalares. SSE2 pertenece al ABI x86-64. `json.fields` mantiene el orden de duplicados, la profundidad, la distinción entre ausente y nulo y la validación del objeto completo. Las vistas públicas de cadenas, la longitud almacenada por objeto y AVX2 quedan pendientes.

The native JSON scanner skips unescaped ASCII in 16-byte SSE2 blocks that fit within the validated range. Escapes, UTF-8, the final partial block and the portable scanner use scalar paths. SSE2 is part of the x86-64 ABI. `json.fields` preserves duplicate handling, depth, the distinction between missing and null, and validation of the entire object. Public string views, per-object lengths and AVX2 remain pending. [JSON](json.md) · [Pruebas diferenciales / Differential cases](../compiler/test_json_projection.py)

## Memoria temporal y alias / Temporary allocation and aliases

`scratch` restaura su marca al salir por fin normal o excepción. Las asignaciones a variables externas y ciertas escrituras de referencias a listas, diccionarios y estructuras conservan el prefijo de arena necesario, con sus alias e identidad. El prefijo conservado puede contener asignaciones sin uso. Las capturas pueden leer sus valores y mutar objetos compartidos dentro del hilo cooperativo. La reasignación de una captura y el control que sale directamente de `scratch` se rechazan. El análisis general interprocedimental de escape, propiedad, alias y tiempos de vida, y la recuperación precisa de grafos siguen pendientes.

`scratch` restores its mark on normal and exceptional exits. Assignments to outer bindings and supported reference stores into lists, dictionaries and records retain the required arena prefix, including identity and aliases. That prefix can contain unused allocations. Captures can read their values and mutate objects on the cooperative thread. Rebinding a capture and control flow that exits `scratch` directly are rejected. General interprocedural escape, ownership, alias and lifetime analysis and precise graph reclamation remain pending. [Referencia y pruebas / Reference and tests](genesis.md#regiones-temporales--temporary-regions)

## Tareas y recursos / Tasks and resources

`async` y `async func` usan una cola FIFO en un hilo. `await` atiende esa cola y conserva el estado local en la pila durante esperas anidadas. Las pruebas cubren esperas sucesivas dentro de bucles y condicionales, grupos ordenados, saturación, cancelación y plazos. El planificador valida el espacio antes de asignar la captura. Mantiene un identificador duradero de 16 bytes por tarea y reutiliza los bloques de trabajo de 32 bytes al terminar, fallar o retirar un trabajo cancelado. La reutilización conserva el resultado, el error y la identidad de los identificadores antiguos. Los identificadores, sus resultados y las capturas siguen en la arena. Un `scratch` activo rechaza la creación y la espera de tareas locales. El lanzador de red mantiene su propia E/S concurrente. La cancelación de código en ejecución, los grupos con cancelación estructurada y el paralelismo general de callbacks siguen pendientes.

`async` and `async func` use a single-threaded FIFO. `await` drives that queue and keeps local state on the stack during nested waits. Tests cover repeated waits in loops and conditionals, ordered groups, queue saturation, cancellation and deadlines. The scheduler checks capacity before allocating the capture. It keeps a durable 16-byte handle and recycles 32-byte job blocks after success, failure or draining a cancelled job. Recycling preserves the results, errors and identities of previously issued handles. Handles, results and captures remain in the arena. An active `scratch` scope rejects submitting and awaiting local tasks. The network launcher runs its own concurrent I/O. Cancelling running code, structured group cancellation and general parallel callbacks remain pending. [Pruebas / Tests](../compiler/test_tasks.py)

En Discord, el compilador propio genera una continuación para un GET directo o una petición configurada con `await request.send()` entre la confirmación y la edición. El fixture comprueba método, cabeceras y cuerpo. El tramo tras la espera se vincula sin las capturas del primero. El encadenamiento de varias suspensiones en el Gateway sigue pendiente.

For Discord, the self-hosted compiler generates one continuation for a direct GET or configured `await request.send()` between acknowledgement and editing the reply. The fixture checks method, headers and body. The compiler analyzes the continuation without access to the first stage's captures. Multiple Gateway suspensions remain pending. [Guía / Guide](discord.md#espera-http-en-callbacks--awaiting-http-in-callbacks) · [Fixture](../compiler/test_native_discord.py)

## Mediciones reproducibles / Reproducible measurements

Linux x86-64, AMD EPYC 7763. Se alternaron siete muestras por compilador y carga después de calentar un proceso separado. El tiempo interno de cadenas cubre 131.072 lecturas de bytes y verifica la suma. El caso de tareas conserva el mismo grupo de dos tareas por iteración, espera el resultado y comprueba que la cola termina vacía. La arena retenida es `memory.used()` menos el valor inicial. Las páginas comprometidas, el RSS y los bytes ocupados son métricas distintas.

Linux x86-64, AMD EPYC 7763. Seven samples per compiler and workload alternate after a separate-process warm-up. The string timing covers 131,072 byte reads with a checksum. The task case keeps the same two tasks per iteration, awaits the result and verifies an empty queue. Retained arena bytes are `memory.used()` minus its initial value. Committed pages, RSS and used bytes are distinct measurements. [Herramienta / Harness](../compiler/benchmark_memory.py) · [Muestras / Samples](../benchmarks/self-v0.31-phase44-linux.json)

| Carga / Workload | Base `0f1bc98` | Fase 4.4 |
| --- | ---: | ---: |
| Lecturas de cadena de 64 B / 64 B string reads | 1,392 ms | 0,548 ms |
| Lecturas de cadena de 1.024 B / 1,024 B string reads | 6,812 ms | 0,562 ms |
| Lecturas de cadena de 8.192 B / 8,192 B string reads | 45,965 ms | 0,561 ms |
| 40.000 tareas, arena retenida / 40,000 tasks, retained arena | 2.560.000 B | 1.280.064 B |
| 100.000 tareas, arena retenida / 100,000 tasks, retained arena | 6.400.000 B | 3.200.064 B |
| 1.000.000 tareas, arena retenida / 1,000,000 tasks, retained arena | 64.000.000 B | 32.000.064 B |
| 1.000.000 tareas, RSS pico / 1,000,000 tasks, peak RSS | 62.464 KiB | 31.232 KiB |
| 1.000.000 tareas, tiempo interno / 1,000,000 tasks, internal time | 45,887 ms | 38,799 ms |
| 24.000 funciones, tiempo / 24,000 functions, time | 526,639 ms | 351,769 ms |
| 24.000 funciones, RSS pico / 24,000 functions, peak RSS | 206.472 KiB | 189.960 KiB |
| Autocompilación Stage 2 / Stage 2 rebuild | 74,117 ms | 49,353 ms |

La prueba de un millón usa 64 bytes para los dos bloques de trabajo reutilizados. El resto retenido crece con los identificadores y capturas. El enlazador ELF/PE copia directamente desde la lista de código al ejecutable y conserva la salida del enlazador anterior para el mismo código máquina. Los resultados del despacho local usan `GatewayEvents.preview()` y `EventEmitter`. La comparación de bots conectados requiere una carga separada autorizada.

The million-task fixture uses 64 bytes for two reusable job blocks. The remaining retained memory grows with handles and captures. The ELF and PE linkers copy directly from the code list to the executable and preserve the prior linker output for the same machine code. Local dispatch uses `GatewayEvents.preview()` and `EventEmitter`. A connected-bot comparison requires a separate authorized workload. [Metodología / Methodology](../benchmarks/discord_sdks/README.md)

## Comparación de SSE2 y Discord / SSE2 and Discord comparison

Para aislar el escáner, se compiló el mismo programa con la ruta SSE2 y con una copia del compilador que emite la implementación portable de `json.__ascii_end`. Nueve muestras de `json.valid` recorrieron aproximadamente 131.072 bytes por caso. Para cadenas ASCII de 64, 1.024 y 4.094 bytes, las medianas escalares fueron 0,741, 0,646 y 0,649 ms. SSE2 registró 0,078, 0,013 y 0,010 ms. Esas cifras miden el caso ASCII con la caché activa.

The isolated scanner test used the same workload with SSE2 enabled and with a compiler copy that emits the portable implementation of `json.__ascii_end`. Nine samples of `json.valid` scan approximately 131,072 bytes per case. For 64, 1,024 and 4,094 byte ASCII strings the scalar medians were 0.741, 0.646 and 0.649 ms. SSE2 measured 0.078, 0.013 and 0.010 ms. These figures measure the ASCII workload with a warm length cache. [Muestras / Samples](../benchmarks/self-v0.31-phase44-linux.json)

| Adaptador / Adapter | Eventos/s | p95 (µs) | p99 (µs) | Components V2/s | Embed + botón/s |
| --- | ---: | ---: | ---: | ---: | ---: |
| TRIPOL `0f1bc98` | 126.098 | 7,705 | 20,217 | 1.248.146 | 270.381 |
| TRIPOL Fase 4.4 | 256.581 | 3,667 | 3,947 | 1.510.294 | 312.882 |
| JavaScript + discord.js | 776.287 | 1,843 | 2,575 | 169.968 | 40.738 |
| TypeScript + discord.js | 808.510 | 1,243 | 2,054 | 160.650 | 39.695 |

Siete tandas rotadas de 20.000 operaciones, un calentamiento por adaptador y la misma carga que la Fase 4.3.1. Se registraron CPU, RSS, arranque y latencia de cada adaptador. / Seven rotated batches of 20,000 operations, one warm-up per adapter, and the Phase 4.3.1 workload. The data records CPU, RSS, startup and latency for each adapter. [Datos / Data](../benchmarks/self-v0.31-phase44-linux.json)

## Límites pendientes / Remaining limits

El protocolo nativo conserva HTTP, TLS, Discord y los intercambios TCP y UDP comprobados. Quedan pendientes sockets persistentes, resolución DNS de propósito general, IOCP y epoll, una comparación directa de libcurl dentro y fuera del proceso y la validación conectada de Discord. La FFI continúa verificando registros C planos y callbacks síncronos sin capturas. Las estructuras anidadas y empaquetadas, los buffers con propiedad transferible y los callbacks desde hilos extranjeros siguen fuera del alcance verificado.

The native protocol retains tested HTTP, TLS, Discord and TCP and UDP exchanges. Persistent sockets, general DNS, IOCP and epoll, a direct in-process versus out-of-process libcurl comparison and live Discord verification remain pending. FFI continues to validate flat C records and synchronous callbacks without captures. Nested and packed structures, transferable buffers and callbacks from foreign threads remain outside the verified scope. [Transporte / Transport](native-transport.md) · [FFI](ffi.md) · [Discord](discord-status.md)
