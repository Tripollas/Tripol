# AI Reference — TRIPOL v0.31.0

**Referencia oficial para asistentes de IA / Official reference for AI assistants**

Public v0.31 preview (historical v0.30 material below) · Apache-2.0 · Windows and Linux x86-64. Browser support is a separate subset. [Release and downloads](https://github.com/tripollang/Tripol/releases/tag/v0.31.0) · [Documentation](https://tripollang.github.io/Tripol/docs/)

## Compilador publicado v0.31.0 / Published compiler v0.31.0

La CLI escrita en TRIPOL se construye con el bootstrap de `main`. Emite ELF64, PE32+ y módulos WebAssembly experimentales con `tripc build archivo.tri --target wasm --profile compact`. La versión nativa compila las 56 bibliotecas oficiales, ejecuta `async` y `await` con un planificador cooperativo y admite `import vault.nombre` y los comandos locales `pkg add`, `pkg remove`, `pkg list` y `pkg verify`. `scratch` conserva las referencias que se guardan en una región de mayor duración y recupera el espacio temporal restante. Para HTTP, HTTPS, Gateway WSS de Discord, REST compatible y sockets TCP/UDP, ejecuta el binario compilado con `tripol-net-run`. El lanzador ejecuta cooldowns persistentes, comprobación de jerarquía y restauración de permisos. El compilador propio encadena continuaciones automáticas de nivel superior con `await http.get(...)`, `await https.get(...)` o `await request.send()` entre la confirmación y la edición en Discord. El lanzador nativo admite además continuaciones explícitas. Las cookies persistentes usan el formato v1 compatible con el lanzador de referencia. La CLI nativa admite llamadas C escalares con `ffi_open`, `ffi_symbol`, `ffi_call` y `ffi_close`, y callbacks C síncronos sin capturas con `ffi_callback`. `ffi_read_utf16(pointer, units)` copia un retorno UTF-16LE de longitud conocida. Usa una firma como `Point[i32;f64]` para estructuras C planas por valor. `json.fields(documento, claves)` valida un objeto una vez y recupera valores por índice. Los módulos WebAssembly independientes admiten `input()` mediante un lector JavaScript del host. La CLI nativa incluye `tripc lsp`, actualización mediante paquetes firmados y `pkg install` / `pkg update` sin conexión. El modo TRIPOL v0.31 del Playground compila y ejecuta dentro de un Web Worker con el compilador escrito en TRIPOL. El motor histórico v0.30 sigue disponible. Los 10 ejemplos marcados como nativos usan su plataforma de destino. Los programas de Windows recompilados con v0.31 usan las API Unicode de consola y conservan los bytes UTF-8 en archivos y pipes. Guarda los fuentes como UTF-8, con BOM inicial opcional. [Guía del compilador nativo](https://github.com/tripollang/Tripol/blob/main/docs/genesis.md)

The TRIPOL-written CLI is built by the bootstrap on `main`. It emits ELF64, PE32+ and experimental WebAssembly modules with `tripc build file.tri --target wasm --profile compact`. The native compiler builds all 56 official libraries, runs `async` and `await` on a cooperative scheduler, and supports `import vault.name` and the local commands `pkg add`, `pkg remove`, `pkg list` and `pkg verify`. `scratch` retains references stored in a longer-lived region and reclaims the remaining temporary space. For HTTP, HTTPS, Discord WSS Gateway, supported REST and TCP/UDP sockets, run the compiled binary with `tripol-net-run`. The launcher supports persistent cooldowns, role checks and channel permission restoration. The self-hosted compiler chains top-level automatic continuations for `await http.get(...)`, `await https.get(...)` or `await request.send()` between acknowledgement and edit in a Discord callback. The native launcher also supports explicit continuations. Persistent cookies use the v1 format shared with the reference launcher. The native CLI supports scalar C calls with `ffi_open`, `ffi_symbol`, `ffi_call` and `ffi_close`, plus synchronous C callbacks for named functions with `ffi_callback`. `ffi_read_utf16(pointer, units)` copies a bounded UTF-16LE return buffer. Use a signature such as `Point[i32;f64]` for flat C records by value. `json.fields(document, keys)` validates an object once and retrieves indexed values. Independent WebAssembly modules support `input()` through a JavaScript host reader. The native CLI includes `tripc lsp`, signed package updates and offline `pkg install` / `pkg update`. The Playground’s TRIPOL v0.31 mode compiles and runs inside a Web Worker with the TRIPOL-written compiler. The historical v0.30 engine remains available. The 10 native-only examples use their target platform. Windows programs rebuilt with v0.31 use the Unicode console APIs and preserve UTF-8 bytes in files and pipes. Save source as UTF-8 with an optional initial BOM. [Native compiler guide](https://github.com/tripollang/Tripol/blob/main/docs/genesis.md)

En la Fase 4.4, `len` y `byte_at` comparten una caché nativa de longitudes. `scratch` invalida entradas al restaurar su marca. JSON usa SSE2 para tramos ASCII acotados. / In Phase 4.4, `len` and `byte_at` share a native length cache. `scratch` invalidates entries when restoring its mark. JSON uses SSE2 for bounded ASCII runs. [Memoria y asincronía / Memory and async](https://github.com/tripollang/Tripol/blob/main/docs/memory-async.md)

En la Fase 5, `compact` elimina funciones inalcanzables, `balanced` pliega subárboles constantes comprobados y `fast` integra funciones escalares sencillas. `debug` conserva todos los cuerpos. Los cuatro perfiles conservan los errores aritméticos. Usa `tripc compile-report programa.tri --profile fast --json` para observar las etapas de compilación. / In Phase 5, `compact` removes unreachable bodies, `balanced` folds checked constant subtrees, and `fast` inlines simple scalar wrappers. `debug` retains all bodies. All four preserve arithmetic errors. Use `tripc compile-report program.tri --profile fast --json` to inspect compile stages. [Informe reproducible / Reproducible report](https://github.com/tripollang/Tripol/blob/main/docs/phase5-optimization.md)


**v0.31 API and migration / API y migración:** use `tripol.web` for HTTP and HTTPS; `http` and `https` remain compatibility aliases. Seven graphics/game modules are not shipped in v0.31. Use `tripc` with `compact`, `balanced`, `fast`, or `debug`. The official signed update feed is not active. [Current catalog](https://tripollang.github.io/Tripol/docs/libraries-v031.html) · [Migration](https://github.com/tripollang/Tripol/blob/v0.31.0/docs/migration-v031.md). The following legacy sections include v0.30 commands and examples; do not treat them as the current catalog.

## Cómo usar este archivo / How to use this file

Para desarrollo, usa TRIPOL v0.31.0 y consulta el apartado del compilador nativo. Prioriza syntax, la guía de Discord de esta versión y las firmas del catálogo actual frente a explicaciones de versiones anteriores. No inventes módulos, sintaxis, métodos, sobrecargas ni capacidades. Escribe ejemplos sencillos y legibles, con tipos explícitos cuando el compilador los necesite. Indica qué requiere el compilador nativo, qué funciona sin conexión y qué necesita una aplicación y un servidor de Discord autorizados.

For development, use TRIPOL v0.31.0 and refer to the native compiler section. Prefer the syntax section, the current Discord guide and exact catalog signatures over historical descriptions. Do not invent modules, syntax, methods, overloads or capabilities. Prefer readable code; add annotations when inference is insufficient. Distinguish native, browser and offline execution from connected validation. Test with the actual compiler before claiming that a program works.

**Current catalog / Catálogo actual:** 64 libraries, 478 functions and 264 methods (742 entries).

**Version precedence / Prioridad de versión:** syntax extends older syntax, Infinity and Quantum rules: contextual monomorphic inference, implicit final-expression returns, named and inline callbacks, scalar literal constant captures and static overloads are supported in their documented scope. syntax Final Polish adds named arguments and immutable snapshots of dynamic scalar captures. Final Completion adds shared captures of structs and lists, cooperative native tasks and one HTTP suspension point in supported Discord callbacks. General polymorphism and parallel execution of arbitrary TRIPOL callbacks remain pending. Earlier limitations in historical sections describe earlier versions.

**Discord:** A returned interaction payload or an explicit `ctx.respond(payload)` sends the initial response; a discarded `ctx.reply(...)` expression does not send it. Use the shared launcher on Windows and Linux for advanced networking; directly executed Windows PE uses the older WinHTTP path. Keep DISCORD_TOKEN in the process environment, never in source, logs or shared binaries. Long live validation, connected-bot comparisons and channel lock recovery after launcher restart remain pending. No production-readiness claim follows from local tests.

Sources: release source `e635e7d26e6b347cb216e1476bffc193179c6236` (language, library and Discord guides); public README `9390b7f360bbff820878fb1836a6216595a452a1`; web catalog and categories `de3b2448bad3bcefd718ea8e1a786937bc6b0b18`. Remaining guide excerpts and 14 lessons retain their earlier snapshot from `ad41ca60704675fb68a100dfa79e2a2e8210c5be` and `279b0e2b4c4e5ab7c002a3ef79f21c082031a8d4`. Older version-specific instructions are historical, not current release requirements.

## syntax collections and typed decoding / Colecciones y decodificación


Use `list([Point(1), Point(2)])` to infer a homogeneous list of records. Declare an empty typed list with `let points:list[Point]=list()`. A nested type such as `list[list[Point]]` keeps the element type at each level. Use `rows.get(0).get(1)` to read a nested element and bind the inner list to a local variable before mutating it. Lists share a checked handle when assigned to another variable. They are allocated in the program arena. A `scratch` scope cannot extract an aggregate element from an outer list since it could let temporary storage escape. Search and sorting on object lists require an explicit field selection.

Usa `list([Point(1), Point(2)])` para inferir una lista homogénea de estructuras. Declara una lista vacía con `let points:list[Point]=list()`. Un tipo como `list[list[Point]]` conserva el tipo de cada nivel. Lee un elemento con `rows.get(0).get(1)` y asigna la lista interna a una variable local si vas a modificarla. Los alias comparten un identificador verificado. Las listas se asignan en la arena del programa. Un bloque `scratch` restringe el acceso a elementos compuestos de listas exteriores para que la memoria temporal no salga del bloque.

`json.decode(Report, raw)` uses the struct declaration at compile time. It handles user structs, nested structs, typed lists, text, booleans and signed 64-bit integers. It raises an assertion on malformed JSON, missing required fields, duplicate keys or incompatible values. Unknown fields are accepted. See Final Polish below for decimals, defaults and optional fields. Function references are outside the JSON schema. Use the same source on native targets and in the Playground. [Runnable example](../examples/simple_r3_objects.tri)

`json.decode(Report, raw)` usa la estructura en tiempo de compilación. Admite estructuras anidadas, listas tipadas, cadenas, booleanos y enteros de 64 bits. Genera un error de aserción ante JSON inválido, campos requeridos ausentes, claves duplicadas o valores incompatibles. Admite campos adicionales. Final Polish añade decimales, valores predeterminados y campos opcionales. Las referencias a funciones quedan fuera del esquema JSON. [Ejemplo ejecutable](../examples/simple_r3_objects.tri)


## syntax Final Polish / Acabado final de syntax

Use named arguments after positional arguments. A call such as `Player(speed: 2.75, name: "Lina")` fills omitted parameters or fields that have defaults. Expressions run once in the order written, even when the names appear out of declaration order. In an overloaded call, the names and types both participate in selecting the signature.

Usa argumentos nombrados después de los posicionales. Una llamada como `Player(speed: 2.75, name: "Lina")` conserva los valores predeterminados de los campos omitidos. Cada expresión se evalúa una vez, en el orden escrito. Los nombres y tipos intervienen en la selección de una sobrecarga.

Declare an optional value with `T?`. Use `null` for absence and `some(value)` for presence. Read it with `.has()`, `.unwrap()` or the lazy fallback `.or_else(value)`. A nested list can be read as `rows[0][1]`. Computed indices are checked on native and WebAssembly targets.

Declara un valor opcional con `T?`. Usa `null` para la ausencia y `some(value)` para un valor presente. Puedes comprobarlo con `.has()`, leerlo con `.unwrap()` o proporcionar un valor alternativo con `.or_else(value)`. La alternativa solo se evalúa si falta el valor. Usa `rows[0][1]` para leer una lista anidada con comprobación de límites.

A closure snapshots integers, Booleans, decimals and text at creation. Captured structs and lists retain the original object. Mutations through the original variable and its aliases are visible to the closure. The closure cannot rebind the captured variable. Captured aggregates and escaping callbacks use the program arena. Native tasks and aggregate captures are forbidden in `scratch` because temporary memory is released on exit. Shared mutations run on the cooperative thread, and an explicit wait can allow another task to change the object before the first task resumes.

Un closure captura una copia de enteros, booleanos, decimales y texto al crearse. Las estructuras y listas capturadas conservan la identidad del objeto original. Las mutaciones hechas desde la variable original o sus alias son visibles para el closure. El closure no puede reasignar la variable capturada. Los agregados y callbacks que sobreviven a la función quedan en la arena del programa. Las tareas nativas y las capturas de agregados se rechazan en `scratch` porque su memoria temporal se libera al salir. Las mutaciones compartidas se ejecutan en el hilo cooperativo. Una espera explícita puede permitir que otra tarea modifique el objeto antes de reanudar la primera.

`json.decode(Player, text)` uses defaults for absent fields and validates the types of present fields. Optional fields accept `null`. `json.encode(Player, player)` serializes the fields in declaration order, with exact finite binary64 decimal output. Invalid recognizable fields produce a diagnostic naming the struct and field. Malformed input, overflow and unrepresentable string contents can be reported by the underlying value reader. Cycles fail the serialization depth check.

`json.decode(Player, texto)` usa los valores predeterminados cuando faltan campos y valida los que están presentes. Los opcionales aceptan `null`. `json.encode(Player, player)` serializa los campos en orden de declaración y conserva el valor exacto de los decimales binarios finitos. Una incompatibilidad de tipo identifica la estructura y el campo cuando el lector puede reconocerlo. La serialización limita la profundidad y rechaza los ciclos. [Ejemplo / Example](../examples/simple_r3_polish.tri)

## async / Tareas nativas

```tripol
async func double(value:int) { value*2 }

first=double(21)
second=async {
    value=await first
    value+1
}
show "Procesando..."
results=await list([first,second])
show results[0],results[1]
```

`async { … }` and `async func` create native tasks with a result inferred from the final expression or declared as `->Type` on the function. Declare a handle with `task[Type]`. The runtime starts queued callbacks in submission order on the program thread when `await` or `task_step()` runs. Each callback may await another task. Awaiting a homogeneous list snapshots its members and collects their results in list order. A task failure propagates to the waiting code using the ordinary `try/catch` mechanism.

`async { … }` y `async func` crean tareas nativas con resultado inferido de la última expresión o declarado mediante `->Tipo` en la función. Puedes declarar un identificador con `task[Tipo]`. El runtime inicia los callbacks en orden de envío en el hilo del programa cuando se ejecuta `await` o `task_step()`. Un callback puede esperar otra tarea. Esperar una lista homogénea fija sus integrantes y recoge los resultados en el orden de la lista. Los fallos se propagan mediante `try/catch`.

| API | English | Español |
| --- | --- | --- |
| `task_step()` | Advances the FIFO queue by one record. Returns false if it is empty. | Avanza un registro de la cola FIFO. Devuelve false si está vacía. |
| `task_limit(n)` | Sets a limit of 1–256 queued and running tasks. Default 64. Returns false for invalid values. | Fija un límite de 1 a 256 tareas entre encoladas y en ejecución. El valor inicial es 64. Devuelve false para valores inválidos. |
| `job.await()` | Waits for the cached result or raises the task error. Equivalent to `await job`. | Espera el resultado guardado o propaga el error. Equivale a `await job`. |
| `job.ready()` | Tests whether the task has completed, failed or been canceled. | Comprueba si la tarea terminó, falló o fue cancelada. |
| `job.cancel()` | Cancels a queued task. Returns false after execution starts. | Cancela una tarea en cola. Devuelve false si ya empezó. |
| `job.request_cancel()` | Cancels a queued task or signals an active one. | Cancela una tarea pendiente o señala una activa. |
| `task_checkpoint()` | Raises cancellation error 125 inside a signaled task. | Propaga el error de cancelación 125 dentro de una tarea señalada. |
| `jobs.join()` | Waits in list order and cancels unfinished siblings on failure. | Espera en el orden de la lista y cancela a los hermanos pendientes de terminar ante un fallo. |
| `job.timeout(ms)` | Sets a deadline on a queued task for 1–86,400,000 ms. An elapsed deadline prevents dispatch or discards a successful result. A CPU-bound callback runs to completion. | Fija un plazo de 1 a 86.400.000 ms en una tarea en cola. Un plazo vencido impide su inicio o descarta el resultado exitoso. Un callback intensivo en CPU continúa hasta terminar. |

Task errors 122–127 mean cyclic or stalled wait, unsafe use inside `scratch`, full queue, cancellation, elapsed deadline and excessive scheduler nesting. The self-hosted scheduler recycles capture buffers and handles whose exclusive ownership the compiler proves. Unproven or aliased handles keep their results. Cancellation is cooperative. A long calculation without checkpoints or an HTTP wait from an ordinary task holds up that thread. The HTTP launcher has its own concurrent I/O workers. General parallel workers and reclamation of arbitrary object graphs remain pending. Native task scheduling is available for Linux and Windows x86-64. WebAssembly supports synchronous aggregate closures.

Los errores 122–127 corresponden a espera cíclica o bloqueada, uso no seguro en `scratch`, cola llena, cancelación, plazo vencido y anidamiento excesivo del planificador. El planificador del compilador propio recicla los buffers de capturas y los identificadores cuya propiedad exclusiva puede demostrar. Los identificadores con alias o de procedencia incierta conservan su resultado. La cancelación es cooperativa. Un cálculo largo sin puntos de comprobación o una espera HTTP dentro de una tarea ordinaria detiene ese hilo. El lanzador HTTP tiene sus propios trabajadores de E/S concurrente. Quedan pendientes los trabajadores paralelos generales y la recuperación de grafos arbitrarios de objetos. La planificación de tareas nativas está disponible en Linux y Windows x86-64. WebAssembly admite closures síncronos con agregados.

[Ejemplo nativo / Native example](https://github.com/tripollang/Tripol/blob/main/examples/async_native.tri)

## Espera HTTP en callbacks / Awaiting HTTP in callbacks

```tripol
import tripol.discord
import tripol.http

bot=discord.bot()
bot.slash("estado","Comprueba una página",func(ctx) {
    ctx.respond(ctx.defer(true))
    response=await http.get("https://example.com")
    ctx.edit_reply("Estado: "+text(response.status))
})
bot.start()
```

Use this pattern in handlers registered with `slash`, `slash_with_options`, `on_button`, `on_select` and `on_modal`. Send the initial response with `ctx.respond(ctx.defer(true))` for a private response or `ctx.respond(ctx.ack())` to update the message of a component interaction. Then assign the result of each top-level `await` of `http.get`, `https.get` or a configured request's `.send()`. End with `ctx.edit_reply` using text, an embed or Components V2. The self-hosted compiler carries local `int`, `bool` and `string` values referenced later across stages. Use the explicit continuation API for other state. The Go reference compiler generates one automatic wait. The shared launcher handles the HTTP work while its Gateway processes other interactions and heartbeats.

Usa este patrón en callbacks registrados mediante `slash`, `slash_with_options`, `on_button`, `on_select` y `on_modal`. Envía la respuesta inicial con `ctx.respond(ctx.defer(true))` para una respuesta privada o con `ctx.respond(ctx.ack())` para actualizar el mensaje de un componente. Asigna después el resultado de cada `await` de nivel superior sobre `http.get`, `https.get` o un `.send()` configurado. Termina con `ctx.edit_reply` y pasa texto, un embed o Components V2. El compilador propio conserva entre etapas los valores locales `int`, `bool` y `string` que se usen después. Usa la API de continuaciones explícitas para otros estados. El compilador Go de referencia genera una espera automática. El lanzador gestiona HTTP mientras su Gateway procesa otras interacciones y heartbeats.

[Bot completo / Full example](https://github.com/tripollang/Tripol/blob/main/examples/discord_async_dashboard.tri)

## Herramientas nativas de desarrollo / Native development tools

La instalación firmada de desarrollo usa `tripc update --bundle DIR --key public.pem --to DIR` y publica una versión en su propio directorio. `tripc lsp` sirve JSON-RPC por stdin y stdout con posiciones UTF-16. `tripc pkg install --from DIR` reconstituye la caché del lock existente y `tripc pkg update NAME FILE.tri --version X.Y.Z` actualiza un paquete local explícito. El backend WebAssembly nativo emite módulos para ejecución aislada y su paridad con los 331 ejemplos se registra aparte del motor público.

The signed development installer uses `tripc update --bundle DIR --key public.pem --to DIR` and publishes each version in its own directory. `tripc lsp` serves JSON-RPC over stdin and stdout with UTF-16 positions. `tripc pkg install --from DIR` restores the cache from the existing lock and `tripc pkg update NAME FILE.tri --version X.Y.Z` updates an explicit local package. The native WebAssembly backend emits modules for isolated execution. Its parity with the 331 examples is tracked independently from the public engine.

[Instalación / Installation](https://github.com/tripollang/Tripol/blob/main/docs/native-distribution.md) · [LSP](https://github.com/tripollang/Tripol/blob/main/docs/lsp.md) · [Vault](https://github.com/tripollang/Tripol/blob/main/docs/vault.md)

## Index / Índice

- Project overview and downloads
- Native language and toolchain guides (including syntax)
- Discord Revolution guide
- Complete standard library catalog (742 entries)
- Additional official guides and 14 lessons

---

# Project overview

<div align="center">

<img src="assets/tripol-emblem.png" alt="TRIPOL official logo" width="220" />

# TRIPOL

**Simple by design. Native by nature.**

A free, experimental programming language that turns readable code directly into native x86-64 executables.

![Version](https://img.shields.io/badge/version-0.28.0-111827) ![License](https://img.shields.io/badge/license-Apache%202.0-2563eb) ![Targets](https://img.shields.io/badge/targets-Windows%20%7C%20Linux-64748b) ![Status](https://img.shields.io/badge/status-experimental-orange)

[Official website](https://tripollang.github.io/Tripol/) · [Online docs](https://tripollang.github.io/Tripol/docs/) · [Quick start](#quick-start) · [Language](#language) · [Libraries](#standard-library) · [Performance](#performance) · [Documentation](#documentation)

</div>

## Discord — v0.28.0 experimental release

**0.28.0 — Discord** introduces syntax contextual inference, inline callbacks and static overloads, alongside slash commands, context menus, modals, embeds, Components V2, emojis, cooldowns, permissions and server administration. Windows and Linux support experimental Discord networking through the shared launcher, including Resume, compression, rate limits and multipart. Prolonged live validation remains pending. [Release and downloads](https://github.com/tripollang/Tripol/releases/tag/v0.28.0). See the bilingual guide and validation matrix for supported features and open work. [Discord guide](docs/discord.md) · [Status and evidence](docs/discord-status.md)

## AI-ready reference / Referencia para IA

[TRIPOL-AI.md](TRIPOL-AI.md) includes v0.28 Discord additions and the historical v0.27.1 documentation snapshot. The current online catalog has 64 modules, 775 functions and 301 methods (1076 entries). Download the Markdown and attach it to your preferred AI assistant. [Direct download](https://tripollang.github.io/Tripol/TRIPOL-AI.md).

## Why TRIPOL?

TRIPOL aims to combine approachable syntax, static type checking, fast compilation and small standalone binaries. Its compiler emits x86-64 instructions directly into PE32+ or ELF64 images. It is implemented in Go, but generated programs do not require Go, Python, a C compiler, LLVM, or a virtual machine. Native operating-system APIs provide I/O, networking and Windows dialogs.

| Current release | Built-in modules | Callable library functions* | Hello world (Windows / Linux) |
|---|---:|---:|---:|
| **0.28.0 — Discord (experimental release)** | 64 | 449 functions + 196 methods (645 catalog entries) | see v0.24 baseline |

*Includes JSON scanner helpers. Sizes are measured for `examples/hello.tri` in nano mode, not a promise for arbitrary programs. TRIPOL is pre-1.0 and is not yet a replacement for mature production languages.*

## compiler — 0.27.1

- syntax: scalar function inference, typed scalar lists, fixed-schema mixed-scalar dictionary literals and the native teaching shell (`tripol shell`).

- syntax: expression interpolation, integer list initializers, readable error descriptions and nine offline bilingual [Academy lessons](docs/academy.md) (`tripol learn es list`).

- Experimental native WGL/OpenGL triangles, GDI fallback, XInput and focused mouse input, clipped tile maps, sprite transforms and particle bursts. The expanded pixel-art demo includes a menu, scrolling camera and optional audio. Actual hardware acceleration requires a compatible driver and local validation.

- Indexed iteration, list subscripts and trailing scalar defaults for record fields.
- Standalone `tripol lsp` editor protocol and `tripol fmt` indentation formatter with VS Code integration.

- 64 standard modules, including SHA-256, PCM WAV creation, Windows WAV playback, explicit option parsing, native process ID/exit and a joined native Windows worker for checked integer sum. General thread callbacks, process spawning and OS argument parsing are not yet included.

- MEMORY R3 extends automatic temporary reclamation to locally owned typed lists and outer allocations around nested loops whose inner iterations allocate no temporaries.
- TIR R7: turbo emits multi-block native SSA for eligible call-free integer and boolean functions, with phi edges, liveness and register allocation. The checked emitter handles the remaining language.
- INCREMENTAL R1 reuses parsed local and embedded modules in cached builds. VECTOR R2 dispatches long constant integer array fills to OS-enabled AVX2, with SSE2 and scalar-tail handling.
- Native checked x86-64 atomics (load, exchange, compare-and-swap, add); no general user thread API yet.
- update: transactional per-user installation with confirmation, rollback backups and a Windows helper; portable/system installs remain manual.

- Native byte I/O (`tripol.io`), bounded binary cursor (`tripol.stream`) and bounded literal/dot/star matching (`tripol.regex`).
- Growable integer lists: `list()`, `add`, `get`, `set`, `remove_at`, `clear`, `size`, `capacity`; stable reference semantics across growth.
- self extends the experimental Linux ELF subset with typed integer functions, forward calls, mutual recursion, short-circuit boolean conditions, else-if, `for`/range, `break`, `continue`, repeated `show`, and direct binary output in `compiler/direct.tri`. Experimental PE32+ console backend also emits Windows executables; not self-hosting yet.

### 0.27.0 foundation

- self experimental multiline ELF generation: checked runtime division/remainder, comparisons, `if`/`else`, `while`, and a file driver. `tripc self` removes the Python transport dependency but the host Go CLI still writes the output; no PE emission or self-hosting yet. [self](docs/genesis.md).
- SYNTAX R2: checked indexed compound assignments `+=`, `-=`, `*=`, `/=`, `%=`; index evaluated once.
- Three new standard modules: bounded `heap`, strict UTF-8 scalar helpers and single-record `csv` helpers. [Libraries](docs/libraries.md).
- update first stage: verified download progress, `--download-only` and receipt history; installation remains manual.
- TIR first stage: statement-level CFG inspection; existing checked optimizer remains the production backend. No full SSA/register allocation.
- VS Code completion, hover, local definition lookup and explicit compiler commands; Windows software-rendered game demo and [Validation Center](docs/testing-v0.27.md).

##  (v0.26)

- update: interactive update notices, 24-hour cache, `tripol update --check` and verified official release downloads with `tripol update`. No automatic installation. [Update guide](docs/update.md).
- self: integer assignments and runtime x86-64 arithmetic with overflow checks, emitting Linux ELF. Still not self-hosting or a full compiler. [self guide](docs/genesis.md).
- `tripol.bitset` and `tripol.profiler`: compact integer bitsets and monotonic timers.

##  (v0.25)

self is the first experimental native executable generator written in TRIPOL: it parses a constant integer `show` expression and emits Linux x86-64 ELF bytes. It is not self-hosting yet. See [self](docs/genesis.md). New bounded reusable `stack` and `queue` modules, plus checked scalar TIR identity simplification. The Go compiler remains the production implementation. Performance gains and binary sizes must be remeasured before release.

##  (v0.24)

New: `arrays.copy_into(destination, source)` reuses equal-sized storage and returns false without modifying the destination on a size mismatch. Arena now supports `--timeout SECONDS`, `copy-reuse`, and p95 in JSON. The static bilingual website is maintained separately on the [`gh-pages` branch](https://github.com/tripollang/Tripol/tree/gh-pages); see [website documentation](docs/website.md).

## Repository layout

- `core/`: production Go compiler and white-box regression tests.
- `compiler/`: self compiler and demos written in TRIPOL.
- `stdlib/`: the 64 standard-library modules, embedded at build time.
- `native/`: assembly source and code generator.
- `tests/`: CLI integration tests and archived test evidence.
- `examples/`, `benchmarks/`, `installer/`, `vscode/`, `docs/`: samples, reproducible measurements, distribution and documentation.

The small root `main.go` keeps `go build -o tripol .` compatible. Run the complete compiler and integration suite with `go test ./core ./tests`.

## Community and tools

[Releases](https://github.com/tripollang/Tripol/releases) · [VS Code extension](vscode/) · [Practical projects](examples/projects/) · [Security policy](SECURITY.md) · [Release and community checklist](docs/ecosystem-release.md)

## Quick start

Install the [Windows x64 setup](https://github.com/tripollang/Tripol/releases/download/v0.28.0/TRIPOL-v0.28-Setup-x64.exe), [Linux x64 archive](https://github.com/tripollang/Tripol/releases/download/v0.28.0/TRIPOL-v0.28-Linux-x64.tar.gz), or [build from source](docs/build.md). The Windows installer is unsigned, per-user and configures PATH. See the [experimental v0.28.0 release](https://github.com/tripollang/Tripol/releases/tag/v0.28.0) for all assets, including the VS Code VSIX and SHA-256 checksums. Physical Ryzen 5 3400G and Radeon Vega 11 / WebGPU validation remains pending.

```cmd
tripol --version
tripol new Hello
cd Hello
tripol run
tripol build
main.exe
```

Write `main.tri`:

```tripol
name = input("What is your name?")
show "Hello", name

numbers = [10, 20, 30]
show "Total:", sum(numbers)
```

Run `tripol learn es` for the offline Spanish tutorial. See [Inicio rápido en español](docs/inicio.md).

## Discord Revolution (Windows and Linux)

```tripol
import tripol.discord

bot = discord.bot()

bot.slash("hola", "Saluda", func(ctx) {
    ctx.reply("Hola desde TRIPOL!")
})

bot.start()
```

Set `DISCORD_TOKEN` in the process environment and use `tripol run` in an authorized test server. The shared launcher supports automatic reconnect and Resume, REST rate limits, compression and multipart; directly launched Windows PE files use the older WinHTTP path. The Discord catalog contains 98 functions and 196 methods. Live networking remains experimental. See [Discord guide](docs/discord.md), [validation](docs/discord-validation.md) and [SDK benchmarks](benchmarks/discord_sdks/).

## Language

```tripol
import tripol.collections

func greet(name = "Guest", score = 10) -> string {
    return f"Hello {name}, score: {score}"
}
show greet()
show greet("Ana", 42)

numbers = [10, 20, 30]
expanded = collections.append(numbers, 40)
show expanded
```

Infinity adds opt-in interpolation (string/int/bool bindings), scalar default arguments and copy-based integer collection helpers. The original array remains unchanged. See [language reference](docs/language.md).

### Recoverable errors

```tripol
import tripol.json

func divide(a, b) {
    return a / b
}

try {
    show divide(10, 0)
} catch code {
    show "Recovered error:", code
} finally {
    show "Finished"
}

show json.get_raw("{\"score\":42}", "score")
```

- Inferred local types, typed functions and records, integer arrays, Float64, immutable text, loops and short-circuit logic.
- Checked integer arithmetic and array bounds; structured diagnostics, optional language-frame traces and recoverable exceptions for selected traps.
- Explicit temporary memory regions (`scratch`) with conservative escape restrictions. Ordinary allocations use a 256 MiB virtual reservation with demand-enabled pages; general reclamation remains pending.
- Direct native compilation, unused-code elimination, constant folding, direct self-tail recursion and SSE2 text scanning.
- Offline embedded standard library and a local package manager, pkg.

### gfx 2D (experimental)

```tripol
import tripol.game
import tripol.canvas

pixels = canvas.create(320, 180)
game.window("graphics", 960, 540)
while game.running() {
    if game.key(27) { break }
    canvas.clear(pixels, 1052688)
    canvas.rectangle(pixels, 320, 180, 140, 70, 40, 40, 16777215)
    game.present(pixels, 320, 180)
    game.wait(16)
}
game.close()
```

The software framebuffer (RGB24, up to 4,194,304 pixels (2048 × 2048)) is written in TRIPOL; its fast clear and Windows presentation use native x86-64 templates and GDI. The v0.14 window was reported working by the project owner; the expanded v0.15 path is PE-inspected and still requires Windows runtime validation. `tripol new Demo --template game` creates a 720p movable-sprite demo. See [graphics guide](docs/graphics.md).

### Native Windows forms (experimental)

```tripol
import tripol.ui
name = ui.form("TRIPOL", "Your name:", "Say hello")
if len(name)>0 { show ui.message("TRIPOL", "Hello " + name) }
```

This is a modal form with a text field and submit/cancel buttons, not a general GUI toolkit. The v0.12 form was successfully demonstrated by the project owner on Windows; HTTPS and the new message-box variants still require Windows runtime validation.

## Standard library

| Category | Modules |
|---|---|
| Data and algorithms | `buffer`, `bitset`, `arrays`, `math`, `stats`, `sort`, `search`, `json`, `random`, `collections`, `matrix`, `sequences`, `bits`, `simd` |
| Text and conversion | `text`, `validate`, `convert`, `encoding`, `compression`, `checksum` |
| System and I/O | `console`, `files`, `system`, `time`, `errors`, `datetime`, `path`, `memory`, `env` |
| Network | `network`, `http`, `https`, `discord` |
| UI and geometry | `ui`, `colors`, `geometry`, `canvas`, `game`, `events`, `image`, `animation`, `physics`, `vector`, `sprite`, `camera`, `particles` |
| Data and testing | `dictionary`, `stack`, `queue`, `testing`, `profiler` |

Use `import tripol.math`, then `math.square(7)`. Run `tripol libs` or `tripol docs json` to inspect exact available functions offline. See [library guide](docs/libraries.md) for supported operations and restrictions. Discord Gateway and REST support Windows and Linux through the experimental shared launcher; see [Discord setup](docs/discord.md). General HTTPS support is platform-dependent.

### pkg — local packages

```cmd
tripc pkg add mylib mylib.tri --version 1.0.0
tripc pkg list
tripc pkg verify
```

Import `vault.mylib`. The lockfile pins the source hash and version. pkg does not yet have a public online registry. Only install trusted code.

## Performance

 0.20 specializes checked zero-based dynamic integer array reductions using four sequential checked additions per iteration and a bounded pointer traversal. The same Arena array workload improved from 1.452 to 0.273 ms internally (5.32x, Linux x64, 21 alternating samples). Other workloads were essentially unchanged; see [raw measurements](benchmarks/omega-linux.json). `simd.equal` implements SSE2 exact equality, not AVX2 or general auto-vectorization.


 0.19 adds a private register ABI for structurally verified binary integer recurrences, loop-invariant power-of-two arithmetic hoisting, nonnegative-index specialization, direct modulo-zero branches and paired quotient/remainder lowering with separate checked accumulator updates. In 21 interleaved Linux Turbo samples the division, registers and recursive workloads fell from 17.025 to 10.178 ms, 11.733 to 7.948 ms and 4.862 to 3.798 ms respectively. The array workload was essentially unchanged. [Raw samples](benchmarks/apex-linux.json). Arena adds a checked array-sum workload and `--json FILE` for raw samples. Full SSA, general register allocation, AVX2 and memory reclamation are still pending.

 0.18 extends reg to four outer integer accumulators and call-free conditional branches with break/continue. It saves/restores added registers and falls back when branches declare locals, calls, nested loops, guards or tracing require the generic backend. Signed power-of-two division/remainder now uses a shorter CQO-based lowering; overflow checks are retained. In Linux Turbo tests, internal division time was 17.435 → 15.096 ms, and four-accumulator time 22.882 → 12.435 ms. Compilation showed no consistent improvement. [Raw samples](benchmarks/titan-linux.json).

**TRIPOL vs Rust:** install Rust with [rustup](https://rustup.rs/), make sure `rustc --version` works (and the native linker is available), and run `tripc bench --compare --runs 10`. It compiles four equivalent i64 programs, uses runtime inputs, enables Rust overflow checks, validates each output, interleaves runs, and reports full compile, internal compute, process and executable size. `--case division|registers|fibonacci|arrays` selects a workload; `--tripol-only` works without Rust. Rust was not installed in the release test environment, so no cross-language results are claimed. See [Arena guide](docs/arena.md).

 0.17 introduces register-backed straight-line integer loops and a private register calling convention for eligible pure scalar leaf functions. `balanced` enables register loops and register leaf calls; `turbo` also inlines up to four scalar arguments using expression registers. `nano` remains the default compact profile. `tripol bench-build` batches small builds and supports profile selection; `tripol bench --internal` reads one explicit `TRIPOL_NS: N` marker produced with `time.now_ns()` / `time.elapsed_ns()`. [ benchmark data](benchmarks/hyper-linux.json) and [reproduction script](benchmarks/hyper.py) compare identical outputs; improvements are specific to the workloads.

CORE 0.16 replaces the regex lexer with a single-pass byte scanner, indexes native relocations, caches scalar TIR per function and avoids linking a discarded validation executable. It preserves full source validation before optimization. Checked direct memory arithmetic, signed constant power-of-two division/remainder, and immutable range-counter lowering improve generated code. In the Linux comparison with 0.15, a 5,000-call program compiled in 17.737 ms versus 46.225 ms, and the game example in 1.139 ms versus 2.959 ms (Windows x64 output, nano, source loading included; compiler startup and executable writes excluded). Signed division/remainder runtime improved from 49.481 to 23.159 ms; recursive Fibonacci remained effectively unchanged. [Reproduction script](benchmarks/core.py) · [Raw measurements](benchmarks/core-linux.json). These results are workload-specific.

graphics framebuffer fill benchmark (Linux, 1,000 fills of 57,600 RGB pixels): manual loop 104.712 ms; native `canvas.clear` 10.552 ms (9.92x in this workload). Both return the same sum. The new [Benchmark Arena](benchmarks/arena.py) compares naive Fibonacci(30) against available compilers/interpreters; C, C++ and Go were faster in this run, while TRIPOL emitted the smallest native binary. [Raw results](benchmarks/quantum-linux.json).


| Workload (Linux) | v0.12 | v0.13 |
|---|---:|---:|
| Repeated length of a constant 4 KiB literal (200,000 calls) | 36.487 ms | 0.463 ms |
| Executable for the literal-length workload | 4,776 B | 595 B |
| Square-function loop (2 million calls) | 6.727 ms | 6.866 ms |

The first workload is intentionally a constant-folding microbenchmark: length is resolved at compile time in nano builds when the built-in `len` receives a string literal. The square workload did not demonstrate a reliable improvement; inline TIR is experimental. See [BENCHMARKS.md](BENCHMARKS.md) for measurement details.

### Previous measurements

| Workload | v0.11 | v0.12 |
|---|---:|---:|
| 20,000 length scans of a 32 KiB string (Linux) | 218.09 ms | 26.89 ms |
| Hello world executable (Windows) | 1,536 B | 1,536 B |

The length benchmark compares identical source and output on the same Linux environment (seven interleaved timed executions per version; process startup included). The speedup is workload-specific. No claim of universal superiority over C, Rust or Go. See [BENCHMARKS.md](BENCHMARKS.md) and `tripol bench` / `tripol bench-build`.

## Compiler architecture

```text
.tri → lexer → parser → static checks → TIR subset / native code generator → PE / ELF
             modules / pkg ─────────────┘
```

Go is the compiler's implementation language, not an intermediate language for user programs. The maintained assembly templates and generated Go tables encode the native helpers. TIR with CORE caching lowers small pure int64 return expressions to a typed tree; eligible zero/one-parameter functions inline in nano, and up to four parameters in the experimental turbo profile using registers; balanced uses a private register ABI for eligible multi-argument leaves, with overflow checks. All other code uses the existing backend. `tripol ir FILE.tri` inspects this subset. General control-flow TIR and full self-hosting remain future work; `compiler/demo.tri` exercises an experimental ASCII lexer written in TRIPOL; `compiler/parser_demo.tri` exercises its checked integer expression parser.

## Documentation

| Guide | Description |
|---|---|
| [Inicio rápido](docs/inicio.md) | Spanish installation and first program |
| [Language reference](docs/language.md) | Types, statements, exceptions and memory |
| [Standard library](docs/libraries.md) | Modules, limits and Windows-specific features |
| [Compiler and build](docs/build.md) | Toolchain, native targets and tests |
| [Graphics](docs/graphics.md) | Software framebuffer and native game window |
| [Guard diagnostics](docs/errors.md) | Errors, recovery, suggestions and tracing |
| [Benchmarks](BENCHMARKS.md) | Reproducible measurements |
| [Changelog](CHANGELOG.md) | Current release changes |
| [Roadmap](ROADMAP.md) | Future work, not guaranteed release dates |
| [Contributing](CONTRIBUTING.md) | Development and review guidelines |

**Current limitations:** experimental x86-64 targets only; ordinary arena reservation capped at 256 MiB (no general GC); no threads, FFI or full GUI toolkit; limited networking and JSON extraction; no general exceptions for native I/O or memory failures. New Windows game windows, dialog variants and HTTPS require execution testing. See the linked guides before using TRIPOL for long-running or production software.

## License

TRIPOL is free and open-source under the [Apache License 2.0](LICENSE). Contributions are welcome subject to repository access. The project intends to keep the language, compiler and official libraries free.

 0.21 adds native checked independent array copy and bounded linear search. Linux interleaved 21-sample medians: copy 4.299 → 2.865 ms; search 1.021 → 0.581 ms, one million int64 values. Arena adds `copy` and `search`. These are workload-specific improvements; Rust was not installed on the release host.

 0.22 adds CPU/OS-gated AVX2 first-match search with a scalar fallback. Linux 21-sample medians: 0.575 → 0.156 ms (one million int64 values, no match). See [raw samples](benchmarks/nexus-linux.json). No general compiler speedup claimed.

## Open ecosystem

The complete buildable compiler, standard library, examples and tests in this repository are Apache-2.0. Optional future private research belongs in separate repositories and is not required to build or use TRIPOL. No proprietary research component is distributed here. See [licensing and governance](docs/open-core.md), [security](SECURITY.md), [contributing](CONTRIBUTING.md) and the [public release checklist](docs/public-release.md).

# Official native guides


---

## Source: docs/language.md

# Language reference — compiler 0.27.1

## Discord 0.28 development

A named function can be stored as a typed callback. `&format_name` takes a reference to the function. Declare the corresponding parameter or field as `func(string)->string` and call a local callback as a regular function.

```tripol
func format_name(name:string)->string {
    return "Hola, " + name
}

func welcome(render:func(string)->string,name:string)->string {
    return render(name)
}

show welcome(&format_name, "Ada")
```

Callback signatures must match the argument and result types. Pass all arguments when invoking a callback, including arguments whose defaults apply to direct calls. References work in native builds and WebAssembly. The current implementation takes references to named functions with ordinary parameter and result types.

Use `list([&callback_a, &callback_b])` to create a list with a single callback signature. Annotate fields and parameters with `list[func(string)->string]` when they store or receive such a list. A scratch block can call `get`, `size` and `capacity` on a surrounding list. These operations expose immutable values and measurements. Mutations of surrounding lists remain outside scratch blocks.

## compiler 0.27.1 reference

Source files are `.tri`. Imports must precede declarations and statements; use `import tripol.math`, `import vault.name`, or a quoted project-local `.tri` path. `//` and `#` start comments; newline or semicolon separates statements. Blocks use braces. Strings use JSON-style quoting and escape sequences (no embedded NUL). Identifiers are ASCII; text is byte-oriented. `let` declares mutable bindings, `const` immutable bindings; bare assignment creates or updates a mutable local. No shadowing. Types: signed checked int64 (`int`), `bool`, IEEE binary64 (`float`), immutable `string`, runtime-length `ints`, named `struct`. Integer and float operations require matching types. `float(n)` converts integers; `show` prints floats with six decimals. Struct fields support scalar, string and `ints` types, not nested records. Struct and dynamic array assignments alias references, and const is not deep immutability.

Functions use `func name(a:int,b:int)->int {return a+b}`; omitted types default to int. Functions have no globals or closures. `if/else if/else`, `while`, `for i in range(start,end)`, `for n in array`, `repeat`, `break`, `continue` are supported. `and/or/not` short circuit; `+=` etc. modify bindings. Fixed arrays of up to 400 integers use stack space; runtime-sized `ints(n)` has 0..4194304 elements and cannot grow directly; `tripol.buffer` implements an explicit growable integer backing array. The 401 stack-slot limit includes temporary locals and exception records. Recursion can exhaust native stack. `assert condition,"message"` checks runtime conditions.

## Exceptions

`try { ... } catch code { ... } finally { ... }` (finally optional). Catch receives integer 10 for arithmetic, 11 for bounds, 12 for assertions, or 100..255 from `throw n` (other values normalize to 100). Catches work across function calls and nested blocks. Finally runs after success, recovery, or a recoverable failure in catch; an exception in finally replaces a pending one. Native input, file, socket, float-format, UI and allocator failures remain fatal. Return inside protected blocks is rejected; break/continue may only target loops inside the same protected block. See [errors](errors.md). No exceptions for OS faults or native stack overflow.

## Temporary memory

```tripol
total=0
repeat 1000 {
    scratch {
        values=ints(65535)
        values[0]=7
        total+=values[0]
    }
}
show total
```

The process-lifetime arena reserves 256 MiB of contiguous virtual address space lazily, enabling 4 KiB pages as allocations advance. On Windows this uses MEM_RESERVE/MEM_COMMIT; on Linux mmap(PROT_NONE)/mprotect. The `memory` module exposes used, accessible/committed and capacity bytes (not RSS). Pages already enabled stay enabled after scratch restores the frontier. `scratch` records and restores the allocation frontier (and input scratch pointer) on normal exit and recoverable unwinding. Locals in the region cannot escape. Outer scalar bindings may be read and modified; outer strings are read-only and outer aggregate bindings cannot be accessed. `return` and loop control leaving a protected region are rejected. Eligible loop-local arrays, strings and lists are automatically reclaimed using proven scratch regions, including supported conditional scopes. General automatic memory reclamation remains pending. Scratch does not sandbox I/O or reverse external side effects. Buffers are reused, not securely wiped. Ordinary allocations outside scratch live until exit. Text concatenation and file/network response caps are 65535 bytes; input is 4096 bytes. See library guide.

## Infinity syntax

`f"Hello {name}, score {score}"` interpolates existing scalar bindings of type string, int or bool. Braces may be escaped as `{{` and `}}`; ordinary quoted strings remain unchanged, including JSON strings. Expressions of type int, bool or string are allowed inside braces, including arithmetic, calls, field access and indexing. Float formatting is not supported. Each field is evaluated once, left to right. Interpolation creates immutable strings using the same bounded arena, with the usual 65535-byte result cap. Use `scratch` for repeated temporary strings when safe.

Functions support trailing optional scalar parameters: `func greet(name="Guest", score:int=10)->string {return f"{name}: {score}"}`. Defaults are side-effect-free scalar constants (including checked foldable integer expressions), evaluated as literals at call sites; type inference for omitted parameter annotations is based on the default, otherwise int. Required parameters must precede optional parameters. Struct constructors may omit trailing fields with scalar defaults. No keyword arguments, dynamic defaults, overloads or callbacks.

`tripol ir FILE.tri` validates the project and prints the subset of small pure checked int64 expressions eligible for TIR lowering. This is not a full program IR. Nano may inline small zero/one-parameter functions; turbo can inline up to four parameters; trace/debug retain call boundaries. The inliner evaluates arguments exactly once and keeps overflow checks. The general backend remains unchanged.

## Quantum syntax and growable buffers

`func twice(n) => n * 2` is shorthand for a single returning expression. The default return type is int; annotate other return types, e.g. `func title()->string => "TRIPOL"`. No anonymous functions or struct methods.

```tripol
import tripol.buffer
b = buffer.create()
b = buffer.push(b, 10)
b = buffer.push(b, 20)
show buffer.values(b)
```

`buffer.push` returns a backing array and must be assigned back. It doubles capacity as necessary up to 4,194,303 values, retaining old allocations until exit or safe scratch reclamation. Existing aliases share in-place updates until growth replaces the backing array; this is not an opaque list object. Mutating library helpers require dynamic arrays rather than borrowed stack literals. See library guide.

## Nova collections

`dictionary.create(capacity)` provides a fixed-capacity byte-string-to-int64 map using an integer array, 1..4096 entries, keys 1..32 bytes. `dictionary.set` returns false when full; `get` has an optional fallback. `remove` clears a slot for reuse. This is not general dictionary literal syntax or a hash table. Avoid mutating its raw storage.

CORE preserves the 0.15 syntax and signed integer division semantics (truncation toward zero, remainder sign follows dividend). Positive literal powers of two can compile to shifts and bias correction. Arithmetic overflow checks remain active for potentially overflowing operations. No new public syntax or memory ownership model in this release.

 adds no new syntax. `balanced` and `turbo` preserve checked integer semantics, argument evaluation order and all source validation. Register lowering is limited to pure scalar leaves and call-free straight-line integer range loops; guards and tracing disable loop register promotion.

 adds no new syntax. Eligible call-free integer range loops may have up to four promoted outer accumulators and conditional branches with break/continue. All checked arithmetic and validation remain.

 adds no syntax. The optimizer may reuse a total invariant expression and specialize restricted binary recurrences; integer arithmetic remains checked.

 adds no grammar changes. array specializes eligible dynamic integer array reduction loops without changing checked arithmetic or bounds semantics.

 adds the stateful Discord REST API (see [Discord guide](discord.md)) and native array copy/search; no new grammar.

Direct self tail calls with full argument lists reuse the frame in all profiles unless tracing. Other recursion remains subject to the OS stack limit.

## Indexed compound assignment (v0.27)

Mutable fixed and dynamic integer arrays support `a[i] += x`, `-=`, `*=`, `/=`, `%=`. The index is checked and evaluated exactly once before loading the old value, then the RHS is evaluated once. Checked arithmetic and recoverable traps are unchanged. Constant arrays cannot be modified. Dynamic integer lists also support these indexed assignments.

## Growable integer lists (0.27.1)

`nums=list()` or `list(initial_capacity)` creates a stable reference to a growable integer collection. `add(value)` returns new size; `get(index)` and `set(index,value)` check bounds; `remove_at(index)` returns removed value; `clear()` resets size; `size()`, `capacity()`, `len(nums)` and `show nums` are supported. Capacity is at most 1048576, subject to process arena limits. Aliases share one handle across growth; old backing allocations remain in the arena. Direct mutation through a constant binding is rejected; another mutable alias can still mutate the shared collection. This is not general memory reclamation. Lists are distinct from `ints`; methods and checked indexing are supported, but array-only functions do not accept lists.

### Indexed collection iteration and default record fields

```tripol
struct Player {name:string="Guest";score:int=0}
p=Player()
numbers=list()
numbers.add(10)
numbers.add(20)
numbers[0]+=5
for i,value in numbers {show i,value}
```
Default fields must be trailing scalar constants of the declared type. Constructors may omit those fields. Iteration supports fixed arrays, dynamic integer arrays and lists; the bound is captured once on entry and each access remains checked. List indexing and checked compound indexed assignment are now supported. A list index is evaluated once; assignment rechecks the current backing array after the RHS (which may mutate an alias). A shrinking list may cause a bounds trap during iteration rather than an invalid memory access.

## syntax

`numbers=list([10,20,30])` initializes a growable integer list. Unlike `numbers=[10,20,30]` (fixed stack array), it can grow with `numbers.add(40)`. The initializer is evaluated left to right once, with up to 400 integer expressions. `list([])` creates an empty list. Existing list(capacity) and fixed arrays retain their behavior. Lists now also infer homogeneous string, bool and float elements from a nonempty initializer. Use `string_list()`, `bool_list()` or `float_list()` for an empty typed list. Mixed lists are rejected. Methods, iteration, display and checked indexing work for these scalar lists. Numeric `sum` and compound indexed assignment remain integer-only.

```tripol
import tripol.errors
numbers=list([10,20,30])
numbers.add(40)
show f"Total items: {len(numbers)}"
try {show numbers[99]} catch code {show errors.message(code)}
```

### Natural dictionaries

```tripol
player = {
    "name": "Alex",
    "health": 100,
    "active": true
}
player["health"] -= 20
show player
```
A dictionary literal is a statically shaped reference with up to 64 unique nonempty literal keys and independently inferred scalar types. It supports checked literal-key lookup, assignment, integer compound assignment, aliases, display and len. Keys and their types cannot change; no dynamic lookup or insertion in this literal type. Use `tripol.dictionary` for runtime string-to-int keys. These are native arena references, not a dynamically typed object model. General reclamation remains limited.

### Simple function inference

A function with a single return expression and no explicit return annotation can infer a scalar return type and omitted parameter types from local expression constraints and calls in the same source unit. For example `func greet(name) => "Hello "+name` and `func double(n) => n*2`. The function is monomorphic; inconsistent calls are rejected by normal type checking. Defaults and explicit signatures are preserved. Ambiguous parameters retain the integer default. Multiple statements, imported call sites and recursive return inference may need explicit annotations.

Integer, boolean and string lists support `contains(value)`, `remove(value)` (first match, returns bool) and `sort()` (in-place, stable, returns size; maximum 4096 items). Strings sort lexicographically by UTF-8 bytes, not locale collation. Float lists retain indexed access, add/remove_at and iteration; value-search and sorting are not included for floats in R1.

Compatibility note: a single-return function with no explicit `->int` can now infer a non-integer return type. Write `->int` if an integer return contract is required, including for exported pkg functions. Explicit mismatches remain compile errors even in unused functions.


## syntax

TRIPOL infers a single signature for each function across a project. Calls and typed callback parameters supply context. For example, `apply(twice)` gives `twice` the signature required by `apply`. A function name is a function reference when a local variable does not shadow it. `&twice` remains valid.

```tripol
func apply(action:func(int)->int) { action(21) }
func twice(x) { x*2 }

show apply(twice)
show apply(func(x) { x+1 })
```

An inferred function returns the value of its last expression when it reaches the end. Final `if/else` branches can each yield a value. Explicit `return` remains available. An anonymous function can capture a scalar literal declared with `const`. The compiler copies that value into the function. Mutable captures, runtime values and aggregate captures require explicit arguments. Method overloads use distinct parameter types. The compiler selects one signature from the provided arguments and available defaults. Conflicting evidence requires a type annotation or separate functions.

TRIPOL infiere una firma por función en todo el proyecto. Las llamadas y los parámetros de callback tipados aportan contexto. En el ejemplo, `apply(twice)` aporta a `twice` la firma requerida por `apply`. El nombre de una función actúa como referencia si ninguna variable local lo oculta. `&twice` sigue siendo válido.

Las funciones con retorno inferido devuelven el valor de la última expresión al llegar al final. Las ramas terminales de un `if/else` pueden aportar un valor cada una. También puedes escribir `return`. Una función anónima puede capturar un literal escalar declarado con `const`. El compilador copia ese valor a la función. Pasa como argumentos explícitos las variables mutables, los valores de ejecución y las estructuras. Las sobrecargas de un método se distinguen por los tipos de sus parámetros. El compilador elige una firma a partir de los argumentos y los valores predeterminados. Si hay conflicto, anota el tipo o escribe funciones separadas.


---

## Source: docs/inicio.md

# Primeros pasos con TRIPOL

Instala la distribución Windows x64 proporcionada por el mantenedor (sin firma digital), o compila desde el código fuente siguiendo [build.md](build.md). Abre un CMD nuevo. No necesitas instalar Go, Python o GCC para usar el compilador distribuido.

```cmd
tripol --version
tripol new MiProyecto
cd MiProyecto
tripol run
tripol build
main.exe
```

Edita `main.tri` en tu editor preferido. En CMD, `cd` cambia de carpeta y `cls` limpia la consola.

```tripol
nombre = input("Tu nombre?")
show "Hola", nombre
```

`tripol learn es` muestra el tutorial sin Internet. `tripol libs` lista bibliotecas; `tripol docs math` muestra su código. `tripol check main.tri --lang=es` comprueba errores. `tripol run main.tri --trace` añade una traza de funciones si el programa falla. Las nuevas funciones Windows (formulario y HTTPS) necesitan prueba real en Windows.

### Novedades de Infinity

```tripol
func saludo(nombre="Usuario", puntos=10)->string {
    return f"Hola {nombre}, tienes {puntos} puntos"
}
show saludo()
show saludo("Ana", 25)
```

Prueba `tripol libs`, `tripol docs collections` y `tripol ir main.tri`.

## Primer juego 2D (Windows x64, experimental)

```cmd
tripol new MiJuego2D --template game
cd MiJuego2D
tripol run
```

Usa WASD o las flechas y Esc para salir. El motor dibuja en un arreglo RGB y presenta la imagen mediante GDI. La ejecución de la ventana todavía requiere validación real en Windows. `tripol run examples/quantum_memory.tri` desde el código fuente comprueba la reserva y la reutilización de memoria. `tripol fix main.tri` muestra una sugerencia de cambio sin modificar código.

---

## Source: docs/academy.md

# TRIPOL Academy — syntax

Offline beginner course. No account, payment or network required. The compiler includes nine lessons; their exact source examples run in the native regression suite. Start with `tripol learn es list` or `tripol learn en list`, then `tripol learn es 1`. Each lesson displays source, expected output and an exercise. Copy it into `main.tri` and run `tripol run`. The older `tripol learn es` and `tripol learn en` overview commands still work. The lessons do not save progress or automatically grade answers yet.

## 1. Primer programa / First program

```tripol
show "Hola, TRIPOL!"
```

Expected:
```text
Hola, TRIPOL!
```

show muestra texto en la terminal. Cambia el saludo. / show prints text to the terminal. Change the greeting.

## 2. Variables / Variables

```tripol
name = "Alex"
score = 10
show f"{name}: {score * 2}"
```

Expected:
```text
Alex: 20
```

Las variables infieren su tipo. Cambia score y vuelve a ejecutar. / Variables infer their type. Change score and run again.

## 3. Condiciones / Conditions

```tripol
score = 80
if score >= 60 {
    show "Passed"
} else {
    show "Try again"
}
```

Expected:
```text
Passed
```

Cambia score a 40 para probar la otra rama. / Change score to 40 to test the other branch.

## 4. Bucles / Loops

```tripol
total = 0
for n in range(1, 6) {
    total += n
}
show total
```

Expected:
```text
15
```

range excluye el limite final. Prueba sumar del 1 al 10. / range excludes its end. Try summing 1 through 10.

## 5. Funciones / Functions

```tripol
func twice(n) => n * 2
show twice(7)
```

Expected:
```text
14
```

Una funcion puede devolver un resultado. Prueba otro numero. / A function can return a result. Try another number.

## 6. Listas / Lists

```tripol
numbers = list([10, 20, 30])
numbers.add(40)
show numbers
```

Expected:
```text
[10, 20, 30, 40]
```

Una lista puede crecer. Los indices comienzan en cero. / A list can grow. Indices start at zero.

## 7. Estructuras / Records

```tripol
struct Player {
    score: int = 0
}
p = Player()
p.score = 5
show p.score
```

Expected:
```text
5
```

Una estructura agrupa datos relacionados. / A record groups related data.

## 8. Bibliotecas / Libraries

```tripol
import tripol.math
show math.square(7)
```

Expected:
```text
49
```

tripol libs enumera bibliotecas; tripol docs math muestra sus funciones. / tripol libs lists libraries; tripol docs math shows their functions.

## 9. Errores / Errors

```tripol
import tripol.errors
try {
    show 10 / 0
} catch code {
    show errors.message(code)
}
```

Expected:
```text
Integer overflow or division by zero
```

try/catch recupera errores comprobados. No todos los fallos son recuperables. / try/catch handles checked errors. Not all failures are recoverable.

## Test your projects

Write `assert` checks in files ending in `.test.tri` and run `tripol test examples/academy` from the repository root. `tripol test` selects only immediate `*.test.tri` files in the current directory; `tripol test FILE.tri` explicitly selects one file. Every selected program is compiled with the balanced profile, run in a separate temporary working directory and checked for exit status. Ten seconds per program, two minutes total execution budget, at most 64 tests. Output from failed tests is limited to 64 KiB. A caught assertion is not a failure. This is not a sandbox; only run trusted project tests, which have ordinary native process permissions. No package installation or network access is performed by the runner itself.

## Interactive shell

Run `tripol shell` to try scalar expressions, assignments and interpolated text without making a project. Each accepted command compiles to a temporary native executable. Pure scalar assignments persist by deterministic replay; failed commands do not change session source. `:help`, `:code`, `:reset`, `:exit` are available. The shell rejects arbitrary calls, imports, loops, aggregate mutation and IO so replay cannot repeat observable effects. It is a teaching shell, not a full incremental REPL.

---

## Source: docs/libraries.md

# Standard library — 55 modules

Exact source and signatures: `tripol docs NAME`, `tripol libs`, or [stdlib](../stdlib). Counts include seven JSON scanner helper functions; use the documented high-level APIs for stable behavior. Modules are embedded and offline. In nano mode unused routines are eliminated; imports do not imply runtime dependencies.

| Module | Functions | Notes |
|---|---:|---|
| binary | 8 | Validated byte arrays and u16/u32 byte-order conversion |
| arrays | 7 | Integer arrays, copying and reversing |
| console | 3 | Prompts and lines |
| convert | 8 | Unit conversions |
| discord | 34 | Experimental Windows Gateway and REST bot, discovery and protocol helpers; see Discord guide |
| env | 1 | Windows environment access |
| simd | 1 | SSE2 exact int64 array equality |
| encoding | 4 | Hexadecimal encoding, not cryptography |
| errors | 5 | Checked input, division and array access |
| files | 5 | Text reads/writes; 65535-byte max read |
| http | 3 | Basic HTTP/1.0 GET, raw status and body |
| https | 1 | Windows WinHTTP GET, public endpoint only |
| json | 15 | Serialization, syntax validation and raw top-level value extraction |
| math | 12 | Checked integer math and Float64 helpers |
| network | 3 | Blocking TCP IPv4 text exchange |
| random | 3 | Seeded pseudo-random, not crypto |
| search | 4 | Linear and binary search |
| sort | 4 | Integer heapsort, returns copies |
| stats | 6 | Mean, population variance, deviation, etc. |
| system | 5 | Compiled target metadata |
| text | 9 | Byte offsets, prefix/suffix and substring search |
| time | 6 | Monotonic timer and sleep, not calendar dates |
| ui | 7 | Windows modal dialogs and text form |
| validate | 6 | ASCII validation |

`json.valid(s)` checks JSON grammar, nested arrays/objects, escapes and UTF-8 bytes up to 4096 bytes and nesting depth 32. `json.get_raw(s,key)` returns the first matching top-level value as raw JSON text, empty if invalid/missing; keys match the serializer's exact quoted spelling (no escaped-key normalization); key <=512 bytes. It does not deserialize arbitrary typed records or resolve JSON paths. Escaped surrogate code units are grammar-checked, not decoded. Internal helper signatures are subject to change. Serializer limits: quoted text <=512 bytes, integer arrays <=128 items.

`ui.form(title,label,button)` displays a fixed modal form with one edit field, submit and cancel. Empty return on cancellation/empty input; text uses Windows ANSI encoding (ASCII labels required), up to 4096 bytes, may truncate longer input. The existing `ui.message` and `ui.confirm` are also Windows-only. No custom layout/events or arbitrary windows. The project owner demonstrated the form on Windows; the new message-box variants are PE-verified and still need Windows execution testing.

`https.get(host,path)` uses Windows WinHTTP with OS certificate verification, DNS, port 443, 5-second per-operation timeouts, no redirects, only successful 2xx responses, ASCII host/path, body <=65535 bytes without NUL. Not an HTTP general-purpose client: no custom headers, auth, POST, async, total deadline or Linux support; certificate/network errors are fatal. The new path is PE-verified, not executed on Windows in the development environment. `discord.gateway()` requests the public discovery endpoint.  adds Discord-specific authenticated REST requests and a test bot, not general authenticated HTTPS or Gateway support. See [Discord guide](discord.md).

`network.exchange` is a blocking IPv4 TCP text exchange (half-close, read until EOF, <=65535 bytes); no DNS/UDP/IPv6/TLS here. `http.get_raw` is plaintext, no chunk decoding or redirects; use trusted test services, never send secrets. File operations can overwrite arbitrary accessible paths, are not atomic and do not create directories. Windows file paths are ANSI. No sandbox. For full signatures and examples consult the source directly.

## Infinity additions

| Module | Functions | Notes |
|---|---:|---|
| bits | 6 | Nonnegative int64 bit operations; indices 0..62 |
| checksum | 3 | Adler-32, sum8, sum16; not cryptography |
| collections | 6 | Append, concatenate, insert, remove, slice, equality; return copies, fixed length |
| colors | 8 | Packed RGB24, channels 0..255, no alpha |
| compression | 3 | Integer-array run-length encoding; not general file compression |
| datetime | 7 | Gregorian calendar 1..9999, ordinal and weekday Monday=1; no clock/time zone |
| geometry | 6 | Float64 shapes, distance and interpolation |
| matrix | 6 | Flat row-major integer matrices; explicit shapes, checked math |
| sequences | 4 | Integer sequences, Fibonacci, factorial and triangular numbers |

Collections return independent arrays capped at 4,194,304 elements. They are not amortized growable vectors or dictionaries. RLE uses `[value,count,...]` pairs, may expand data, limits to 32767 runs and 65535 decoded elements, and validates all counts. `checksum` is noncryptographic and unsuitable for authentication. `ui.warning`, `ui.error`, `ui.retry`, and `ui.choose` use native message boxes; choose returns Win32 IDs Yes=6, No=7, Cancel=2. No custom widgets yet; see Quantum canvas and game APIs below.

## Quantum additions

| Module | Functions | Notes |
|---|---:|---|
| animation | 6 | Interpolation, easing and frame selection |
| buffer | 8 | Growable int buffer, explicit reassignment on push; cap 4,194,303 values |
| canvas | 9 | RGB24 framebuffer, clipping, fill, lines, circles and pixel blend; 4,194,304 pixels max |
| events | 7 | Foreground key state (Windows) and common key codes |
| game | 6 | Single Win32 window, GDI presentation, pump, key polling, close, wait |
| image | 6 | Flip, crop, grayscale, small P3 PPM export (<=256 pixels) |
| memory | 4 | Virtual reservation, used and committed/enabled page counts, not RSS |
| path | 6 | Lexical separators/basename/dirname/extension/join; no normalization |
| physics | 5 | AABB, bounds, integration, gravity; not a rigid-body solver |
| vector | 7 | Float64 vector helpers and int array scaling |

For graphics limitations, see [graphics](graphics.md). `buffer.push` must be assigned back; it grows by copying, old backing storage stays allocated. `path` does not resolve symlinks or validate filesystem paths. The game window is Windows-only and PE-inspected, actual execution pending.

## Nova additions

| Module | Functions | Notes |
|---|---:|---|
| camera | 4 | Integer coordinates and camera bounds |
| dictionary | 8 | Fixed-capacity byte-string to int64 map, linear lookup, reusable slots |
| particles | 4 | Caller-owned integer position, velocity and life arrays |
| sprite | 3 | RGB array drawing with clipping and optional transparent color |
| testing | 4 | Checked expectations for scalar values |

Sprite source and destination must not alias; copy first if needed. The map is not a general heterogeneous collection. Testing failures use recoverable assertions. Camera world conversion truncates toward zero. Particles advance by integer ticks and have no autonomous emission.

`time.now_ns()` and `time.elapsed_ns(start)` expose a monotonic timer in nanoseconds, with platform-dependent precision. The origin is unspecified; only differences should be used.

 adds the stateful Discord REST API (see [Discord guide](discord.md)) and native array copy/search; no new grammar.

: `search.linear` / `arrays.contains` use AVX2 for large arrays when supported by CPU and OS, scalar otherwise. `discord.run` uses experimental Gateway; `run_rest` preserves old behavior.

## stack / queue ()

Both modules expose `create(limit=32)`, `capacity`, `size`, `push`, `peek`, `pop`, `clear`. They use bounded integer backing arrays. `push` returns false when full; `peek`/`pop` assert on empty. `clear` resets logical size without freeing arena storage. Do not mutate the internal headers. See `examples/projects/collections.tri`.

## bitset / profiler ()

`bitset.create(count)` allocates a compact bounded bitset (63 bits per word, at most 1,048,576 bits). `capacity`, `contains`, `add`, `remove`, `count` expose checked operations. `add` and `remove` report whether membership changed. `profiler.start()` and `profiler.elapsed(started)` measure elapsed monotonic nanoseconds, not CPU sampling.

## compiler modules

- `heap`: bounded signed integer min-heap, create/capacity/size/push/peek/pop. No allocation after creation during valid operations. Full push returns false; empty peek/pop assert.
- `utf8`: continuation, width_at, valid, count, scalar_at. Byte offsets, strict scalar validation (overlong encodings, surrogates and out-of-range code points rejected). NUL is not representable in current strings. No normalization or grapheme segmentation.
- `csv`: escape a single field, fields/valid for a single comma-separated record with quoted fields and doubled quotes. No file/stream parser yet.

See `examples/projects/quantum_x_libraries.tri` and `memory_stress.tri`.

## 0.27.1 additional modules

- `io`: `read(path,limit=65536)` and `write(path,data)`. Binary int arrays, values 0..255; limit 65536 bytes. Invalid sizes, bytes, oversized input and OS I/O failures are fatal, matching existing file I/O. Writes replace the destination after input validation; not transactional. Reads reserve storage for the requested limit and return actual length.
- `stream`: in-memory byte cursor `create`, `position`, `remaining`, `seek`, `read_byte`, `read_u16` (little endian). Cursor is mutable, checked, and allocates only at creation.
- `regex`: `valid`, `matches`. Bounded byte-oriented full-string matching supporting literal, `.` and `*`; pattern max 128 bytes, input max 4096. No groups, captures, alternation or Unicode matching.

- `atomic`: `load(data,index)`, `exchange(data,index,value)` returns old value, `compare_exchange(data,index,expected,value)` returns bool, `add(data,index,delta)` returns new value. Aligned x86-64 loads and locked RMW instructions; checked index/arithmetic. No general thread API or claim of thread-safe runtime allocation yet.

## compiler standard-library expansion

- `crypto`: `sha256_bytes(data)` (32 digest bytes), `sha256(data)` and `sha256_text(text)` (lowercase hex). Standard SHA-256, bounded input 65536 bytes, tested against Go's standard implementation. No encryption, KDF or independent security audit.
- `audio`: `wav_mono(samples,rate=22050)`, `square_wave(hz,milliseconds,rate=22050,amplitude=5000)`, `save_wav(path,samples,rate=22050)`, `playback_supported()`, `play_file(path)`. Signed 16-bit mono PCM, 8–48 kHz, at most 32746 samples. Windows synchronous WAV playback via WinMM; other targets return false for playback. Device availability is not guaranteed. No mixer or streaming audio.
- `cli`: `option_name`, `find_option`, `has`, `value`, `integer` operate on an explicitly supplied whitespace-separated option string with `--name` and `--name=value` tokens. Last occurrence wins; no quoting or shell interpretation. Does not read OS argv.
- `process`: `id()`, `platform()`, `exit(code=0)`. Current process ID and explicit termination, checked exit code 0–255. No child spawning.
- `thread`: `supported()`, `sum(data)`, `sleep(milliseconds)`. Windows starts and joins an OS thread for an ordered checked integer reduction; caller waits, callback cannot allocate or mutate the input. Linux reports unsupported for the worker. No general thread callbacks or claims of parallel speedup.

gfx additionally extends game/events/canvas/sprite/particles/audio with OpenGL triangles, XInput, focused mouse coordinates, software tile maps and transformations, reusable particle bursts and drawing, and optional system tones. See [graphics](graphics-r3.md) for contracts and platform limits.


---

## Source: docs/errors.md

# diag

`tripol check main.tri --lang=es` shows file, line and column where available, error code and hint. `--diagnostics=json` emits a structured diagnostic on stderr, including `suggestion` when an unknown variable/function has one close unambiguous spelling. Suggestions never rewrite files. Type diagnostics may only report statement lines. Reports first compilation failure, not all errors.

`tripol run main.tri --trace` or `tripol build main.tri --trace` instruments native language function frames; uncaught failures display the active call chain, not instruction-level debug symbols or native OS stack traces. Tail-call elimination can remove logical frames; a rethrow reports the active frames at propagation. Tracing adds overhead; use normal nano for benchmarks. `tripol explain TP2001` gives the meaning of a code.

| Code | Meaning | Recoverable via catch? |
|---|---|---|
| TP1000–TP1008 | Compilation / I/O diagnostics | Not applicable |
| TP2001 (10) | Arithmetic | Yes |
| TP2002 (11) | Bounds | Yes |
| TP2003 (12) | Assertion | Yes |
| TP2004 (13) | Input/text/arena | No |
| TP2005 (14) | Files | No |
| TP2006 (15) | Network / HTTPS | No |
| TP2007 (16) | Float formatting | No |
| TP2008 (17) | UI | No |
| TP2009 (100–255) | Uncaught explicit exception | Yes |
| TP9000 | Internal compiler error | Not applicable |

`try { show 10/0 } catch code { show code } finally { show "done" }` prints 10 then done. Catch receives the integer native error code. Finally executes on successful/recoverable paths, not on fatal native failure or OS termination. A failure inside finally propagates. `throw` accepts int; values outside 100–255 normalize to 100. The native runtime still has no general resource-unwinding machinery for I/O failures. See [language](language.md).

`tripol fix FILE.tri` validates a project and previews an unambiguous single identifier spelling correction on the diagnostic line when available. It never edits a source file; ambiguous occurrences and qualified names are not rewritten. JSON diagnostics include `fix_before` / `fix_after` if a preview exists. First-error reporting remains.

---

## Source: docs/build.md

# Build and architecture

Go 1.23+ is required for contributors rebuilding the compiler, not for users of distributed binaries. On a supported x86-64 host:

```sh
go test -count=1 -v ./core ./tests
go vet . ./core ./stdlib ./tests
CGO_ENABLED=0 go build -trimpath -ldflags='-s -w' -o tripol .
mkdir -p installer/payload
cp examples/hello.tri installer/payload/hello.tri
CGO_ENABLED=0 GOOS=windows GOARCH=amd64 go build -trimpath -ldflags='-s -w' -o installer/payload/tripol.exe .
CGO_ENABLED=0 GOOS=windows GOARCH=amd64 go build -trimpath -ldflags='-s -w' -o TRIPOL-v0.27-Setup-x64.exe ./installer
```

The installer is unsigned, installs under `%LOCALAPPDATA%\Programs\TRIPOL`, uses PowerShell to update user PATH, and supports `--quiet` and `--uninstall`. Close and reopen CMD. Linux x86-64 ELF uses direct syscalls; Windows PE32+ uses OS DLLs for selected functionality. There is no external language runtime in generated executables.

`core/main.go` owns parser, checking and x86 emitter; feature files implement language/runtime helpers; `native/liberty.S` is maintained assembly; `core/liberty_code.go` contains checked-in generated byte templates. Maintainers can regenerate with `python native/generate.py` (requires GNU as/objdump/objcopy); not needed for regular compiler builds. `stdlib` is embedded; `installer` produces Windows setup. `vscode` provides syntax highlighting, not a full debugger. `core/tir.go` implements a typed scalar expression subset used for experimental inlining and `tripol ir` inspection. The experimental turbo profile can inline up to four int64 arguments; general TIR is still pending. `compiler/` contains self and its lexer/parser demos, not the production compiler. The root `main.go` delegates to `core.Run()`. Go white-box tests stay under `core/`; CLI integration tests live in `tests/`.

CLI: `tripol build FILE.tri --target windows|linux -o OUTPUT --profile compact|balanced|fast|debug`, `tripol check`, `tripol run`, `tripol bench FILE.tri --runs N`, `tripol bench-build FILE.tri --runs N`. Default source main.tri, default nano; debug disables optional optimizations, not a native debugger; explicit self tail calls reuse their frame unless tracing. Turbo enables additional scalar inlining, not guaranteed speed improvement. `tripol fix FILE.tri` previews a unique spelling replacement without editing. Bench measures process startup and execution, one warm-up excluded, stdout discarded, stdin closed; use noninteractive programs. Bench-build measures source load and compilation excluding startup/write, checks deterministic output. No built-in timeout.

pkg: `tripc pkg add NAME FILE.tri --version X.Y.Z`, `tripc pkg list`, `tripc pkg verify`, `tripc pkg remove NAME`. Lockfile pins version and SHA-256, cache `.tripol/packages/`; copy both for offline builds. No remote registry, scripts or semver solver; trust package code. See `core/vault.go` and tests for exact constraints.

CORE: `core/core.go` implements the byte scanner and selected checked native instruction lowering. The validation pass still checks every source body before reachability optimization; only the final pass links runtime helpers and serializes the executable. `core/tir.go` caches each scalar lowering for the duration of the optimized build. The optimized range induction increment cannot overflow because the immutable index is strictly below its signed bound.

##  profiles and measurement

`nano` retains the existing compact backend. `balanced` promotes selected call-free integer loops and uses a register ABI for small scalar leaves. `turbo` also performs register-based multi-argument scalar inlining. General control-flow allocation remains pending. All profiles retain source validation and checked arithmetic.

`tripol bench-build FILE.tri --runs 20 --profile fast` reports per-build averages within calibrated batches, includes deterministic output checking, and excludes CLI startup and disk writes. `tripol bench examples/bench_hyper_internal.tri --profile fast --runs 20 --internal` reports both user-instrumented region time and process time. The benchmark program must emit exactly one `TRIPOL_NS: N` line with a nonnegative integer. Use noninteractive programs with small output. `time.now_ns()` uses CLOCK_MONOTONIC on Linux and QPC on Windows; units are nanoseconds, not a guarantee of one-nanosecond clock resolution.

 extends register loops with multiple outer bindings and restricted conditionals. `tripc bench --compare --runs 10` uses locally installed Rust, not an embedded or downloaded compiler; see [arena.md](arena.md).

 adds a restricted recursive register ABI and proof-driven loop optimizations; `tripc bench --compare --json arena.json` exports raw samples.

 adds `tripol new MiBot --template discord`, native Windows REST polling and `tripol.simd`. See [Discord guide](discord.md) for security and limitations.

 adds the stateful Discord REST API (see [Discord guide](discord.md)) and native array copy/search; no new grammar.

Direct self tail calls with full argument lists reuse the frame in all profiles unless tracing. Other recursion remains subject to the OS stack limit.

 adds experimental native WinHTTP WebSocket Gateway and AVX2 search. Gateway requires Windows; offline tests and PE imports validated on Linux. See [Discord guide](discord.md).

 adds optional Discord channel filtering, validated binary byte-array codecs and two-vector AVX2 search. See the CI workflow for proposed Windows and Linux checks.

self: [experimental compiler written in TRIPOL](genesis.md). The Go compiler remains required to bootstrap it. It emits Linux ELF from constant expressions or bounded integer assignments and runtime arithmetic.

See [update](update.md) for explicit update checks and downloads.

TIR adds experimental statement-level CFG inspection to `tripol ir`; protected control flow is skipped. The production optimizer remains the existing scalar/register backend. See [self](genesis.md), [update](update.md), and [Windows validation](testing-v0.27.md).

### mem and TIR

The compiler proves a narrow subset of straight-line loop bodies cannot retain references beyond the iteration: local integer arrays, scalar arithmetic, local indexing and selected pure builtins. It inserts a scratch region with exception cleanup in every profile. Unproven bodies retain the previous arena behavior. General ownership/GC, string reclamation and arbitrary escape analysis remain pending. `examples/projects/auto_memory.tri` checks reuse. Constant pure conditions can eliminate unreachable branches only after complete source validation. `tripol ir` shows CFG and typed single-block SSA def/use inspection for eligible int64 functions; checked operations are retained even if unused. CFG phi nodes and a general SSA code generator remain pending.

## editor editor commands

`tripol fmt main.tri` prints formatted source without modifying the file. `tripol fmt --stdin` reads source from standard input. Formatting adjusts indentation and verifies unchanged tokens, comments are preserved, and CRLF is retained. VS Code Format Document invokes this command in a trusted workspace.

`tripol lsp` starts a standalone JSON-RPC Language Server Protocol server over standard input/output (no sockets). It accepts full-buffer synchronization and provides syntax/type diagnostics for self-contained or standard-library programs, completion, library signature hover, same-document definitions, document symbols and formatting. Relative local imports can be resolved from currently open file buffers, with project-wide revalidation and cross-file definition/hover/completion. Missing open buffers and pkg imports produce an incomplete-validation warning. No filesystem access or subprocess execution by the LSP server. This is an initial LSP implementation, not full workspace indexing or incremental type analysis.

TIR now lowers eligible multi-statement, call-free checked int64 functions in balanced/turbo to straight-line SSA machine code. Linear scan allocates six volatile value registers and spills excess live values into frame slots; the backend preserves checked dead computations and source evaluation order. Division/remainder, calls and control-flow joins retain the existing backend. No general CFG SSA or phi insertion yet.

mem additionally proves local immutable strings and growable integer list operations non-escaping inside eligible straight-line loop bodies. Outer strings may be read but not reassigned; outer aggregate aliases, arbitrary functions, branches and control transfer remain outside this proof. `examples/projects/memory_temporaries.tri` exercises one million string iterations and 100,000 list iterations. TIR now reuses dominated identical pure scalar SSA expressions and propagates checked constant expressions; an overflow/divide-by-zero expression is not folded away. No general GC or cross-block SSA yet.

TIR extends the native scalar SSA backend to signed checked division and remainder. Functions containing either operation reserve RCX/RDX as scratch and use four value registers plus spills; other functions retain six. Positive power-of-two constant divisors use the existing signed truncation-toward-zero optimization. Zero divisors and MinInt64/-1 continue to trap, including unused checked results.

editor open-buffer mode resolves transitive relative `.tri` imports confined to the entry file's directory, checks cycles and imported top-level statements, and revalidates open documents when a buffer opens, changes, or closes. Navigation reads only currently open documents. This is not disk-wide workspace indexing; closed files and pkg packages still require normal `tripol check`.

mem now extends the region proof across if/else scopes: each branch is analyzed independently and new local names disappear at the join. Eligible conditional loop bodies reclaim all temporary allocations at iteration exit, including on recoverable traps. A possible outer reference assignment in either branch disables automatic reclamation for the whole loop. Arbitrary nested loops, calls and cross-region control transfer remain conservative fallbacks.

### TIR compilation efficiency

Optimized profiles validate every body with the original checked emitter, but reuse the validation machine-code, relocation and literal buffers between bodies rather than retaining a throwaway image. The standalone LSP uses the same bounded validation path. Reachability skips only branches proven constant by the same fold used by optimized emission; all branches are still type-checked. Debug keeps its original full-image behavior and skips unnecessary reachability traversal. SSA CSE uses typed value keys, avoiding string formatting, and linear scan recycles spill slots after their last use. Measure the validation path with `go test ./core -run '^$' -bench BenchmarkValidationBuffer -benchmem -count=5`. This benchmark compares the old accumulated validation image with the new reused buffers, not total compiler peak RSS. No numerical speedup is asserted before measurement.

Use `tripol compile-report main.tri --profile fast --json` for measured load/parse, validation, reachability, emission and linking nanoseconds; also reports selected functions, image size, SHA-256 and validation buffer capacity. It produces exactly the bytes the normal compiler would produce but does not write or execute the image. Timings exclude formatting and hashing, and buffer capacity is not process peak RAM. Debug omits the separate validation pass. The benchmark workflow publishes stage measurements and the old/new validation microbenchmark alongside existing benchmark artifacts.

## compiler optimization — CFG constants

Balanced and turbo run a post-validation forward scalar constant pass over structured control flow. At an if/else join, every branch that can continue must agree on the value. A proven condition selects its branch, and an edge that returns, breaks or continues contributes no value to the join. The pass tracks int/bool values already known at entry to the conditional, keeps the original AST for validation and debug, and treats scratch and try as barriers. Reports include optimization time, scalar substitutions, agreed joins and constant branches. General multi-block SSA and phi-node register allocation remain experimental goals.

compiler optimization also emits checked x86-64 immediate arithmetic for signed 8/32-bit constants in scalar SSA. Constants used exclusively as encodable right-hand operands of addition, subtraction or multiplication no longer consume value registers or spill slots. Wide constants, return values and division operands keep the existing allocation. Every arithmetic instruction still branches on signed overflow.

The CFG pass retains known scalar facts across a loop only when no statement in its body writes that variable. Range bounds may use entry constants because they are evaluated once; while conditions use invariant constants only. The body is analyzed with invariant entry facts and its outgoing facts are discarded at the backedge. Protected/opaque loop bodies disable this optimization. No trapping expression is hoisted or speculatively evaluated. `compile-report` includes an invariant-fact counter; this is not a count of dynamically saved instructions.

### TIR PARALLEL R1

Structured CFG optimization uses independent function-body workers for units with at least 64 declarations, bounded to four workers and GOMAXPROCS by default. Set `TRIPOL_JOBS=1` for serial operation or `TRIPOL_JOBS=2`, `3`, `4` for a bounded override. Smaller units remain serial. Validation, native emission and linking remain sequential. No concurrent modification of input AST, no shared mutable fact map, and stable output order; tests compare both AST and native PE/ELF bytes between one and four workers. `go test ./core -run '^$' -bench BenchmarkCFGWorkers -benchmem -count=3` measures the optimization pass, not overall compilation speed. Parallelism can be slower for small workloads and allocate more memory, so no speedup is assumed.

### INCREMENTAL R1 (experimental)

`tripol build main.tri --profile fast --cache` enables parsed-module and native image caches. Local and embedded modules reuse independent parsed units by source bytes and compiler executable SHA-256. An edit invalidates the affected unit. Each build still resolves imports, checks pkg integrity and reads source bytes. Debug and traced builds bypass both caches. The image cache also keys the complete resolved AST, profile and target. When that key changes, semantic validation, optimization, emission and linking run for the complete project.

Module entries are limited to 8 MiB apiece under `TRIPOL/modules-r1`. Image entries are limited to 64 MiB apiece under `TRIPOL/compiler-r1`. Both locations live under the OS user cache directory. Entries are checksummed and written through temporary files. Use a cache directory controlled by your user account. Remove either directory to reclaim space.

### TIR LINK R1 and CFG R2

The native linker reserves the literal tail in one capacity operation, preserving byte layout and first-use order. Relative relocations are checked for valid write offsets and signed 32-bit displacement before patching. `BenchmarkLinkLiterals` compares incremental growth with preallocation. Balanced and turbo additionally remove unreachable statement tails after direct return/break/continue, and use validated scalar equality/boolean conditions to refine branch-local facts. Validation still runs before any pruning, and checked return expressions remain intact. These are not a general SSA or PGO backend. No new speedup is claimed before measurement.

### VECTOR R2, SSA R2 and PGO R1

Balanced and turbo recognize a zero-based integer array fill with a constant value. Balanced uses SSE2. Turbo checks CPUID and XGETBV before using AVX2 on fills of at least 32 elements. Short fills and CPUs without OS-enabled AVX2 use SSE2 and a scalar tail. Oversized fills keep the original bounds trap. Protected scopes and other loop bodies use the ordinary emitter.

Turbo lowers eligible call-free integer and boolean functions to native multi-block SSA. It supports conditionals, short-circuit logic, loops, break, continue and returns. The register allocator uses live-in and live-out sets across edges, reuses spill slots, and applies parallel copies on phi edges. Checked computations keep their original evaluation order. Calls, aggregate values and protected regions use the established native backend. `compile-report` counts functions lowered through multi-block SSA.

PGO R1 records physical function entries during a separate checked, unoptimized training execution on the local x86-64 host, then sorts reachable native function bodies in descending observed frequency, keeping equal-frequency source order. It does not change semantics, inline hot calls, or profile individual branches. Tail-restart jumps are not counted. Training executes the source program with the current user's permissions, no stdin, discarded stdout, a 30-second timeout and up to 8 MiB of stderr observations; use only trusted noninteractive programs. Existing profile files are not overwritten. Profiles are matched to the exact compiler executable, expanded parsed project and target. Rebuild/retrain if any changes. Profile data is a layout hint, not trusted executable code. No speedup is guaranteed; compare against ordinary turbo.

```sh
tripol pgo-train examples/bench_compiler_revolution.tri -o profile.json
tripol build examples/bench_compiler_revolution.tri --profile fast --pgo profile.json -o optimized
```

The CI matrix checks ordinary debug, turbo and PGO output equality and cache byte-equivalence on native Windows/Linux. These are proposed automated acceptance gates until the corresponding CI runs pass. compiler optimization R1 is scoped to the implemented conservative optimization subsets; general vectorization, full CFG SSA, function-level incremental builds and richer PGO remain research work.

---

## Source: docs/testing-v0.27.md

# compiler — Windows validation

Run only after the v0.27.1 release is published. Save v0.26 results first, on the same PC and with the same profile, workload and power settings:

```cmd
tripol --version
tripc bench --compare --runs 20 --profile fast --tripol-only --json arena-v026.json
tripol update --check
tripol update
```

update downloads and verifies the official installer. Close TRIPOL processes, run the verified unsigned installer from the printed path and reopen the terminal. Do not install if verification failed.

## Installed compiler

```cmd
where tripol
tripol --version
tripol doctor
tripol new Test027
cd Test027
tripol check
tripol run
tripol build
main.exe
```

Expected: TRIPOL 0.27.1 and Hello, TRIPOL! from the generated program. Check all four profiles: nano, balanced, turbo, debug. Each must give equivalent results.

## Validation Center

From a clone of the repository, in PowerShell:

```powershell
powershell -NoProfile -File .\tests\manual\test-v027.ps1
```

It verifies the installed version, native compiler execution, all four profiles, compound array operations, recoverable arithmetic/bounds failures, new libraries and invalid source rejection. It writes `tripol-validation-v027.json` in the invocation directory. Add `-Benchmark` for the full Arena run, or `-CheckUpdates` for a live network check. It never installs updates. If script execution is restricted, review the source and use a process-scoped execution policy if permitted, or run the commands manually.

## self

```cmd
tripol build compiler/file.tri --target windows -o genesis-stage.exe
tripc self genesis-stage.exe examples/projects/genesis_r3.tri -o genesis-demo
```

Expected: an ELF64 Linux x86-64 executable. On a Linux x86-64 system run `chmod +x genesis-demo && ./genesis-demo`; expected output 30. The stage is written in TRIPOL; Go CLI transports hexadecimal bytes to disk (no Python). Linux executes the emitted ELF. A separate native PE stage now produces Windows executables directly. Full self-hosting remains pending.

```cmd
tripol build compiler/windows.tri --target windows -o genesis-win.exe
genesis-win.exe
```

Enter `examples/projects/genesis_control.tri` and `genesis-control.exe` on separate lines, using a new output path. Then run `genesis-control.exe`. Expected four lines: 4, 42, 2, 1. This exercises forward calls, mutual recursion, else-if, and short-circuit evaluation.

## Libraries and memory

```cmd
tripol run examples/projects/quantum_x_libraries.tri
tripol run examples/projects/memory_stress.tri
```

Library output: 10 20 30, then 8, then 3. The stress example performs one million push/pop pairs on a bounded heap and verifies unchanged used arena bytes. Arena bytes are not total process RSS; use Task Manager separately. Also run `tripol run examples/projects/memory_temporaries.tri` to check one million string iterations and 100,000 list iterations. Expected equality checks are true. These examples demonstrate scoped automatic reclamation, not general garbage collection.

## Graphics

```cmd
tripol build examples/projects/quantum_x/main.tri -o quantum-x.exe
quantum-x.exe
```

Space/click/XInput A starts. Move with WASD/arrows or the left stick; collect golden lights; M toggles optional system tones; ESC exits. Check camera, particles, mouse, controls, stability and average paced FPS. The main demo uses CPU software rendering; the separate OpenGL demo below is experimental.

## Editor

Install the official v0.27.1 VSIX through VS Code's Extensions: Install from VSIX command. Open a .tri file, try import completion, function completion/hover and local function definition lookup. Save, then run TRIPOL: Check source. Try invalid code and inspect Problems. Explicit Build/Run commands require trusted workspace; check-on-save is optional and off by default. Use Format Document (or `tripol fmt main.tri`) and try the experimental `tripol lsp` stdio server. The experimental standalone LSP resolves imports across open buffers; test an unsaved change to an imported function and Go to Definition. Full disk-wide indexing is still pending.

## Updates and offline

Run `tripol update --check`, `tripol update --history`, and (when a newer release exists) `tripol update --download-only`. Disconnect the network and build a local program: compilation must remain independent of the network. Explicit online checks may fail cleanly. For supported per-user installations with a newer official compiler asset, update offers `tripol update --install` and `tripol update --rollback` with confirmation. Older updaters and portable/system installations remain manual. Test rollback in an isolated installation, not on your only working compiler. Use local Go HTTP tests to exercise invalid metadata, tampered assets and interrupted downloads; do not publish fake releases.

## Repeat measurements and source tests

```cmd
tripc bench --compare --runs 20 --profile fast --tripol-only --json arena-v027.json
go test -count=1 -v ./core ./tests
go vet . ./core ./stdlib ./tests
go build -o tripol.exe .
tripol.exe --version
```

Compare medians and p95 for the same case names in both JSON files. Record hardware, versions, profile, output equivalence and sample counts. No universal speed claims. Keep any failure logs; do not disable tests.

For the 0.27.1 additions: `tripol run examples/projects/dynamic_list.tri`, `tripol run examples/projects/binary_io.tri` from a disposable working directory (writes quantum-bytes.bin), and `tripol build compiler/direct.tri -o genesis-stage.exe`. See [self](genesis.md) for the direct driver. Retain prior version reports for comparison.

### Experimental OpenGL and XInput

See [gfx graphics](graphics-r3.md). Compile the OpenGL demo, resize the window and press ESC. Record whether OpenGL succeeds, frames and elapsed time. The fallback is a reopened GDI window. Test physical gamepads separately; CI only checks imports, no-window behavior and validation.

---

## Source: docs/arena.md

#  Benchmark Arena: TRIPOL vs Rust

Install TRIPOL 0.19 and a native Rust toolchain from https://rustup.rs/. Windows MSVC Rust also needs the MSVC C++ linker and Windows SDK (Visual Studio Build Tools if absent). Reopen CMD and confirm `rustc --version` and `tripol --version`.

```cmd
tripc bench --compare --runs 10 --profile fast
tripc bench --compare --case registers --runs 20 --profile balanced
tripc bench --compare --tripol-only --runs 10
```

No Python, Cargo or Internet access is required by the arena itself. It writes paired source files into a temporary directory, invokes the installed compilers and runs the resulting executables. Rust command uses `-C opt-level=3 -C overflow-checks=yes -C debuginfo=0 -C strip=symbols`. Both use signed i64 checked arithmetic and the same input read before the timed region. Workloads and both source programs are embedded in `arena.go`, available for review. Three full CLI builds per contestant include startup, linking and writes. One program warm-up is excluded. Execution order alternates and each output must match the expected result. A build times out after 120 seconds and a run after 30 seconds. Temporary artifacts are removed on normal completion and diagnostic unwind.

- `division`: 12 million iterations, output -750000.
- `registers`: 6 million iterations, four accumulators and a branch, output 45000000 21000000 42000000 46500000.
- `fibonacci`: recursive Fibonacci(30), output 832040.
- `arrays`: sum one million initialized i64 values, output 511370976; allocation and initialization occur before timer.

The report prints median full build, internal calculation, end-to-end process time and on-disk binary bytes. Rust's standard library/runtime and OS linkage differ from TRIPOL's minimal runtime, so binary size does not measure the same feature footprint or RAM. Both compilers may optimize the algorithm, including loop transformations. Overflow checks are enabled in both, but other language/runtime checks may differ. Compare on the same PC with low background load. The results apply only to these workloads and do not prove general superiority. `--case all|division|registers|fibonacci|arrays`, `--profile compact|balanced|fast|debug`, `--runs 1..30` are supported. Rust was not available in the release environment; TRIPOL-only was exercised, Rust integration requires local validation.

Use `tripc bench --compare --runs 20 --profile fast --json arena-apex.json` to save all raw build/internal/process samples and verified outputs. The named JSON file is created or overwritten. The original three workload sources have not changed.

## 

`--case copy` measures allocation and copy of one million int64 elements, with checksum after timing. `--case search` measures scanning one million integers for a missing value. `--case all` now includes six workloads. The original four workloads are unchanged. Rust uses checked i64 arithmetic; these tests are not a comprehensive language comparison.

## 
`--timeout 300` configures per-process timeouts (default 120 seconds; 1–900 allowed). Only the Rust version probe retries once on a timeout; failed timed trials abort instead of silently dropping samples. `--case copy-reuse` compares preallocated equal-sized buffers on both languages. JSON includes nearest-rank internal p95. It is a separate workload, not a direct speedup of the allocating `copy` test.

 retains the existing Arena workloads. Interactive update checks are disabled for Arena and benchmarks to avoid measurement interference. No new cross-language performance results claimed.

compiler retains Arena's existing comparable workloads and JSON measurements. Capture v0.26 and v0.27 on the same host using `--runs 20 --profile fast --tripol-only` with distinct `--json` paths. No new cross-language backends or measured improvements are claimed in this first implementation.

## bench companion benchmarks

On Linux, `python benchmarks/compare_versions.py --old /path/to/v026 --new /path/to/v027 --runs 7 --out comparison.json` compares the same existing Arena workloads. `python benchmarks/quantum_x.py --compiler /path/to/v027 --runs 7 --out languages.json` measures checked Fibonacci(30) against available C, C++, Rust, Go, Zig and Python tools, verifies every result, records build/runtime medians and p95, native executable sizes, and a separate GNU time RSS probe when available. Missing or incompatible tools are explicitly recorded, not assigned synthetic results. The dedicated compiler benchmarks workflow uploads both reports. Hosted runners vary, so do not extrapolate to other hardware or workloads.

---

## Source: docs/graphics.md

# gfx 2D

`tripol.canvas` creates software RGB24 framebuffers using dynamic integer arrays (row-major, no alpha). Dimensions must be 1..2048 each, product <=4194304. For example, 320×180 is 57,600 pixels. Use `canvas.clear`, `canvas.rectangle` (clipped), `canvas.pixel`, and `canvas.get`.  adds native checked horizontal span fills, `canvas.line`, `canvas.circle`, and `canvas.blend` (constant-opacity single pixel). Mutable operations accept dynamic arrays; do not mutate raw shape metadata or pass a const alias if immutability matters. `image.flip_x`, `flip_y`, `crop`, and `grayscale` produce copies. PPM export is limited to 256 pixels. These operations are available on Windows and Linux.

`tripol.game` is Windows x64 only, one window and one native staging buffer. `game.window(title,w,h)` opens/replaces a window (ASCII title, window size 64..2048 each). `game.running()` pumps Win32 messages and tests window lifetime; `game.key(vk)` reads a virtual-key value only when the window is foreground; `game.present(pixels,w,h)` validates RGB and shape then scales the framebuffer into the client area with GDI StretchDIBits. `game.close()` destroys the window and releases its staging buffer. `game.wait(ms)` uses the existing native sleep routine; no vsync. `events` exposes arrow, space, escape codes. Escape in the demo exits. Closing via X also exits the message loop. Call running and present regularly; no retained drawing on WM_PAINT, no dedicated render thread. Resize can cause temporary repaint/flicker. RGB-array sprites support clipped drawing and a transparent color key. There is no PNG decoding, texture filtering, text/font rendering, mouse events, audio, GPU acceleration, general window controls or FPS guarantee. The owner reported the previous Windows demo working. The  staging buffer is 16 MiB and uses direct GDI presentation; the new path was cross-built and PE-inspected, not executed on Windows.

```tripol
import tripol.game
import tripol.canvas
p=canvas.create(320,180)
game.window("graphics",960,540)
while game.running() {
    if game.key(27) {break}
    canvas.clear(p,1052688)
    canvas.rectangle(p,320,180,140,70,40,40,16777215)
    game.present(p,320,180)
    game.wait(16)
}
game.close()
```

Use `tripol new Demo --template game` for a 720p moving-sprite demo, or `examples/quantum_game.tri`. Use `tripol build examples/quantum_game.tri --target windows -o quantum.exe` from the source tree. Generated executable calls USER32/GDI32/KERNEL32 directly; no Go runtime in user code. Platform-specific errors exit 17, reported as TP2008 by `tripol run`.

---

## Source: docs/graphics-r3.md

# gfx — experimental graphics backend
The existing Windows GDI framebuffer renderer is unchanged. A separate native WGL/OpenGL 1.1 path accepts an integer array of triangles: each triangle has nine elements (x, y, RGB per vertex), coordinates -1000..1000, colors 0..16777215, maximum 10000 triangles. It renders interpolated vertex colors, clears the background and swaps buffers. It retains the window's WGL context and releases it when game.close runs. GL failure returns false. Do not mix GDI and OpenGL in the same window: close/reopen the window before switching.

Windows OpenGL may be backed by hardware or Microsoft software rendering. No claim of actual hardware acceleration or measured FPS is made. This backend does not yet provide GPU textures, shaders or batched modern GPU commands. Linux returns false; no new runtime dependencies beyond Windows system DLLs.

```cmd
tripol build examples/projects/quantum_x/opengl.tri -o quantum-gl.exe
quantum-gl.exe
```

Expected: a colored triangle, or a cyan square on the software fallback window. Escape closes. Test window resize, repeat close/reopen and report frames and elapsed ns. The current demo uses a 16 ms sleep, so it measures paced presentation, not maximum throughput.

XInput 1.4 (Windows 8+) support is available via events.pad_connected, pad_buttons, pad_axis and pad_trigger. Controllers 0–3; axes 0–3 (left X/Y, right X/Y, -32768..32767), triggers 0–1 (0..255), buttons are the native XInput mask. -1 means unavailable, which overlaps a valid axis value; check connection separately. No vibration. Linux returns disconnected. Device availability and physical controller input require manual testing.

The software API now includes clipped palette tile maps (`canvas.tile_map`), clockwise 90° rotation and nearest-neighbor resizing (`sprite.rotate90`, `sprite.scale_nearest`), clipped scaled drawing with color key and uniform opacity (`sprite.draw_scaled`), pooled particle bursts and drawing, and game-focused logical mouse coordinates (`events.mouse_x`, `mouse_y`, `mouse_left`). `audio.beep` uses a synchronous Windows system tone without writing files. The updated main demo has a scrolling map, start menu, camera, XInput movement, optional audio and paced FPS report. GPU textures, shaders, general scene graph and asynchronous audio remain pending.

---

## Source: docs/web-engine.md

# TRIPOL web — compatibility contract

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

---

## Source: docs/discord.md

# Discord — TRIPOL 0.28 experimental release

## syntax bots / Bots con syntax

Use `bot.slash("info", "Informacion del bot", info)` to infer the signature of `func info(ctx)`. End the callback with `ctx.reply(value)` to return the payload. The accepted values are strings, a single embed, an embed batch and Components V2. Only a returned payload or an explicit `ctx.respond(payload)` sends the initial response. An earlier expression whose result is discarded builds a payload without sending it.

Usa `bot.slash("info", "Informacion del bot", info)` para inferir la firma de `func info(ctx)`. Termina el callback con `ctx.reply(valor)` para devolver el payload. Puedes pasar texto, un embed, un lote de embeds o un panel de Components V2. El envío inicial ocurre al devolver el payload o llamar explícitamente a `ctx.respond(payload)`. Una expresión anterior cuyo resultado se descarta solo construye el payload.

- [Bot con un embed / Embed bot](../examples/discord_simple_embeds.tri)
- [Bot con panel y botón inline / Components V2 bot](../examples/discord_simple_components.tri)

`discord.container("#FFFFFF")` wraps the layout in an accented container. Use button styles `"primary"`, `"secondary"`, `"success"` and `"danger"` or their numeric equivalents. `panel.premium(sku_id)` adds a purchase button for an application SKU. Discord handles the purchase. Use the typed button callback for ordinary buttons.

`discord.container("#FFFFFF")` envuelve el panel en un contenedor con color. Usa los estilos `"primary"`, `"secondary"`, `"success"` y `"danger"` o sus equivalentes numéricos. `panel.premium(sku_id)` añade un botón de compra de un SKU de la aplicación. Discord gestiona la compra. Los botones comunes admiten los callbacks tipados.

## Run an offline example / Prueba un ejemplo sin conexión

```tripol
import tripol.discord

bot = discord.bot()
bot.command("hola", "¡Hola, compañero!")
show bot.preview("hola")

embed = discord.embed()
embed.title("Hola")
embed.description("Creado con TRIPOL")
embed.color("#00A0FF")
embed.field("Versión", "0.28.0", true)
show embed.payload()
```

Run `tripol run examples/discord_new.tri` on Linux or Windows, or open the Discord library examples in the Playground. Neither offline operation uses credentials. On a new bot the prefix is empty. Set `bot.prefix("!")` to match `!hola`. Duplicate command names replace their previous response.

Ejecuta `tripol run examples/discord_new.tri` en Linux o Windows, o abre los ejemplos de la biblioteca Discord en el Playground. Ambas operaciones funcionan sin credenciales. El prefijo inicial es vacío. Usa `bot.prefix("!")` para responder a `!hola`. Un comando repetido sustituye la respuesta anterior.

## Permissions and decimal choices / Permisos y elecciones decimales

Specify a permission name such as `"manage_messages"` when registering a command. Use `ctx.can("manage_messages")` in the callback to check the effective member permissions Discord supplied, including Administrator. Numeric bitsets still work for registration. This check does not inspect a target’s role hierarchy.

Puedes indicar un permiso como `"manage_messages"` al registrar un comando. Usa `ctx.can("manage_messages")` en el callback para comprobar los permisos efectivos del miembro informados por Discord, incluido Administrador. El registro también admite máscaras numéricas. Para actuar sobre un objetivo, la jerarquía de sus roles se comprueba por separado.

Build fixed decimal choices with `choices.number("Half", "0.5")`. The decimal text becomes a JSON number. `ctx.target_username()` and `ctx.target_content()` read the resolved selection in context menus. `server.move_role(role_id, position)` reorders a role above @everyone.

Añade elecciones decimales con `choices.number("Mitad", "0.5")`. El texto decimal se convierte en un número JSON. `ctx.target_username()` y `ctx.target_content()` leen la selección de un menú contextual. `server.move_role(role_id, position)` reordena un rol por encima de @everyone.

## Connect / Conecta

Set `DISCORD_TOKEN` before starting a bot in an authorized private server. For text commands and message callbacks, enable Message Content Intent. Use `tripol new MiBot --template discord` and `tripol run` on Windows or Linux x86-64.

Configura `DISCORD_TOKEN` antes de iniciar el bot en un servidor privado autorizado. Para comandos de texto y callbacks de mensajes, activa Message Content Intent. Usa `tripol new MiBot --template discord` y `tripol run` en Windows o Linux x86-64.

On Linux x86-64, `tripol build` packages the native program together with the TRIPOL launcher when it uses Discord networking. The launcher extracts the inner ELF into a private temporary directory and uses two inherited pipes for transport. It uses system trust roots for TLS. A raw Linux ELF cross-compiled from Windows can be launched on Linux with `tripol discord-run FILE`. A Linux bundle includes the compiler launcher, so it is larger than the inner ELF.

En Linux x86-64, `tripol build` empaqueta el programa nativo con el lanzador de TRIPOL si usa la red de Discord. El lanzador extrae el ELF a un directorio temporal privado y usa dos tuberías heredadas para el transporte. TLS usa los certificados de confianza del sistema. Un ELF generado desde Windows se ejecuta en Linux con `tripol discord-run FILE`. El paquete de Linux incluye el lanzador del compilador y ocupa más que el ELF interior.

On Windows x64, `tripol run` and `tripol discord-run FILE.exe` use the same TLS launcher as Linux. It negotiates zlib-stream, resumes sessions, checks heartbeat acknowledgements, reuses HTTPS connections and handles global and per-bucket rate limits. The directly launched PE uses the standalone WinHTTP fallback. See the [live validation guide](discord-validation.md).

En Windows x64, `tripol run` y `tripol discord-run FILE.exe` usan el mismo lanzador TLS que Linux. Negocia zlib-stream, reanuda sesiones, verifica las confirmaciones de heartbeat, reutiliza HTTPS y controla los límites globales y por bucket. El PE iniciado directamente usa WinHTTP. Consulta la [guía de validación conectada](discord-validation.md).

## Message callbacks / Callbacks de mensajes

```tripol
import tripol.discord

func answer(message:discord.Message)->string {
    if message.matches("hola") {
        return message.reply("¡Hola!")
    }
    return ""
}

bot = discord.bot()
bot.on_message(&answer)
show bot.preview_event("{\"op\":0,\"t\":\"MESSAGE_CREATE\",\"d\":{\"channel_id\":\"123\",\"content\":\"hola\",\"author\":{\"id\":\"456\"}}}")
```

Use `bot.start()` for the Gateway. Fixed text commands have precedence over the callback. Returning an empty string skips the reply. The context exposes `author_id`, `channel_id`, `content_json` and `event_json`. Bot and webhook messages are ignored.

Usa `bot.start()` para conectarte al Gateway. Los comandos de texto fijos tienen prioridad. Devuelve un texto vacío para omitir la respuesta. El contexto expone `author_id`, `channel_id`, `content_json` y `event_json`. Se omiten los mensajes de bots y webhooks.

## Gateway events / Eventos del Gateway

```tripol
import tripol.discord

func joined(event:discord.GatewayEvent)->bool {
    show "Nuevo miembro", event.guild_id, event.user_id
    return true
}

registry = discord.events()
registry.intent("GUILD_MEMBERS")
registry.on("member_join", &joined)
show registry.preview("{\"op\":0,\"t\":\"GUILD_MEMBER_ADD\",\"s\":9,\"d\":{\"guild_id\":\"321\",\"user\":{\"id\":\"567\"}}}")
```

Call `bot.start_with_events(registry)` to connect with the same callbacks while keeping existing text and slash commands. Each event uses a `func(discord.GatewayEvent)->bool` handler. The context exposes `name`, `sequence`, `guild_id`, `channel_id`, `user_id` and `data_json`. Use `event.field(name)` to read any event property as JSON. Callbacks execute in arrival order and `registry.preview(event_json)` returns the handler's boolean result for testing.

Usa `bot.start_with_events(registry)` para conectar los mismos callbacks y conservar los comandos de texto y slash. Cada evento usa un manejador `func(discord.GatewayEvent)->bool`. El contexto expone `name`, `sequence`, `guild_id`, `channel_id`, `user_id` y `data_json`. Usa `event.field(nombre)` para leer cualquier propiedad como JSON. Los callbacks se ejecutan en orden de llegada y `registry.preview(event_json)` devuelve el booleano del manejador durante las pruebas.

Register official dispatch names such as `READY`, `GUILD_ROLE_UPDATE`, `MESSAGE_DELETE`, `MESSAGE_REACTION_ADD`, `VOICE_STATE_UPDATE` and `RESUMED`. The three member aliases are `member_join`, `member_leave` and `member_update`. The registry requests `GUILDS` by default. Use `registry.intent("GUILD_MESSAGE_REACTIONS")` for guild reactions and enable `GUILD_MEMBERS` or `GUILD_PRESENCES` in the registry and Developer Portal before registering privileged callbacks. The dedicated slash, button, select and modal methods handle interactions. Voice server credentials remain reserved for voice transport.

Registra nombres oficiales como `READY`, `GUILD_ROLE_UPDATE`, `MESSAGE_DELETE`, `MESSAGE_REACTION_ADD`, `VOICE_STATE_UPDATE` y `RESUMED`. Los alias de miembros son `member_join`, `member_leave` y `member_update`. El registro solicita `GUILDS` de forma predeterminada. Usa `registry.intent("GUILD_MESSAGE_REACTIONS")` para las reacciones del servidor y activa `GUILD_MEMBERS` o `GUILD_PRESENCES` en el registro y en el portal de desarrolladores antes de registrar callbacks privilegiados. Los métodos slash, de botones, selectores y formularios manejan las interacciones. Las credenciales del servidor de voz quedan reservadas para el transporte de voz.

## Slash commands and interactions / Comandos slash e interacciones

```tripol
import tripol.discord

func hello(ctx:discord.Interaction)->string {
    return ctx.reply("Hola, " + ctx.option_text("name"), true)
}

options=discord.slash_options()
options.add("name", "Tu nombre", "string", true)
bot=discord.bot()
bot.slash_with_options("hello", "Saluda", &hello, options, "123")
show bot.preview_interaction("{\"op\":0,\"t\":\"INTERACTION_CREATE\",\"d\":{\"type\":2,\"data\":{\"type\":1,\"name\":\"hello\",\"guild_id\":\"123\",\"options\":[{\"type\":3,\"name\":\"name\",\"value\":\"Ana\"}]}}}")
```

Use `bot.slash(name, description, &handler, guild_id="")` for a command without options. An empty guild ID registers globally. A guild ID limits registration to one server. The same name can have a different callback in each registered scope. At startup the bot reads its application ID, compares remote commands with the local definitions and creates or updates the changed ones. Registration leaves unrelated commands in place. This version supports ASCII lowercase command names and string, integer, boolean, user, channel, role, mentionable, number and attachment options.

Usa `bot.slash(nombre, descripción, &manejador, guild_id="")` para un comando sin opciones. Un ID de servidor vacío hace el registro global. Con un ID, el registro se limita a ese servidor. Un mismo nombre puede tener un callback diferente en cada ámbito. Al iniciar, el bot consulta su aplicación, compara los comandos y crea o actualiza los que cambiaron. El registro conserva los demás comandos. Se admiten nombres ASCII en minúsculas y opciones de texto, entero, booleano, usuario, canal, rol, mencionable, número y adjunto.

Register component and modal callbacks with `bot.on_button(id, &handler)`, `bot.on_select(id, &handler)` and `bot.on_modal(id, &handler)`. The handler can return an initial response such as `ctx.reply(text, true)`, `ctx.defer(true)`, `ctx.ack()`, `ctx.reply_components(layout)`, `ctx.update_components(layout)`, `ctx.reply_embeds(batch)` or `ctx.open_modal(form)`. Discord requires an initial response within three seconds.

Registra callbacks con `bot.on_button(id, &manejador)`, `bot.on_select(id, &manejador)` y `bot.on_modal(id, &manejador)`. El manejador puede devolver la respuesta inicial. `ctx.reply(texto, true)` responde en privado, `ctx.defer(true)` difiere la respuesta privada, y `ctx.ack()` confirma una interacción sobre un mensaje. Los métodos de componentes, embeds y formularios devuelven sus respectivos payloads. Discord exige una respuesta inicial en tres segundos.

```tripol
import tripol.discord

func report(ctx:discord.Interaction)->string {
    if ctx.respond(ctx.defer(true)) {
        if ctx.edit_reply("Informe listo") {
            ctx.followup("Consulta el resultado arriba", true)
        }
    }
    return ""
}

bot = discord.bot()
bot.slash("informe", "Prepara un informe", &report)
bot.start()
```

Connected native handlers can use `ctx.respond(payload)` to send the initial response before doing more work. It attempts delivery once and reports whether Discord acknowledged it. Use `ctx.edit_reply(text)` to fill a deferred response or edit its original message. `ctx.edit_response(body)` accepts a Discord edit payload, including `layout.payload()` for an original Components V2 message. `ctx.followup(text, true)` sends a private follow-up and returns its message ID, or an empty string if the request fails. For a response deferred with `ctx.defer()`, edit the original before posting a separate follow-up. The interaction token stays internal. Linux end-to-end tests use a local TLS server. Windows builds use WinHTTP and still need live validation.

Los callbacks nativos conectados pueden usar `ctx.respond(payload)` para enviar la respuesta inicial antes de continuar. Intenta entregarla una vez e indica si Discord la confirmó. Usa `ctx.edit_reply(texto)` para completar una respuesta diferida o editar su mensaje original. `ctx.edit_response(body)` acepta un payload de edición de Discord, incluido `layout.payload()` para un mensaje original Components V2. `ctx.followup(texto, true)` envía un seguimiento privado y devuelve el ID del mensaje, o una cadena vacía si falla la solicitud. Para una respuesta diferida con `ctx.defer()`, edita el original antes de enviar un seguimiento separado. El token de interacción queda en el contexto interno. Las pruebas de extremo a extremo de Linux usan un servidor TLS local. Las compilaciones de Windows usan WinHTTP y siguen pendientes de validación en vivo.

`ctx.option(name)` returns raw JSON, `ctx.option_text(name)` decodes a JSON string, `ctx.values()` returns selected values and `ctx.field(id)` reads a submitted text input. `ctx.field_data(id)` returns the JSON array for select and file-upload inputs. The original interaction data is available as `ctx.data_json`, including resolved attachment metadata.

`ctx.option(nombre)` devuelve JSON, `ctx.option_text(nombre)` decodifica una cadena, `ctx.values()` devuelve los valores seleccionados y `ctx.field(id)` lee un texto enviado. `ctx.field_data(id)` devuelve el arreglo JSON de los selectores y campos de archivos. `ctx.data_json` contiene los datos originales de la interacción y los metadatos resueltos de adjuntos.

After `id = ctx.followup(text)`, use `ctx.edit_followup(id, text)` or `ctx.delete_followup(id)`. Use `ctx.edit_followup_payload(id, layout.payload())` to update an existing Components V2 follow-up. These methods return false on a failed request and require a successful initial response in the same handler.

Después de `id = ctx.followup(texto)`, usa `ctx.edit_followup(id, texto)` o `ctx.delete_followup(id)`. Usa `ctx.edit_followup_payload(id, layout.payload())` para actualizar un seguimiento existente de Components V2. Estos métodos devuelven false si falla la solicitud y requieren una respuesta inicial confirmada dentro del mismo callback.

Use `tripol new Feedback --template discord-slash` for a runnable example. Set `DISCORD_TOKEN`, optionally set `DISCORD_GUILD_ID`, and install the bot application with the `applications.commands` scope on a private test server.

Usa `tripol new Feedback --template discord-slash` para generar un ejemplo ejecutable. Configura `DISCORD_TOKEN`, opcionalmente `DISCORD_GUILD_ID`, e instala la aplicación con el alcance `applications.commands` en un servidor privado.

### Context menus / Menús contextuales

```tripol
import tripol.discord

func inspect(ctx) {
    ctx.reply("ID: " + ctx.target_id(), true)
}

bot = discord.bot()
bot.user_menu("Ver perfil", inspect, "123")
bot.message_menu("Ver mensaje", inspect, "123")
bot.start()
```

User and message menus can share a name because Discord assigns them different command types. `ctx.target_id()` returns the selected ID, and `ctx.target()` returns the user or message object from Discord's resolved data. Use the last argument of `user_menu`, `message_menu`, `slash` or `slash_with_options` for default permissions. For example, `"8192"` requires Manage Messages, `"0"` disables the command by default except for administrators, and `"everyone"` clears that default requirement. An empty value omits the permission field.

Los menús de usuario y mensaje pueden compartir nombre porque Discord les asigna tipos distintos. `ctx.target_id()` devuelve el ID seleccionado y `ctx.target()` devuelve el objeto de usuario o mensaje que resolvió Discord. Usa el último argumento de `user_menu`, `message_menu`, `slash` o `slash_with_options` para configurar los permisos predeterminados. Por ejemplo, `"8192"` requiere Manage Messages, `"0"` desactiva el comando de forma predeterminada salvo para administradores y `"everyone"` elimina ese requisito predeterminado. Una cadena vacía omite el campo.

### Subcommands, choices and autocomplete / Subcomandos, elecciones y autocompletado

```tripol
import tripol.discord

func search(ctx:discord.Interaction)->string {
    return ctx.reply("Busca " + ctx.option_text("query"), true)
}

func suggest(ctx:discord.Interaction)->string {
    choices = discord.command_choices()
    if ctx.focused()=="query" and ctx.option_text("query")=="ca" {
        choices.add("Café", "cafe")
    }
    return ctx.autocomplete(choices)
}

arguments = discord.slash_options()
arguments.add("query", "Qué buscar", "string", true, true)
limits = discord.command_choices()
limits.integer("Diez", 10)
arguments.choose("limit", "Resultados máximos", limits)
commands = discord.slash_options()
commands.subcommand("find", "Busca una bebida", arguments)
root = discord.slash_options()
root.group("drinks", "Bebidas", commands)
bot = discord.bot()
bot.slash_with_options("order", "Haz tu pedido", &search, root)
bot.on_autocomplete("order", &suggest)
bot.start()
```

The example registers `/order drinks find`. `subcommand(name, description, options)` creates a branch and `group(name, description, subcommands)` collects one or more subcommands. Each command or subcommand accepts up to 25 options at its level. Keep required arguments first. The callback reads `ctx.command_group()` and `ctx.subcommand()` when it needs to select a branch. Pass `true` as the fifth argument of `options.add` to enable autocomplete. Use `ctx.focused()` to find the active option and `ctx.option(name)` to read a raw numeric value. Return `ctx.autocomplete(choices)` even when the list is empty. `options.choose` defines a fixed choice list. The builder supports up to 25 text or integer choices, including integer suggestions for number options. Fractional choice values are pending.

El ejemplo registra `/order drinks find`. `subcommand(nombre, descripción, opciones)` crea un subcomando y `group(nombre, descripción, subcomandos)` agrupa uno o más. Cada comando o subcomando admite hasta 25 opciones por nivel. Coloca primero los argumentos obligatorios. El callback lee `ctx.command_group()` y `ctx.subcommand()` para identificar la rama elegida. Pasa `true` como quinto argumento de `options.add` para activar el autocompletado. Usa `ctx.focused()` para identificar la opción activa y `ctx.option(nombre)` para leer un valor numérico en JSON. Devuelve `ctx.autocomplete(elecciones)` aunque la lista esté vacía. `options.choose` define una lista de elecciones fijas. El constructor admite hasta 25 elecciones de texto o enteras, con sugerencias enteras para opciones de tipo número. Quedan pendientes los valores fraccionarios.

## Components V2

```tripol
import tripol.discord

panel = discord.components()
panel.text("## Bienvenido")
panel.separator()
panel.link("Documentación", "https://tripollang.github.io/Tripol/docs/")
message = discord.components()
message.container(panel, 41215)
show message.payload()
```

The payload includes flag 32768 and disables mentions. The builder also has `button(label, custom_id, style=1)`, `section(content, thumbnail_url, description="")` and `gallery(urls)`. It validates the 40-component limit, duplicate button IDs, container nesting and field lengths. Text Display content can total 4,000 characters across the message. The encoded body must fit in the TRIPOL string capacity of 65,535 bytes. Use `message.send(channel_id)` on Windows or Linux. Use `discord.button_row()` to group up to five buttons. `discord.select(id, kind)` supports string, user, role, mentionable and channel menus. `discord.modal(id, title)` supports text inputs, selects, help text, file-upload inputs, radio groups, checkbox groups and individual checkboxes. The Linux launcher can send multipart attachments with `send_files`.

El JSON incluye la bandera 32768 y desactiva las menciones. El constructor también ofrece `button(label, custom_id, style=1)`, `section(content, thumbnail_url, description="")` y `gallery(urls)`. Valida el límite de 40 componentes, los IDs de botones duplicados, el anidamiento y las longitudes de los campos. El contenido de Text Display admite 4.000 caracteres por mensaje. El JSON debe caber en la capacidad de cadena de TRIPOL de 65.535 bytes. Usa `message.send(channel_id)` en Windows o Linux. Usa `discord.button_row()` para agrupar hasta cinco botones. `discord.select(id, tipo)` admite texto, usuario, rol, mencionable y canal. `discord.modal(id, título)` admite texto, selectores, ayuda, campos de archivos, grupos de opción única, grupos de casillas y casillas individuales. Los lanzadores de Windows y Linux envían adjuntos multipart con `send_files`.

For modal choices, create a String Select with the options and pass it to `form.radio(label, menu)` or `form.checkbox_group(label, menu)`. Use `form.checkbox(id, label)` for a single checkbox. Read a radio selection with `ctx.field(id)`, a group or selector with `ctx.field_values(id)` and a checkbox with `ctx.checked(id)`.

Para los campos de opciones, crea un selector de texto con las opciones y pásalo a `form.radio(etiqueta, selector)` o `form.checkbox_group(etiqueta, selector)`. Usa `form.checkbox(id, etiqueta)` para una casilla individual. Lee la selección única con `ctx.field(id)`, el grupo o selector con `ctx.field_values(id)` y la casilla con `ctx.checked(id)`.

#Use `ctx.has_field(id)` to distinguish a submitted empty field from an absent one. `ctx.field_attachment(id, index=0)` returns the selected file’s `id`, `filename`, `url`, `size` and `content_type`. An unresolved file has an empty ID. The method reads the submission without opening or downloading the file.

Usa `ctx.has_field(id)` para distinguir un campo enviado vacío de uno ausente. `ctx.field_attachment(id, index=0)` devuelve `id`, `filename`, `url`, `size` y `content_type`. Un archivo sin resolver tiene ID vacío. El método lee la respuesta del formulario sin abrir ni descargar el archivo.

## Button and select customization / Personalización de botones y selectores

`panel.button("Aceptar", "accept", "success", "✅")` combines text and emoji. Use an empty label for an emoji-only button. Add `true` after the emoji to disable it. For a row, the existing disabled argument comes first, as in `row.button("Aceptar", "accept", "success", false, "✅")`. `row.disable("accept")` disables that button before the row is added to a new layout, and `row.disable("accept", false)` enables it. To update a sent Components V2 message, build the new layout and use `ctx.update_components(panel)` or `room.edit_components(message_id, panel)`.

`panel.button("Aceptar", "accept", "success", "✅")` combina texto y emoji. Usa una etiqueta vacía para mostrar solo el emoji. Añade `true` después del emoji para deshabilitarlo. En una fila se conserva primero el argumento de deshabilitación, como en `row.button("Aceptar", "accept", "success", false, "✅")`. `row.disable("accept")` deshabilita ese botón antes de añadir la fila a un panel nuevo. Usa `row.disable("accept", false)` para habilitarlo. Para actualizar un mensaje Components V2 ya enviado, crea el nuevo panel y usa `ctx.update_components(panel)` o `room.edit_components(message_id, panel)`.

Use Unicode, a custom emoji ID, `"<:check:123>"` or `"<a:party:123>"` for an animated custom emoji. Pass it as the last argument of `menu.option(label, value, description, selected, emoji)`. `menu.disable()` applies to a select in a message. Discord handles link and premium buttons directly. See the executable example for all six styles. [Buttons example](../examples/discord_buttons.tri)

Usa Unicode, un ID de emoji personalizado, `"<:check:123>"` o `"<a:party:123>"` para un emoji personalizado animado. Pásalo como último argumento de `menu.option(etiqueta, valor, descripción, seleccionado, emoji)`. `menu.disable()` se aplica a los selectores de mensajes. Discord gestiona los botones de enlace y de compra. El ejemplo ejecutable reúne los seis estilos. [Ejemplo de botones](../examples/discord_buttons.tri)

### Attachments / Adjuntos

```tripol
import tripol.discord

panel = discord.container()
panel.file("report.txt")
message_id = panel.send_files("123", list(["./report.txt"]))
show message_id
```

With the Linux or Windows launcher, `send_files` streams 1–10 local files into a multipart channel message and returns its ID or an empty string on failure. `ctx.reply_files(content, paths, true)` sends a private initial response immediately and returns whether it was accepted. It accepts text, an embed, a batch or Components V2. Use distinct ASCII filenames and use the exact basename in `discord.attachment_url("photo.png")` or `panel.file("report.txt")`. Follow-up uploads and replacement of existing attachments remain pending.

Con el lanzador de Linux o Windows, `send_files` adjunta entre 1 y 10 archivos locales a un canal y devuelve el ID o una cadena vacía si falla. `ctx.reply_files(contenido, rutas, true)` envía de inmediato la respuesta inicial privada e indica si se aceptó. Admite texto, un embed, un lote o Components V2. Usa nombres ASCII distintos y el nombre exacto del archivo en `discord.attachment_url("photo.png")` o `panel.file("report.txt")`. Quedan pendientes los adjuntos en seguimientos y la sustitución de archivos.

For uploads submitted by users, call `form.file("files", "Upload", list(["image", ".pdf"]), 0, 2, false)`. Discord applies up to ten extension filters. Check the actual contents before trusting an upload.

Para archivos enviados por usuarios, llama a `form.file("files", "Adjuntar", list(["image", ".pdf"]), 0, 2, false)`. Discord aplica hasta diez filtros por extensión. Comprueba el contenido del archivo antes de confiar en él.

## Discord Studio

```sh
tripol discord studio main.tri --metrics studio.jsonl
```

On Linux x86-64, Studio runs the bot and samples its RSS, CPU ticks, connection state, heartbeat latency, uptime, guild count at READY, queued dispatches, REST requests, errors and rate limits. The launcher and bot process are reported separately. The output file must be new. Without `--metrics`, snapshots are sent to standard error. The export contains counters and process measurements. Live command and interaction metrics, log filtering and Windows monitoring are pending.

En Linux x86-64, Studio ejecuta el bot y toma muestras de RSS, ticks de CPU, conexión, latencia de heartbeat, tiempo activo, servidores en READY, cola de eventos, peticiones REST, errores y límites. El lanzador y el bot se miden por separado. Usa un archivo de salida nuevo. Sin `--metrics`, las muestras se escriben en la salida de error. Quedan pendientes las métricas por comando e interacción, el filtrado de logs y el monitoreo en Windows.

Studio adds `events_by_type`, `interactions_by_type` and `commands_by_name` to its Linux samples. They count events admitted to the Gateway queue, not callback results. Command keys include their type, such as `user/Ver perfil`. The counters contain neither interaction tokens nor component IDs. Names beyond the tracked set are counted under `other`.

Studio añade `events_by_type`, `interactions_by_type` y `commands_by_name` a sus muestras de Linux. Cuentan los eventos admitidos en la cola del Gateway. Los resultados de los callbacks se registran por separado si el programa los mide. Las claves incluyen el tipo del comando, como `user/Ver perfil`. Los contadores mantienen fuera los tokens de interacción y los IDs de componentes. Los nombres que exceden el conjunto registrado se agrupan en `other`.

## Member moderation and welcome bot / Moderación de miembros y bienvenida

```tripol
import tripol.discord

server = discord.guild("123")
member = server.member("456")
show member.read()
```

Use the numeric IDs from an authorized server. `member.kick()`, `member.ban(delete_message_seconds=0)` and `member.unban()` remove a member, ban them with optional removal of up to seven days of messages, or revoke a ban. `member.nickname(text)` sets a nickname, and an empty string clears it. `member.timeout(until)` sets an ISO 8601 deadline, and `member.timeout()` clears it. Discord enforces the 28-day maximum. `member.role(id, false)` removes a role and `member.role(id)` adds it. These methods report success as a boolean so the bot can continue after a failed request. Discord enforces bot permissions and role hierarchy. `member.dm(text)` and `discord.post_message(channel_id, text)` return the sent message ID or an empty string if delivery fails.

Usa los IDs numéricos de un servidor autorizado. `member.kick()`, `member.ban(delete_message_seconds=0)` y `member.unban()` expulsan, banean con borrado opcional de hasta siete días de mensajes o revocan el baneo. `member.nickname(texto)` cambia el apodo y una cadena vacía lo elimina. `member.timeout(hasta)` recibe una fecha ISO 8601 y `member.timeout()` retira el aislamiento. Discord aplica el máximo de 28 días. `member.role(id, false)` quita un rol y `member.role(id)` lo añade. Estos métodos devuelven un booleano para que el bot pueda continuar si falla la solicitud. Discord aplica los permisos y la jerarquía de roles del bot. `member.dm(texto)` y `discord.post_message(channel_id, texto)` devuelven el ID del mensaje o una cadena vacía si falla el envío.

Use `tripol new Welcome --template discord-welcome` to send a welcome to a channel when a human joins the configured server. The generated README covers the required environment variables, Server Members Intent and channel permissions. The template skips bots and other servers, and continues receiving events if a send fails.

Usa `tripol new Bienvenida --template discord-welcome` para enviar un saludo a un canal cuando se une una persona al servidor configurado. El README generado indica las variables de entorno, Server Members Intent y los permisos del canal. La plantilla omite bots y otros servidores y continúa recibiendo eventos si falla un envío.

Create a restricted bot with `tripol new Moderator --template discord-moderation`. Set `DISCORD_TOKEN`, `DISCORD_GUILD_ID` and `DISCORD_OPERATOR_ID`. The `/kick`, `/ban`, `/unban`, `/timeout` and `/warn` commands check the operator, guild and effective permissions returned by Discord. Verified callers receive a private acknowledgment. `/warn` appends a JSON line to `discord-warnings.jsonl` or the path in `DISCORD_WARNINGS_PATH`. Keep it in a directory writable only by the bot account.

Crea un bot restringido con `tripol new Moderador --template discord-moderation`. Configura `DISCORD_TOKEN`, `DISCORD_GUILD_ID` y `DISCORD_OPERATOR_ID`. Los comandos `/kick`, `/ban`, `/unban`, `/timeout` y `/warn` comprueban operador, servidor y permisos efectivos devueltos por Discord. Se confirma en privado a los usuarios autorizados. `/warn` guarda una línea JSON en `discord-warnings.jsonl` o en la ruta de `DISCORD_WARNINGS_PATH`. Usa un directorio donde solo pueda escribir la cuenta del bot.

## Channel moderation / Moderación de canales

```tripol
import tripol.discord

room = discord.channel_ref("123")
show room.read()
```

`room.slowmode(15)` sets a 15-second delay and `room.slowmode(0)` clears it. Use `room.pin(message_id)` to pin and `room.pin(message_id, false)` to unpin. `room.delete_message(id)` removes one message. `room.purge(ids)` requires a list of 2–100 distinct message IDs. Discord enforces bulk deletion eligibility, including the 14-day age limit. `room.react(id, "🔥")` adds the bot's reaction. Use `false` as the last argument to remove it. Unicode emoji and custom `name:id` values are percent-encoded automatically.

`room.slowmode(15)` fija una espera de 15 segundos y `room.slowmode(0)` la retira. Usa `room.pin(message_id)` para fijar un mensaje y `room.pin(message_id, false)` para desfijarlo. `room.delete_message(id)` borra un mensaje. `room.purge(ids)` requiere entre 2 y 100 IDs distintos. Discord aplica los requisitos del borrado masivo, incluido el límite de 14 días de antigüedad. `room.react(id, "🔥")` añade la reacción del bot. Usa `false` como último argumento para retirarla. Los emoji Unicode y los valores personalizados `nombre:id` se codifican automáticamente.

Configure the token of an authorized bot. Discord checks the required permissions. These methods return a boolean on mutations and keep the native program running if the request fails.

Configura el token de un bot autorizado. Discord comprueba los permisos requeridos. Los métodos que modifican el canal o un mensaje devuelven un booleano y permiten que el programa siga ejecutándose si falla la solicitud.

### Channels, categories and audit / Canales, categorías y auditoría

Use `server.create_channel(name, kind, parent_id, topic)` with `"text"`, `"voice"`, `"category"` or `"announcement"`. The result is the new ID or an empty string on failure. `server.channels()` returns the REST response as JSON. Read the audit log with `server.audit(limit, before, action)`. On a channel, use `rename`, `topic`, `move` and `delete`. An empty parent in `move()` detaches the channel from its category. `edit_message` and `edit_components` update messages owned by the bot.

Usa `server.create_channel(nombre, tipo, parent_id, tema)` con `"text"`, `"voice"`, `"category"` o `"announcement"`. Devuelve el ID nuevo o una cadena vacía si falla. `server.channels()` devuelve la respuesta REST como JSON. Consulta auditoría con `server.audit(límite, antes, acción)`. En un canal están disponibles `rename`, `topic`, `move` y `delete`. Un padre vacío en `move()` saca el canal de su categoría. `edit_message` y `edit_components` actualizan mensajes del propio bot.

### Guild roles / Roles de servidor

Use `server.create_role("Reviewer", "0", "#FFFFFF")` to create a role with no permissions of its own. The method returns its ID. `server.roles()` lists the roles. Use `role = server.role_ref(id)` with `role.read()`, `role.edit(name, permissions, color)` and `role.delete()`. Empty edit arguments leave those properties as they are. `role.permissions()` reads the combined guild permissions of the role and @everyone as a decimal string. Effective permissions for a member in a channel also depend on other roles and overrides.

Usa `server.create_role("Revisor", "0", "#FFFFFF")` para crear un rol sin permisos propios. El método devuelve su ID. `server.roles()` lista los roles. Usa `role = server.role_ref(id)` con `role.read()`, `role.edit(nombre, permisos, color)` y `role.delete()`. Los argumentos vacíos de edición conservan esas propiedades. `role.permissions()` devuelve como cadena decimal los permisos combinados del rol y @everyone en el servidor. Los permisos efectivos de un miembro en un canal también dependen de los demás roles y las excepciones.

## API

| Method / Método | Behavior / Comportamiento |
| --- | --- |
| `discord.bot()` | Create a bot configuration / Crea una configuración de bot |
| `bot.prefix(value)` | Set a prefix of up to 32 UTF-8 bytes / Define un prefijo de hasta 32 bytes UTF-8 |
| `bot.status(value)` | Set `online`, `idle`, `dnd` or `invisible` / Define el estado indicado |
| `bot.activity(value)` | Set the activity text, up to 128 UTF-8 bytes / Define una actividad de hasta 128 bytes UTF-8 |
| `bot.command(name, response)` | Set one of up to 16 exact text commands / Configura uno de hasta 16 comandos de texto exactos |
| `bot.preview(content)` | Return the exact reply or an empty string / Devuelve la respuesta exacta o texto vacío |
| `bot.start()` | Open a blocking Gateway session / Abre una sesión Gateway bloqueante |
| `discord.embed()` | Create an empty embed / Crea un embed vacío |
| `embed.title(value)` | Set the title / Define el título |
| `embed.description(value)` | Set the description / Define la descripción |
| `embed.footer(value)` | Set the footer text / Define el pie |
| `embed.url(value)`, `embed.image(value)`, `embed.thumbnail(value)` | Set the title link, image or thumbnail / Define el enlace, la imagen o la miniatura |
| `embed.color(value)` | Set an RGB color as `#RRGGBB` / Define un color RGB como `#RRGGBB` |
| `embed.field(label, value, inline=false)` | Append one of up to 25 fields / Añade uno de hasta 25 campos |
| `embed.payload()` | Build JSON including disabled mentions / Genera el JSON con las menciones desactivadas |
| `embed.send(channel_id)` | Send the embed over Discord REST from Windows or Linux / Envía el embed por Discord REST desde Windows o Linux |

Text commands accept names of 1–96 bytes and replies of 1–512 bytes, both UTF-8. Use `embed.author(name, url="", icon_url="")` and `embed.timestamp(rfc3339)` for authors and timestamps. `discord.embeds()` groups up to 10 embeds with 6,000 characters of combined text. Individual limits are 256 for title, author and field name, 4,096 for description, 2,048 for footer, and 1,024 for field value. The optional `intents` parameter on legacy `discord.run()` accepts `33281` (default for guild prefix commands) or `1` (GUILDS only).

Los comandos aceptan nombres de 1–96 bytes y respuestas de 1–512 bytes, ambos en UTF-8. Usa `embed.author(nombre, url="", icon_url="")` y `embed.timestamp(rfc3339)` para autor y fecha. `discord.embeds()` agrupa hasta 10 embeds con 6.000 caracteres de texto combinado. Los límites son 256 para título, autor y nombre de campo, 4.096 para descripción, 2.048 para pie y 1.024 para valor de campo. El parámetro opcional `intents` de `discord.run()` acepta `33281` (predeterminado para comandos de texto) o `1` (solo GUILDS).

## Discord R5 — Windows WinHTTP backend

`discord.run()` now uses a persistent TLS WebSocket to `gateway.discord.gg/?v=10&encoding=json`, not REST polling. The native WinHTTP upgrade, send and receive calls are compiled directly into the executable. A native receiver thread reads one complete UTF-8 message (including fragments) into bounded private storage. The main thread waits locally, wakes on message arrival and schedules Gateway heartbeats; no 2.5-second network polling. Sending messages still uses Discord HTTPS REST POST. No Python, Node.js or external Discord SDK is required by the generated executable.

### Create a legacy bot

Create a bot at https://discord.com/developers/applications, enable Message Content Intent for prefix commands, install it on a small private test server and give it View Channel and Send Messages permissions. Read Message History is needed for the explicit REST fallback. A channel ID is optional: only select one if you want to restrict replies or send a greeting before any command. Use a bot token, not a user token.

```tripol
import tripol.discord

discord.login_env()
discord.activity("Programando en TRIPOL")
discord.reply("!hola", "Hola compa!")
discord.reply("!ping", "Pong!")
discord.run()
```

`setup` simply combines `login` and `channel`. These older methods continue to work. The optional `welcome` sends a greeting once on READY; `say` sends immediately by REST. `status("online")` is optional (default online); `idle`, `dnd`, `invisible` also supported in the initial Identify payload. `activity` sets a playing activity, up to 128 UTF-8 bytes. Up to 16 exact commands across accessible guild channels (or one selected channel); duplicate registration replaces the response. Bots and webhooks are ignored. Prefix commands match decoded text exactly, including UTF-8 characters represented with JSON escapes.

For sharing code or binaries, do not embed a token. Instead use:

```powershell
$secure = Read-Host 'Bot token' -AsSecureString
$env:DISCORD_TOKEN = [System.Net.NetworkCredential]::new('', $secure).Password
tripol new MiBot --template discord
cd MiBot
notepad main.tri
tripol run
```

The generated template does not need a channel ID. `login_env()` reads `DISCORD_TOKEN`; optional `channel(...)` restricts replies. Never publish or share the token; a literal is extractable from both source and compiled binary. Reset a leaked token in the developer portal. Remove the environment variable after stopping: `Remove-Item Env:DISCORD_TOKEN`.

### Protocol and limitations

Initial Hello (10), Identify (2), Dispatch (0), sequence tracking, periodic Heartbeat (1) with null before the first sequence, Heartbeat ACK (11), server heartbeat requests, READY and MESSAGE_CREATE are implemented. `connected()` reports local READY state; `ping()` reports last heartbeat round trip in milliseconds or -1 before ACK, not message latency. Both are primarily diagnostics while running; the simple `run` API blocks. `preview` and `gateway_reply` support offline matching tests. `identify_payload` is a protocol helper containing the secret; do not print or log it.

The standalone Windows PE uses WinHTTP and the system certificate store. It accepts uncompressed text frames up to 65,535 bytes and dispatches callbacks in order. Use the TRIPOL launcher on Windows for Resume, transport compression, HTTPS reuse, rate-limit handling and multipart uploads.

Explicit fallback: `discord.run_rest()` restores 's 2.5-second REST polling, which may miss messages. Legacy `listen`, `send`, `latest`, `matches`, `message_id`, `gateway` and token/URL helpers remain available. See `tripol docs discord` for the complete module, including the protocol helpers.

Official protocol: https://discord.com/developers/docs/events/gateway ; WinHTTP WebSocket API: https://learn.microsoft.com/windows/win32/api/winhttp/nf-winhttp-winhttpwebsocketcompleteupgrade ; rate limits: https://discord.com/developers/docs/topics/rate-limits .

###  routing

`configured()` now means a token is configured, rather than a token and channel. `has_channel()` checks whether a channel filter exists. `all_channels()` clears the filter. `send_to(channel, message)` uses the configured bot token; `say()` and a nonempty `welcome()` require a selected channel. `run_rest()` still requires a channel. `event_channel(event)` validates the numeric channel ID and optional filter; `gateway_reply(event)` ignores bot/webhook authors as before. Guild message intents are unchanged; DMs are not enabled. Tests verify routing on Linux in all four profiles, but live Windows Gateway is not validated here.

## Cooldowns and command permissions / Cooldowns y permisos de comandos

Register the slash command before configuring it. `bot.cooldown("work", 60)` reserves one execution per user every 60 seconds. Choose `"channel"`, `"guild"` or `"global"` for a shared cooldown within the command’s registration scope. An optional message is followed by the remaining seconds. Use zero seconds to disable the rule. A command that needs a channel, server or user ID is denied when that context is absent.

Registra el comando slash antes de configurarlo. `bot.cooldown("work", 60)` reserva una ejecución por usuario cada 60 segundos. Elige `"channel"`, `"guild"` o `"global"` para compartir el cooldown dentro del ámbito de registro del comando. Un mensaje opcional precede a los segundos restantes. Usa cero segundos para desactivar la regla. Si falta el ID requerido por el ámbito, el comando se rechaza.

```tripol
import tripol.discord

bot=discord.bot()
bot.slash("work","Earn points",func(ctx) {ctx.reply("Done",true)})
show bot.cooldown("work",60,"user","Try again in")
```

`ctx.cooldown_remaining()` returns rounded-up seconds, or `-1` when unavailable. Use `ctx.reset_cooldown()` for the current bucket. For administrative tools, use `discord.cooldown_bucket("work","user",user_id,guild_id)` with `.remaining()` and `.reset()`. A reservation is made before the handler and remains after an error unless the handler resets it. `bot.persist_cooldowns("cooldowns.json")` keeps active cooldowns across restarts. Use a separate file per app in a directory writable by its account. In persistent mode each successful reservation or reset saves a snapshot. A file lock prevents two launchers from writing the same file. In-memory entries expire automatically.

`ctx.cooldown_remaining()` devuelve los segundos redondeados hacia arriba o `-1` cuando la consulta no está disponible. Usa `ctx.reset_cooldown()` para restablecer el registro actual. Para herramientas administrativas, usa `discord.cooldown_bucket("work","user",user_id,guild_id)` con `.remaining()` y `.reset()`. La reserva se hace antes del callback y se mantiene si ocurre un error. El callback puede restablecerla. `bot.persist_cooldowns("cooldowns.json")` conserva los cooldowns activos al reiniciar. Usa un archivo distinto por aplicación en un directorio donde pueda escribir su cuenta. Cuando la persistencia está activa, cada reserva o restablecimiento guarda una instantánea. Un candado impide la escritura por dos lanzadores. Los registros en memoria caducan automáticamente.

`bot.permission("ban","BAN_MEMBERS")` sets the registration default and checks the effective permissions Discord sends for the invoking member and bot in the current channel. For kick, ban and timeout, a single top-level user option is inferred as the member to protect. Specify the option as the third argument when the target cannot be inferred. Pass the registration guild ID as the fourth argument to `permission` and the fifth to `cooldown`. Run protected moderation and cooldowns through `tripol run` or `tripol discord-run`.

`bot.permission("ban","BAN_MEMBERS")` configura el permiso predeterminado y comprueba los permisos efectivos del miembro y del bot que Discord comunica para el canal. Para expulsar, banear y aislar se infiere el objetivo cuando hay una sola opción de usuario en el nivel superior. Indica la opción como tercer argumento si el objetivo no se puede deducir. El ID de servidor de registro es el cuarto argumento de `permission` y el quinto de `cooldown`. Ejecuta la moderación protegida y los cooldowns con `tripol run` o `tripol discord-run`.

The hierarchy check protects the owner, the operator and the bot itself. It verifies the highest roles for the member, target and bot, and denies timeout of an administrator. `ctx.can()`, `ctx.bot_can()` and `ctx.can_moderate()` are available for explicit checks. Lower-level REST methods use the bot’s authorization on Discord. Use a protected callback when accepting administrative requests from users.

La comprobación de jerarquía protege al propietario, al operador y al propio bot. Verifica los roles superiores del miembro, el objetivo y el bot, y rechaza el aislamiento de un administrador. `ctx.can()`, `ctx.bot_can()` y `ctx.can_moderate()` permiten comprobaciones explícitas. Los métodos REST de bajo nivel usan la autorización del bot en Discord. Usa un callback protegido para aceptar solicitudes administrativas de usuarios.

Use `bot.restrict("ban","role",role_id)` to restrict a command to a role. Use `"user"`, `"channel"` or `"guild"` for those scopes. IDs within a scope are alternatives. A command that configures several scopes must satisfy each of them. `ctx.has_role(role_id)` supports an explicit role check. The launcher evaluates restrictions before reserving a cooldown or starting a hierarchy check.

Usa `bot.restrict("ban","role",role_id)` para restringir un comando a un rol. Usa `"user"`, `"channel"` o `"guild"` para esos ámbitos. Los IDs de un mismo ámbito son alternativas. Un comando con varios ámbitos configurados debe satisfacer cada uno. `ctx.has_role(role_id)` permite comprobar un rol expresamente. El lanzador evalúa las restricciones antes de reservar el cooldown o verificar la jerarquía.

## Channel and resource management / Gestión de canales y recursos

`channel.lock()` saves the @everyone overwrite and denies Send Messages for that role. Explicit user and role overrides continue to apply. `channel.unlock()` restores exactly the saved overwrite in the same launcher, or removes the temporary overwrite if the channel did not have one. If the overwrite has changed externally, the operation returns false and preserves the external edit. Use `overwrite(id, allow, deny, "user")` or `overwrite(id, allow, deny, "role")` for explicit changes, and `clear_overwrite(id)` to remove one. `guild.private_channel(name, user_id)` creates a text channel that grants that member access and denies viewing to @everyone. `guild.move_channel(id, position)` updates the channel order.

`channel.lock()` guarda el permiso de @everyone y le deniega Enviar mensajes. Los permisos explícitos de otros roles y usuarios siguen aplicándose. `channel.unlock()` restaura la configuración guardada dentro del mismo lanzador o quita el permiso temporal si antes no existía. Si el permiso cambió externamente, devuelve false y conserva el cambio. Usa `overwrite(id, allow, deny, "user")` o `overwrite(id, allow, deny, "role")` para cambios explícitos, y `clear_overwrite(id)` para eliminar uno. `guild.private_channel(name, user_id)` crea un canal de texto que permite el acceso a ese miembro y deniega la vista a @everyone. `guild.move_channel(id, position)` actualiza el orden.

`channel.create_webhook(name)` returns a typed webhook. Use `.read()`, `.edit(name)` and `.delete()` to administer it. The returned read information omits credentials. `.send()` accepts text, embeds or Components V2. `.send_files()` streams local attachments through the launcher. Discord controls which components each webhook can use. `channel.invite(max_age, max_uses)` returns the code; list invitations with `.invites()`, inspect one with `discord.invite_info(code)` and remove it with `discord.revoke_invite(code)`.

`channel.create_webhook(name)` devuelve un webhook tipado. Usa `.read()`, `.edit(name)` y `.delete()` para administrarlo. La información devuelta al consultar omite las credenciales. `.send()` recibe texto, embeds o Components V2. `.send_files()` transmite adjuntos locales mediante el lanzador. Discord controla qué componentes puede usar cada webhook. `channel.invite(max_age, max_uses)` devuelve el código. Enumera invitaciones con `.invites()`, consulta una con `discord.invite_info(code)` y elimínala con `discord.revoke_invite(code)`.

Create a thread with `channel.thread(name)` or `channel.thread_from(message_id, name)`. Use `thread.thread_member(id)`, `thread.archive()` and `thread.lock_thread()`. For forums, use `guild.create_channel(name, "forum")`, `forum.post(title, text, tags)` and `post.apply_tags(tags)`. Use `discord.forum_tags()` to build the full set supplied to `forum.set_forum_tags(tags)`, including the IDs of existing labels that should stay. The [live validation guide](discord-validation.md) lists the required permissions and expected results.

Crea un hilo con `channel.thread(name)` o `channel.thread_from(message_id, name)`. Usa `thread.thread_member(id)`, `thread.archive()` y `thread.lock_thread()`. Para foros, usa `guild.create_channel(name, "forum")`, `forum.post(title, text, tags)` y `post.apply_tags(tags)`. Usa `discord.forum_tags()` para construir el conjunto completo que recibe `forum.set_forum_tags(tags)), incluidos los IDs de las etiquetas que quieras conservar. La [guía de validación conectada](discord-validation.md) recoge los permisos y resultados esperados.


---

# Complete standard library reference / Biblioteca estándar completa

TRIPOL v0.31 release candidate / Candidato de lanzamiento TRIPOL v0.31.

## tripol.arrays — 50 functions, 0 methods

### arrays.make

```tripol
func arrays.make(n:int, value:int) -> ints
```

EN · Create an array filled with a single value.
ES · Crea un arreglo lleno del mismo valor.

```tripol
import tripol.arrays

show arrays.make(3, 7)
```

```output
[7, 7, 7]
```

### arrays.total

```tripol
func arrays.total(a:ints) -> int
```

EN · Sum every integer in an array.
ES · Suma todos los enteros de un arreglo.

```tripol
import tripol.arrays

a = [1, 2, 3]
show arrays.total(a)
```

```output
6
```

### arrays.count

```tripol
func arrays.count(a:ints, value:int) -> int
```

EN · Count occurrences of a value.
ES · Cuenta las apariciones de un valor.

```tripol
import tripol.arrays

a = [2, 5, 2]
show arrays.count(a, 2)
```

```output
2
```

### arrays.contains

```tripol
func arrays.contains(a:ints, value:int) -> bool
```

EN · Check whether a value appears in an array.
ES · Comprueba si un valor aparece en un arreglo.

```tripol
import tripol.arrays

a = [1, 2, 3]
show arrays.contains(a, 2)
```

```output
true
```

### arrays.reversed

```tripol
func arrays.reversed(a:ints) -> ints
```

EN · Return a new array in reverse order.
ES · Devuelve un arreglo nuevo en orden inverso.

```tripol
import tripol.arrays

a = [1, 2, 3]
show arrays.reversed(a)
```

```output
[3, 2, 1]
```

### arrays.copy

```tripol
func arrays.copy(a:ints) -> ints
```

EN · Create an independent copy of an array.
ES · Crea una copia independiente de un arreglo.

```tripol
import tripol.arrays

a = [1, 2]
b = arrays.copy(a)
b[0] = 9
show a, b
```

```output
[1, 2] [9, 2]
```

### arrays.length

```tripol
func arrays.length(a:ints) -> int
```

EN · Count elements in an array.
ES · Cuenta los elementos de un arreglo.

```tripol
import tripol.arrays

a = [10, 20, 30]
show arrays.length(a)
```

```output
3
```

### arrays.copy_into

```tripol
func arrays.copy_into(destination:ints, source:ints) -> bool
```

EN · Copy values into an existing dynamic array of equal length.
ES · Copia valores a un arreglo dinámico existente de igual longitud.

```tripol
import tripol.arrays

source = [4, 7]
destination = ints(2)
show arrays.copy_into(destination, source)
show destination
```

```output
true
[4, 7]
```

### arrays.zeros

```tripol
func arrays.zeros(n:int) ->ints
```

EN · Zero-filled array
ES · Array de ceros

```tripol
import tripol.arrays

show arrays.zeros(3)
```

```output
[0, 0, 0]
```

### arrays.ones

```tripol
func arrays.ones(n:int) ->ints
```

EN · One-filled array
ES · Array de unos

```tripol
import tripol.arrays

show arrays.ones(3)
```

```output
[1, 1, 1]
```

### arrays.range

```tripol
func arrays.range(start:int,end:int,step=1) ->ints
func arrays.range(end:int) ->ints
```

EN · Half-open integer sequence, positive or negative step
ES · Secuencia entera semiabierta, paso positivo o negativo

```tripol
import tripol.arrays

show arrays.range(5),arrays.range(5,-1,-2)
```

```output
[0, 1, 2, 3, 4] [5, 3, 1]
```

### arrays.repeat

```tripol
func arrays.repeat(a:ints,times:int) ->ints
func arrays.repeat(value:int,times:int) ->ints
```

EN · Repeat an array or scalar
ES · Repite un array o un entero

```tripol
import tripol.arrays

a=[1,2]
show arrays.repeat(a,2),arrays.repeat(7,3)
```

```output
[1, 2, 1, 2] [7, 7, 7]
```

### arrays.concat

```tripol
func arrays.concat(a:ints,b:ints) ->ints
```

EN · Join arrays in independent storage
ES · Une arrays en almacenamiento independiente

```tripol
import tripol.arrays

a=[1,2]
b=[3,4]
show arrays.concat(a,b)
```

```output
[1, 2, 3, 4]
```

### arrays.slice

```tripol
func arrays.slice(a:ints,start:int,end:int) ->ints
```

EN · Copy a half-open slice
ES · Copia una sección semiabierta

```tripol
import tripol.arrays

a=[1,2,3,4]
show arrays.slice(a,1,3)
```

```output
[2, 3]
```

### arrays.from_list

```tripol
func arrays.from_list(a:list) ->ints
```

EN · Copy integer list to array
ES · Copia una lista de enteros a array

```tripol
import tripol.arrays

show arrays.from_list(list([1,2,3]))
```

```output
[1, 2, 3]
```

### arrays.to_list

```tripol
func arrays.to_list(a:ints) ->list
```

EN · Copy array to growable integer list
ES · Copia un array a lista ampliable

```tripol
import tripol.arrays

a=[1,2,3]
b=arrays.to_list(a)
b.add(4)
show b
```

```output
[1, 2, 3, 4]
```

### arrays.index_of

```tripol
func arrays.index_of(a:ints,value:int) ->int
```

EN · First matching index or -1
ES · Primer índice coincidente o -1

```tripol
import tripol.arrays

a=[3,1,3]
show arrays.index_of(a,3)
```

```output
0
```

### arrays.last_index_of

```tripol
func arrays.last_index_of(a:ints,value:int) ->int
```

EN · Last matching index or -1
ES · Último índice coincidente o -1

```tripol
import tripol.arrays

a=[3,1,3]
show arrays.last_index_of(a,3)
```

```output
2
```

### arrays.find_all

```tripol
func arrays.find_all(a:ints,value:int) ->ints
```

EN · All matching indices
ES · Todos los índices coincidentes

```tripol
import tripol.arrays

a=[3,1,3]
show arrays.find_all(a,3)
```

```output
[0, 2]
```

### arrays.first

```tripol
func arrays.first(a:ints) ->int
```

EN · First element; rejects empty arrays
ES · Primer elemento; rechaza arrays vacíos

```tripol
import tripol.arrays

a=[3,1,2]
show arrays.first(a)
```

```output
3
```

### arrays.last

```tripol
func arrays.last(a:ints) ->int
```

EN · Last element; rejects empty arrays
ES · Último elemento; rechaza arrays vacíos

```tripol
import tripol.arrays

a=[3,1,2]
show arrays.last(a)
```

```output
2
```

### arrays.min

```tripol
func arrays.min(a:ints) ->int
```

EN · Minimum signed integer
ES · Menor entero con signo

```tripol
import tripol.arrays

a=[3,1,2]
show arrays.min(a)
```

```output
1
```

### arrays.max

```tripol
func arrays.max(a:ints) ->int
```

EN · Maximum signed integer
ES · Mayor entero con signo

```tripol
import tripol.arrays

a=[3,1,2]
show arrays.max(a)
```

```output
3
```

### arrays.binary_search

```tripol
func arrays.binary_search(a:ints,value:int) ->int
```

EN · First match in sorted ascending input, or -1
ES · Primera coincidencia en orden ascendente o -1

```tripol
import tripol.arrays

a=[1,2,2,3]
show arrays.binary_search(a,2)
```

```output
1
```

### arrays.fill

```tripol
func arrays.fill(a:ints,value:int) ->int
```

EN · Fill dynamic array in place; return length
ES · Rellena array dinámico; devuelve longitud

```tripol
import tripol.arrays

a=arrays.zeros(3)
show arrays.fill(a,7),a
```

```output
3 [7, 7, 7]
```

### arrays.fill_range

```tripol
func arrays.fill_range(a:ints,start:int,end:int,value:int) ->int
```

EN · Fill half-open interval in place
ES · Rellena intervalo semiabierto en el mismo array

```tripol
import tripol.arrays

a=arrays.zeros(4)
show arrays.fill_range(a,1,3,7),a
```

```output
2 [0, 7, 7, 0]
```

### arrays.reverse_in_place

```tripol
func arrays.reverse_in_place(a:ints) ->int
```

EN · Reverse dynamic array in place
ES · Invierte el array dinámico sin copiar

```tripol
import tripol.arrays

a=arrays.range(1,4)
show arrays.reverse_in_place(a),a
```

```output
3 [3, 2, 1]
```

### arrays.swap

```tripol
func arrays.swap(a:ints,i:int,j:int) ->bool
```

EN · Swap two valid indices in place
ES · Intercambia dos índices válidos

```tripol
import tripol.arrays

a=arrays.range(1,4)
show arrays.swap(a,0,2),a
```

```output
true [3, 2, 1]
```

### arrays.replace

```tripol
func arrays.replace(a:ints,old:int,value:int) ->bool
```

EN · Replace first occurrence in place
ES · Reemplaza primera coincidencia

```tripol
import tripol.arrays

a=arrays.make(3,1)
show arrays.replace(a,1,9),a
```

```output
true [9, 1, 1]
```

### arrays.replace_all

```tripol
func arrays.replace_all(a:ints,old:int,value:int) ->int
```

EN · Replace all occurrences, returning count
ES · Reemplaza todas las coincidencias y devuelve cantidad

```tripol
import tripol.arrays

a=arrays.make(3,1)
show arrays.replace_all(a,1,9),a
```

```output
3 [9, 9, 9]
```

### arrays.rotate

```tripol
func arrays.rotate(a:ints,steps:int) ->ints
```

EN · Right-rotated copy, negative steps rotate left
ES · Copia rotada a la derecha; paso negativo a la izquierda

```tripol
import tripol.arrays

a=[1,2,3]
show arrays.rotate(a,1)
```

```output
[3, 1, 2]
```

### arrays.sort

```tripol
func arrays.sort(a:ints) ->int
```

EN · Sort dynamic array in place, return length
ES · Ordena array dinámico en el mismo almacenamiento

```tripol
import tripol.arrays

a=arrays.range(3,0,-1)
show arrays.sort(a),a
```

```output
3 [1, 2, 3]
```

### arrays.sorted

```tripol
func arrays.sorted(a:ints) ->ints
```

EN · Return independent ascending copy
ES · Devuelve copia ascendente independiente

```tripol
import tripol.arrays

a=[3,1,2]
show arrays.sorted(a),a
```

```output
[1, 2, 3] [3, 1, 2]
```

### arrays.is_sorted

```tripol
func arrays.is_sorted(a:ints) ->bool
```

EN · Check ascending order
ES · Comprueba orden ascendente

```tripol
import tripol.arrays

a=[1,2,2]
show arrays.is_sorted(a)
```

```output
true
```

### arrays.unique

```tripol
func arrays.unique(a:ints) ->ints
```

EN · Keep first occurrence of each value
ES · Conserva primera aparición de cada valor

```tripol
import tripol.arrays

a=[3,1,3,2,1]
show arrays.unique(a)
```

```output
[3, 1, 2]
```

### arrays.equal

```tripol
func arrays.equal(a:ints,b:ints) ->bool
```

EN · Exact integer-array equality
ES · Igualdad exacta de arrays enteros

```tripol
import tripol.arrays

a=[1,2]
b=[1,2]
show arrays.equal(a,b)
```

```output
true
```

### arrays.add

```tripol
func arrays.add(a:ints,b:ints) ->ints
```

EN · Checked elementwise addition
ES · Suma verificada elemento a elemento

```tripol
import tripol.arrays

a=[1,2]
b=[3,4]
show arrays.add(a,b)
```

```output
[4, 6]
```

### arrays.subtract

```tripol
func arrays.subtract(a:ints,b:ints) ->ints
```

EN · Checked elementwise subtraction
ES · Resta verificada elemento a elemento

```tripol
import tripol.arrays

a=[1,2]
b=[3,4]
show arrays.subtract(a,b)
```

```output
[-2, -2]
```

### arrays.multiply

```tripol
func arrays.multiply(a:ints,b:ints) ->ints
```

EN · Checked elementwise multiplication
ES · Multiplicación verificada elemento a elemento

```tripol
import tripol.arrays

a=[1,2]
b=[3,4]
show arrays.multiply(a,b)
```

```output
[3, 8]
```

### arrays.dot

```tripol
func arrays.dot(a:ints,b:ints) ->int
```

EN · Checked dot product
ES · Producto escalar verificado

```tripol
import tripol.arrays

a=[1,2]
b=[3,4]
show arrays.dot(a,b)
```

```output
11
```

### arrays.map

```tripol
func arrays.map(a:ints,transform:func(int)->int) ->ints
```

EN · Apply integer callback to each element
ES · Transforma cada elemento con callback entero

```tripol
import tripol.arrays

a=[1,2,3]
show arrays.map(a,func(n) {return n*2})
```

```output
[2, 4, 6]
```

### arrays.filter

```tripol
func arrays.filter(a:ints,predicate:func(int)->bool) ->ints
```

EN · Keep elements matching callback
ES · Conserva elementos que cumplen callback

```tripol
import tripol.arrays

a=[1,2,3,4]
show arrays.filter(a,func(n) {return n>=3})
```

```output
[3, 4]
```

### arrays.reduce

```tripol
func arrays.reduce(a:ints,initial:int,combine:func(int,int)->int) ->int
```

EN · Left fold with explicit initial value
ES · Reducción de izquierda a derecha con valor inicial

```tripol
import tripol.arrays

a=[1,2,3]
show arrays.reduce(a,0,func(x,y) {return x+y})
```

```output
6
```

### arrays.any

```tripol
func arrays.any(a:ints,predicate:func(int)->bool) ->bool
```

EN · True if any callback result is true
ES · Verdadero si alguna coincidencia cumple

```tripol
import tripol.arrays

a=[1,2,3]
show arrays.any(a,func(n) {return n==2})
```

```output
true
```

### arrays.all

```tripol
func arrays.all(a:ints,predicate:func(int)->bool) ->bool
```

EN · True if every callback result is true
ES · Verdadero si todas las coincidencias cumplen

```tripol
import tripol.arrays

a=[1,2,3]
show arrays.all(a,func(n) {return n>0})
```

```output
true
```

### arrays.take

```tripol
func arrays.take(a:ints,count:int) ->ints
```

EN · Copy first count elements
ES · Copia primeros elementos

```tripol
import tripol.arrays

a=[1,2,3]
show arrays.take(a,2)
```

```output
[1, 2]
```

### arrays.drop

```tripol
func arrays.drop(a:ints,count:int) ->ints
```

EN · Copy remaining elements after count
ES · Copia elementos restantes tras descartar

```tripol
import tripol.arrays

a=[1,2,3]
show arrays.drop(a,1)
```

```output
[2, 3]
```

### arrays.prefix_sum

```tripol
func arrays.prefix_sum(a:ints) ->ints
```

EN · Checked inclusive prefix sums
ES · Sumas acumuladas inclusivas verificadas

```tripol
import tripol.arrays

a=[1,2,3]
show arrays.prefix_sum(a)
```

```output
[1, 3, 6]
```

### arrays.cumulative_product

```tripol
func arrays.cumulative_product(a:ints) ->ints
```

EN · Checked inclusive cumulative products
ES · Productos acumulados inclusivos verificados

```tripol
import tripol.arrays

a=[2,3,4]
show arrays.cumulative_product(a)
```

```output
[2, 6, 24]
```

### arrays.is_empty

```tripol
func arrays.is_empty(a:ints) ->bool
```

EN · Check whether array length is zero
ES · Comprueba si la longitud es cero

```tripol
import tripol.arrays

show arrays.is_empty(arrays.zeros(0))
```

```output
true
```

## tripol.atomic — 4 functions, 0 methods

### atomic.load

```tripol
func atomic.load(data:ints,index:int) ->int
```

EN · Read the signed integer at an aligned array index.
ES · Lee el entero con signo en un índice alineado del arreglo.

```tripol
import tripol.atomic

a=ints(1)
a[0]=7
show atomic.load(a,0)
```

```output
7
```

### atomic.exchange

```tripol
func atomic.exchange(data:ints,index:int,value:int) ->int
```

EN · Replace the indexed value and return its previous value.
ES · Reemplaza el valor del índice y devuelve el anterior.

```tripol
import tripol.atomic

a=ints(1)
a[0]=7
show atomic.exchange(a,0,9),a[0]
```

```output
7 9
```

### atomic.compare_exchange

```tripol
func atomic.compare_exchange(data:ints,index:int,expected:int,value:int) ->bool
```

EN · Replace the value only if it equals the expected value.
ES · Reemplaza el valor solo si coincide con el esperado.

```tripol
import tripol.atomic

a=ints(1)
show atomic.compare_exchange(a,0,0,9),a[0]
```

```output
true 9
```

### atomic.add

```tripol
func atomic.add(data:ints,index:int,delta:int) ->int
```

EN · Add a signed delta with overflow checking and return the new value.
ES · Suma un incremento con comprobación de desbordamiento y devuelve el valor nuevo.

```tripol
import tripol.atomic

a=ints(1)
show atomic.add(a,0,4)
```

```output
4
```

## tripol.audio — 6 functions, 0 methods

### audio.wav_mono

```tripol
func audio.wav_mono(samples:ints,rate=22050) ->ints
```

EN · Encode signed 16-bit mono samples as a PCM WAV byte array at the specified sample rate.
ES · Codifica muestras mono de 16 bits con signo en un arreglo PCM WAV a la frecuencia indicada.

```tripol
import tripol.audio

a=ints(1)
show len(audio.wav_mono(a))
```

```output
46
```

### audio.square_wave

```tripol
func audio.square_wave(hz:int,milliseconds:int,rate=22050,amplitude=5000) ->ints
```

EN · Generate samples for a square wave using frequency, duration, sample rate and amplitude.
ES · Genera muestras de onda cuadrada con frecuencia, duración, frecuencia de muestreo y amplitud.

```tripol
import tripol.audio

show len(audio.square_wave(440,10,8000))
```

```output
80
```

### audio.save_wav

```tripol
func audio.save_wav(path:string,samples:ints,rate=22050) ->int
```

EN · Write PCM samples to the given WAV path and return the byte count.
ES · Escribe muestras PCM en la ruta WAV y devuelve el número de bytes.

```tripol
import tripol.audio

a=ints(1)
show audio.save_wav("tone.wav",a)
```

```output
46
```

### audio.playback_supported

```tripol
func audio.playback_supported() ->bool
```

EN · Check whether the current target provides native WAV playback.
ES · Comprueba si el destino actual ofrece reproducción WAV nativa.

```tripol
import tripol.audio

show audio.playback_supported()
```

```output
false
```

### audio.play_file

```tripol
func audio.play_file(path:string) ->bool
```

EN · Play a WAV file from its path on a supported Windows host.
ES · Reproduce un archivo WAV por su ruta en Windows compatible.

```tripol
import tripol.audio

a=ints(1)
audio.save_wav("tone.wav",a)
show audio.play_file("tone.wav")
```

### audio.beep

```tripol
func audio.beep(hz:int,milliseconds:int) ->bool
```

EN · Play a brief system tone with the specified frequency and duration.
ES · Reproduce un tono breve con la frecuencia y duración indicadas.

```tripol
import tripol.audio

show audio.beep(440,100)
```

## tripol.binary — 8 functions, 0 methods

### binary.is_byte

```tripol
func binary.is_byte(value:int) ->bool
```

EN · Check if an integer fits in one byte.
ES · Comprueba si un entero cabe en un byte.

```tripol
import tripol.binary

show binary.is_byte(255)
show binary.is_byte(256)
```

```output
true
false
```

### binary.valid

```tripol
func binary.valid(data:ints) ->bool
```

EN · Check whether all elements are bytes from 0 to 255.
ES · Comprueba si todos los elementos son bytes de 0 a 255.

```tripol
import tripol.binary

a = [0, 128, 255]
show binary.valid(a)
```

```output
true
```

### binary.read_u16_le

```tripol
func binary.read_u16_le(data:ints,offset:int) ->int
```

EN · Read a 16-bit unsigned number in little-endian order.
ES · Lee un entero sin signo de 16 bits en orden little-endian.

```tripol
import tripol.binary

a = [1, 2]
show binary.read_u16_le(a, 0)
```

```output
513
```

### binary.read_u32_le

```tripol
func binary.read_u32_le(data:ints,offset:int) ->int
```

EN · Read four bytes as a little-endian unsigned integer.
ES · Lee cuatro bytes como entero sin signo en orden little-endian.

```tripol
import tripol.binary

a = [1, 2, 0, 0]
show binary.read_u32_le(a, 0)
```

```output
513
```

### binary.u16_le

```tripol
func binary.u16_le(value:int) ->ints
```

EN · Encode an unsigned 16-bit value with the least significant byte first.
ES · Codifica un entero sin signo de 16 bits con el byte menos significativo primero.

```tripol
import tripol.binary

show binary.u16_le(513)
```

```output
[1, 2]
```

### binary.u32_le

```tripol
func binary.u32_le(value:int) ->ints
```

EN · Encode an unsigned 32-bit value into four little-endian bytes.
ES · Codifica un entero sin signo de 32 bits en cuatro bytes little-endian.

```tripol
import tripol.binary

show binary.u32_le(65536)
```

```output
[0, 0, 1, 0]
```

### binary.read_u16_be

```tripol
func binary.read_u16_be(data:ints,offset:int) ->int
```

EN · Read two bytes with the most significant byte first.
ES · Lee dos bytes con el byte más significativo primero.

```tripol
import tripol.binary

a = [2, 1]
show binary.read_u16_be(a, 0)
```

```output
513
```

### binary.u16_be

```tripol
func binary.u16_be(value:int) ->ints
```

EN · Encode an unsigned 16-bit value in big-endian order.
ES · Codifica un entero sin signo de 16 bits en orden big-endian.

```tripol
import tripol.binary

show binary.u16_be(513)
```

```output
[2, 1]
```

## tripol.bits — 6 functions, 0 methods

### bits.mask

```tripol
func bits.mask(index:int) ->int
```

EN · Create a number with only one bit set.
ES · Crea un número con un único bit activado.

```tripol
import tripol.bits

show bits.mask(3)
```

```output
8
```

### bits.test

```tripol
func bits.test(n:int,index:int) ->bool
```

EN · Check whether a bit is set.
ES · Comprueba si un bit está activado.

```tripol
import tripol.bits

show bits.test(8, 3)
```

```output
true
```

### bits.set

```tripol
func bits.set(n:int,index:int) ->int
```

EN · Turn on a bit without changing other bits.
ES · Activa un bit sin modificar los demás.

```tripol
import tripol.bits

show bits.set(1, 2)
```

```output
5
```

### bits.clear

```tripol
func bits.clear(n:int,index:int) ->int
```

EN · Turn off a bit.
ES · Desactiva un bit.

```tripol
import tripol.bits

show bits.clear(7, 1)
```

```output
5
```

### bits.toggle

```tripol
func bits.toggle(n:int,index:int) ->int
```

EN · Reverse the state of a bit.
ES · Invierte el estado de un bit.

```tripol
import tripol.bits

show bits.toggle(5, 2)
```

```output
1
```

### bits.count

```tripol
func bits.count(n:int) ->int
```

EN · Count the number of set bits.
ES · Cuenta los bits activados.

```tripol
import tripol.bits

show bits.count(7)
```

```output
3
```

## tripol.bitset — 6 functions, 0 methods

### bitset.create

```tripol
func bitset.create(count:int) ->ints
```

EN · Create an empty compact set with a fixed number of bit positions.
ES · Crea un conjunto compacto vacío con una cantidad fija de posiciones.

```tripol
import tripol.bitset

b = bitset.create(100)
show bitset.count(b)
```

```output
0
```

### bitset.capacity

```tripol
func bitset.capacity(a:ints) ->int
```

EN · Return the number of addressable bit positions.
ES · Devuelve la cantidad de posiciones de bits disponibles.

```tripol
import tripol.bitset

b = bitset.create(100)
show bitset.capacity(b)
```

```output
100
```

### bitset.contains

```tripol
func bitset.contains(a:ints,index:int) ->bool
```

EN · Check whether an indexed bit is set.
ES · Comprueba si está activado un bit por su índice.

```tripol
import tripol.bitset

b = bitset.create(100)
bitset.add(b, 65)
show bitset.contains(b, 65)
```

```output
true
```

### bitset.add

```tripol
func bitset.add(a:ints,index:int) ->bool
```

EN · Set a bit and return true only if it was previously unset.
ES · Activa un bit y devuelve true solo si antes estaba desactivado.

```tripol
import tripol.bitset

b = bitset.create(100)
show bitset.add(b, 65)
show bitset.add(b, 65)
```

```output
true
false
```

### bitset.remove

```tripol
func bitset.remove(a:ints,index:int) ->bool
```

EN · Clear a bit and return whether it was previously set.
ES · Desactiva un bit y devuelve si antes estaba activado.

```tripol
import tripol.bitset

b = bitset.create(100)
bitset.add(b, 65)
show bitset.remove(b, 65)
```

```output
true
```

### bitset.count

```tripol
func bitset.count(a:ints) ->int
```

EN · Count the active bits in the set.
ES · Cuenta los bits activados en el conjunto.

```tripol
import tripol.bitset

b = bitset.create(100)
bitset.add(b, 1)
bitset.add(b, 65)
show bitset.count(b)
```

```output
2
```

## tripol.buffer — 8 functions, 0 methods

### buffer.create

```tripol
func buffer.create(initial=4) ->ints
```

EN · Create an empty growable integer buffer with an initial capacity.
ES · Crea un búfer dinámico de enteros vacío con capacidad inicial.

```tripol
import tripol.buffer

b = buffer.create(2)
show buffer.size(b)
```

```output
0
```

### buffer.capacity

```tripol
func buffer.capacity(b:ints) ->int
```

EN · Return the number of storage positions currently allocated.
ES · Devuelve cuántas posiciones de almacenamiento están reservadas.

```tripol
import tripol.buffer

b = buffer.create(4)
show buffer.capacity(b)
```

```output
4
```

### buffer.size

```tripol
func buffer.size(b:ints) ->int
```

EN · Return the number of stored values.
ES · Devuelve cuántos valores contiene el búfer.

```tripol
import tripol.buffer

b = buffer.create()
b = buffer.push(b, 10)
show buffer.size(b)
```

```output
1
```

### buffer.push

```tripol
func buffer.push(b:ints,value:int) ->ints
```

EN · Append an integer and grow storage when necessary.
ES · Añade un entero y amplía el almacenamiento si hace falta.

```tripol
import tripol.buffer

b = buffer.create(1)
b = buffer.push(b, 10)
b = buffer.push(b, 20)
show buffer.values(b)
```

```output
[10, 20]
```

### buffer.get

```tripol
func buffer.get(b:ints,index:int) ->int
```

EN · Read an element at a zero-based index.
ES · Lee un elemento por su índice, empezando en cero.

```tripol
import tripol.buffer

b = buffer.create()
b = buffer.push(b, 42)
show buffer.get(b, 0)
```

```output
42
```

### buffer.set

```tripol
func buffer.set(b:ints,index:int,value:int) ->int
```

EN · Replace an existing element and return the new value.
ES · Reemplaza un elemento existente y devuelve el nuevo valor.

```tripol
import tripol.buffer

b = buffer.create()
b = buffer.push(b, 1)
show buffer.set(b, 0, 9)
```

```output
9
```

### buffer.pop

```tripol
func buffer.pop(b:ints) ->int
```

EN · Remove and return the last stored integer.
ES · Elimina y devuelve el último entero guardado.

```tripol
import tripol.buffer

b = buffer.create()
b = buffer.push(b, 7)
show buffer.pop(b)
```

```output
7
```

### buffer.values

```tripol
func buffer.values(b:ints) ->ints
```

EN · Copy the logical contents into a new array.
ES · Copia el contenido lógico a un arreglo nuevo.

```tripol
import tripol.buffer

b = buffer.create()
b = buffer.push(b, 5)
show buffer.values(b)
```

```output
[5]
```

## tripol.checksum — 3 functions, 0 methods

### checksum.adler32

```tripol
func checksum.adler32(s:string) ->int
```

EN · Calculate the Adler-32 checksum of the UTF-8 bytes.
ES · Calcula la suma de comprobación Adler-32 de los bytes UTF-8.

```tripol
import tripol.checksum

show checksum.adler32("abc")
```

```output
38600999
```

### checksum.sum8

```tripol
func checksum.sum8(s:string) ->int
```

EN · Sum bytes modulo 256.
ES · Suma los bytes módulo 256.

```tripol
import tripol.checksum

show checksum.sum8("abc")
```

```output
38
```

### checksum.sum16

```tripol
func checksum.sum16(s:string) ->int
```

EN · Sum bytes modulo 65536.
ES · Suma los bytes módulo 65536.

```tripol
import tripol.checksum

show checksum.sum16("abc")
```

```output
294
```

## tripol.cli — 5 functions, 0 methods

### cli.option_name

```tripol
func cli.option_name(name:string) ->bool
```

EN · Validate an option name without the leading two dashes.
ES · Valida un nombre de opción sin los dos guiones iniciales.

```tripol
import tripol.cli

show cli.option_name("retries")
```

```output
true
```

### cli.find_option

```tripol
func cli.find_option(line:string,name:string) ->int
```

EN · Find the byte offset of the last named option in the input text, or return -1.
ES · Busca la posición en bytes de la última opción indicada o devuelve -1.

```tripol
import tripol.cli

show cli.find_option("build --fast","fast")
```

```output
6
```

### cli.has

```tripol
func cli.has(line:string,name:string) ->bool
```

EN · Check for a named option in whitespace-delimited input text.
ES · Comprueba si aparece la opción indicada en texto separado por espacios.

```tripol
import tripol.cli

show cli.has("--fast --count=3","fast")
```

```output
true
```

### cli.value

```tripol
func cli.value(line:string,name:string,fallback="") ->string
```

EN · Read the last value assigned to the named option, using a fallback when absent.
ES · Lee el último valor de la opción indicada o usa el valor por defecto si falta.

```tripol
import tripol.cli

show cli.value("--mode=fast","mode","slow")
```

```output
fast
```

### cli.integer

```tripol
func cli.integer(line:string,name:string,fallback=0) ->int
```

EN · Read an integer option or use the given fallback value.
ES · Lee una opción entera o usa el valor por defecto indicado.

```tripol
import tripol.cli

show cli.integer("--count=3","count",1)
```

```output
3
```

## tripol.collections — 6 functions, 0 methods

### collections.append

```tripol
func collections.append(a:ints,value:int) ->ints
```

EN · Return a new array with an extra element at the end.
ES · Devuelve un arreglo nuevo con un elemento adicional al final.

```tripol
import tripol.collections

a = [1, 2]
show collections.append(a, 3)
```

```output
[1, 2, 3]
```

### collections.concat

```tripol
func collections.concat(a:ints,b:ints) ->ints
```

EN · Join two arrays into a new one.
ES · Une dos arreglos en uno nuevo.

```tripol
import tripol.collections

a = [1, 2]
b = [3, 4]
show collections.concat(a, b)
```

```output
[1, 2, 3, 4]
```

### collections.part

```tripol
func collections.part(a:ints,start:int,end:int) ->ints
```

EN · Copy a range, including start but excluding end.
ES · Copia un intervalo, incluyendo start pero excluyendo end.

```tripol
import tripol.collections

a = [10, 20, 30, 40]
show collections.part(a, 1, 3)
```

```output
[20, 30]
```

### collections.remove_at

```tripol
func collections.remove_at(a:ints,index:int) ->ints
```

EN · Copy an array without an indexed element.
ES · Copia un arreglo sin el elemento indicado.

```tripol
import tripol.collections

a = [10, 20, 30]
show collections.remove_at(a, 1)
```

```output
[10, 30]
```

### collections.insert

```tripol
func collections.insert(a:ints,index:int,value:int) ->ints
```

EN · Make a new array with a value inserted at an index.
ES · Crea un arreglo nuevo insertando un valor en un índice.

```tripol
import tripol.collections

a = [10, 30]
show collections.insert(a, 1, 20)
```

```output
[10, 20, 30]
```

### collections.equal

```tripol
func collections.equal(a:ints,b:ints) ->bool
```

EN · Check whether two arrays contain the same ordered values.
ES · Comprueba si dos arreglos contienen los mismos valores en el mismo orden.

```tripol
import tripol.collections

a = [1, 2]
b = [1, 2]
show collections.equal(a, b)
```

```output
true
```

## tripol.colors — 8 functions, 0 methods

### colors.rgb

```tripol
func colors.rgb(r:int,g:int,b:int) ->int
```

EN · Pack red, green and blue channels into one RGB24 integer.
ES · Empaqueta los canales rojo, verde y azul en un entero RGB24.

```tripol
import tripol.colors

show colors.rgb(255, 0, 0)
```

```output
16711680
```

### colors.valid

```tripol
func colors.valid(c:int) ->bool
```

EN · Check whether a number is a valid RGB24 color.
ES · Comprueba si un número representa un color RGB24 válido.

```tripol
import tripol.colors

show colors.valid(16777215)
```

```output
true
```

### colors.red

```tripol
func colors.red(c:int) ->int
```

EN · Extract the red channel.
ES · Extrae el canal rojo.

```tripol
import tripol.colors

show colors.red(colors.rgb(10, 20, 30))
```

```output
10
```

### colors.green

```tripol
func colors.green(c:int) ->int
```

EN · Extract the green channel.
ES · Extrae el canal verde.

```tripol
import tripol.colors

show colors.green(colors.rgb(10, 20, 30))
```

```output
20
```

### colors.blue

```tripol
func colors.blue(c:int) ->int
```

EN · Extract the blue channel.
ES · Extrae el canal azul.

```tripol
import tripol.colors

show colors.blue(colors.rgb(10, 20, 30))
```

```output
30
```

### colors.invert

```tripol
func colors.invert(c:int) ->int
```

EN · Invert all three RGB channels.
ES · Invierte los tres canales RGB.

```tripol
import tripol.colors

show colors.invert(0)
```

```output
16777215
```

### colors.gray

```tripol
func colors.gray(v:int) ->int
```

EN · Create a gray color with equal RGB channels.
ES · Crea un color gris con los tres canales iguales.

```tripol
import tripol.colors

show colors.gray(1)
```

```output
65793
```

### colors.mix

```tripol
func colors.mix(a:int,b:int,percent:int) ->int
```

EN · Blend two colors using an integer percentage from 0 to 100.
ES · Mezcla dos colores usando un porcentaje entero de 0 a 100.

```tripol
import tripol.colors

show colors.mix(0, 255, 50)
```

```output
127
```

## tripol.compression — 3 functions, 0 methods

### compression.rle_encode

```tripol
func compression.rle_encode(a:ints) ->ints
```

EN · Replace runs of equal integers with value/count pairs.
ES · Reemplaza secuencias de enteros iguales por parejas valor/cantidad.

```tripol
import tripol.compression

a = [7, 7, 7, 2]
show compression.rle_encode(a)
```

```output
[7, 3, 2, 1]
```

### compression.rle_valid

```tripol
func compression.rle_valid(a:ints) ->bool
```

EN · Check whether RLE pairs can be safely decoded.
ES · Comprueba si las parejas RLE se pueden decodificar correctamente.

```tripol
import tripol.compression

a = [7, 3, 2, 1]
show compression.rle_valid(a)
```

```output
true
```

### compression.rle_decode

```tripol
func compression.rle_decode(a:ints) ->ints
```

EN · Expand RLE value/count pairs into the original array.
ES · Expande las parejas RLE valor/cantidad al arreglo original.

```tripol
import tripol.compression

a = [7, 3, 2, 1]
show compression.rle_decode(a)
```

```output
[7, 7, 7, 2]
```

## tripol.console — 3 functions, 0 methods

### console.ask

```tripol
func console.ask(prompt:string) -> string
```

EN · Display a prompt and read a line of text.
ES · Muestra una pregunta y lee una línea de texto.

```tripol
import tripol.console

name = console.ask("Name:")
show name
```

### console.ask_int

```tripol
func console.ask_int(prompt:string) -> int
```

EN · Display a prompt and read an integer.
ES · Muestra una pregunta y lee un entero.

```tripol
import tripol.console

age = console.ask_int("Age:")
show age + 1
```

### console.line

```tripol
func console.line(message:string) -> int
```

EN · Print a line and return zero.
ES · Imprime una línea y devuelve cero.

```tripol
import tripol.console

console.line("Hola TRIPOL")
```

```output
Hola TRIPOL
```

## tripol.convert — 60 functions, 0 methods

### convert.celsius_to_fahrenheit

```tripol
func convert.celsius_to_fahrenheit(c:float) -> float
```

EN · Convert Celsius to Fahrenheit.
ES · Convierte grados Celsius a Fahrenheit.

```tripol
import tripol.convert

show convert.celsius_to_fahrenheit(20.0)
```

```output
68.000000
```

### convert.fahrenheit_to_celsius

```tripol
func convert.fahrenheit_to_celsius(f:float) -> float
```

EN · Convert Fahrenheit to Celsius.
ES · Convierte grados Fahrenheit a Celsius.

```tripol
import tripol.convert

show convert.fahrenheit_to_celsius(68.0)
```

```output
20.000000
```

### convert.km_to_miles

```tripol
func convert.km_to_miles(k:float) -> float
```

EN · Convert kilometers to miles.
ES · Convierte kilómetros a millas.

```tripol
import tripol.convert

show convert.km_to_miles(1.609344)
```

```output
1.000000
```

### convert.miles_to_km

```tripol
func convert.miles_to_km(m:float) -> float
```

EN · Convert miles to kilometers.
ES · Convierte millas a kilómetros.

```tripol
import tripol.convert

show convert.miles_to_km(1.0)
```

```output
1.609344
```

### convert.kg_to_lb

```tripol
func convert.kg_to_lb(k:float) -> float
```

EN · Convert kilograms to pounds.
ES · Convierte kilogramos a libras.

```tripol
import tripol.convert

show convert.kg_to_lb(0.45359237)
```

```output
1.000000
```

### convert.lb_to_kg

```tripol
func convert.lb_to_kg(l:float) -> float
```

EN · Convert pounds to kilograms.
ES · Convierte libras a kilogramos.

```tripol
import tripol.convert

show convert.lb_to_kg(1.0)
```

```output
0.453592
```

### convert.celsius_to_kelvin

```tripol
func convert.celsius_to_kelvin(c:float) -> float
```

EN · Convert Celsius to kelvin.
ES · Convierte grados Celsius a kelvin.

```tripol
import tripol.convert

show convert.celsius_to_kelvin(0.0)
```

```output
273.150000
```

### convert.kelvin_to_celsius

```tripol
func convert.kelvin_to_celsius(k:float) -> float
```

EN · Convert kelvin to Celsius.
ES · Convierte kelvin a grados Celsius.

```tripol
import tripol.convert

show convert.kelvin_to_celsius(273.15)
```

```output
0.000000
```

### convert.try_int

```tripol
func convert.try_int(value:string) ->int?
func convert.try_int(value:int) ->int?
func convert.try_int(value:bool) ->int?
func convert.try_int(value:float) ->int?
```

EN · Optional integer conversion; null on invalid input
ES · Conversión entera opcional; null si falla

```tripol
import tripol.convert

show convert.try_int("bad").or_else(7),convert.try_int("42").unwrap()
```

```output
7 42
```

### convert.to_int

```tripol
func convert.to_int(value:string) ->int
func convert.to_int(value:float) ->int
func convert.to_int(value:int) ->int
func convert.to_int(value:bool) ->int
```

EN · Convert to checked int64, truncating decimals
ES · Convierte a int64 verificado, truncando decimales

```tripol
import tripol.convert

show convert.to_int("150"),convert.to_int(-3.9),convert.to_int(true)
```

```output
150 -3 1
```

### convert.try_float

```tripol
func convert.try_float(value:string) ->float?
func convert.try_float(value:float) ->float?
func convert.try_float(value:int) ->float?
func convert.try_float(value:bool) ->float?
```

EN · Optional finite decimal conversion
ES · Conversión decimal finita opcional

```tripol
import tripol.convert

show convert.try_float("bad").has(),convert.try_float("0.5").unwrap()
```

```output
false 0.500000
```

### convert.to_float

```tripol
func convert.to_float(value:string) ->float
func convert.to_float(value:int) ->float
func convert.to_float(value:float) ->float
func convert.to_float(value:bool) ->float
```

EN · Convert to finite binary64
ES · Convierte a decimal binary64 finito

```tripol
import tripol.convert

show convert.to_float("3.14"),convert.to_float(2)
```

```output
3.140000 2.000000
```

### convert.to_string

```tripol
func convert.to_string(value:string) ->string
func convert.to_string(value:int) ->string
func convert.to_string(value:bool) ->string
func convert.to_string(value:float) ->string
```

EN · Convert to text; decimal output is exact
ES · Convierte a texto; la expansión decimal es exacta

```tripol
import tripol.convert

show convert.to_string(2026),convert.to_string(0.5),convert.to_string(true)
```

```output
2026 0.5 true
```

### convert.try_bool

```tripol
func convert.try_bool(value:string) ->bool?
func convert.try_bool(value:bool) ->bool?
func convert.try_bool(value:int) ->bool?
func convert.try_bool(value:float) ->bool?
```

EN · Optional boolean conversion
ES · Conversión booleana opcional

```tripol
import tripol.convert

show convert.try_bool("maybe").has(),convert.try_bool("yes").unwrap()
```

```output
false true
```

### convert.to_bool

```tripol
func convert.to_bool(value:string) ->bool
func convert.to_bool(value:bool) ->bool
func convert.to_bool(value:int) ->bool
func convert.to_bool(value:float) ->bool
```

EN · Convert recognized text or finite scalar to boolean
ES · Convierte texto reconocido o escalar finito a booleano

```tripol
import tripol.convert

show convert.to_bool("YES"),convert.to_bool(0)
```

```output
true false
```

### convert.type_of

```tripol
func convert.type_of(value:int) ->string
func convert.type_of(value:float) ->string
func convert.type_of(value:bool) ->string
func convert.type_of(value:string) ->string
func convert.type_of(value:ints) ->string
func convert.type_of(value:list) ->string
func convert.type_of(value:string_list) ->string
func convert.type_of(value:float_list) ->string
func convert.type_of(value:bool_list) ->string
```

EN · Return the supported scalar or array/list type name
ES · Devuelve el nombre del tipo escalar o de colección compatible

```tripol
import tripol.convert

show convert.type_of(42),convert.type_of(0.5),convert.type_of(true)
```

```output
int float bool
```

### convert.to_base

```tripol
func convert.to_base(value:int,base:int) ->string
```

EN · Format a signed integer in base 2..36
ES · Formatea entero con signo en base 2..36

```tripol
import tripol.convert

show convert.to_base(35,36)
```

```output
Z
```

### convert.from_base

```tripol
func convert.from_base(value:string,base:int) ->int
```

EN · Parse a checked signed integer in base 2..36
ES · Lee entero verificado con signo en base 2..36

```tripol
import tripol.convert

show convert.from_base("Z",36)
```

```output
35
```

### convert.to_binary

```tripol
func convert.to_binary(value:int) ->string
```

EN · Signed binary numeral
ES · Numeral binario con signo

```tripol
import tripol.convert

show convert.to_binary(255)
```

```output
11111111
```

### convert.from_binary

```tripol
func convert.from_binary(value:string) ->int
```

EN · Read a signed binary numeral
ES · Lee un numeral binario con signo

```tripol
import tripol.convert

show convert.from_binary("11111111")
```

```output
255
```

### convert.to_hex

```tripol
func convert.to_hex(value:int) ->string
```

EN · Uppercase signed hexadecimal numeral
ES · Numeral hexadecimal con signo en mayúsculas

```tripol
import tripol.convert

show convert.to_hex(255)
```

```output
FF
```

### convert.from_hex

```tripol
func convert.from_hex(value:string) ->int
```

EN · Read case-insensitive hexadecimal
ES · Lee hexadecimal sin distinguir mayúsculas

```tripol
import tripol.convert

show convert.from_hex("ff")
```

```output
255
```

### convert.to_octal

```tripol
func convert.to_octal(value:int) ->string
```

EN · Signed octal numeral
ES · Numeral octal con signo

```tripol
import tripol.convert

show convert.to_octal(255)
```

```output
377
```

### convert.from_octal

```tripol
func convert.from_octal(value:string) ->int
```

EN · Read signed octal numeral
ES · Lee un numeral octal con signo

```tripol
import tripol.convert

show convert.from_octal("377")
```

```output
255
```

### convert.meters_to_feet

```tripol
func convert.meters_to_feet(v:float) ->float
```

EN · Meters to feet
ES · Metros a pies

```tripol
import tripol.convert

show convert.meters_to_feet(0.3048)
```

```output
1.000000
```

### convert.feet_to_meters

```tripol
func convert.feet_to_meters(v:float) ->float
```

EN · Feet to meters
ES · Pies a metros

```tripol
import tripol.convert

show convert.feet_to_meters(1.0)
```

```output
0.304800
```

### convert.cm_to_inches

```tripol
func convert.cm_to_inches(v:float) ->float
```

EN · Centimeters to inches
ES · Centímetros a pulgadas

```tripol
import tripol.convert

show convert.cm_to_inches(2.54)
```

```output
1.000000
```

### convert.inches_to_cm

```tripol
func convert.inches_to_cm(v:float) ->float
```

EN · Inches to centimeters
ES · Pulgadas a centímetros

```tripol
import tripol.convert

show convert.inches_to_cm(1.0)
```

```output
2.540000
```

### convert.meters_to_km

```tripol
func convert.meters_to_km(v:float) ->float
```

EN · Meters to kilometers
ES · Metros a kilómetros

```tripol
import tripol.convert

show convert.meters_to_km(1000.0)
```

```output
1.000000
```

### convert.km_to_meters

```tripol
func convert.km_to_meters(v:float) ->float
```

EN · Kilometers to meters
ES · Kilómetros a metros

```tripol
import tripol.convert

show convert.km_to_meters(1.0)
```

```output
1000.000000
```

### convert.grams_to_kg

```tripol
func convert.grams_to_kg(v:float) ->float
```

EN · Grams to kilograms
ES · Gramos a kilogramos

```tripol
import tripol.convert

show convert.grams_to_kg(1000.0)
```

```output
1.000000
```

### convert.kg_to_grams

```tripol
func convert.kg_to_grams(v:float) ->float
```

EN · Kilograms to grams
ES · Kilogramos a gramos

```tripol
import tripol.convert

show convert.kg_to_grams(1.0)
```

```output
1000.000000
```

### convert.liters_to_gallons

```tripol
func convert.liters_to_gallons(v:float) ->float
```

EN · Liters to US liquid gallons
ES · Litros a galones líquidos estadounidenses

```tripol
import tripol.convert

show convert.liters_to_gallons(3.785411784)
```

```output
1.000000
```

### convert.gallons_to_liters

```tripol
func convert.gallons_to_liters(v:float) ->float
```

EN · US liquid gallons to liters
ES · Galones líquidos estadounidenses a litros

```tripol
import tripol.convert

show convert.gallons_to_liters(1.0)
```

```output
3.785412
```

### convert.bytes_to_kb

```tripol
func convert.bytes_to_kb(v:float) ->float
```

EN · Bytes to decimal KB
ES · Bytes a KB decimal

```tripol
import tripol.convert

show convert.bytes_to_kb(1000.0)
```

```output
1.000000
```

### convert.kb_to_bytes

```tripol
func convert.kb_to_bytes(v:float) ->float
```

EN · Decimal KB to bytes
ES · KB decimal a bytes

```tripol
import tripol.convert

show convert.kb_to_bytes(1.0)
```

```output
1000.000000
```

### convert.bytes_to_mb

```tripol
func convert.bytes_to_mb(v:float) ->float
```

EN · Bytes to decimal MB
ES · Bytes a MB decimal

```tripol
import tripol.convert

show convert.bytes_to_mb(1000000.0)
```

```output
1.000000
```

### convert.mb_to_bytes

```tripol
func convert.mb_to_bytes(v:float) ->float
```

EN · Decimal MB to bytes
ES · MB decimal a bytes

```tripol
import tripol.convert

show convert.mb_to_bytes(1.0)
```

```output
1000000.000000
```

### convert.bytes_to_gb

```tripol
func convert.bytes_to_gb(v:float) ->float
```

EN · Bytes to decimal GB
ES · Bytes a GB decimal

```tripol
import tripol.convert

show convert.bytes_to_gb(1000000000.0)
```

```output
1.000000
```

### convert.gb_to_bytes

```tripol
func convert.gb_to_bytes(v:float) ->float
```

EN · Decimal GB to bytes
ES · GB decimal a bytes

```tripol
import tripol.convert

show convert.gb_to_bytes(1.0)
```

```output
1000000000.000000
```

### convert.bytes_to_tb

```tripol
func convert.bytes_to_tb(v:float) ->float
```

EN · Bytes to decimal TB
ES · Bytes a TB decimal

```tripol
import tripol.convert

show convert.bytes_to_tb(1000000000000.0)
```

```output
1.000000
```

### convert.tb_to_bytes

```tripol
func convert.tb_to_bytes(v:float) ->float
```

EN · Decimal TB to bytes
ES · TB decimal a bytes

```tripol
import tripol.convert

show convert.tb_to_bytes(1.0)
```

```output
1000000000000.000000
```

### convert.bytes_to_bits

```tripol
func convert.bytes_to_bits(v:float) ->float
```

EN · Bytes to bits
ES · Bytes a bits

```tripol
import tripol.convert

show convert.bytes_to_bits(1.0)
```

```output
8.000000
```

### convert.bits_to_bytes

```tripol
func convert.bits_to_bytes(v:float) ->float
```

EN · Bits to bytes
ES · Bits a bytes

```tripol
import tripol.convert

show convert.bits_to_bytes(8.0)
```

```output
1.000000
```

### convert.kmh_to_mph

```tripol
func convert.kmh_to_mph(v:float) ->float
```

EN · Kilometers/hour to miles/hour
ES · Kilómetros/hora a millas/hora

```tripol
import tripol.convert

show convert.kmh_to_mph(1.609344)
```

```output
1.000000
```

### convert.mph_to_kmh

```tripol
func convert.mph_to_kmh(v:float) ->float
```

EN · Miles/hour to kilometers/hour
ES · Millas/hora a kilómetros/hora

```tripol
import tripol.convert

show convert.mph_to_kmh(1.0)
```

```output
1.609344
```

### convert.ms_to_kmh

```tripol
func convert.ms_to_kmh(v:float) ->float
```

EN · Meters/second to kilometers/hour
ES · Metros/segundo a kilómetros/hora

```tripol
import tripol.convert

show convert.ms_to_kmh(1.0)
```

```output
3.600000
```

### convert.kmh_to_ms

```tripol
func convert.kmh_to_ms(v:float) ->float
```

EN · Kilometers/hour to meters/second
ES · Kilómetros/hora a metros/segundo

```tripol
import tripol.convert

show convert.kmh_to_ms(3.6)
```

```output
1.000000
```

### convert.hours_to_seconds

```tripol
func convert.hours_to_seconds(v:float) ->float
```

EN · Hours to seconds
ES · Horas a segundos

```tripol
import tripol.convert

show convert.hours_to_seconds(1.0)
```

```output
3600.000000
```

### convert.seconds_to_hours

```tripol
func convert.seconds_to_hours(v:float) ->float
```

EN · Seconds to hours
ES · Segundos a horas

```tripol
import tripol.convert

show convert.seconds_to_hours(3600.0)
```

```output
1.000000
```

### convert.fahrenheit_to_kelvin

```tripol
func convert.fahrenheit_to_kelvin(v:float) ->float
```

EN · Fahrenheit to Kelvin
ES · Fahrenheit a Kelvin

```tripol
import tripol.convert

show convert.fahrenheit_to_kelvin(32.0)
```

```output
273.150000
```

### convert.kelvin_to_fahrenheit

```tripol
func convert.kelvin_to_fahrenheit(v:float) ->float
```

EN · Kelvin to Fahrenheit
ES · Kelvin a Fahrenheit

```tripol
import tripol.convert

show convert.kelvin_to_fahrenheit(273.15)
```

```output
32.000000
```

### convert.length

```tripol
func convert.length(value:float,from:string,to:string) ->float
func convert.length(value:int,from:string,to:string) ->float
```

EN · Convert length using mm, cm, m, km, in, ft, yd, mi, nmi
ES · Convierte longitud entre mm, cm, m, km, in, ft, yd, mi, nmi

```tripol
import tripol.convert

show convert.length(5,"km","m")
```

```output
5000.000000
```

### convert.mass

```tripol
func convert.mass(value:float,from:string,to:string) ->float
func convert.mass(value:int,from:string,to:string) ->float
```

EN · Convert mass using mg, g, kg, t, oz, lb
ES · Convierte masa entre mg, g, kg, t, oz, lb

```tripol
import tripol.convert

show convert.mass(2,"kg","g")
```

```output
2000.000000
```

### convert.volume

```tripol
func convert.volume(value:float,from:string,to:string) ->float
func convert.volume(value:int,from:string,to:string) ->float
```

EN · Convert mL, L, m3 and US liquid measures gal, qt, pt, cup, floz
ES · Convierte mL, L, m3 y medidas líquidas estadounidenses

```tripol
import tripol.convert

show convert.volume(2,"L","mL")
```

```output
2000.000000
```

### convert.speed

```tripol
func convert.speed(value:float,from:string,to:string) ->float
func convert.speed(value:int,from:string,to:string) ->float
```

EN · Convert m/s, km/h, mph, ft/s or kn
ES · Convierte m/s, km/h, mph, ft/s o kn

```tripol
import tripol.convert

show convert.speed(36,"km/h","m/s")
```

```output
10.000000
```

### convert.storage

```tripol
func convert.storage(value:float,from:string,to:string) ->float
func convert.storage(value:int,from:string,to:string) ->float
```

EN · Convert decimal and binary storage units, bit and B
ES · Convierte unidades digitales decimales y binarias, bit y B

```tripol
import tripol.convert

show convert.storage(5,"GB","MB"),convert.storage(5,"GiB","MiB")
```

```output
5000.000000 5120.000000
```

### convert.duration

```tripol
func convert.duration(value:float,from:string,to:string) ->float
func convert.duration(value:int,from:string,to:string) ->float
```

EN · Convert ns, us, ms, s, min, h, d, wk
ES · Convierte ns, us, ms, s, min, h, d, wk

```tripol
import tripol.convert

show convert.duration(2,"h","s")
```

```output
7200.000000
```

### convert.angle

```tripol
func convert.angle(value:float,from:string,to:string) ->float
func convert.angle(value:int,from:string,to:string) ->float
```

EN · Convert rad, deg, turn and grad
ES · Convierte rad, deg, turn y grad

```tripol
import tripol.convert

show convert.angle(180,"deg","rad")
```

```output
3.141593
```

### convert.temperature

```tripol
func convert.temperature(value:float,from:string,to:string) ->float
func convert.temperature(value:int,from:string,to:string) ->float
```

EN · Convert C, F or K
ES · Convierte C, F o K

```tripol
import tripol.convert

show convert.temperature(30,"C","F")
```

```output
86.000000
```

## tripol.crypto — 3 functions, 0 methods

### crypto.sha256_bytes

```tripol
func crypto.sha256_bytes(data:ints) ->ints
```

EN · Hash byte values with SHA-256 and return the 32 digest bytes.
ES · Calcula SHA-256 sobre los bytes y devuelve los 32 bytes del resumen.

```tripol
import tripol.crypto

data=ints(1)
data[0]=97
show len(crypto.sha256_bytes(data))
```

```output
32
```

### crypto.sha256

```tripol
func crypto.sha256(data:ints) ->string
```

EN · Hash a byte array with SHA-256 and return its hexadecimal digest.
ES · Calcula SHA-256 sobre el arreglo de bytes y devuelve el resumen hexadecimal.

```tripol
import tripol.crypto

data=ints(1)
data[0]=97
show crypto.sha256(data)
```

```output
ca978112ca1bbdcafac231b39a23dc4da786eff8147c4e72b9807785afee48bb
```

### crypto.sha256_text

```tripol
func crypto.sha256_text(value:string) ->string
```

EN · Hash the UTF-8 bytes of a string and return the hexadecimal SHA-256 digest.
ES · Calcula SHA-256 sobre los bytes UTF-8 del texto y devuelve el resumen hexadecimal.

```tripol
import tripol.crypto

show crypto.sha256_text("abc")
```

```output
ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
```

## tripol.csv — 3 functions, 0 methods

### csv.escape

```tripol
func csv.escape(field:string) ->string
```

EN · Quote one CSV field and double any embedded double quote.
ES · Entrecomilla un campo CSV y duplica las comillas dobles internas.

```tripol
import tripol.csv

show csv.escape("a,b")
```

```output
"a,b"
```

### csv.fields

```tripol
func csv.fields(record:string) ->int
```

EN · Count fields in one comma-separated record, returning -1 for invalid quoting.
ES · Cuenta los campos de un registro separado por comas y devuelve -1 si las comillas son inválidas.

```tripol
import tripol.csv

show csv.fields("\"a,b\",c")
```

```output
2
```

### csv.valid

```tripol
func csv.valid(record:string) ->bool
```

EN · Validate a single CSV record, including quoted fields.
ES · Valida un registro CSV, incluidos los campos entrecomillados.

```tripol
import tripol.csv

show csv.valid("a,b,c")
```

```output
true
```

## tripol.datetime — 18 functions, 20 methods

### datetime.leap

```tripol
func datetime.leap(y:int) ->bool
```

EN · Check whether a year has 366 days.
ES · Comprueba si un año es bisiesto y tiene 366 días.

```tripol
import tripol.datetime

show datetime.leap(2024)
```

```output
true
```

### datetime.days_in_month

```tripol
func datetime.days_in_month(y:int,m:int) ->int
```

EN · Count the days in a month and year.
ES · Devuelve cuántos días tiene un mes de un año concreto.

```tripol
import tripol.datetime

show datetime.days_in_month(2024, 2)
```

```output
29
```

### datetime.valid

```tripol
func datetime.valid(y:int,m:int,d:int) ->bool
```

EN · Check whether a date exists.
ES · Comprueba si una fecha es válida.

```tripol
import tripol.datetime

show datetime.valid(2024, 2, 29)
```

```output
true
```

### datetime.day_of_year

```tripol
func datetime.day_of_year(y:int,m:int,d:int) ->int
```

EN · Find the position of a day within its year.
ES · Devuelve la posición de un día dentro de su año.

```tripol
import tripol.datetime

show datetime.day_of_year(2024, 2, 1)
```

```output
32
```

### datetime.ordinal

```tripol
func datetime.ordinal(y:int,m:int,d:int) ->int
```

EN · Return the day number counted from year 1.
ES · Devuelve el número de día contado desde el año 1.

```tripol
import tripol.datetime

show datetime.ordinal(1, 1, 1)
show datetime.ordinal(1, 1, 2)
```

```output
1
2
```

### datetime.weekday

```tripol
func datetime.weekday(y:int,m:int,d:int) ->int
```

EN · Return a weekday number, with Monday = 1.
ES · Devuelve el número del día de la semana, con lunes = 1.

```tripol
import tripol.datetime

show datetime.weekday(2024, 1, 1)
```

```output
1
```

### datetime.days_between

```tripol
func datetime.days_between(y1:int,m1:int,d1:int,y2:int,m2:int,d2:int) ->int
```

EN · Calculate the signed difference in days between dates.
ES · Calcula la diferencia con signo en días entre fechas.

```tripol
import tripol.datetime

show datetime.days_between(2024, 1, 1, 2024, 1, 3)
```

```output
2
```

### datetime.valid_time

```tripol
func datetime.valid_time(hour:int,minute:int,second:int) ->bool
```

EN · Validate time fields
ES · Valida campos horarios

```tripol
import tripol.datetime

show datetime.valid_time(23,59,59)
```

```output
true
```

### datetime.valid_offset

```tripol
func datetime.valid_offset(offset_minutes:int) ->bool
```

EN · Validate UTC offset in minutes
ES · Valida desplazamiento UTC en minutos

```tripol
import tripol.datetime

show datetime.valid_offset(-300)
```

```output
true
```

### datetime.create

```tripol
func datetime.create(year:int,month:int,day:int,hour=0,minute=0,second=0,offset_minutes=0) ->DateTime
```

EN · Create a date/time object
ES · Crea un objeto de fecha y hora

```tripol
import tripol.datetime

d=datetime.create(2024,2,29)
show d.iso()
```

```output
2024-02-29T00:00:00Z
```

### datetime.from_ordinal

```tripol
func datetime.from_ordinal(value:int) ->DateTime
```

EN · Convert a Gregorian ordinal
ES · Convierte un ordinal gregoriano

```tripol
import tripol.datetime

d=datetime.from_ordinal(1)
show d.iso()
```

```output
0001-01-01T00:00:00Z
```

### datetime.from_unix

```tripol
func datetime.from_unix(value:int,offset_minutes=0) ->DateTime
func datetime.from_unix(value:int,zone:string) ->DateTime
```

EN · Convert Unix seconds
ES · Convierte segundos Unix

```tripol
import tripol.datetime

d=datetime.from_unix(0,-300)
show d.iso()
```

```output
1969-12-31T19:00:00-05:00
```

### datetime.parse

```tripol
func datetime.parse(value:string) ->DateTime
```

EN · Parse an ISO date/time
ES · Interpreta fecha y hora ISO

```tripol
import tripol.datetime

d=datetime.parse("2024-02-29")
show d.iso()
```

```output
2024-02-29T00:00:00Z
```

### datetime.timezone_offset

```tripol
func datetime.timezone_offset(value:int,zone:string) ->int
```

EN · Get named zone offset at an instant
ES · Obtiene desplazamiento de zona en un instante

```tripol
import tripol.datetime

show datetime.timezone_offset(1704067200,"America/Bogota")
```

```output
-300
```

### datetime.now

```tripol
func datetime.now(zone="UTC") ->DateTime
func datetime.now(offset_minutes:int) ->DateTime
```

EN · Read the wall clock
ES · Lee el reloj civil

```tripol
import tripol.datetime

d=datetime.now("America/Bogota")
show d.offset_minutes
```

```output
-300
```

### datetime.today

```tripol
func datetime.today(zone="UTC") ->DateTime
func datetime.today(offset_minutes:int) ->DateTime
```

EN · Read the current calendar date at midnight
ES · Lee fecha actual a medianoche

```tripol
import tripol.datetime

d=datetime.today()
show d.hour,d.minute,d.second
```

```output
0 0 0
```

### datetime.utc

```tripol
func datetime.utc() ->DateTime
```

EN · Read the UTC wall clock
ES · Lee el reloj UTC

```tripol
import tripol.datetime

d=datetime.utc()
show d.offset_minutes
```

```output
0
```

### datetime.unix

```tripol
func datetime.unix() ->int
```

EN · Read current Unix seconds
ES · Lee segundos Unix actuales

```tripol
import tripol.datetime

show datetime.unix()>0
```

```output
true
```

### datetime.DateTime.to_unix

```tripol
func datetime.DateTime.to_unix() ->int
```

EN · Convert to Unix seconds
ES · Convierte a segundos Unix

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show datetime.parse("1970-01-01").to_unix()
```

```output
0
```

### datetime.DateTime.format

```tripol
func datetime.DateTime.format(pattern="YYYY-MM-DD HH:mm:ss") ->string
```

EN · Format date and time
ES · Formatea fecha y hora

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.format("DD/MM/YYYY")
```

```output
29/02/2024
```

### datetime.DateTime.iso

```tripol
func datetime.DateTime.iso() ->string
```

EN · Format an ISO date/time
ES · Formatea fecha y hora ISO

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.iso()
```

```output
2024-02-29T12:00:00Z
```

### datetime.DateTime.weekday

```tripol
func datetime.DateTime.weekday() ->int
```

EN · Weekday, Monday=1
ES · Día de la semana, lunes=1

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.weekday()
```

```output
4
```

### datetime.DateTime.day_of_year

```tripol
func datetime.DateTime.day_of_year() ->int
```

EN · Day of year
ES · Día del año

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.day_of_year()
```

```output
60
```

### datetime.DateTime.is_weekend

```tripol
func datetime.DateTime.is_weekend() ->bool
```

EN · Check weekend
ES · Comprueba fin de semana

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.is_weekend()
```

```output
false
```

### datetime.DateTime.is_leap_year

```tripol
func datetime.DateTime.is_leap_year() ->bool
```

EN · Check leap year
ES · Comprueba año bisiesto

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.is_leap_year()
```

```output
true
```

### datetime.DateTime.add_days

```tripol
func datetime.DateTime.add_days(days:int) ->DateTime
```

EN · Add calendar days
ES · Suma días de calendario

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.add_days(1).iso()
```

```output
2024-03-01T12:00:00Z
```

### datetime.DateTime.add_months

```tripol
func datetime.DateTime.add_months(months:int) ->DateTime
```

EN · Add calendar months
ES · Suma meses de calendario

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.add_months(1).iso()
```

```output
2024-03-29T12:00:00Z
```

### datetime.DateTime.add_years

```tripol
func datetime.DateTime.add_years(years:int) ->DateTime
```

EN · Add calendar years
ES · Suma años de calendario

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.add_years(1).iso()
```

```output
2025-02-28T12:00:00Z
```

### datetime.DateTime.add_seconds

```tripol
func datetime.DateTime.add_seconds(seconds:int) ->DateTime
```

EN · Add seconds
ES · Suma segundos

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.add_seconds(1).iso()
```

```output
2024-02-29T12:00:01Z
```

### datetime.DateTime.add_minutes

```tripol
func datetime.DateTime.add_minutes(minutes:int) ->DateTime
```

EN · Add minutes
ES · Suma minutos

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.add_minutes(1).iso()
```

```output
2024-02-29T12:01:00Z
```

### datetime.DateTime.add_hours

```tripol
func datetime.DateTime.add_hours(hours:int) ->DateTime
```

EN · Add hours
ES · Suma horas

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.add_hours(1).iso()
```

```output
2024-02-29T13:00:00Z
```

### datetime.DateTime.diff_days

```tripol
func datetime.DateTime.diff_days(other:DateTime) ->int
```

EN · Signed local calendar day difference
ES · Diferencia de días locales con signo

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.diff_days(d.add_days(2))
```

```output
2
```

### datetime.DateTime.diff_seconds

```tripol
func datetime.DateTime.diff_seconds(other:DateTime) ->int
```

EN · Signed elapsed second difference
ES · Diferencia de segundos con signo

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.diff_seconds(d.add_seconds(2))
```

```output
2
```

### datetime.DateTime.compare

```tripol
func datetime.DateTime.compare(other:DateTime) ->int
```

EN · Compare two instants
ES · Compara dos instantes

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.compare(d.add_days(1))
```

```output
-1
```

### datetime.DateTime.start_of_month

```tripol
func datetime.DateTime.start_of_month() ->DateTime
```

EN · First day of month at midnight
ES · Primer día del mes a medianoche

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.start_of_month().iso()
```

```output
2024-02-01T00:00:00Z
```

### datetime.DateTime.end_of_month

```tripol
func datetime.DateTime.end_of_month() ->DateTime
```

EN · Last day of month at 23:59:59
ES · Último día del mes a las 23:59:59

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.end_of_month().iso()
```

```output
2024-02-29T23:59:59Z
```

### datetime.DateTime.with_offset

```tripol
func datetime.DateTime.with_offset(offset_minutes:int) ->DateTime
```

EN · Convert to another fixed UTC offset
ES · Convierte a otro desplazamiento UTC fijo

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.with_offset(-300).iso()
```

```output
2024-02-29T07:00:00-05:00
```

### datetime.DateTime.in_zone

```tripol
func datetime.DateTime.in_zone(zone:string) ->DateTime
```

EN · Convert to a supported named zone
ES · Convierte a una zona horaria compatible

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.in_zone("America/New_York").iso()
```

```output
2024-02-29T07:00:00-05:00
```

## tripol.dictionary — 8 functions, 0 methods

### dictionary.create

```tripol
func dictionary.create(capacity=32) ->ints
```

EN · Create a fixed-capacity map from text keys to integers.
ES · Crea un mapa de capacidad fija con claves de texto y valores enteros.

```tripol
import tripol.dictionary

d = dictionary.create(2)
show dictionary.size(d)
```

```output
0
```

### dictionary.capacity

```tripol
func dictionary.capacity(d:ints) ->int
```

EN · Return the maximum number of entries.
ES · Devuelve la cantidad máxima de entradas.

```tripol
import tripol.dictionary

d = dictionary.create(4)
show dictionary.capacity(d)
```

```output
4
```

### dictionary.locate

```tripol
func dictionary.locate(d:ints,key:string) ->int
```

EN · Find the internal slot offset of a key, or -1.
ES · Busca el desplazamiento interno de una clave, o -1.

```tripol
import tripol.dictionary

d = dictionary.create(2)
show dictionary.locate(d, "score")
```

```output
-1
```

### dictionary.contains

```tripol
func dictionary.contains(d:ints,key:string) ->bool
```

EN · Check if a key exists.
ES · Comprueba si existe una clave.

```tripol
import tripol.dictionary

d = dictionary.create(2)
dictionary.set(d, "score", 42)
show dictionary.contains(d, "score")
```

```output
true
```

### dictionary.get

```tripol
func dictionary.get(d:ints,key:string,fallback=0) ->int
```

EN · Read an integer by key, returning a fallback if missing.
ES · Lee un entero por su clave, devolviendo un valor alternativo si falta.

```tripol
import tripol.dictionary

d = dictionary.create(2)
show dictionary.get(d, "score", -1)
```

```output
-1
```

### dictionary.size

```tripol
func dictionary.size(d:ints) ->int
```

EN · Count occupied entries.
ES · Cuenta las entradas ocupadas.

```tripol
import tripol.dictionary

d = dictionary.create(2)
dictionary.set(d, "score", 42)
show dictionary.size(d)
```

```output
1
```

### dictionary.set

```tripol
func dictionary.set(d:ints,key:string,value:int) ->bool
```

EN · Insert or update an integer; return false if full and the key is new.
ES · Inserta o actualiza un entero; devuelve false si está lleno y la clave es nueva.

```tripol
import tripol.dictionary

d = dictionary.create(2)
show dictionary.set(d, "score", 42)
show dictionary.get(d, "score")
```

```output
true
42
```

### dictionary.remove

```tripol
func dictionary.remove(d:ints,key:string) ->bool
```

EN · Remove an existing key; return false if absent.
ES · Elimina una clave existente; devuelve false si no existe.

```tripol
import tripol.dictionary

d = dictionary.create(2)
dictionary.set(d, "score", 42)
show dictionary.remove(d, "score")
show dictionary.size(d)
```

```output
true
0
```

## tripol.discord — 99 functions, 206 methods

### discord.gateway

```tripol
func discord.gateway() ->string
```

EN · Discover the public Discord Gateway address without a bot token.
ES · Consulta la dirección pública del Gateway de Discord sin utilizar un token.

```tripol
import tripol.discord

show discord.gateway()
```

### discord.api_host

```tripol
func discord.api_host() ->string
```

EN · Get the hostname used by the Discord API.
ES · Obtiene el nombre del servidor de la API de Discord.

```tripol
import tripol.discord

show discord.api_host()
```

```output
discord.com
```

### discord.token

```tripol
func discord.token() ->string
```

EN · Read DISCORD_TOKEN from the local environment.
ES · Lee DISCORD_TOKEN desde el entorno local.

```tripol
import tripol.discord

secret = discord.token()
show len(secret) > 0
```

```output
true
```

### discord.channel_path

```tripol
func discord.channel_path(channel:string) ->string
```

EN · Build the API path used to access messages in a channel.
ES · Construye la ruta de la API que permite acceder a los mensajes de un canal.

```tripol
import tripol.discord

show discord.channel_path("123")
```

```output
/api/v10/channels/123/messages
```

### discord.send

```tripol
func discord.send(channel:string,message:string) ->bool
```

EN · Send a message using the token stored in the local environment.
ES · Envía un mensaje usando el token configurado en el entorno local.

```tripol
import tripol.discord

show discord.send("YOUR_CHANNEL_ID", "Hola!")
```

### discord.latest

```tripol
func discord.latest(channel:string) ->string
```

EN · Fetch the newest message in a channel as JSON.
ES · Obtiene el mensaje más reciente de un canal como JSON.

```tripol
import tripol.discord

message = discord.latest("YOUR_CHANNEL_ID")
show len(message) > 0
```

### discord.message_id

```tripol
func discord.message_id(message:string) ->int
```

EN · Extract a numeric ID from a message JSON object.
ES · Extrae el ID numérico de un mensaje JSON.

```tripol
import tripol.discord

message = "{\"id\":\"123\"}"
show discord.message_id(message)
```

```output
123
```

### discord.matches

```tripol
func discord.matches(message:string,command:string) ->bool
```

EN · Check whether a message is an exact command from a non-bot, non-webhook author.
ES · Comprueba si un mensaje coincide exactamente con un comando y no procede de un bot ni webhook.

```tripol
import tripol.discord

message = "{\"content\":\"!caf\\u00e9\",\"author\":{\"bot\":false}}"
show discord.matches(message, "!café")
show discord.matches(message, "!adios")
```

```output
true
false
```

### discord.listen

```tripol
func discord.listen(channel:string,command:string,response:string) ->int
```

EN · Start a legacy bot loop for one command in one channel.
ES · Inicia un bot antiguo que escucha un único comando en un canal.

```tripol
import tripol.discord

discord.listen("YOUR_CHANNEL_ID", "!hola", "Hola!")
```

### discord.login

```tripol
func discord.login(secret:string) ->bool
```

EN · Configure the bot using a token supplied to the function.
ES · Configura el bot utilizando un token recibido por la función.

```tripol
import tripol.discord

secret = discord.token()
show discord.login(secret)
```

```output
true
```

### discord.login_env

```tripol
func discord.login_env() ->bool
```

EN · Load the bot token from DISCORD_TOKEN into private local configuration.
ES · Carga el token de DISCORD_TOKEN en la configuración privada local.

```tripol
import tripol.discord

show discord.login_env()
```

```output
true
```

### discord.channel

```tripol
func discord.channel(id:string) ->bool
```

EN · Select the channel filter for incoming Gateway commands and the destination for say().
ES · Selecciona el filtro de canal para comandos Gateway y el destino de say().

```tripol
import tripol.discord

show discord.channel("123")
show discord.has_channel()
```

```output
true
true
```

### discord.reply

```tripol
func discord.reply(command:string,response:string) ->bool
```

EN · Register or replace the response to an exact command.
ES · Registra o reemplaza la respuesta de un comando exacto.

```tripol
import tripol.discord

discord.reply("!hola", "Hola!")
show discord.preview("!hola")
```

```output
Hola!
```

### discord.reset

```tripol
func discord.reset() ->bool
```

EN · Clear the local bot configuration, including token, commands and channel.
ES · Borra la configuración local del bot, incluidos token, comandos y canal.

```tripol
import tripol.discord

discord.reply("!hola", "Hola!")
show discord.reset()
show discord.preview("!hola") == ""
```

```output
true
true
```

### discord.configured

```tripol
func discord.configured() ->bool
```

EN · Check whether a token has been stored in the local bot configuration.
ES · Comprueba si hay un token guardado en la configuración local.

```tripol
import tripol.discord

discord.reset()
show discord.configured()
```

```output
false
```

### discord.preview

```tripol
func discord.preview(command:string) ->string
```

EN · Look up a registered command response without sending a message.
ES · Consulta una respuesta registrada sin enviar un mensaje.

```tripol
import tripol.discord

discord.reply("!hola", "Hola!")
show discord.preview("!hola")
```

```output
Hola!
```

### discord.dispatch

```tripol
func discord.dispatch(message:string) ->string
```

EN · Find the registered response to a raw message JSON without making a network request.
ES · Busca la respuesta registrada para un mensaje JSON sin realizar peticiones de red.

```tripol
import tripol.discord

discord.reply("!hola", "Hola!")
message = "{\"id\":\"123\",\"content\":\"!hola\",\"author\":{\"bot\":false}}"
show discord.dispatch(message)
```

```output
Hola!
```

### discord.send_to

```tripol
func discord.send_to(id:string,message:string) ->bool
```

EN · Send a message to a specific channel using the configured token.
ES · Envía un mensaje a un canal concreto utilizando el token configurado.

```tripol
import tripol.discord

discord.login_env()
show discord.send_to("YOUR_CHANNEL_ID", "Hola!")
```

### discord.has_channel

```tripol
func discord.has_channel() ->bool
```

EN · Check whether a channel has been selected.
ES · Comprueba si hay un canal seleccionado.

```tripol
import tripol.discord

discord.channel("123")
show discord.has_channel()
```

```output
true
```

### discord.all_channels

```tripol
func discord.all_channels() ->bool
```

EN · Remove the channel filter so Gateway replies can work in permitted channels.
ES · Elimina el filtro para responder en canales permitidos mediante Gateway.

```tripol
import tripol.discord

discord.channel("123")
show discord.all_channels()
show discord.has_channel()
```

```output
true
false
```

### discord.say

```tripol
func discord.say(message:string) ->bool
```

EN · Send a message to the currently selected channel.
ES · Envía un mensaje al canal seleccionado.

```tripol
import tripol.discord

discord.login_env()
discord.channel("YOUR_CHANNEL_ID")
show discord.say("Hola!")
```

### discord.parse_latest

```tripol
func discord.parse_latest(result:string) ->string
```

EN · Extract the first message object from a JSON array returned by REST.
ES · Extrae el primer objeto de mensaje de un arreglo JSON devuelto por REST.

```tripol
import tripol.discord

result = "[{\"id\":\"123\"},{\"id\":\"456\"}]"
show discord.parse_latest(result)
```

```output
{"id":"123"}
```

### discord.run_rest

```tripol
func discord.run_rest() ->int
```

EN · Start the legacy REST polling loop using the configured channel and commands.
ES · Inicia el bucle antiguo de sondeo REST con el canal y comandos configurados.

```tripol
import tripol.discord

discord.login_env()
discord.channel("YOUR_CHANNEL_ID")
discord.reply("!hola", "Hola!")
discord.run_rest()
```

### discord.setup

```tripol
func discord.setup(secret:string,id:string) ->bool
```

EN · Configure the token and channel in one call.
ES · Configura el token y el canal en una sola llamada.

```tripol
import tripol.discord

secret = discord.token()
show discord.setup(secret, "123")
```

```output
true
```

### discord.status

```tripol
func discord.status(value:string) ->bool
```

EN · Choose the presence status sent when the bot identifies itself to Discord.
ES · Elige el estado de presencia que se envía al identificarse el bot.

```tripol
import tripol.discord

show discord.status("idle")
```

```output
true
```

### discord.activity

```tripol
func discord.activity(value:string) ->bool
```

EN · Choose the activity text displayed by the bot when connecting.
ES · Elige el texto de actividad que muestra el bot al conectarse.

```tripol
import tripol.discord

show discord.activity("Programando con TRIPOL")
```

```output
true
```

### discord.welcome

```tripol
func discord.welcome(value:string) ->bool
```

EN · Set a message to send once the Gateway is ready.
ES · Configura un mensaje que se envía cuando el Gateway está listo.

```tripol
import tripol.discord

discord.channel("123")
show discord.welcome("Bot listo!")
```

```output
true
```

### discord.connected

```tripol
func discord.connected() ->bool
```

EN · Check the local Gateway ready state.
ES · Comprueba si el Gateway está listo según su estado local.

```tripol
import tripol.discord

discord.reset()
show discord.connected()
```

```output
false
```

### discord.ping

```tripol
func discord.ping() ->int
```

EN · Get the most recent Gateway heartbeat round-trip time in milliseconds.
ES · Obtiene la última latencia de heartbeat del Gateway en milisegundos.

```tripol
import tripol.discord

discord.reset()
show discord.ping()
```

```output
-1
```

### discord.identify_payload

```tripol
func discord.identify_payload(intents=33281) ->string
```

EN · Build the Gateway identification JSON, including the private token.
ES · Construye el JSON de identificación del Gateway, que incluye el token privado.

```tripol
import tripol.discord

discord.login_env()
payload = discord.identify_payload()
show len(payload) > 0
```

```output
true
```

### discord.heartbeat_payload

```tripol
func discord.heartbeat_payload(sequence:int) ->string
```

EN · Build the JSON heartbeat for a Gateway sequence number.
ES · Construye el JSON de heartbeat para un número de secuencia.

```tripol
import tripol.discord

show discord.heartbeat_payload(7)
show discord.heartbeat_payload(-1)
```

```output
{"op":1,"d":7}
{"op":1,"d":null}
```

### discord.event_channel

```tripol
func discord.event_channel(event:string) ->string
```

EN · Extract the channel ID of a MESSAGE_CREATE Gateway event and apply the channel filter.
ES · Extrae el ID de canal de un evento Gateway MESSAGE_CREATE y aplica el filtro de canal.

```tripol
import tripol.discord

event = "{\"op\":0,\"t\":\"MESSAGE_CREATE\",\"d\":{\"channel_id\":\"123\",\"content\":\"!hola\",\"author\":{\"bot\":false}}}"
show discord.event_channel(event)
```

```output
123
```

### discord.gateway_reply

```tripol
func discord.gateway_reply(event:string) ->string
```

EN · Resolve a registered reply from a Gateway event without opening a connection.
ES · Busca la respuesta registrada para un evento Gateway sin abrir una conexión.

```tripol
import tripol.discord

discord.reply("!hola", "Hola!")
event = "{\"op\":0,\"t\":\"MESSAGE_CREATE\",\"d\":{\"channel_id\":\"123\",\"content\":\"!hola\",\"author\":{\"bot\":false}}}"
show discord.gateway_reply(event)
```

```output
Hola!
```

### discord.ignore_message

```tripol
func discord.ignore_message(message:Message) ->string
```

EN · Return an empty response for the default message handler.
ES · Devuelve texto vacío para el manejador predeterminado.

```tripol
import tripol.discord

m = discord.Message("","","123","456")
show discord.ignore_message(m) == ""
```

```output
true
```

### discord.event_id

```tripol
func discord.event_id(raw:string) ->string
```

EN · Extract a numeric Discord ID from a quoted JSON value.
ES · Extrae un ID numérico de Discord a partir de un valor JSON entre comillas.

```tripol
import tripol.discord

show discord.event_id("\"123\"")
```

```output
123
```

### discord.dispatch_message

```tripol
func discord.dispatch_message(event:string,handler:func(Message)->string) ->string
```

EN · Validate a MESSAGE_CREATE event and invoke a typed message callback.
ES · Valida un evento MESSAGE_CREATE y ejecuta un callback tipado.

```tripol
import tripol.discord

func answer(m:discord.Message)->string {
    if m.matches("hola") {return m.reply("¡Hola, " + m.author_id + "!")}
    return ""
}
show discord.dispatch_message("{\"op\":0,\"t\":\"MESSAGE_CREATE\",\"d\":{\"channel_id\":\"123\",\"content\":\"hola\",\"author\":{\"id\":\"456\"}}}", &answer)
```

```output
¡Hola, 456!
```

### discord.run

```tripol
func discord.run(intents=33281) ->int
```

EN · Start the bot and keep it connected to Discord to answer registered commands.
ES · Inicia el bot y lo mantiene conectado a Discord para responder comandos registrados.

```tripol
import tripol.discord

discord.login_env()
discord.status("online")
discord.activity("TRIPOL")
discord.reply("!hola", "Hola!")
discord.run()
```

### discord.run_handler

```tripol
func discord.run_handler(handler:func(Message)->string,intents=33281) ->int
```

EN · Run the configured Gateway with a typed message handler.
ES · Ejecuta el Gateway configurado con un manejador de mensajes tipado.

```tripol
import tripol.discord

func answer(m:discord.Message)->string {
    if m.matches("hola") {return m.reply("¡Hola, " + m.author_id + "!")}
    return ""
}
discord.login_env()
discord.run_handler(&answer)
```

### discord.run_session

```tripol
func discord.run_session(handler:func(Message)->string,intents:int,keys:string_list,handlers:list[func(Interaction)->string]) ->int
```

EN · Run a configured Gateway with a message and interaction registry.
ES · Ejecuta un Gateway con sus manejadores de mensajes e interacciones.

```tripol
import tripol.discord

discord.login_env()
discord.run_session(&discord.ignore_message,1,string_list(),discord.empty_interactions())
```

### discord.bot

```tripol
func discord.bot() ->Bot
```

EN · Create a bot with its own command table and presence settings.
ES · Crea un bot con su propia tabla de comandos y configuración de presencia.

```tripol
import tripol.discord

bot = discord.bot()
bot.command("hola", "¡Hola!")
show bot.preview("hola")
```

```output
¡Hola!
```

### discord.ignore_gateway_event

```tripol
func discord.ignore_gateway_event(event:GatewayEvent) ->bool
```

EN · Return false for an event without an active handler.
ES · Devuelve false si un evento carece de manejador activo.

```tripol
import tripol.discord

event=discord.GatewayEvent("MESSAGE_DELETE",8,"321","123","","{\"id\":\"999\"}")
show discord.ignore_gateway_event(event)
```

```output
false
```

### discord.events

```tripol
func discord.events() ->GatewayEvents
```

EN · Create an independent registry for Gateway events and intents.
ES · Crea un registro independiente para eventos e intents del Gateway.

```tripol
import tripol.discord

registry=discord.events()
show registry.intent_mask()
```

```output
1
```

### discord.gateway_intent

```tripol
func discord.gateway_intent(name:string) ->int
```

EN · Look up the bit index of an official Gateway intent.
ES · Consulta la posición del bit de un intent oficial del Gateway.

```tripol
import tripol.discord

show discord.gateway_intent("GUILD_MEMBERS")
```

```output
1
```

### discord.gateway_event_name

```tripol
func discord.gateway_event_name(name:string) ->string
```

EN · Translate a member alias or validate an uppercase dispatch name.
ES · Traduce un alias de miembros o valida un nombre de evento en mayúsculas.

```tripol
import tripol.discord

show discord.gateway_event_name("member_join")
```

```output
GUILD_MEMBER_ADD
```

### discord.deliver_gateway_event

```tripol
func discord.deliver_gateway_event(event:string,name:string,handler:func(GatewayEvent)->bool) ->bool
```

EN · Invoke a typed handler for a matching Gateway dispatch.
ES · Ejecuta un callback tipado para un evento del Gateway que coincide.

```tripol
import tripol.discord

func ready(event:discord.GatewayEvent)->bool {return event.name=="READY"}
show discord.deliver_gateway_event("{\"op\":0,\"t\":\"READY\",\"s\":1,\"d\":{}}","READY",&ready)
```

```output
true
```

### discord.embed

```tripol
func discord.embed() ->Embed
```

EN · Create an empty Discord embed builder.
ES · Crea un constructor de embeds de Discord vacío.

```tripol
import tripol.discord

embed = discord.embed()
embed.title("Bienvenido")
show embed.payload()
```

```output
{"embeds":[{"title":"Bienvenido"}],"allowed_mentions":{"parse":[]}}
```

### discord.rgb_color

```tripol
func discord.rgb_color(value:string) ->int
```

EN · Convert a #RRGGBB color into its RGB integer.
ES · Convierte un color #RRGGBB a su entero RGB.

```tripol
import tripol.discord

show discord.rgb_color("#FFFFFF")
```

```output
16777215
```

### discord.attachment_name_valid

```tripol
func discord.attachment_name_valid(filename:string) ->bool
```

EN · Check the filename used by a Discord attachment reference.
ES · Valida el nombre utilizado en una referencia a un adjunto de Discord.

```tripol
import tripol.discord

show discord.attachment_name_valid("report.txt")
```

```output
true
```

### discord.attachment_url

```tripol
func discord.attachment_url(filename:string) ->string
```

EN · Build a reference to a file uploaded in the same message.
ES · Crea una referencia a un archivo adjunto al mismo mensaje.

```tripol
import tripol.discord

show discord.attachment_url("report.txt")
```

```output
attachment://report.txt
```

### discord.attachment_media_url

```tripol
func discord.attachment_media_url(value:string) ->bool
```

EN · Accept an HTTP URL or a valid message attachment reference.
ES · Valida una URL HTTP o una referencia a un archivo adjunto.

```tripol
import tripol.discord

show discord.attachment_media_url("attachment://report.txt")
```

```output
true
```

### discord.upload_envelope

```tripol
func discord.upload_envelope(payload:string,paths:string_list) ->string
```

EN · Serialize a payload and a list of paths for the launcher.
ES · Serializa un payload y una lista de rutas para el lanzador.

```tripol
import tripol.discord

show discord.upload_envelope("{}",list(["report.txt"]))
```

```output
{"payload":{},"files":["report.txt"]}
```

### discord.send_attachments

```tripol
func discord.send_attachments(channel_id:string,payload:string,paths:string_list) ->string
```

EN · Stream files and a Discord message payload to a channel.
ES · Envía archivos y el payload de un mensaje a un canal.

```tripol
import tripol.discord

show discord.send_attachments("123",discord.interaction_message("Informe"),list(["report.txt"]))
```

### discord.media_url

```tripol
func discord.media_url(value:string) ->bool
```

EN · Validate the HTTP and HTTPS URL format supported by Discord builders.
ES · Valida el formato HTTP y HTTPS admitido por los constructores de Discord.

```tripol
import tripol.discord

show discord.media_url("https://example.org/image.png")
```

```output
true
```

### discord.components

```tripol
func discord.components() ->Components
```

EN · Create a Components V2 message builder.
ES · Crea un constructor de mensajes Components V2.

```tripol
import tripol.discord

layout = discord.components()
layout.text("Hola")
show layout.payload()
```

```output
{"flags":32768,"components":[{"type":10,"content":"Hola"}],"allowed_mentions":{"parse":[]}}
```

### discord.container

```tripol
func discord.container(color="#FFFFFF") ->Components
```

EN · Create a Components V2 panel with an accent color.
ES · Crea un panel Components V2 con color de acento.

```tripol
import tripol.discord

panel=discord.container("#FFFFFF")
show panel.text("Hola")
```

```output
true
```

### discord.interaction_message

```tripol
func discord.interaction_message(content:string,ephemeral=false) ->string
```

EN · Build a text message for edits or follow-ups, with mentions disabled.
ES · Prepara un mensaje de texto para edición o seguimiento con las menciones desactivadas.

```tripol
import tripol.discord

show discord.interaction_message("Hola", true)
```

```output
{"content":"Hola","flags":64,"allowed_mentions":{"parse":[]}}
```

### discord.cancel_http

```tripol
func discord.cancel_http(receipt:int) ->bool
```

EN · Cancel an upstream request owned by a deferred Discord reply.
ES · Cancela la petición de una respuesta diferida de Discord.

```tripol
import tripol.discord

show discord.cancel_http(0)
```

```output
false
```

### discord.interaction_option

```tripol
func discord.interaction_option(data:string,name:string,focused=false) ->string
```

EN · Read the JSON object for a named or focused option, including within a subcommand.
ES · Lee el objeto JSON de una opción o del campo activo, incluso dentro de un subcomando.

```tripol
import tripol.discord

show discord.interaction_option("{\"type\":1,\"name\":\"order\",\"options\":[{\"type\":2,\"name\":\"drinks\",\"options\":[{\"type\":1,\"name\":\"find\",\"options\":[{\"name\":\"query\",\"type\":3,\"value\":\"ca\",\"focused\":true}]}]}]}","",true)
```

```output
{"name":"query","type":3,"value":"ca","focused":true}
```

### discord.first_command_option

```tripol
func discord.first_command_option(data:string) ->string
```

EN · Read the first option object in interaction or subcommand data.
ES · Lee el primer objeto de opción en los datos de una interacción o subcomando.

```tripol
import tripol.discord

show discord.first_command_option("{\"type\":1,\"name\":\"order\",\"options\":[{\"type\":2,\"name\":\"drinks\",\"options\":[{\"type\":1,\"name\":\"find\",\"options\":[{\"name\":\"query\",\"type\":3,\"value\":\"ca\",\"focused\":true}]}]}]}")
```

```output
{"type":2,"name":"drinks","options":[{"type":1,"name":"find","options":[{"name":"query","type":3,"value":"ca","focused":true}]}]}
```

### discord.ignore_interaction

```tripol
func discord.ignore_interaction(context:Interaction) ->string
```

EN · Return an empty response for an unused callback.
ES · Devuelve texto vacío para un callback sin respuesta.

```tripol
import tripol.discord

ctx=discord.Interaction(3,"hola","123","456","789","123","567","{\"values\":[\"42\",\"43\"]}",true)
show discord.ignore_interaction(ctx)==""
```

```output
true
```

### discord.empty_interactions

```tripol
func discord.empty_interactions() ->list[func(Interaction)->string]
```

EN · Create an empty typed list for interaction handlers.
ES · Crea una lista tipada vacía para callbacks de interacción.

```tripol
import tripol.discord

handlers=discord.empty_interactions()
show handlers.size()
```

```output
0
```

### discord.interaction_selector

```tripol
func discord.interaction_selector(event:string) ->string
```

EN · Read the dispatch key from an interaction event.
ES · Lee la clave de despacho de un evento de interacción.

```tripol
import tripol.discord

show discord.interaction_selector("{\"op\":0,\"t\":\"INTERACTION_CREATE\",\"d\":{\"id\":\"123\",\"token\":\"fixture-token\",\"type\":2,\"data\":{\"type\":1,\"name\":\"hola\",\"options\":[{\"type\":3,\"name\":\"text\",\"value\":\"Ana\"}]}}}")
```

```output
s"hola"/
```

### discord.interaction_key_end

```tripol
func discord.interaction_key_end(key:string) ->int
```

EN · Locate the start of a command route’s guild suffix.
ES · Localiza dónde comienza el sufijo de servidor en una ruta de comando.

```tripol
import tripol.discord

show discord.interaction_key_end("ushow/321")
```

```output
5
```

### discord.interaction_matches

```tripol
func discord.interaction_matches(key:string,selector:string) ->bool
```

EN · Compare a registered key with a Discord interaction selector.
ES · Compara una clave registrada con el selector de un evento.

```tripol
import tripol.discord

show discord.interaction_matches("shola", "s\"hola\"")
```

```output
true
```

### discord.interaction_context

```tripol
func discord.interaction_context(payload:string,key:string) ->Interaction
```

EN · Build an offline interaction context from the event data and a dispatch key.
ES · Crea un contexto de interacción sin conexión a partir de los datos del evento y una clave de despacho.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":2,\"id\":\"123\"}","shola")
show ctx.id,ctx.name
```

```output
123 hola
```

### discord.dispatch_interaction

```tripol
func discord.dispatch_interaction(event:string,key:string,handler:func(Interaction)->string) ->string
```

EN · Invoke a typed callback and build its initial response.
ES · Ejecuta el callback tipado y construye su respuesta inicial.

```tripol
import tripol.discord

func answer(ctx:discord.Interaction)->string {return ctx.reply("Hola, "+ctx.option_text("text"),true)}
show discord.dispatch_interaction("{\"op\":0,\"t\":\"INTERACTION_CREATE\",\"d\":{\"id\":\"123\",\"token\":\"fixture-token\",\"type\":2,\"data\":{\"type\":1,\"name\":\"hola\",\"options\":[{\"type\":3,\"name\":\"text\",\"value\":\"Ana\"}]}}}","shola",&answer)
```

```output
{"type":4,"data":{"content":"Hola, Ana","flags":64,"allowed_mentions":{"parse":[]}}}
```

### discord.deliver_interaction

```tripol
func discord.deliver_interaction(event:string,key:string,handler:func(Interaction)->string,policy="") ->bool
```

EN · Send the returned response to the interaction callback endpoint.
ES · Envía la respuesta devuelta al endpoint de la interacción.

```tripol
import tripol.discord

func answer(ctx:discord.Interaction)->string {return ctx.reply("Hola, "+ctx.option_text("text"),true)}
discord.deliver_interaction("{\"op\":0,\"t\":\"INTERACTION_CREATE\",\"d\":{\"id\":\"123\",\"token\":\"fixture-token\",\"type\":2,\"data\":{\"type\":1,\"name\":\"hola\",\"options\":[{\"type\":3,\"name\":\"text\",\"value\":\"Ana\"}]}}}","shola",&answer)
```

### discord.slash_name

```tripol
func discord.slash_name(name:string) ->bool
```

EN · Validate the supported slash name syntax.
ES · Valida la sintaxis admitida para un nombre slash.

```tripol
import tripol.discord

show discord.slash_name("hola-2")
```

```output
true
```

### discord.permissions_bitset_valid

```tripol
func discord.permissions_bitset_valid(value:string) ->bool
```

EN · Check the canonical decimal format of a permission bitset.
ES · Comprueba el formato decimal canónico de una máscara de permisos.

```tripol
import tripol.discord

show discord.permissions_bitset_valid("8192")
```

```output
true
```

### discord.permission_index

```tripol
func discord.permission_index(name:string) ->int
```

EN · Find the bit index of a named Discord permission.
ES · Obtén el índice del bit de un permiso de Discord.

```tripol
import tripol.discord

show discord.permission_index("manage_messages")
```

```output
13
```

### discord.command_permission_payload

```tripol
func discord.command_permission_payload(default_permissions:string) ->string
```

EN · Serialize default application command permissions.
ES · Serializa los permisos predeterminados de un comando de aplicación.

```tripol
import tripol.discord

show discord.command_permission_payload("8192")
```

```output
,"default_member_permissions":"8192"
```

### discord.cooldown_bucket

```tripol
func discord.cooldown_bucket(command:string,scope:string,subject="",guild_id="") ->CooldownBucket
```

EN · Select a cooldown record by command, scope and subject.
ES · Selecciona un cooldown por comando, ámbito y sujeto.

```tripol
import tripol.discord

bucket=discord.cooldown_bucket("work","user","456")
show bucket.remaining()
```

### discord.slash_is_current

```tripol
func discord.slash_is_current(remote:string,definition:string) ->bool
```

EN · Compare a local slash definition with the remote command array.
ES · Compara una definición slash local con el arreglo remoto.

```tripol
import tripol.discord

show discord.slash_is_current("[{\"name\":\"hola\",\"description\":\"Saluda\",\"type\":1}]","{\"name\":\"hola\",\"description\":\"Saluda\",\"type\":1}")
```

```output
true
```

### discord.sync_slash_commands

```tripol
func discord.sync_slash_commands(specs:string_list,guilds:string_list) ->bool
```

EN · Synchronize application commands in the specified scopes.
ES · Sincroniza comandos de aplicación en los ámbitos indicados.

```tripol
import tripol.discord

discord.login_env()
specs=string_list(["{\"name\":\"hola\",\"description\":\"Saluda\",\"type\":1}"])
show discord.sync_slash_commands(specs,string_list([""]))
```

### discord.interaction_values

```tripol
func discord.interaction_values(values:string) ->string_list
```

EN · Decode a list of selected string values.
ES · Decodifica una lista de valores de texto seleccionados.

```tripol
import tripol.discord

values=discord.interaction_values("[\"Ada\"]")
show values[0]
```

```output
Ada
```

### discord.modal_field_value

```tripol
func discord.modal_field_value(node:string,id:string,property:string,depth:int) ->string
```

EN · Find a property in a submitted modal component by custom ID.
ES · Busca una propiedad de un campo entregado por su ID.

```tripol
import tripol.discord

ctx=discord.Interaction(5,"hola","123","456","789","123","567","{\"components\":[{\"type\":18,\"component\":{\"custom_id\":\"topic\",\"value\":\"Hola\"}},{\"type\":18,\"component\":{\"custom_id\":\"file\",\"values\":[\"42\"]}}]}",false)
show discord.modal_field_value(ctx.data_json,"topic","value",0)
```

```output
"Hola"
```

### discord.modal

```tripol
func discord.modal(id:string,title:string) ->Modal
```

EN · Create a modal with a custom ID and a title.
ES · Crea un formulario con ID y título.

```tripol
import tripol.discord

form=discord.modal("sample","Cuéntanos")
form.text("topic","Tema")
show len(form.payload())>0
```

```output
true
```

### discord.select

```tripol
func discord.select(id:string,kind="string",minimum=1,maximum=1) ->Select
```

EN · Create a String, User, Role, Mentionable or Channel Select.
ES · Crea un selector de texto, usuario, rol, mencionable o canal.

```tripol
import tripol.discord

menu=discord.select("choice","string",0,1)
menu.option("Azul","b")
show len(menu.payload())>0
```

```output
true
```

### discord.timestamp_valid

```tripol
func discord.timestamp_valid(value:string) ->bool
```

EN · Validate a calendar date and time with an RFC 3339 offset.
ES · Valida una fecha con zona horaria RFC 3339.

```tripol
import tripol.discord

show discord.timestamp_valid("2028-02-29T10:15:30Z")
```

```output
true
```

### discord.embeds

```tripol
func discord.embeds() ->Embeds
```

EN · Create a batch of up to ten traditional embeds.
ES · Crea un lote de hasta diez embeds tradicionales.

```tripol
import tripol.discord

e=discord.embed()
e.title("Hola")
batch=discord.embeds()
batch.add(e)
show len(batch.payload())>0
```

```output
true
```

### discord.slash_options

```tripol
func discord.slash_options() ->SlashOptions
```

EN · Create a builder for flat application command options.
ES · Crea un constructor de opciones planas para comandos.

```tripol
import tripol.discord

opts=discord.slash_options()
show opts.payload()
```

```output
[]
```

### discord.command_choices

```tripol
func discord.command_choices() ->CommandChoices
```

EN · Create a typed choice list for a command or autocomplete callback.
ES · Crea una lista tipada de elecciones para un comando o autocompletado.

```tripol
import tripol.discord

choices=discord.command_choices()
show choices.payload()
```

```output
[]
```

### discord.slash_number_signature

```tripol
func discord.slash_number_signature(value:string) ->string
```

EN · Normalize equivalent Discord number spellings for command sync.
ES · Normaliza representaciones equivalentes de números para sincronizar comandos.

```tripol
import tripol.discord

show discord.slash_number_signature("1.250")==discord.slash_number_signature("125e-2")
```

```output
true
```

### discord.slash_choice_signature

```tripol
func discord.slash_choice_signature(choices:string) ->string
```

EN · Normalize a Discord choice list for comparison when syncing commands.
ES · Normaliza una lista de elecciones para compararla al sincronizar comandos.

```tripol
import tripol.discord

show discord.slash_choice_signature("[{\"value\":10,\"name\":\"D\\u00edez\"}]")
```

```output
"Díez":1e1;
```

### discord.slash_option_signature

```tripol
func discord.slash_option_signature(options:string,depth=0) ->string
```

EN · Normalize supported slash option fields for comparison.
ES · Normaliza los campos de opciones slash para compararlos.

```tripol
import tripol.discord

opts=discord.slash_options()
opts.add("text","Nombre","string",true)
show len(discord.slash_option_signature(opts.payload()))>0
```

```output
true
```

### discord.file_types_payload

```tripol
func discord.file_types_payload(types:string_list) ->string
```

EN · Serialize attachment extension filters.
ES · Serializa filtros por extensión de adjuntos.

```tripol
import tripol.discord

show discord.file_types_payload(list(["image",".pdf"]))
```

```output
["image",".pdf"]
```

### discord.emoji_payload

```tripol
func discord.emoji_payload(emoji:string) ->string
```

EN · Serialize a Unicode, custom or animated Discord emoji.
ES · Serializa un emoji Unicode, personalizado o animado.

```tripol
import tripol.discord

show discord.emoji_payload("✅")
```

```output
{"name":"✅"}
```

### discord.button_row

```tripol
func discord.button_row() ->Buttons
```

EN · Create a row of up to five buttons.
ES · Crea una fila de hasta cinco botones.

```tripol
import tripol.discord

buttons=discord.button_row()
buttons.button("Aceptar","confirm",1)
layout=discord.components()
show layout.row(buttons)
```

```output
true
```

### discord.button_style

```tripol
func discord.button_style(name:string) ->int
```

EN · Look up a custom button style by name.
ES · Consulta un estilo de botón por nombre.

```tripol
import tripol.discord

show discord.button_style("primary")
```

```output
1
```

### discord.guild

```tripol
func discord.guild(id:string) ->Guild
```

EN · Build a typed server reference from its ID.
ES · Crea una referencia tipada a un servidor por su ID.

```tripol
import tripol.discord

server=discord.guild("123")
show server.id
```

```output
123
```

### discord.role_payload

```tripol
func discord.role_payload(name:string,permissions:string,color:string) ->string
```

EN · Build a role update with only the supplied fields.
ES · Genera una actualización de rol con los campos indicados.

```tripol
import tripol.discord

show discord.role_payload("Reviewer","0","#FFFFFF")
```

```output
{"name":"Reviewer","permissions":"0","colors":{"primary_color":16777215}}
```

### discord.post_message

```tripol
func discord.post_message(channel_id:string,content:string) ->string
```

EN · Post a text message with mentions disabled and return its ID.
ES · Envía un mensaje con las menciones desactivadas y devuelve su ID.

```tripol
import tripol.discord

show discord.post_message("123","Hola")
```

### discord.channel_ref

```tripol
func discord.channel_ref(id:string) ->Channel
```

EN · Create a typed reference to a Discord channel by ID.
ES · Crea una referencia tipada a un canal de Discord por ID.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.id()
```

```output
123
```

### discord.webhook_ref

```tripol
func discord.webhook_ref(id:string,credential="") ->Webhook
```

EN · Create a typed webhook reference without contacting Discord.
ES · Crea una referencia tipada de webhook sin contactar con Discord.

```tripol
import tripol.discord

hook=discord.webhook_ref("901")
show hook.id()
```

```output
901
```

### discord.invite_path

```tripol
func discord.invite_path(code:string) ->string
```

EN · Build a Discord API path from a validated invitation code.
ES · Construye una ruta de Discord a partir de un código de invitación válido.

```tripol
import tripol.discord

show discord.invite_path("sample")
```

```output
/api/v10/invites/sample
```

### discord.invite_info

```tripol
func discord.invite_info(code:string,counts=false) ->string
```

EN · Read information and expiration for an invitation.
ES · Consulta los datos y la caducidad de una invitación.

```tripol
import tripol.discord

show discord.invite_info("sample",true)
```

### discord.revoke_invite

```tripol
func discord.revoke_invite(code:string) ->bool
```

EN · Delete a Discord invitation code.
ES · Elimina un código de invitación de Discord.

```tripol
import tripol.discord

show discord.revoke_invite("sample")
```

### discord.archive_minutes

```tripol
func discord.archive_minutes(duration:string) ->int
```

EN · Convert a named Discord thread archive period to minutes.
ES · Convierte en minutos un periodo de archivado con nombre.

```tripol
import tripol.discord

show discord.archive_minutes("day")
```

```output
1440
```

### discord.forum_tags

```tripol
func discord.forum_tags() ->ForumTags
```

EN · Construct the replacement set for available forum labels.
ES · Construye el conjunto de sustitución de las etiquetas disponibles.

```tripol
import tripol.discord

tags=discord.forum_tags()
tags.tag("Ideas","",false,"✅")
show tags.payload()
```

```output
[{"name":"Ideas","moderated":false,"emoji_name":"✅"}]
```

### discord.Message.matches

```tripol
func discord.Message.matches(content:string) ->bool
```

EN · Compare the decoded message content with exact UTF-8 text.
ES · Compara el contenido decodificado del mensaje con texto UTF-8 exacto.

```tripol
import tripol.discord

func answer(m:discord.Message)->string {
    if m.matches("hola") {return m.reply("¡Hola, " + m.author_id + "!")}
    return ""
}
bot = discord.bot()
bot.on_message(&answer)
show bot.preview_event("{\"op\":0,\"t\":\"MESSAGE_CREATE\",\"d\":{\"channel_id\":\"123\",\"content\":\"hola\",\"author\":{\"id\":\"456\"}}}")
```

```output
¡Hola, 456!
```

### discord.Message.reply

```tripol
func discord.Message.reply(content:string) ->string
```

EN · Validate and return the message a handler wants to send.
ES · Valida y devuelve el mensaje que quiere enviar el manejador.

```tripol
import tripol.discord

func answer(m:discord.Message)->string {
    if m.matches("hola") {return m.reply("¡Hola, " + m.author_id + "!")}
    return ""
}
bot = discord.bot()
bot.on_message(&answer)
show bot.preview_event("{\"op\":0,\"t\":\"MESSAGE_CREATE\",\"d\":{\"channel_id\":\"123\",\"content\":\"hola\",\"author\":{\"id\":\"456\"}}}")
```

```output
¡Hola, 456!
```

### discord.Bot.prefix

```tripol
func discord.Bot.prefix(value:string) ->bool
```

EN · Set the command prefix. The initial prefix is empty.
ES · Define el prefijo del comando. El prefijo inicial está vacío.

```tripol
import tripol.discord

bot = discord.bot()
bot.command("hola", "¡Hola!")
bot.prefix("!")
show bot.preview("!hola")
```

```output
¡Hola!
```

### discord.Bot.status

```tripol
func discord.Bot.status(value:string) ->bool
```

EN · Set the initial presence to online, idle, dnd or invisible.
ES · Define la presencia inicial como online, idle, dnd o invisible.

```tripol
import tripol.discord

bot = discord.bot()
show bot.status("idle")
```

```output
true
```

### discord.Bot.activity

```tripol
func discord.Bot.activity(value:string) ->bool
```

EN · Set the activity text shown in the initial presence.
ES · Define el texto de actividad de la presencia inicial.

```tripol
import tripol.discord

bot = discord.bot()
show bot.activity("Programando en TRIPOL")
```

```output
true
```

### discord.Bot.command

```tripol
func discord.Bot.command(name:string,response:string) ->bool
```

EN · Register an exact text command or replace its reply.
ES · Registra un comando de texto exacto o sustituye su respuesta.

```tripol
import tripol.discord

bot = discord.bot()
bot.command("ping", "Pong!")
show bot.preview("ping")
```

```output
Pong!
```

### discord.Bot.preview

```tripol
func discord.Bot.preview(content:string) ->string
```

EN · Look up an exact reply locally, with the configured prefix.
ES · Busca la respuesta exacta localmente con el prefijo configurado.

```tripol
import tripol.discord

bot = discord.bot()
bot.command("ping", "Pong!")
show bot.preview("ping"), bot.preview("other") == ""
```

```output
Pong! true
```

### discord.Bot.on_message

```tripol
func discord.Bot.on_message(handler:func(Message)->string) ->bool
```

EN · Register a typed callback for messages that do not match fixed commands.
ES · Registra un callback tipado para mensajes que no coinciden con comandos fijos.

```tripol
import tripol.discord

func answer(m:discord.Message)->string {
    if m.matches("hola") {return m.reply("¡Hola, " + m.author_id + "!")}
    return ""
}
bot = discord.bot()
bot.on_message(&answer)
show bot.preview_event("{\"op\":0,\"t\":\"MESSAGE_CREATE\",\"d\":{\"channel_id\":\"123\",\"content\":\"hola\",\"author\":{\"id\":\"456\"}}}")
```

```output
¡Hola, 456!
```

### discord.Bot.preview_event

```tripol
func discord.Bot.preview_event(event:string) ->string
```

EN · Dispatch an example Gateway event offline.
ES · Procesa sin conexión un evento de ejemplo del Gateway.

```tripol
import tripol.discord

func answer(m:discord.Message)->string {
    if m.matches("hola") {return m.reply("¡Hola, " + m.author_id + "!")}
    return ""
}
bot = discord.bot()
bot.on_message(&answer)
show bot.preview_event("{\"op\":0,\"t\":\"MESSAGE_CREATE\",\"d\":{\"channel_id\":\"123\",\"content\":\"hola\",\"author\":{\"id\":\"456\"}}}")
```

```output
¡Hola, 456!
```

### discord.Bot.start

```tripol
func discord.Bot.start() ->int
```

EN · Start a blocking Gateway session. Set Message Content Intent when using text commands.
ES · Inicia una sesión Gateway bloqueante. Activa Message Content Intent al usar comandos de texto.

```tripol
import tripol.discord

bot = discord.bot()
bot.command("hola", "¡Hola!")
bot.start()
```

### discord.Bot.start_with_events

```tripol
func discord.Bot.start_with_events(registry:GatewayEvents) ->int
```

EN · Start a native bot and its Gateway event registry.
ES · Inicia un bot nativo y su registro de eventos del Gateway.

```tripol
import tripol.discord

func ready(event:discord.GatewayEvent)->bool {return event.name=="READY"}
registry=discord.events()
registry.on("READY",&ready)
bot=discord.bot()
bot.start_with_events(registry)
```

### discord.GatewayEvent.field

```tripol
func discord.GatewayEvent.field(name:string) ->string
```

EN · Read a property of the event body as raw JSON.
ES · Lee una propiedad del cuerpo del evento como JSON.

```tripol
import tripol.discord

event=discord.GatewayEvent("MESSAGE_DELETE",8,"321","123","","{\"id\":\"999\"}")
show event.field("id")
```

```output
"999"
```

### discord.GatewayEvents.intent

```tripol
func discord.GatewayEvents.intent(name:string) ->bool
```

EN · Enable a named Gateway intent in the registry.
ES · Activa un intent del Gateway por nombre.

```tripol
import tripol.discord

registry=discord.events()
show registry.intent("GUILD_MESSAGE_REACTIONS")
```

```output
true
```

### discord.GatewayEvents.intent_mask

```tripol
func discord.GatewayEvents.intent_mask() ->int
```

EN · Read the bit mask to identify with the registry intents.
ES · Lee la máscara de bits configurada en el registro.

```tripol
import tripol.discord

registry=discord.events()
registry.intent("GUILD_MEMBERS")
show registry.intent_mask()
```

```output
3
```

### discord.GatewayEvents.on

```tripol
func discord.GatewayEvents.on(name:string,handler:func(GatewayEvent)->bool) ->bool
```

EN · Register or replace the typed callback for a Gateway event.
ES · Registra o reemplaza el callback tipado de un evento del Gateway.

```tripol
import tripol.discord

func ready(event:discord.GatewayEvent)->bool {return event.name=="READY"}
registry=discord.events()
show registry.on("READY",&ready)
```

```output
true
```

### discord.GatewayEvents.on_http

```tripol
func discord.GatewayEvents.on_http(name:string,handler:func(GatewayEvent)->bool) ->bool
```

EN · Register a callback for a background HTTP response.
ES · Registra un callback para una respuesta HTTP en segundo plano.

```tripol
import tripol.discord

import tripol.web

func fetch(ctx) {
    request=web.request("GET","http://127.0.0.1:8765/health")
    ctx.defer_http(request,"health")
    ""
}
func completed(event) {
    response=event.http_response()
    event.complete_http(response.text)
}
events=discord.events()
events.on_http("health",completed)
bot=discord.bot()
bot.slash("health","Read the local status",fetch)
bot.start_with_events(events)
```

### discord.GatewayEvents.on_http_delivery

```tripol
func discord.GatewayEvents.on_http_delivery(name:string,handler:func(GatewayEvent)->bool) ->bool
```

EN · Register a status callback for a queued edit.
ES · Registra un callback para el estado de una edición encolada.

```tripol
import tripol.discord

func delivered(event) {event.http_delivered()}
events=discord.events()
show events.on_http_delivery("status",delivered)
```

```output
true
```

### discord.GatewayEvents.preview

```tripol
func discord.GatewayEvents.preview(event:string) ->bool
```

EN · Dispatch a fixture through the registry without live credentials.
ES · Despacha un evento de prueba en el registro sin credenciales.

```tripol
import tripol.discord

func ready(event:discord.GatewayEvent)->bool {return event.name=="READY"}
registry=discord.events()
registry.on("READY",&ready)
show registry.preview("{\"op\":0,\"t\":\"READY\",\"s\":1,\"d\":{}}")
```

```output
true
```

### discord.Embed.title

```tripol
func discord.Embed.title(value:string) ->bool
```

EN · Set an embed title of up to 256 UTF-8 bytes.
ES · Define un título de hasta 256 bytes UTF-8.

```tripol
import tripol.discord

embed = discord.embed()
show embed.title("Ayuda")
```

```output
true
```

### discord.Embed.description

```tripol
func discord.Embed.description(value:string) ->bool
```

EN · Set an embed description of up to 512 UTF-8 bytes.
ES · Define una descripción de hasta 512 bytes UTF-8.

```tripol
import tripol.discord

embed = discord.embed()
show embed.description("Escribe !hola")
```

```output
true
```

### discord.Embed.footer

```tripol
func discord.Embed.footer(value:string,icon_url="") ->bool
```

EN · Set a footer of up to 512 UTF-8 bytes.
ES · Define un pie de hasta 512 bytes UTF-8.

```tripol
import tripol.discord

embed = discord.embed()
show embed.footer("DISCORD REVOLUTION")
```

```output
true
```

### discord.Embed.color

```tripol
func discord.Embed.color(value:string) ->bool
```

EN · Set the RGB accent as six hex digits preceded by #.
ES · Define el color RGB con seis dígitos hexadecimales precedidos por #.

```tripol
import tripol.discord

embed = discord.embed()
show embed.color("#00A0FF")
```

```output
true
```

### discord.Embed.url

```tripol
func discord.Embed.url(value:string) ->bool
```

EN · Set the link associated with the title.
ES · Define el enlace del título.

```tripol
import tripol.discord

embed = discord.embed()
show embed.url("https://example.org/")
```

```output
true
```

### discord.Embed.image

```tripol
func discord.Embed.image(value:string) ->bool
```

EN · Set the main image.
ES · Define la imagen principal.

```tripol
import tripol.discord

embed = discord.embed()
show embed.image("https://example.org/main.png")
```

```output
true
```

### discord.Embed.thumbnail

```tripol
func discord.Embed.thumbnail(value:string) ->bool
```

EN · Set the thumbnail image.
ES · Define la miniatura.

```tripol
import tripol.discord

embed = discord.embed()
show embed.thumbnail("https://example.org/thumb.png")
```

```output
true
```

### discord.Embed.field

```tripol
func discord.Embed.field(label:string,value:string,inline=false) ->bool
```

EN · Add one of up to 25 fields. Set inline to true for a compact field.
ES · Añade uno de hasta 25 campos. Usa inline en true para un campo compacto.

```tripol
import tripol.discord

embed = discord.embed()
show embed.field("Versión", "0.28.0", true)
```

```output
true
```

### discord.Embed.text_size

```tripol
func discord.Embed.text_size() ->int
```

EN · Count characters subject to the combined embed limit.
ES · Cuenta los caracteres sujetos al límite combinado.

```tripol
import tripol.discord

e=discord.embed()
e.title("Hola")
show e.text_size()
```

```output
4
```

### discord.Embed.entry

```tripol
func discord.Embed.entry() ->string
```

EN · Build a single embed object for a message.
ES · Genera la estructura de un embed para un mensaje.

```tripol
import tripol.discord

e=discord.embed()
e.title("Hola")
show len(e.entry())>0
```

```output
true
```

### discord.Embed.payload

```tripol
func discord.Embed.payload() ->string
```

EN · Generate Discord create-message JSON with mentions disabled.
ES · Genera el JSON de creación de mensajes de Discord con menciones desactivadas.

```tripol
import tripol.discord

embed = discord.embed()
embed.title("Hola")
show embed.payload()
```

```output
{"embeds":[{"title":"Hola"}],"allowed_mentions":{"parse":[]}}
```

### discord.Embed.send

```tripol
func discord.Embed.send(channel_id:string) ->bool
```

EN · Send the embed to a Discord channel over REST.
ES · Envía el embed a un canal de Discord por REST.

```tripol
import tripol.discord

embed = discord.embed()
embed.title("Hola")
embed.send("123")
```

### discord.Embed.send_files

```tripol
func discord.Embed.send_files(channel_id:string,paths:string_list) ->string
```

EN · Publish an embed with its referenced files.
ES · Publica un embed con los archivos a los que hace referencia.

```tripol
import tripol.discord

embed=discord.embed()
embed.image(discord.attachment_url("photo.png"))
show embed.send_files("123",list(["photo.png"]))
```

### discord.Components.append_entry

```tripol
func discord.Components.append_entry(entry:string,weight:int) ->bool
```

EN · Append a pre-serialized entry with a component count.
ES · Añade un componente serializado y su recuento.

```tripol
import tripol.discord

layout = discord.components()
show layout.append_entry("{\"type\":10,\"content\":\"Hola\"}",1)
```

```output
true
```

### discord.Components.entries_json

```tripol
func discord.Components.entries_json() ->string
```

EN · Encode the component array for a message or container.
ES · Serializa el arreglo de componentes para un mensaje o contenedor.

```tripol
import tripol.discord

layout = discord.components()
layout.text("Hola")
show layout.entries_json()
```

```output
[{"type":10,"content":"Hola"}]
```

### discord.Components.append_text

```tripol
func discord.Components.append_text(entry:string,weight:int,characters:int) ->bool
```

EN · Append a serialized entry and account for its Text Display characters.
ES · Inserta un componente serializado y contabiliza su texto.

```tripol
import tripol.discord

layout=discord.components()
show layout.append_text("{\"type\":10,\"content\":\"Hola\"}",1,4)
```

```output
true
```

### discord.Components.text

```tripol
func discord.Components.text(content:string) ->bool
```

EN · Add a Text Display within the aggregate 4,000-character budget.
ES · Añade texto dentro del límite total de 4.000 caracteres.

```tripol
import tripol.discord

layout = discord.components()
show layout.text("Bienvenido")
```

```output
true
```

### discord.Components.separator

```tripol
func discord.Components.separator(spacing=1,divider=true) ->bool
```

EN · Add a separator with small or large spacing.
ES · Añade un separador con espacio pequeño o grande.

```tripol
import tripol.discord

layout = discord.components()
show layout.separator(2,false)
```

```output
true
```

### discord.Components.link

```tripol
func discord.Components.link(label:string,url:string,emoji="",disabled=false) ->bool
```

EN · Add a link button inside an action row.
ES · Añade un botón de enlace dentro de una fila.

```tripol
import tripol.discord

layout = discord.components()
show layout.link("Docs", "https://example.org/docs")
```

```output
true
```

### discord.Components.premium

```tripol
func discord.Components.premium(sku_id:string,disabled=false) ->bool
```

EN · Add a purchase button for an application SKU.
ES · Añade un botón de compra para un SKU de la aplicación.

```tripol
import tripol.discord

panel=discord.container()
show panel.premium("123456")
```

```output
true
```

### discord.Components.button

```tripol
func discord.Components.button(label:string,custom_id:string,style=1,emoji="",disabled=false) ->bool
func discord.Components.button(label:string,custom_id:string,style:string,emoji="",disabled=false) ->bool
```

EN · Add a button with a unique custom ID inside an action row.
ES · Añade un botón con un ID único dentro de una fila.

```tripol
import tripol.discord

layout = discord.components()
show layout.button("OK","accept",3)
```

```output
true
```

### discord.Components.section

```tripol
func discord.Components.section(content:string,thumbnail_url:string,description="") ->bool
```

EN · Add a section with a text display and thumbnail accessory.
ES · Añade una sección con texto y una miniatura.

```tripol
import tripol.discord

layout = discord.components()
show layout.section("Bienvenido","https://example.org/image.png","Foto")
```

```output
true
```

### discord.Components.gallery

```tripol
func discord.Components.gallery(urls:string_list) ->bool
```

EN · Add a Media Gallery with 1 to 10 public URLs.
ES · Añade una galería multimedia con 1 a 10 URLs públicas.

```tripol
import tripol.discord

layout = discord.components()
show layout.gallery(string_list(["https://example.org/image.png"]))
```

```output
true
```

### discord.Components.container

```tripol
func discord.Components.container(children:Components,accent=-1,spoiler=false) ->bool
```

EN · Wrap a component array in a container with an optional RGB accent.
ES · Agrupa componentes en un contenedor con color RGB opcional.

```tripol
import tripol.discord

layout = discord.components()
layout.text("Hola")
message=discord.components()
show message.container(layout,41215)
```

```output
true
```

### discord.Components.payload

```tripol
func discord.Components.payload() ->string
```

EN · Build a message body with the Components V2 flag and mentions disabled.
ES · Genera el mensaje con la bandera Components V2 y menciones desactivadas.

```tripol
import tripol.discord

layout = discord.components()
layout.text("Hola")
show layout.payload()
```

```output
{"flags":32768,"components":[{"type":10,"content":"Hola"}],"allowed_mentions":{"parse":[]}}
```

### discord.Components.send

```tripol
func discord.Components.send(channel_id:string) ->bool
```

EN · Send a Components V2 message to a channel.
ES · Envía un mensaje Components V2 a un canal.

```tripol
import tripol.discord

layout = discord.components()
layout.text("Hola")
layout.send("123")
```

### discord.Components.file

```tripol
func discord.Components.file(filename:string,spoiler=false) ->bool
```

EN · Display a file attached to the same V2 message.
ES · Muestra un archivo adjunto al mismo mensaje V2.

```tripol
import tripol.discord

panel=discord.container()
show panel.file("report.txt",true)
```

```output
true
```

### discord.Components.send_files

```tripol
func discord.Components.send_files(channel_id:string,paths:string_list) ->string
```

EN · Publish a V2 layout with files and return the new message ID.
ES · Publica un panel V2 con archivos y devuelve el ID del mensaje.

```tripol
import tripol.discord

panel=discord.container()
panel.file("report.txt")
show panel.send_files("123",list(["report.txt"]))
```

### discord.Interaction.reply

```tripol
func discord.Interaction.reply(content:string,ephemeral=false) ->string
func discord.Interaction.reply(embed:Embed,ephemeral=false) ->string
func discord.Interaction.reply(batch:Embeds,ephemeral=false) ->string
func discord.Interaction.reply(layout:Components,ephemeral=false) ->string
```

EN · Build an initial text, embed, embed batch or Components V2 reply.
ES · Construye una respuesta inicial de texto, embed, lote de embeds o Components V2.

```tripol
import tripol.discord

func answer(ctx:discord.Interaction)->string {return ctx.reply("Hola, "+ctx.option_text("text"),true)}
b=discord.bot()
b.slash("hola","Saluda",&answer)
show b.preview_interaction("{\"op\":0,\"t\":\"INTERACTION_CREATE\",\"d\":{\"id\":\"123\",\"token\":\"fixture-token\",\"type\":2,\"data\":{\"type\":1,\"name\":\"hola\",\"options\":[{\"type\":3,\"name\":\"text\",\"value\":\"Ana\"}]}}}")
```

```output
{"type":4,"data":{"content":"Hola, Ana","flags":64,"allowed_mentions":{"parse":[]}}}
```

### discord.Interaction.reply_files

```tripol
func discord.Interaction.reply_files(content:string,paths:string_list,ephemeral=false) ->bool
func discord.Interaction.reply_files(embed:Embed,paths:string_list,ephemeral=false) ->bool
func discord.Interaction.reply_files(batch:Embeds,paths:string_list,ephemeral=false) ->bool
func discord.Interaction.reply_files(layout:Components,paths:string_list,ephemeral=false) ->bool
```

EN · Send the initial interaction response immediately with local files.
ES · Envía de inmediato la respuesta inicial a la interacción con archivos locales.

```tripol
import tripol.discord

func report(ctx) {
 panel=discord.components()
 panel.file("report.txt")
 show ctx.reply_files(panel,list(["report.txt"]),true)
 ""
}
bot=discord.bot()
bot.slash("report","Send a test file",report)
bot.start()
```

### discord.Interaction.defer_http

```tripol
func discord.Interaction.defer_http(request:web.Request,event:string,ephemeral=true) ->bool
```

EN · Defer an interaction and start a background HTTP request.
ES · Difiere una interacción e inicia una petición HTTP en segundo plano.

```tripol
import tripol.discord

import tripol.web

func fetch(ctx) {
    request=web.request("GET","http://127.0.0.1:8765/health")
    ctx.defer_http(request,"health")
    ""
}
func completed(event) {
    response=event.http_response()
    event.complete_http(response.text)
}
events=discord.events()
events.on_http("health",completed)
bot=discord.bot()
bot.slash("health","Read the local status",fetch)
bot.start_with_events(events)
```

### discord.Interaction.defer_http_task

```tripol
func discord.Interaction.defer_http_task(request:web.Request,event:string,ephemeral=true) ->int
```

EN · Start a cancelable request after deferring a reply.
ES · Inicia una petición cancelable tras diferir la respuesta.

```tripol
import tripol.discord

import tripol.web
func load(ctx:discord.Interaction)->int {
 r=web.request("GET","https://example.com/")
 return ctx.defer_http_task(r,"status")
}
```

### discord.Interaction.defer_http_update

```tripol
func discord.Interaction.defer_http_update(request:web.Request,event:string) ->int
```

EN · Start a cancelable request to update the original component message.
ES · Inicia una petición cancelable para editar el mensaje original del componente.

```tripol
import tripol.discord

import tripol.web
func load(ctx:discord.Interaction)->int {
 r=web.request("GET","https://example.com/")
 return ctx.defer_http_update(r,"status")
}
```

### discord.GatewayEvent.http_response

```tripol
func discord.GatewayEvent.http_response() ->web.Response
```

EN · Read a completed HTTP response through a typed result.
ES · Lee una respuesta HTTP terminada mediante un resultado tipado.

```tripol
import tripol.discord

import tripol.web

func fetch(ctx) {
    request=web.request("GET","http://127.0.0.1:8765/health")
    ctx.defer_http(request,"health")
    ""
}
func completed(event) {
    response=event.http_response()
    event.complete_http(response.text)
}
events=discord.events()
events.on_http("health",completed)
bot=discord.bot()
bot.slash("health","Read the local status",fetch)
bot.start_with_events(events)
```

### discord.GatewayEvent.http_receipt

```tripol
func discord.GatewayEvent.http_receipt() ->int
```

EN · Read the receipt for an HTTP result or delivery status.
ES · Lee el recibo del resultado HTTP o de su entrega.

```tripol
import tripol.discord

ev=discord.GatewayEvent("TRIPOL_HTTP:status",0,"","","","{\"receipt\":7}")
show ev.http_receipt()
```

```output
7
```

### discord.GatewayEvent.complete_http

```tripol
func discord.GatewayEvent.complete_http(message:string) ->bool
func discord.GatewayEvent.complete_http(embed:Embed) ->bool
func discord.GatewayEvent.complete_http(batch:Embeds) ->bool
func discord.GatewayEvent.complete_http(layout:Components) ->bool
```

EN · Wait for the one allowed edit of the deferred reply. Supports text, embeds and Components V2.
ES · Espera la edición de la respuesta diferida. Admite texto, embeds y Components V2.

```tripol
import tripol.discord

func result(event:discord.GatewayEvent)->bool {
 panel=discord.components()
 panel.text("# Status")
 return event.complete_http(panel)
}
```

### discord.GatewayEvent.queue_http

```tripol
func discord.GatewayEvent.queue_http(message:string) ->bool
func discord.GatewayEvent.queue_http(embed:Embed) ->bool
func discord.GatewayEvent.queue_http(layout:Components) ->bool
```

EN · Queue a single edit with text, an embed or Components V2.
ES · Encola una sola edición con texto, un embed o Components V2.

```tripol
import tripol.discord

func result(event:discord.GatewayEvent)->bool {
 panel=discord.components()
 panel.text("# Status")
 return event.queue_http(panel)
}
```

### discord.GatewayEvent.http_delivered

```tripol
func discord.GatewayEvent.http_delivered() ->bool
```

EN · Check whether a queued Discord edit succeeded.
ES · Comprueba si se completó una edición de Discord.

```tripol
import tripol.discord

ev=discord.GatewayEvent("TRIPOL_HTTP_DELIVERY:status",0,"","","","{\"receipt\":7,\"ok\":true}")
show ev.http_delivered()
```

```output
true
```

### discord.Interaction.defer

```tripol
func discord.Interaction.defer(ephemeral=false) ->string
```

EN · Acknowledge an interaction for a later response.
ES · Confirma una interacción para responder más tarde.

```tripol
import tripol.discord

ctx=discord.Interaction(3,"hola","123","456","789","123","567","{\"values\":[\"42\",\"43\"]}",true)
show ctx.defer(true)
```

```output
{"type":5,"data":{"flags":64}}
```

### discord.Interaction.ack

```tripol
func discord.Interaction.ack() ->string
```

EN · Acknowledge a component interaction on its existing message.
ES · Confirma la interacción de un componente sobre su mensaje.

```tripol
import tripol.discord

ctx=discord.Interaction(3,"hola","123","456","789","123","567","{\"values\":[\"42\",\"43\"]}",true)
show ctx.ack()
```

```output
{"type":6}
```

### discord.Interaction.reply_components

```tripol
func discord.Interaction.reply_components(layout:Components,ephemeral=false) ->string
```

EN · Build an initial reply containing a V2 layout.
ES · Construye una respuesta inicial con componentes V2.

```tripol
import tripol.discord

ctx=discord.Interaction(3,"hola","123","456","789","123","567","{\"values\":[\"42\",\"43\"]}",true)
layout=discord.components()
layout.text("Hola")
show len(ctx.reply_components(layout,true))>0
```

```output
true
```

### discord.Interaction.update_components

```tripol
func discord.Interaction.update_components(layout:Components) ->string
```

EN · Update the source message with a V2 layout.
ES · Actualiza el mensaje de origen con componentes V2.

```tripol
import tripol.discord

ctx=discord.Interaction(3,"hola","123","456","789","123","567","{\"values\":[\"42\",\"43\"]}",true)
layout=discord.components()
layout.text("Hola")
show len(ctx.update_components(layout))>0
```

```output
true
```

### discord.Interaction.option

```tripol
func discord.Interaction.option(name:string) ->string
```

EN · Read a raw JSON command option, including inside a selected subcommand.
ES · Lee una opción como JSON, incluso dentro del subcomando seleccionado.

```tripol
import tripol.discord

ctx=discord.Interaction(2,"hola","123","456","789","123","567","{\"options\":[{\"name\":\"text\",\"value\":\"Ana\"}]}",false)
show ctx.option("text")
```

```output
"Ana"
```

### discord.Interaction.command_group

```tripol
func discord.Interaction.command_group() ->string
```

EN · Read the selected slash subcommand group name.
ES · Lee el nombre del grupo de subcomandos seleccionado.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":4,\"data\":{\"type\":1,\"name\":\"order\",\"options\":[{\"type\":2,\"name\":\"drinks\",\"options\":[{\"type\":1,\"name\":\"find\",\"options\":[{\"name\":\"query\",\"type\":3,\"value\":\"ca\",\"focused\":true}]}]}]}}","aorder")
show ctx.command_group()
```

```output
drinks
```

### discord.Interaction.subcommand

```tripol
func discord.Interaction.subcommand() ->string
```

EN · Read a selected slash subcommand, including a grouped subcommand.
ES · Lee el subcomando slash seleccionado, incluso dentro de un grupo.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":4,\"data\":{\"type\":1,\"name\":\"order\",\"options\":[{\"type\":2,\"name\":\"drinks\",\"options\":[{\"type\":1,\"name\":\"find\",\"options\":[{\"name\":\"query\",\"type\":3,\"value\":\"ca\",\"focused\":true}]}]}]}}","aorder")
show ctx.subcommand()
```

```output
find
```

### discord.Interaction.focused

```tripol
func discord.Interaction.focused() ->string
```

EN · Read the option name currently being filled during autocomplete.
ES · Lee el nombre de la opción que se está rellenando.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":4,\"data\":{\"type\":1,\"name\":\"order\",\"options\":[{\"type\":2,\"name\":\"drinks\",\"options\":[{\"type\":1,\"name\":\"find\",\"options\":[{\"name\":\"query\",\"type\":3,\"value\":\"ca\",\"focused\":true}]}]}]}}","aorder")
show ctx.focused()
```

```output
query
```

### discord.Bot.bind_interaction

```tripol
func discord.Bot.bind_interaction(key:string,handler:func(Interaction)->string,definition="",guild_id="") ->bool
```

EN · Bind a callback to a protocol-prefixed route key.
ES · Asocia un callback a una clave con prefijo de protocolo.

```tripol
import tripol.discord

func answer(ctx:discord.Interaction)->string {return ctx.reply("Hola, "+ctx.option_text("text"),true)}
b=discord.bot()
show b.bind_interaction("shola",&answer)
```

```output
true
```

### discord.Interaction.can

```tripol
func discord.Interaction.can(permission:string) ->bool
```

EN · Check the effective member permissions supplied by Discord.
ES · Comprueba los permisos efectivos del miembro informados por Discord.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":2,\"guild_id\":\"123\",\"member\":{\"permissions\":\"8192\"},\"data\":{\"type\":2,\"target_id\":\"42\",\"resolved\":{\"users\":{\"42\":{\"id\":\"42\",\"username\":\"Ada\"}}}}}","uProfile")
show ctx.can("manage_messages"),ctx.can("kick_members")
```

```output
true false
```

### discord.Interaction.bot_can

```tripol
func discord.Interaction.bot_can(permission:string) ->bool
```

EN · Check the bot’s effective permission in the interaction’s channel.
ES · Comprueba el permiso efectivo del bot en el canal de la interacción.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":2,\"guild_id\":\"321\",\"app_permissions\":\"8192\"}","swork/")
show ctx.bot_can("MANAGE_MESSAGES")
```

```output
true
```

### discord.Bot.permission

```tripol
func discord.Bot.permission(name:string,permission:string,target_option="",guild_id="") ->bool
```

EN · Require effective permissions and check a moderation target when applicable.
ES · Exige permisos efectivos y comprueba el objetivo cuando corresponde.

```tripol
import tripol.discord

bot=discord.bot()
bot.slash("work","Earn points",func(ctx) {ctx.reply("Done",true)})
show bot.permission("work","MANAGE_MESSAGES")
```

```output
true
```

### discord.Bot.cooldown

```tripol
func discord.Bot.cooldown(name:string,seconds:int,scope="user",message="",guild_id="") ->bool
```

EN · Require a minimum interval between executions of a registered slash command.
ES · Exige un intervalo mínimo entre ejecuciones de un comando slash registrado.

```tripol
import tripol.discord

bot=discord.bot()
bot.slash("work","Earn points",func(ctx) {ctx.reply("Done",true)})
show bot.cooldown("work",60,"user","Try again in")
```

```output
true
```

### discord.Bot.restrict

```tripol
func discord.Bot.restrict(name:string,scope:string,id:string,guild_id="") ->bool
```

EN · Allow specific users, roles, channels or guilds to invoke a registered slash command.
ES · Permite que ciertos usuarios, roles, canales o servidores invoquen un comando slash registrado.

```tripol
import tripol.discord

bot=discord.bot()
bot.slash("work","Earn points",func(ctx) {ctx.reply("Done")})
show bot.restrict("work","channel","456")
```

```output
true
```

### discord.Interaction.has_role

```tripol
func discord.Interaction.has_role(id:string) ->bool
```

EN · Check whether the invoking member has a specified role.
ES · Comprueba si el miembro que invoca tiene un rol determinado.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":2,\"guild_id\":\"321\",\"member\":{\"roles\":[\"456\"]}}","swork/")
show ctx.has_role("456")
```

```output
true
```

### discord.Bot.persist_cooldowns

```tripol
func discord.Bot.persist_cooldowns(path:string) ->bool
```

EN · Save active cooldown reservations across restarts.
ES · Guarda las reservas de cooldown activas al reiniciar.

```tripol
import tripol.discord

bot=discord.bot()
bot.slash("work","Earn points",func(ctx) {ctx.reply("Done",true)})
show bot.persist_cooldowns("cooldowns.json")
```

```output
true
```

### discord.Interaction.can_moderate

```tripol
func discord.Interaction.can_moderate(target:string,permission:string) ->bool
```

EN · Check effective permissions, the owner and member role hierarchy against a target.
ES · Comprueba permisos efectivos, propietario y jerarquía frente a un objetivo.

```tripol
import tripol.discord

bot=discord.bot()
bot.slash("check","Verify role order",func(ctx) {ctx.reply(text_status(ctx.can_moderate("456","BAN_MEMBERS")),true)})
func text_status(allowed:bool)->string {if allowed {return "Allowed"};return "Denied"}
bot.start()
```

### discord.CooldownBucket.remaining

```tripol
func discord.CooldownBucket.remaining() ->int
```

EN · Query the seconds remaining for a specific cooldown bucket.
ES · Consulta los segundos restantes para un cooldown específico.

```tripol
import tripol.discord

bucket=discord.cooldown_bucket("work","user","456")
show bucket.remaining()
```

### discord.CooldownBucket.reset

```tripol
func discord.CooldownBucket.reset() ->bool
```

EN · Reset a cooldown for a specific scope and subject.
ES · Restablece un cooldown para un ámbito y sujeto específicos.

```tripol
import tripol.discord

bucket=discord.cooldown_bucket("work","user","456")
show bucket.reset()
```

### discord.Interaction.cooldown_remaining

```tripol
func discord.Interaction.cooldown_remaining() ->int
```

EN · Return the remaining time for the reserved bucket in seconds.
ES · Devuelve los segundos restantes de la reserva actual.

```tripol
import tripol.discord

bot=discord.bot()
bot.slash("work","Earn points",func(ctx) {ctx.reply(text(ctx.cooldown_remaining()))})
bot.cooldown("work",60)
bot.start()
```

### discord.Interaction.reset_cooldown

```tripol
func discord.Interaction.reset_cooldown() ->bool
```

EN · Reset the current interaction’s cooldown bucket.
ES · Restablece el cooldown de la interacción actual.

```tripol
import tripol.discord

bot=discord.bot()
bot.slash("work","Earn points",func(ctx) {show ctx.reset_cooldown();ctx.reply("Done")})
bot.cooldown("work",60)
bot.start()
```

### discord.Bot.slash

```tripol
func discord.Bot.slash(name:string,description:string,handler:func(Interaction)->string,guild_id="",default_permissions="") ->bool
```

EN · Register a typed slash command in a global or guild scope.
ES · Registra un comando slash tipado global o por servidor.

```tripol
import tripol.discord

func answer(ctx:discord.Interaction)->string {return ctx.reply("Hola, "+ctx.option_text("text"),true)}
b=discord.bot()
b.slash("hola","Saluda",&answer)
show b.preview_interaction("{\"op\":0,\"t\":\"INTERACTION_CREATE\",\"d\":{\"id\":\"123\",\"token\":\"fixture-token\",\"type\":2,\"data\":{\"type\":1,\"name\":\"hola\",\"options\":[{\"type\":3,\"name\":\"text\",\"value\":\"Ana\"}]}}}")
```

```output
{"type":4,"data":{"content":"Hola, Ana","flags":64,"allowed_mentions":{"parse":[]}}}
```

### discord.Bot.slash_with_options

```tripol
func discord.Bot.slash_with_options(name:string,description:string,handler:func(Interaction)->string,options:SlashOptions,guild_id="",default_permissions="") ->bool
```

EN · Register a slash command with a typed option schema.
ES · Registra un comando slash con opciones tipadas.

```tripol
import tripol.discord

func answer(ctx:discord.Interaction)->string {return ctx.reply("Hola, "+ctx.option_text("text"),true)}
b=discord.bot()
opts=discord.slash_options()
opts.add("text","Nombre","string",true)
b.slash_with_options("hola","Saluda",&answer,opts,"123")
show b.preview_interaction("{\"op\":0,\"t\":\"INTERACTION_CREATE\",\"d\":{\"id\":\"123\",\"token\":\"fixture-token\",\"type\":2,\"data\":{\"type\":1,\"name\":\"hola\",\"guild_id\":\"123\",\"options\":[{\"type\":3,\"name\":\"text\",\"value\":\"Ana\"}]}}}")
```

```output
{"type":4,"data":{"content":"Hola, Ana","flags":64,"allowed_mentions":{"parse":[]}}}
```

### discord.Bot.user_menu

```tripol
func discord.Bot.user_menu(name:string,handler:func(Interaction)->string,guild_id="",default_permissions="") ->bool
```

EN · Register a typed user context menu.
ES · Registra un menú contextual de usuario tipado.

```tripol
import tripol.discord

func selected(ctx) { ctx.reply("ID: "+ctx.target_id(),true) }
bot=discord.bot()
show bot.user_menu("Ver perfil",selected,"123","8192")
```

```output
true
```

### discord.Bot.message_menu

```tripol
func discord.Bot.message_menu(name:string,handler:func(Interaction)->string,guild_id="",default_permissions="") ->bool
```

EN · Register a typed message context menu.
ES · Registra un menú contextual de mensaje tipado.

```tripol
import tripol.discord

func selected(ctx) { ctx.reply("ID: "+ctx.target_id(),true) }
bot=discord.bot()
show bot.message_menu("Ver mensaje",selected)
```

```output
true
```

### discord.Interaction.target_id

```tripol
func discord.Interaction.target_id() ->string
```

EN · Return the selected Discord user or message ID.
ES · Devuelve el ID del usuario o mensaje seleccionado.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":2,\"data\":{\"type\":2,\"target_id\":\"42\",\"resolved\":{\"users\":{\"42\":{\"id\":\"42\",\"username\":\"Ada\"}}}}}","uPerfil/")
show ctx.target_id()
```

```output
42
```

### discord.Interaction.target

```tripol
func discord.Interaction.target() ->string
```

EN · Read the selected user or message from the resolved interaction data.
ES · Lee el usuario o mensaje seleccionado de los datos resueltos.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":2,\"data\":{\"type\":2,\"target_id\":\"42\",\"resolved\":{\"users\":{\"42\":{\"id\":\"42\",\"username\":\"Ada\"}}}}}","uPerfil/")
show ctx.target()
```

```output
{"id":"42","username":"Ada"}
```

### discord.Interaction.target_username

```tripol
func discord.Interaction.target_username() ->string
```

EN · Read the username selected by a user context menu.
ES · Lee el nombre de usuario seleccionado en un menú de usuario.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":2,\"guild_id\":\"123\",\"member\":{\"permissions\":\"8192\"},\"data\":{\"type\":2,\"target_id\":\"42\",\"resolved\":{\"users\":{\"42\":{\"id\":\"42\",\"username\":\"Ada\"}}}}}","uProfile")
show ctx.target_username()
```

```output
Ada
```

### discord.Interaction.target_content

```tripol
func discord.Interaction.target_content() ->string
```

EN · Read the text selected by a message context menu.
ES · Lee el texto seleccionado en un menú de mensaje.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":2,\"data\":{\"type\":3,\"target_id\":\"42\",\"resolved\":{\"messages\":{\"42\":{\"id\":\"42\",\"content\":\"Hola\"}}}}}","pQuote")
show ctx.target_content()
```

```output
Hola
```

### discord.Bot.on_button

```tripol
func discord.Bot.on_button(id:string,handler:func(Interaction)->string) ->bool
```

EN · Register a handler for a custom button ID.
ES · Registra un manejador para el ID de un botón.

```tripol
import tripol.discord

func answer(ctx:discord.Interaction)->string {return ctx.reply("Hola, "+ctx.option_text("text"),true)}
b=discord.bot()
show b.on_button("confirm",&answer)
```

```output
true
```

### discord.Bot.on_select

```tripol
func discord.Bot.on_select(id:string,handler:func(Interaction)->string) ->bool
```

EN · Register a handler for a custom select ID.
ES · Registra un manejador para el ID de un selector.

```tripol
import tripol.discord

func answer(ctx:discord.Interaction)->string {return ctx.reply("Hola, "+ctx.option_text("text"),true)}
b=discord.bot()
show b.on_select("choice",&answer)
```

```output
true
```

### discord.Bot.on_modal

```tripol
func discord.Bot.on_modal(id:string,handler:func(Interaction)->string) ->bool
```

EN · Register a handler for a submitted modal ID.
ES · Registra un manejador para el ID de un formulario enviado.

```tripol
import tripol.discord

func answer(ctx:discord.Interaction)->string {return ctx.reply("Hola, "+ctx.option_text("text"),true)}
b=discord.bot()
show b.on_modal("sample",&answer)
```

```output
true
```

### discord.Bot.on_autocomplete

```tripol
func discord.Bot.on_autocomplete(name:string,handler:func(Interaction)->string,guild_id="") ->bool
```

EN · Register an autocomplete handler for a global or server command.
ES · Registra un callback de autocompletado global o por servidor.

```tripol
import tripol.discord

func suggest(ctx:discord.Interaction)->string {
    choices=discord.command_choices()
    choices.add("Café","cafe")
    return ctx.autocomplete(choices)
}
b=discord.bot()
b.on_autocomplete("order",&suggest)
show b.preview_interaction("{\"op\":0,\"t\":\"INTERACTION_CREATE\",\"d\":{\"type\":4,\"data\":{\"type\":1,\"name\":\"order\",\"options\":[{\"type\":2,\"name\":\"drinks\",\"options\":[{\"type\":1,\"name\":\"find\",\"options\":[{\"name\":\"query\",\"type\":3,\"value\":\"ca\",\"focused\":true}]}]}]}}}")
```

```output
{"type":8,"data":{"choices":[{"name":"Café","value":"cafe"}]}}
```

### discord.Bot.preview_interaction

```tripol
func discord.Bot.preview_interaction(event:string) ->string
```

EN · Execute a typed interaction callback without connecting.
ES · Ejecuta un callback tipado de interacción sin conexión.

```tripol
import tripol.discord

func answer(ctx:discord.Interaction)->string {return ctx.reply("Hola, "+ctx.option_text("text"),true)}
b=discord.bot()
b.slash("hola","Saluda",&answer)
show b.preview_interaction("{\"op\":0,\"t\":\"INTERACTION_CREATE\",\"d\":{\"id\":\"123\",\"token\":\"fixture-token\",\"type\":2,\"data\":{\"type\":1,\"name\":\"hola\",\"options\":[{\"type\":3,\"name\":\"text\",\"value\":\"Ana\"}]}}}")
```

```output
{"type":4,"data":{"content":"Hola, Ana","flags":64,"allowed_mentions":{"parse":[]}}}
```

### discord.Interaction.option_text

```tripol
func discord.Interaction.option_text(name:string) ->string
```

EN · Decode a string option from the interaction.
ES · Decodifica una opción de texto de la interacción.

```tripol
import tripol.discord

ctx=discord.Interaction(2,"hola","123","456","789","123","567","{\"options\":[{\"name\":\"text\",\"value\":\"Ana\"}]}",false)
show ctx.option_text("text")
```

```output
Ana
```

### discord.Interaction.values

```tripol
func discord.Interaction.values() ->string_list
```

EN · Return submitted select values or entity IDs.
ES · Devuelve los valores o IDs seleccionados.

```tripol
import tripol.discord

ctx=discord.Interaction(3,"hola","123","456","789","123","567","{\"values\":[\"42\",\"43\"]}",true)
values=ctx.values()
show values[0],values[1]
```

```output
42 43
```

### discord.Interaction.field

```tripol
func discord.Interaction.field(id:string) ->string
```

EN · Read the decoded text of a submitted input.
ES · Lee el texto decodificado de un campo enviado.

```tripol
import tripol.discord

ctx=discord.Interaction(5,"hola","123","456","789","123","567","{\"components\":[{\"type\":18,\"component\":{\"custom_id\":\"topic\",\"value\":\"Hola\"}},{\"type\":18,\"component\":{\"custom_id\":\"file\",\"values\":[\"42\"]}}]}",false)
show ctx.field("topic")
```

```output
Hola
```

### discord.Modal.add_label

```tripol
func discord.Modal.add_label(id:string,label:string,component:string,description="") ->bool
```

EN · Wrap a serialized form field in a Label component.
ES · Envuelve un campo serializado en un componente Label.

```tripol
import tripol.discord

form=discord.modal("sample","Cuéntanos")
show form.add_label("topic","Tema","{\"type\":4,\"custom_id\":\"topic\",\"style\":1}")
```

```output
true
```

### discord.Modal.text

```tripol
func discord.Modal.text(id:string,label:string,style=1,required=true,min_length=0,max_length=4000,placeholder="",value="",description="") ->bool
```

EN · Add a single-line or paragraph text input.
ES · Añade un campo de texto de una línea o de párrafo.

```tripol
import tripol.discord

form=discord.modal("sample","Cuéntanos")
show form.text("topic","Tema",2,true,2,4000)
```

```output
true
```

### discord.Modal.payload

```tripol
func discord.Modal.payload() ->string
```

EN · Build the modal JSON payload.
ES · Genera el JSON del formulario.

```tripol
import tripol.discord

form=discord.modal("sample","Cuéntanos")
form.text("topic","Tema")
show len(form.payload())>0
```

```output
true
```

### discord.Interaction.open_modal

```tripol
func discord.Interaction.open_modal(form:Modal) ->string
```

EN · Build the response that displays a modal.
ES · Construye la respuesta que abre un formulario.

```tripol
import tripol.discord

ctx=discord.Interaction(3,"hola","123","456","789","123","567","{\"values\":[\"42\",\"43\"]}",true)
form=discord.modal("sample","Cuéntanos")
form.text("topic","Tema")
show len(ctx.open_modal(form))>0
```

```output
true
```

### discord.Select.placeholder

```tripol
func discord.Select.placeholder(value:string) ->bool
```

EN · Set the empty-state text of a select menu.
ES · Define el texto inicial de un selector.

```tripol
import tripol.discord

menu=discord.select("choice","string",0,1)
show menu.placeholder("Elige un color")
```

```output
true
```

### discord.Select.option

```tripol
func discord.Select.option(label:string,value:string,description="",selected=false,emoji="") ->bool
```

EN · Add a label and value to a String Select.
ES · Añade una etiqueta y un valor a un selector de texto.

```tripol
import tripol.discord

menu=discord.select("choice","string",0,1)
show menu.option("Azul","b","Un color")
```

```output
true
```

### discord.Select.disable

```tripol
func discord.Select.disable(disabled=true) ->bool
```

EN · Disable or enable a select menu in a message.
ES · Deshabilita o habilita un selector en un mensaje.

```tripol
import tripol.discord

menu=discord.select("status")
menu.option("Ready","ready","",false,"✅")
show menu.disable()
```

```output
true
```

### discord.Select.default_id

```tripol
func discord.Select.default_id(id:string,kind:string) ->bool
```

EN · Add a default entity to an auto-populated select.
ES · Añade una entidad predeterminada a un selector automático.

```tripol
import tripol.discord

menu=discord.select("people","user")
show menu.default_id("123","user")
```

```output
true
```

### discord.Select.channels

```tripol
func discord.Select.channels(kinds:ints) ->bool
```

EN · Limit the channel types shown in a Channel Select.
ES · Limita los tipos de canal de un selector de canales.

```tripol
import tripol.discord

menu=discord.select("room","channel")
allowed=ints(1)
allowed[0]=2
show menu.channels(allowed)
```

```output
true
```

### discord.Select.payload

```tripol
func discord.Select.payload() ->string
```

EN · Build the complete JSON for a select component.
ES · Genera el JSON completo de un selector.

```tripol
import tripol.discord

menu=discord.select("choice","string",0,1)
menu.option("Azul","b")
show len(menu.payload())>0
```

```output
true
```

### discord.Components.select

```tripol
func discord.Components.select(menu:Select) ->bool
```

EN · Add a select menu as one action row.
ES · Añade un selector en una fila.

```tripol
import tripol.discord

menu=discord.select("choice","string",0,1)
menu.option("Azul","b")
layout=discord.components()
show layout.select(menu)
```

```output
true
```

### discord.Modal.select

```tripol
func discord.Modal.select(label:string,menu:Select,required=true,description="") ->bool
```

EN · Add a select menu to a form label.
ES · Añade un selector a una etiqueta de formulario.

```tripol
import tripol.discord

menu=discord.select("choice","string",0,1)
menu.option("Azul","b")
form=discord.modal("sample","Cuéntanos")
show form.select("Color",menu,false)
```

```output
true
```

### discord.Modal.help_text

```tripol
func discord.Modal.help_text(content:string) ->bool
```

EN · Add explanatory Text Display content to a form.
ES · Añade texto de ayuda a un formulario.

```tripol
import tripol.discord

form=discord.modal("sample","Cuéntanos")
show form.help_text("Cuéntanos más")
```

```output
true
```

### discord.Embed.author

```tripol
func discord.Embed.author(name:string,url="",icon_url="") ->bool
```

EN · Set an author name, link and icon.
ES · Define el nombre, el enlace y el icono del autor.

```tripol
import tripol.discord

e=discord.embed()
e.title("Hola")
show e.author("Ada","https://example.org","https://example.org/icon.png")
```

```output
true
```

### discord.Embed.timestamp

```tripol
func discord.Embed.timestamp(value:string) ->bool
```

EN · Set an RFC 3339 embed timestamp.
ES · Define la fecha del embed mediante RFC 3339.

```tripol
import tripol.discord

e=discord.embed()
e.title("Hola")
show e.timestamp("2028-02-29T10:15:30Z")
```

```output
true
```

### discord.Embeds.add

```tripol
func discord.Embeds.add(embed:Embed) ->bool
```

EN · Append an embed and enforce the combined text budget.
ES · Añade un embed y valida el límite de texto combinado.

```tripol
import tripol.discord

e=discord.embed()
e.title("Hola")
batch=discord.embeds()
show batch.add(e)
```

```output
true
```

### discord.Embeds.payload

```tripol
func discord.Embeds.payload() ->string
```

EN · Build the message payload for multiple traditional embeds.
ES · Genera el JSON de un mensaje con varios embeds.

```tripol
import tripol.discord

e=discord.embed()
e.title("Hola")
batch=discord.embeds()
batch.add(e)
show len(batch.payload())>0
```

```output
true
```

### discord.Embeds.send

```tripol
func discord.Embeds.send(channel_id:string) ->bool
```

EN · Send a batch of embeds to a channel.
ES · Envía un lote de embeds a un canal.

```tripol
import tripol.discord

e=discord.embed()
e.title("Hola")
batch=discord.embeds()
batch.add(e)
batch.send("123")
```

### discord.Embeds.send_files

```tripol
func discord.Embeds.send_files(channel_id:string,paths:string_list) ->string
```

EN · Publish an embed batch and attached files.
ES · Publica un lote de embeds y sus archivos adjuntos.

```tripol
import tripol.discord

embed=discord.embed()
embed.image(discord.attachment_url("photo.png"))
batch=discord.embeds()
batch.add(embed)
show batch.send_files("123",list(["photo.png"]))
```

### discord.Interaction.reply_embeds

```tripol
func discord.Interaction.reply_embeds(batch:Embeds,ephemeral=false) ->string
```

EN · Build an initial reply containing a traditional embed batch.
ES · Construye una respuesta inicial con un lote de embeds tradicionales.

```tripol
import tripol.discord

ctx=discord.Interaction(3,"hola","123","456","789","123","567","{\"values\":[\"42\",\"43\"]}",true)
e=discord.embed()
e.title("Hola")
batch=discord.embeds()
batch.add(e)
show len(ctx.reply_embeds(batch,true))>0
```

```output
true
```

### discord.SlashOptions.add

```tripol
func discord.SlashOptions.add(name:string,description:string,kind="string",required=false,autocomplete=false) ->bool
```

EN · Add a typed flat slash option with optional requiredness.
ES · Añade una opción slash tipada y permite marcarla requerida.

```tripol
import tripol.discord

opts=discord.slash_options()
show opts.add("text","Nombre","string",true)
```

```output
true
```

### discord.SlashOptions.subcommand

```tripol
func discord.SlashOptions.subcommand(name:string,description:string,options:SlashOptions) ->bool
```

EN · Add a subcommand with its argument schema.
ES · Añade un subcomando con su esquema de argumentos.

```tripol
import tripol.discord

arguments=discord.slash_options()
arguments.add("query","Qué buscar","string",true,true)
commands=discord.slash_options()
show commands.subcommand("find","Busca",arguments)
```

```output
true
```

### discord.SlashOptions.group

```tripol
func discord.SlashOptions.group(name:string,description:string,subcommands:SlashOptions) ->bool
```

EN · Add a group containing one or more subcommands.
ES · Añade un grupo con uno o más subcomandos.

```tripol
import tripol.discord

arguments=discord.slash_options()
arguments.add("query","Qué buscar","string",true,true)
commands=discord.slash_options()
commands.subcommand("find","Busca",arguments)
root=discord.slash_options()
show root.group("drinks","Bebidas",commands)
```

```output
true
```

### discord.SlashOptions.choose

```tripol
func discord.SlashOptions.choose(name:string,description:string,choices:CommandChoices,required=false) ->bool
```

EN · Add a fixed text or integer choice option.
ES · Añade una opción con elecciones fijas de texto o de entero.

```tripol
import tripol.discord

choices=discord.command_choices()
choices.integer("Diez",10)
arguments=discord.slash_options()
show arguments.choose("limit","Límite",choices)
```

```output
true
```

### discord.SlashOptions.payload

```tripol
func discord.SlashOptions.payload() ->string
```

EN · Serialize the declared command options.
ES · Serializa las opciones declaradas del comando.

```tripol
import tripol.discord

opts=discord.slash_options()
opts.add("text","Nombre","string",true)
show len(opts.payload())>2
```

```output
true
```

### discord.CommandChoices.add

```tripol
func discord.CommandChoices.add(label:string,value:string) ->bool
```

EN · Add a text value and its displayed label.
ES · Añade un valor de texto con su etiqueta visible.

```tripol
import tripol.discord

choices=discord.command_choices()
show choices.add("Café","cafe")
```

```output
true
```

### discord.CommandChoices.integer

```tripol
func discord.CommandChoices.integer(label:string,value:int) ->bool
```

EN · Add an integer value and its displayed label.
ES · Añade un valor entero con su etiqueta visible.

```tripol
import tripol.discord

choices=discord.command_choices()
show choices.integer("Diez",10)
```

```output
true
```

### discord.CommandChoices.number

```tripol
func discord.CommandChoices.number(label:string,value:string) ->bool
```

EN · Add a fractional choice from decimal text.
ES · Añade una elección fraccionaria a partir de texto decimal.

```tripol
import tripol.discord

choices=discord.command_choices()
choices.number("Half","0.5")
show choices.payload()
```

```output
[{"name":"Half","value":0.5}]
```

### discord.CommandChoices.payload

```tripol
func discord.CommandChoices.payload() ->string
```

EN · Serialize a list of choices as Discord JSON.
ES · Serializa una lista de elecciones en el JSON de Discord.

```tripol
import tripol.discord

choices=discord.command_choices()
choices.integer("Diez",10)
show choices.payload()
```

```output
[{"name":"Diez","value":10}]
```

### discord.Interaction.autocomplete

```tripol
func discord.Interaction.autocomplete(choices:CommandChoices) ->string
```

EN · Build the type-8 callback response from matching choices.
ES · Genera una respuesta de autocompletado tipo 8 con elecciones compatibles.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":4,\"data\":{\"type\":1,\"name\":\"order\",\"options\":[{\"type\":2,\"name\":\"drinks\",\"options\":[{\"type\":1,\"name\":\"find\",\"options\":[{\"name\":\"query\",\"type\":3,\"value\":\"ca\",\"focused\":true}]}]}]}}","aorder")
choices=discord.command_choices()
choices.add("Café","cafe")
show ctx.autocomplete(choices)
```

```output
{"type":8,"data":{"choices":[{"name":"Café","value":"cafe"}]}}
```

### discord.Interaction.field_data

```tripol
func discord.Interaction.field_data(id:string) ->string
```

EN · Read the submitted value array of a select or file upload.
ES · Lee el arreglo enviado por un selector o un campo de archivos.

```tripol
import tripol.discord

ctx=discord.Interaction(5,"hola","123","456","789","123","567","{\"components\":[{\"type\":18,\"component\":{\"custom_id\":\"topic\",\"value\":\"Hola\"}},{\"type\":18,\"component\":{\"custom_id\":\"file\",\"values\":[\"42\"]}}]}",false)
show ctx.field_data("file")
```

```output
["42"]
```

### discord.Interaction.has_field

```tripol
func discord.Interaction.has_field(id:string) ->bool
```

EN · Check whether a field was submitted, including when empty.
ES · Comprueba si se envió un campo, incluso vacío.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":5,\"data\":{\"components\":[{\"type\":18,\"component\":{\"type\":4,\"custom_id\":\"name\",\"value\":\"\"}},{\"type\":18,\"component\":{\"type\":6,\"custom_id\":\"roles\",\"values\":[\"100\",\"200\"]}},{\"type\":18,\"component\":{\"type\":19,\"custom_id\":\"file\",\"values\":[\"42\"]}}],\"resolved\":{\"attachments\":{\"42\":{\"id\":\"42\",\"filename\":\"report.pdf\",\"url\":\"https://example.com/report.pdf\",\"size\":42,\"content_type\":\"application/pdf\"}}}}}","mFeedback")
show ctx.has_field("name"),ctx.has_field("missing")
```

```output
true false
```

### discord.Interaction.field_values

```tripol
func discord.Interaction.field_values(id:string) ->string_list
```

EN · Read the selected values as a string list.
ES · Lee los valores seleccionados como una lista de cadenas.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":5,\"data\":{\"components\":[{\"type\":18,\"component\":{\"type\":4,\"custom_id\":\"name\",\"value\":\"\"}},{\"type\":18,\"component\":{\"type\":6,\"custom_id\":\"roles\",\"values\":[\"100\",\"200\"]}},{\"type\":18,\"component\":{\"type\":19,\"custom_id\":\"file\",\"values\":[\"42\"]}}],\"resolved\":{\"attachments\":{\"42\":{\"id\":\"42\",\"filename\":\"report.pdf\",\"url\":\"https://example.com/report.pdf\",\"size\":42,\"content_type\":\"application/pdf\"}}}}}","mFeedback")
roles=ctx.field_values("roles")
show roles[0],roles[1]
```

```output
100 200
```

### discord.Interaction.field_attachment

```tripol
func discord.Interaction.field_attachment(id:string,index=0) ->UploadedFile
```

EN · Read the metadata of an uploaded file by field and index.
ES · Lee los metadatos de un archivo subido por campo e índice.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":5,\"data\":{\"components\":[{\"type\":18,\"component\":{\"type\":4,\"custom_id\":\"name\",\"value\":\"\"}},{\"type\":18,\"component\":{\"type\":6,\"custom_id\":\"roles\",\"values\":[\"100\",\"200\"]}},{\"type\":18,\"component\":{\"type\":19,\"custom_id\":\"file\",\"values\":[\"42\"]}}],\"resolved\":{\"attachments\":{\"42\":{\"id\":\"42\",\"filename\":\"report.pdf\",\"url\":\"https://example.com/report.pdf\",\"size\":42,\"content_type\":\"application/pdf\"}}}}}","mFeedback")
file=ctx.field_attachment("file")
show file.filename,file.size
```

```output
report.pdf 42
```

### discord.Modal.file

```tripol
func discord.Modal.file(id:string,label:string,minimum=1,maximum=1,required=true,description="") ->bool
func discord.Modal.file(id:string,label:string,types:string_list,minimum=1,maximum=1,required=true,description="") ->bool
```

EN · Add an input for files submitted by the user.
ES · Añade un campo para archivos enviados por el usuario.

```tripol
import tripol.discord

form=discord.modal("sample","Cuéntanos")
show form.file("file","Adjunto",0,2,false)
```

```output
true
```

### discord.Buttons.button

```tripol
func discord.Buttons.button(label:string,id:string,style=1,disabled=false,emoji="") ->bool
func discord.Buttons.button(label:string,id:string,style:string,disabled=false,emoji="") ->bool
```

EN · Add a custom button to a multi-button row.
ES · Añade un botón personalizado a una fila.

```tripol
import tripol.discord

buttons=discord.button_row()
show buttons.button("Aceptar","confirm",3)
```

```output
true
```

### discord.Buttons.link

```tripol
func discord.Buttons.link(label:string,url:string,disabled=false,emoji="") ->bool
```

EN · Add a link button to a multi-button row.
ES · Añade un botón de enlace a una fila.

```tripol
import tripol.discord

buttons=discord.button_row()
show buttons.link("Docs","https://example.org/docs")
```

```output
true
```

### discord.Buttons.premium

```tripol
func discord.Buttons.premium(sku_id:string,disabled=false) ->bool
```

EN · Add an SKU button to a row without a custom ID.
ES · Añade a una fila un botón de SKU sin ID personalizado.

```tripol
import tripol.discord

row=discord.button_row()
show row.premium("123456")
```

```output
true
```

### discord.Buttons.disable

```tripol
func discord.Buttons.disable(id:string,disabled=true) ->bool
```

EN · Disable or enable a button in a row by its custom ID.
ES · Deshabilita o habilita un botón de la fila por su ID.

```tripol
import tripol.discord

row=discord.button_row()
row.button("Done","done","success",false,"✅")
show row.disable("done")
```

```output
true
```

### discord.Components.row

```tripol
func discord.Components.row(buttons:Buttons) ->bool
```

EN · Add a group of buttons and validate its custom IDs.
ES · Añade un grupo de botones y valida sus IDs.

```tripol
import tripol.discord

buttons=discord.button_row()
buttons.button("Aceptar","confirm",1)
layout=discord.components()
show layout.row(buttons)
```

```output
true
```

### discord.Modal.choice_group

```tripol
func discord.Modal.choice_group(label:string,menu:Select,radio:bool,required:bool,description="") ->bool
```

EN · Build a radio or checkbox group from manually specified options.
ES · Construye un grupo de opción única o de casillas con opciones definidas.

```tripol
import tripol.discord

form=discord.modal("colors","Colores")
menu=discord.select("color")
menu.option("Azul","blue")
menu.option("Rojo","red")
show form.choice_group("Color",menu,true,true)
```

```output
true
```

### discord.Modal.radio

```tripol
func discord.Modal.radio(label:string,menu:Select,required=true,description="") ->bool
```

EN · Add a Radio Group with one selected option.
ES · Añade un grupo de opción única.

```tripol
import tripol.discord

form=discord.modal("colors","Colores")
menu=discord.select("color")
menu.option("Azul","blue")
menu.option("Rojo","red")
show form.radio("Color",menu)
```

```output
true
```

### discord.Modal.checkbox_group

```tripol
func discord.Modal.checkbox_group(label:string,menu:Select,required=true,description="") ->bool
```

EN · Add a Checkbox Group with multiple options.
ES · Añade un grupo de casillas con varias opciones.

```tripol
import tripol.discord

form=discord.modal("colors","Colores")
menu=discord.select("color")
menu.option("Azul","blue")
menu.option("Rojo","red")
show form.checkbox_group("Colores",menu)
```

```output
true
```

### discord.Modal.checkbox

```tripol
func discord.Modal.checkbox(id:string,label:string,checked=false,description="") ->bool
```

EN · Add a single checkbox with an optional default.
ES · Añade una casilla individual con un valor predeterminado opcional.

```tripol
import tripol.discord

form=discord.modal("colors","Colores")
show form.checkbox("agree","Acepto",true)
```

```output
true
```

### discord.Interaction.checked

```tripol
func discord.Interaction.checked(id:string) ->bool
```

EN · Read the submitted value of a checkbox.
ES · Lee el valor enviado de una casilla.

```tripol
import tripol.discord

ctx=discord.Interaction(5,"form","","","","","","{\"components\":[{\"type\":18,\"component\":{\"type\":23,\"custom_id\":\"agree\",\"value\":true}}]}",false)
show ctx.checked("agree")
```

```output
true
```

### discord.Interaction.respond

```tripol
func discord.Interaction.respond(body:string) ->bool
```

EN · Send the initial response once before continuing in a connected handler.
ES · Envía la respuesta inicial una sola vez antes de continuar en un callback conectado.

```tripol
import tripol.discord

func report(ctx:discord.Interaction)->string {
    if ctx.respond(ctx.defer(true)) {
        ctx.edit_reply("Informe listo")
    }
    return ""
}
bot=discord.bot()
bot.slash("informe","Prepara un informe",&report)
bot.start()
```

### discord.Interaction.edit_response

```tripol
func discord.Interaction.edit_response(body:string) ->bool
```

EN · Edit the original interaction reply with a Discord message payload.
ES · Edita la respuesta original de la interacción con un payload de mensaje de Discord.

```tripol
import tripol.discord

func report(ctx:discord.Interaction)->string {
    if ctx.respond(ctx.defer(true)) {
        ctx.edit_response(discord.interaction_message("Informe listo"))
    }
    return ""
}
bot=discord.bot()
bot.slash("informe","Prepara un informe",&report)
bot.start()
```

### discord.Interaction.edit_reply

```tripol
func discord.Interaction.edit_reply(content:string) ->bool
```

EN · Fill a deferred response or update the text of the original reply.
ES · Completa una respuesta diferida o actualiza el texto de la respuesta original.

```tripol
import tripol.discord

func report(ctx:discord.Interaction)->string {
    if ctx.respond(ctx.defer(true)) {
        ctx.edit_reply("Informe listo")
    }
    return ""
}
bot=discord.bot()
bot.slash("informe","Prepara un informe",&report)
bot.start()
```

### discord.Interaction.followup

```tripol
func discord.Interaction.followup(content:string,ephemeral=false) ->string
```

EN · Send a text follow-up and return its message ID, or empty text on failure.
ES · Envía un seguimiento de texto y devuelve el ID del mensaje, o una cadena vacía si falla.

```tripol
import tripol.discord

func report(ctx:discord.Interaction)->string {
    if ctx.respond(ctx.reply("Procesado",true)) {
        show ctx.followup("Informe listo", true)
    }
    return ""
}
bot=discord.bot()
bot.slash("informe","Prepara un informe",&report)
bot.start()
```

### discord.Interaction.edit_followup_payload

```tripol
func discord.Interaction.edit_followup_payload(message_id:string,body:string) ->bool
```

EN · Edit a follow-up with a message payload.
ES · Edita un seguimiento con un payload de mensaje.

```tripol
import tripol.discord

func reply(ctx) {
    if ctx.respond(ctx.reply("Hola", true)) {
        id=ctx.followup("Mensaje")
        if id!="" {
            ctx.edit_followup_payload(id,discord.interaction_message("Actualizado"))
        }
    }
    return ""
}
bot=discord.bot()
bot.slash("hola","Saluda",reply)
bot.start()
```

### discord.Interaction.edit_followup

```tripol
func discord.Interaction.edit_followup(message_id:string,content:string) ->bool
```

EN · Edit the text of an interaction follow-up.
ES · Edita el texto de un seguimiento de interacción.

```tripol
import tripol.discord

func reply(ctx) {
    if ctx.respond(ctx.reply("Hola", true)) {
        id=ctx.followup("Mensaje")
        if id!="" {
            ctx.edit_followup(id,"Actualizado")
        }
    }
    return ""
}
bot=discord.bot()
bot.slash("hola","Saluda",reply)
bot.start()
```

### discord.Interaction.delete_followup

```tripol
func discord.Interaction.delete_followup(message_id:string) ->bool
```

EN · Delete a follow-up by its message ID.
ES · Borra un seguimiento por ID de mensaje.

```tripol
import tripol.discord

func reply(ctx) {
    if ctx.respond(ctx.reply("Hola", true)) {
        id=ctx.followup("Mensaje")
        if id!="" {
            ctx.delete_followup(id)
        }
    }
    return ""
}
bot=discord.bot()
bot.slash("hola","Saluda",reply)
bot.start()
```

### discord.Guild.member

```tripol
func discord.Guild.member(id:string) ->Member
```

EN · Build a typed member reference from a user ID within the server.
ES · Crea una referencia tipada a un miembro a partir de su ID de usuario.

```tripol
import tripol.discord

server=discord.guild("123")
member=server.member("456")
show member.id()
```

```output
456
```

### discord.Guild.channels

```tripol
func discord.Guild.channels() ->string
```

EN · Fetch the guild’s channel list as JSON.
ES · Consulta la lista de canales del servidor como JSON.

```tripol
import tripol.discord

server=discord.guild("321")
show server.channels()
```

### discord.Guild.create_channel

```tripol
func discord.Guild.create_channel(name:string,kind="text",parent_id="",topic="") ->string
```

EN · Create a text, voice, category or announcement channel.
ES · Crea un canal de texto, voz, categoría o anuncios.

```tripol
import tripol.discord

server=discord.guild("321")
show server.create_channel("help","text","456","Support")
```

### discord.Guild.audit

```tripol
func discord.Guild.audit(limit=25,before="",action=0) ->string
```

EN · Fetch a page of audit logs with optional filters.
ES · Consulta una página del registro de auditoría con filtros opcionales.

```tripol
import tripol.discord

server=discord.guild("321")
show server.audit(25,"",10)
```

### discord.Guild.roles

```tripol
func discord.Guild.roles() ->string
```

EN · Fetch the server’s roles as JSON.
ES · Consulta los roles del servidor como JSON.

```tripol
import tripol.discord

server=discord.guild("321")
show server.roles()
```

### discord.Guild.move_role

```tripol
func discord.Guild.move_role(role_id:string,position:int) ->bool
```

EN · Move a role to a position above @everyone.
ES · Mueve un rol a una posición por encima de @everyone.

```tripol
import tripol.discord

server=discord.guild("123")
show server.move_role("456",2)
```

### discord.Guild.role_ref

```tripol
func discord.Guild.role_ref(id:string) ->Role
```

EN · Create a typed role reference within a server.
ES · Crea una referencia tipada a un rol de un servidor.

```tripol
import tripol.discord

server=discord.guild("321")
role=server.role_ref("42")
show role.id()
```

```output
42
```

### discord.Guild.create_role

```tripol
func discord.Guild.create_role(name:string,permissions="0",color="") ->string
```

EN · Create a role with decimal permissions and an optional hex color.
ES · Crea un rol con permisos decimales y un color HEX opcional.

```tripol
import tripol.discord

server=discord.guild("321")
show server.create_role("Reviewer","0","#FFFFFF")
```

### discord.Role.id

```tripol
func discord.Role.id() ->string
```

EN · Return the role ID as text.
ES · Devuelve el ID del rol como texto.

```tripol
import tripol.discord

server=discord.guild("321")
role=server.role_ref("42")
show role.id()
```

```output
42
```

### discord.Role.read

```tripol
func discord.Role.read() ->string
```

EN · Fetch the Discord JSON for the role.
ES · Consulta los datos JSON del rol en Discord.

```tripol
import tripol.discord

server=discord.guild("321")
role=server.role_ref("42")
show role.read()
```

### discord.Role.permissions

```tripol
func discord.Role.permissions() ->string
```

EN · Fetch the role and @everyone combined guild permissions.
ES · Consulta los permisos combinados del rol y @everyone en el servidor.

```tripol
import tripol.discord

server=discord.guild("321")
role=server.role_ref("42")
show role.permissions()
```

### discord.Role.edit

```tripol
func discord.Role.edit(name="",permissions="",color="") ->bool
```

EN · Update the supplied role name, permissions or primary color.
ES · Actualiza el nombre, los permisos o el color principal indicados.

```tripol
import tripol.discord

server=discord.guild("321")
role=server.role_ref("42")
show role.edit("Review","8192")
```

### discord.Role.delete

```tripol
func discord.Role.delete() ->bool
```

EN · Delete the selected role.
ES · Elimina el rol seleccionado.

```tripol
import tripol.discord

server=discord.guild("321")
role=server.role_ref("42")
show role.delete()
```

### discord.Member.id

```tripol
func discord.Member.id() ->string
```

EN · Return a member’s user ID as text.
ES · Devuelve como texto el ID de usuario del miembro.

```tripol
import tripol.discord

server=discord.guild("123")
member=server.member("456")
show member.id()
```

```output
456
```

### discord.Member.read

```tripol
func discord.Member.read() ->string
```

EN · Fetch the member’s Discord JSON data.
ES · Consulta los datos JSON del miembro en Discord.

```tripol
import tripol.discord

server=discord.guild("123")
member=server.member("456")
show member.read()
```

### discord.Member.kick

```tripol
func discord.Member.kick() ->bool
```

EN · Remove the member from the guild.
ES · Expulsa al miembro del servidor.

```tripol
import tripol.discord

server=discord.guild("123")
member=server.member("456")
show member.kick()
```

### discord.Member.ban

```tripol
func discord.Member.ban(delete_message_seconds=0) ->bool
```

EN · Ban the member with optional deletion of recent messages.
ES · Banea al miembro con borrado opcional de mensajes recientes.

```tripol
import tripol.discord

server=discord.guild("123")
member=server.member("456")
show member.ban(3600)
```

### discord.Member.unban

```tripol
func discord.Member.unban() ->bool
```

EN · Revoke a ban for the stored user ID.
ES · Revoca un baneo para el ID de usuario asociado.

```tripol
import tripol.discord

server=discord.guild("123")
member=server.member("456")
show member.unban()
```

### discord.Member.nickname

```tripol
func discord.Member.nickname(value:string) ->bool
```

EN · Set or clear the member’s nickname.
ES · Cambia o limpia el apodo del miembro.

```tripol
import tripol.discord

server=discord.guild("123")
member=server.member("456")
show member.nickname("Ada")
```

### discord.Member.timeout

```tripol
func discord.Member.timeout(until="") ->bool
```

EN · Set an ISO 8601 timeout deadline or clear the existing timeout.
ES · Establece una fecha ISO 8601 para el aislamiento o retíralo.

```tripol
import tripol.discord

server=discord.guild("123")
member=server.member("456")
show member.timeout()
```

### discord.Member.role

```tripol
func discord.Member.role(role_id:string,enabled=true) ->bool
```

EN · Add or remove an existing server role for the member.
ES · Añade o retira al miembro un rol existente en el servidor.

```tripol
import tripol.discord

server=discord.guild("123")
member=server.member("456")
show member.role("789",false)
```

### discord.Member.dm

```tripol
func discord.Member.dm(content:string) ->string
```

EN · Send a direct message and return its message ID.
ES · Envía un mensaje directo y devuelve su ID.

```tripol
import tripol.discord

server=discord.guild("123")
member=server.member("456")
show member.dm("Hola")
```

### discord.Channel.id

```tripol
func discord.Channel.id() ->string
```

EN · Return the channel ID as text.
ES · Devuelve el ID del canal como texto.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.id()
```

```output
123
```

### discord.Channel.read

```tripol
func discord.Channel.read() ->string
```

EN · Fetch the channel JSON from Discord.
ES · Consulta el JSON del canal en Discord.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.read()
```

### discord.Channel.rename

```tripol
func discord.Channel.rename(name:string) ->bool
```

EN · Rename a Discord channel.
ES · Cambia el nombre de un canal de Discord.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.rename("support")
```

### discord.Channel.topic

```tripol
func discord.Channel.topic(topic:string) ->bool
```

EN · Change the topic of a channel that supports it.
ES · Cambia el tema de un canal compatible.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.topic("Updates")
```

### discord.Channel.move

```tripol
func discord.Channel.move(parent_id="") ->bool
```

EN · Move a channel to a category or unset its parent.
ES · Mueve un canal a una categoría o retira la categoría actual.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.move("456")
```

### discord.Channel.delete

```tripol
func discord.Channel.delete() ->bool
```

EN · Delete the selected Discord channel.
ES · Elimina el canal de Discord seleccionado.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.delete()
```

### discord.Channel.lock

```tripol
func discord.Channel.lock() ->bool
```

EN · Save the @everyone overwrite and deny Send Messages.
ES · Guarda el permiso de @everyone y deniega Enviar mensajes.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.lock()
show room.unlock()
```

### discord.Channel.unlock

```tripol
func discord.Channel.unlock() ->bool
```

EN · Restore the saved overwrite in the same launcher.
ES · Restaura el permiso guardado en el mismo lanzador.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.lock()
show room.unlock()
```

### discord.Channel.overwrite

```tripol
func discord.Channel.overwrite(id:string,allow="0",deny="0",kind="role") ->bool
```

EN · Set allow and deny permission masks for a user or role.
ES · Establece las máscaras de permisos permitidos y denegados para un usuario o rol.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.overwrite("456","1024","0","user")
```

### discord.Channel.clear_overwrite

```tripol
func discord.Channel.clear_overwrite(id:string) ->bool
```

EN · Remove a user or role permission overwrite.
ES · Elimina el permiso explícito de un usuario o rol.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.clear_overwrite("456")
```

### discord.Guild.move_channel

```tripol
func discord.Guild.move_channel(channel_id:string,position:int) ->bool
```

EN · Move a channel to a numeric position in the server.
ES · Mueve un canal a una posición numérica del servidor.

```tripol
import tripol.discord

server=discord.guild("321")
show server.move_channel("123",2)
```

### discord.Guild.private_channel

```tripol
func discord.Guild.private_channel(name:string,user_id:string,parent_id="") ->string
```

EN · Create a text channel for a member with @everyone denied view access.
ES · Crea un canal de texto para un miembro y deniega la vista a @everyone.

```tripol
import tripol.discord

server=discord.guild("321")
show server.private_channel("support","456")
```

### discord.Webhook.id

```tripol
func discord.Webhook.id() ->string
```

EN · Return the webhook identifier without exposing its credentials.
ES · Devuelve el ID del webhook sin exponer sus credenciales.

```tripol
import tripol.discord

hook=discord.webhook_ref("901")
show hook.id()
```

```output
901
```

### discord.Channel.create_webhook

```tripol
func discord.Channel.create_webhook(name:string) ->Webhook
```

EN · Create a typed incoming webhook in a channel.
ES · Crea un acceso webhook entrante tipado en un canal.

```tripol
import tripol.discord

room=discord.channel_ref("123")
hook=room.create_webhook("Updates")
show hook.id()
```

### discord.Webhook.read

```tripol
func discord.Webhook.read() ->WebhookInfo
```

EN · Fetch webhook metadata while omitting the credential.
ES · Consulta los metadatos del webhook y omite sus credenciales.

```tripol
import tripol.discord

hook=discord.webhook_ref("901")
info=hook.read()
show info.name
```

### discord.Webhook.edit

```tripol
func discord.Webhook.edit(name:string,channel_id="") ->bool
```

EN · Update the name of a webhook and optionally its channel.
ES · Actualiza el nombre de un webhook y, opcionalmente, su canal.

```tripol
import tripol.discord

hook=discord.webhook_ref("901")
show hook.edit("News")
```

### discord.Webhook.delete

```tripol
func discord.Webhook.delete() ->bool
```

EN · Delete an incoming webhook with bot authorization.
ES · Elimina un webhook entrante con autorización del bot.

```tripol
import tripol.discord

hook=discord.webhook_ref("901")
show hook.delete()
```

### discord.Webhook.send

```tripol
func discord.Webhook.send(content:string) ->string
func discord.Webhook.send(embed:Embed) ->string
func discord.Webhook.send(batch:Embeds) ->string
func discord.Webhook.send(layout:Components) ->string
```

EN · Send text, an embed, an embed batch or a supported Components V2 layout.
ES · Envía texto, un embed, un lote de embeds o un diseño compatible de Components V2.

```tripol
import tripol.discord

hook=discord.channel_ref("123").create_webhook("Updates")
show hook.send("Release notes")
```

### discord.Webhook.send_files

```tripol
func discord.Webhook.send_files(layout:Components,paths:string_list) ->string
func discord.Webhook.send_files(embed:Embed,paths:string_list) ->string
func discord.Webhook.send_files(content:string,paths:string_list) ->string
```

EN · Send a message with local attachments through the native launcher.
ES · Envía un mensaje con archivos locales mediante el lanzador nativo.

```tripol
import tripol.discord

hook=discord.channel_ref("123").create_webhook("Updates")
show hook.send_files("Report",list(["report.txt"]))
```

### discord.Channel.invite

```tripol
func discord.Channel.invite(max_age=86400,max_uses=0,temporary=false,unique=true) ->string
```

EN · Create an invitation with an expiration and optional use limit.
ES · Crea una invitación con caducidad y límite de usos opcional.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.invite(600,1)
```

### discord.Channel.invites

```tripol
func discord.Channel.invites() ->string
```

EN · List the invitations in a channel.
ES · Enumera las invitaciones de un canal.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.invites()
```

### discord.Guild.invites

```tripol
func discord.Guild.invites() ->string
```

EN · List the invitations in a server.
ES · Enumera las invitaciones de un servidor.

```tripol
import tripol.discord

server=discord.guild("321")
show server.invites()
```

### discord.Channel.thread

```tripol
func discord.Channel.thread(name:string,archive="day",private=false) ->string
```

EN · Start a public or private thread with a named archive period.
ES · Inicia un hilo público o privado con un periodo de archivado por nombre.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.thread("Planning","hour",true)
```

### discord.Channel.thread_from

```tripol
func discord.Channel.thread_from(message_id:string,name:string,archive="day") ->string
```

EN · Start a thread under an existing message.
ES · Inicia un hilo a partir de un mensaje existente.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.thread_from("456","Planning")
```

### discord.Channel.archive

```tripol
func discord.Channel.archive(enabled=true) ->bool
```

EN · Archive or unarchive a thread or forum publication.
ES · Archiva o desarchiva un hilo o publicación de foro.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.archive()
```

### discord.Channel.lock_thread

```tripol
func discord.Channel.lock_thread(enabled=true) ->bool
```

EN · Change the locked state of a thread or forum publication.
ES · Cambia el estado de bloqueo de un hilo o publicación de foro.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.lock_thread()
```

### discord.Channel.thread_member

```tripol
func discord.Channel.thread_member(user_id="@me",enabled=true) ->bool
```

EN · Add or remove a member, or join or leave as the bot.
ES · Añade o retira un miembro o entra y sal como bot.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.thread_member()
```

### discord.Channel.post

```tripol
func discord.Channel.post(title:string,content:string,archive="day") ->string
func discord.Channel.post(title:string,content:string,tags:string_list,archive="day") ->string
```

EN · Create a forum post with optional tag IDs and archive period.
ES · Crea una publicación de foro con IDs de etiquetas y archivado opcionales.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.post("Planning","First post",list(["456"]))
```

### discord.Channel.apply_tags

```tripol
func discord.Channel.apply_tags(tags:string_list) ->bool
```

EN · Set up to five tag IDs on a forum publication.
ES · Aplica hasta cinco IDs de etiquetas a una publicación de foro.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.apply_tags(list(["456"]))
```

### discord.ForumTags.tag

```tripol
func discord.ForumTags.tag(name:string,id="",moderated=false,emoji="") ->bool
```

EN · Add a new or existing label and optional emoji to the set.
ES · Añade una etiqueta nueva o existente y un emoji opcional al conjunto.

```tripol
import tripol.discord

tags=discord.forum_tags()
show tags.tag("Ideas","",false,"✅")
```

```output
true
```

### discord.ForumTags.payload

```tripol
func discord.ForumTags.payload() ->string
```

EN · Serialize the configured set of forum tags.
ES · Serializa el conjunto configurado de etiquetas del foro.

```tripol
import tripol.discord

tags=discord.forum_tags()
tags.tag("Ideas","",false,"✅")
show tags.payload()
```

```output
[{"name":"Ideas","moderated":false,"emoji_name":"✅"}]
```

### discord.Channel.set_forum_tags

```tripol
func discord.Channel.set_forum_tags(tags:ForumTags) ->bool
```

EN · Replace the full set of available forum labels.
ES · Sustituye el conjunto completo de etiquetas disponibles en el foro.

```tripol
import tripol.discord

room=discord.channel_ref("123")
tags=discord.forum_tags()
tags.tag("Ideas","",false,"✅")
show room.set_forum_tags(tags)
```

### discord.Channel.slowmode

```tripol
func discord.Channel.slowmode(seconds:int) ->bool
```

EN · Set the channel delay in seconds.
ES · Fija la espera entre mensajes en segundos.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.slowmode(15)
```

### discord.Channel.delete_message

```tripol
func discord.Channel.delete_message(message_id:string) ->bool
```

EN · Delete a single message by ID.
ES · Borra un mensaje por ID.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.delete_message("456")
```

### discord.Channel.edit_message

```tripol
func discord.Channel.edit_message(message_id:string,content:string) ->bool
```

EN · Edit the text of a message owned by the bot.
ES · Edita el texto de un mensaje del propio bot.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.edit_message("456","Listo")
```

### discord.Channel.edit_components

```tripol
func discord.Channel.edit_components(message_id:string,layout:Components) ->bool
```

EN · Replace the layout of a Components V2 message owned by the bot.
ES · Sustituye el panel de un mensaje Components V2 del propio bot.

```tripol
import tripol.discord

room=discord.channel_ref("123")
panel=discord.container()
panel.button("Done","done","success","✅",true)
show room.edit_components("456",panel)
```

### discord.Channel.purge

```tripol
func discord.Channel.purge(message_ids:string_list) ->bool
```

EN · Bulk-delete 2–100 distinct message IDs.
ES · Borra en bloque entre 2 y 100 IDs distintos.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.purge(list(["456","789"]))
```

### discord.Channel.pin

```tripol
func discord.Channel.pin(message_id:string,pinned=true) ->bool
```

EN · Pin or unpin a message in the channel.
ES · Fija o desfija un mensaje del canal.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.pin("456",true)
```

### discord.Channel.react

```tripol
func discord.Channel.react(message_id:string,emoji:string,enabled=true) ->bool
```

EN · Add or remove the bot’s own reaction on a message.
ES · Añade o retira la reacción del bot a un mensaje.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.react("456","🔥")
```

## tripol.encoding — 4 functions, 0 methods

### encoding.hex_digit

```tripol
func encoding.hex_digit(n:int) -> string
```

EN · Convert 0–15 to one hexadecimal digit.
ES · Convierte un entero entre 0 y 15 en un dígito hexadecimal.

```tripol
import tripol.encoding

show encoding.hex_digit(15)
```

```output
f
```

### encoding.hex_byte

```tripol
func encoding.hex_byte(n:int) -> string
```

EN · Convert a byte to two hexadecimal digits.
ES · Convierte un byte en dos dígitos hexadecimales.

```tripol
import tripol.encoding

show encoding.hex_byte(255)
```

```output
ff
```

### encoding.hex_int

```tripol
func encoding.hex_int(n:int) -> string
```

EN · Convert a nonnegative integer into hexadecimal text.
ES · Convierte un entero no negativo en texto hexadecimal.

```tripol
import tripol.encoding

show encoding.hex_int(256)
```

```output
100
```

### encoding.hex_text

```tripol
func encoding.hex_text(s:string) -> string
```

EN · Encode UTF-8 bytes as hexadecimal text.
ES · Codifica los bytes UTF-8 en texto hexadecimal.

```tripol
import tripol.encoding

show encoding.hex_text("Hi")
```

```output
4869
```

## tripol.env — 1 functions, 0 methods

### env.get

```tripol
func env.get(name:string) ->string
```

EN · Read a local process environment variable.
ES · Lee una variable del entorno del proceso local.

```tripol
import tripol.env

show len(env.get("TRIPOL_DEMO")) > 0
```

## tripol.errors — 7 functions, 0 methods

### errors.is_int

```tripol
func errors.is_int(s:string) ->bool
```

EN · Check whether text represents a valid signed 64-bit integer.
ES · Comprueba si el texto representa un entero válido de 64 bits con signo.

```tripol
import tripol.errors

show errors.is_int("-42")
show errors.is_int("abc")
```

```output
true
false
```

### errors.int_or

```tripol
func errors.int_or(s:string,fallback:int) ->int
```

EN · Convert text to an integer or return a fallback.
ES · Convierte texto a entero o devuelve un valor alternativo.

```tripol
import tripol.errors

show errors.int_or("abc", 7)
```

```output
7
```

### errors.can_divide

```tripol
func errors.can_divide(a:int,b:int) ->bool
```

EN · Check whether integer division avoids zero and overflow.
ES · Comprueba si una división entera evita el cero y el desbordamiento.

```tripol
import tripol.errors

show errors.can_divide(10, 0)
```

```output
false
```

### errors.div_or

```tripol
func errors.div_or(a:int,b:int,fallback:int) ->int
```

EN · Divide safely or return a fallback.
ES · Divide de forma segura o devuelve un valor alternativo.

```tripol
import tripol.errors

show errors.div_or(10, 0, -1)
```

```output
-1
```

### errors.get_or

```tripol
func errors.get_or(a:ints,index:int,fallback:int) ->int
```

EN · Read an array element or return a fallback for an invalid index.
ES · Lee un elemento o devuelve un valor alternativo si el índice no es válido.

```tripol
import tripol.errors

a = [10, 20]
show errors.get_or(a, 5, -1)
```

```output
-1
```

### errors.message

```tripol
func errors.message(code:int) ->string
```

EN · Get the English description of an exception code.
ES · Obtiene la descripción en inglés de un código de excepción.

```tripol
import tripol.errors

show errors.message(11)
```

```output
Index out of bounds
```

### errors.message_es

```tripol
func errors.message_es(code:int) ->string
```

EN · Get the Spanish description of an exception code.
ES · Obtiene la descripción en español de un código de excepción.

```tripol
import tripol.errors

show errors.message_es(11)
```

```output
Indice fuera de rango
```

## tripol.events — 14 functions, 0 methods

### events.pressed

```tripol
func events.pressed(key:int) ->bool
```

EN · Check whether a key is held in the focused game window.
ES · Comprueba si se mantiene pulsada una tecla en la ventana del juego.

```tripol
import tripol.events



show events.pressed(events.space())
```

### events.left

```tripol
func events.left() ->int
```

EN · Return the key code for left arrow.
ES · Devuelve el código de la tecla flecha izquierda.

```tripol
import tripol.events

show events.left()
```

```output
37
```

### events.right

```tripol
func events.right() ->int
```

EN · Return the key code for right arrow.
ES · Devuelve el código de la tecla flecha derecha.

```tripol
import tripol.events

show events.right()
```

```output
39
```

### events.up

```tripol
func events.up() ->int
```

EN · Return the key code for up arrow.
ES · Devuelve el código de la tecla flecha arriba.

```tripol
import tripol.events

show events.up()
```

```output
38
```

### events.down

```tripol
func events.down() ->int
```

EN · Return the key code for down arrow.
ES · Devuelve el código de la tecla flecha abajo.

```tripol
import tripol.events

show events.down()
```

```output
40
```

### events.escape

```tripol
func events.escape() ->int
```

EN · Return the key code for Escape.
ES · Devuelve el código de la tecla Escape.

```tripol
import tripol.events

show events.escape()
```

```output
27
```

### events.space

```tripol
func events.space() ->int
```

EN · Return the key code for space bar.
ES · Devuelve el código de la tecla barra espaciadora.

```tripol
import tripol.events

show events.space()
```

```output
32
```

### events.pad_connected

```tripol
func events.pad_connected(controller=0) ->bool
```

EN · Check whether a controller is connected.
ES · Comprueba si un mando está conectado.

```tripol
import tripol.events

show events.pad_connected(0)
```

### events.pad_buttons

```tripol
func events.pad_buttons(controller=0) ->int
```

EN · Read the controller button bitmask.
ES · Lee la máscara de botones del mando.

```tripol
import tripol.events

show events.pad_buttons(0)
```

### events.pad_axis

```tripol
func events.pad_axis(axis:int,controller=0) ->int
```

EN · Read one of four stick axes.
ES · Lee uno de los cuatro ejes de los sticks.

```tripol
import tripol.events

show events.pad_axis(0, 0)
```

### events.pad_trigger

```tripol
func events.pad_trigger(trigger:int,controller=0) ->int
```

EN · Read one of two controller triggers.
ES · Lee uno de los dos gatillos del mando.

```tripol
import tripol.events

show events.pad_trigger(0, 0)
```

### events.mouse_x

```tripol
func events.mouse_x(width:int) ->int
```

EN · Read the horizontal mouse coordinate scaled to the logical width.
ES · Lee la coordenada horizontal del ratón adaptada al ancho lógico.

```tripol
import tripol.events



show events.mouse_x(320)
```

### events.mouse_y

```tripol
func events.mouse_y(height:int) ->int
```

EN · Read the vertical mouse coordinate scaled to the logical height.
ES · Lee la coordenada vertical del ratón adaptada al alto lógico.

```tripol
import tripol.events



show events.mouse_y(240)
```

### events.mouse_left

```tripol
func events.mouse_left() ->bool
```

EN · Check whether the left mouse button is held.
ES · Comprueba si el botón izquierdo del ratón está pulsado.

```tripol
import tripol.events



show events.mouse_left()
```

## tripol.files — 5 functions, 0 methods

### files.read

```tripol
func files.read(path:string) -> string
```

EN · Read text from a file.
ES · Lee texto de un archivo.

```tripol
import tripol.files

files.write("demo.txt", "Hola")
show files.read("demo.txt")
```

```output
Hola
```

### files.write

```tripol
func files.write(path:string, content:string) -> int
```

EN · Write text, replacing previous content.
ES · Escribe texto, reemplazando el contenido anterior.

```tripol
import tripol.files

files.write("demo.txt", "Hola")
show files.read("demo.txt")
```

```output
Hola
```

### files.append

```tripol
func files.append(path:string, content:string) -> int
```

EN · Add text at the end of a file.
ES · Añade texto al final de un archivo.

```tripol
import tripol.files

files.write("demo.txt", "Hola")
files.append("demo.txt", " TRIPOL")
show files.read("demo.txt")
```

```output
Hola TRIPOL
```

### files.write_line

```tripol
func files.write_line(path:string, content:string) -> int
```

EN · Replace file contents with a line ending in a newline.
ES · Reemplaza el contenido con una línea terminada en salto de línea.

```tripol
import tripol.files

files.write_line("demo.txt", "Hola")
show len(files.read("demo.txt"))
```

```output
5
```

### files.append_line

```tripol
func files.append_line(path:string, content:string) -> int
```

EN · Append a line ending in a newline.
ES · Añade una línea terminada en salto de línea.

```tripol
import tripol.files

files.write_line("demo.txt", "Uno")
files.append_line("demo.txt", "Dos")
show len(files.read("demo.txt"))
```

```output
8
```

## tripol.geometry — 6 functions, 0 methods

### geometry.rectangle

```tripol
func geometry.rectangle(w:float,h:float) ->float
```

EN · Calculate a rectangle's area.
ES · Calcula el área de un rectángulo.

```tripol
import tripol.geometry

show geometry.rectangle(4.0, 3.0)
```

```output
12.000000
```

### geometry.circle

```tripol
func geometry.circle(r:float) ->float
```

EN · Calculate the area of a circle.
ES · Calcula el área de un círculo.

```tripol
import tripol.geometry

show geometry.circle(1.0)
```

```output
3.141593
```

### geometry.circumference

```tripol
func geometry.circumference(r:float) ->float
```

EN · Calculate the perimeter of a circle.
ES · Calcula el perímetro de un círculo.

```tripol
import tripol.geometry

show geometry.circumference(1.0)
```

```output
6.283185
```

### geometry.triangle

```tripol
func geometry.triangle(b:float,h:float) ->float
```

EN · Calculate triangle area from base and height.
ES · Calcula el área de un triángulo a partir de base y altura.

```tripol
import tripol.geometry

show geometry.triangle(6.0, 4.0)
```

```output
12.000000
```

### geometry.distance

```tripol
func geometry.distance(x:float,y:float,u:float,v:float) ->float
```

EN · Calculate Euclidean distance between two 2D points.
ES · Calcula la distancia euclidiana entre dos puntos 2D.

```tripol
import tripol.geometry

show geometry.distance(0.0, 0.0, 3.0, 4.0)
```

```output
5.000000
```

### geometry.lerp

```tripol
func geometry.lerp(a:float,b:float,t:float) ->float
```

EN · Interpolate or extrapolate between two values.
ES · Interpola o extrapola entre dos valores.

```tripol
import tripol.geometry

show geometry.lerp(10.0, 20.0, 0.5)
```

```output
15.000000
```

## tripol.heap — 6 functions, 0 methods

### heap.create

```tripol
func heap.create(limit=32) ->ints
```

EN · Allocate a min-heap with space for the specified number of integers.
ES · Crea un montículo mínimo con espacio para la cantidad indicada de enteros.

```tripol
import tripol.heap

h=heap.create(3)
show heap.size(h)
```

```output
0
```

### heap.capacity

```tripol
func heap.capacity(h:ints) ->int
```

EN · Read the maximum number of values accepted by the heap.
ES · Lee la cantidad máxima de valores admitidos por el montículo.

```tripol
import tripol.heap

h=heap.create(3)
show heap.capacity(h)
```

```output
3
```

### heap.size

```tripol
func heap.size(h:ints) ->int
```

EN · Count the currently stored values in the heap.
ES · Cuenta los valores almacenados actualmente en el montículo.

```tripol
import tripol.heap

h=heap.create(3)
heap.push(h,7)
show heap.size(h)
```

```output
1
```

### heap.push

```tripol
func heap.push(h:ints,value:int) ->bool
```

EN · Insert an integer and return false if the heap is full.
ES · Inserta un entero y devuelve false si el montículo está lleno.

```tripol
import tripol.heap

h=heap.create(1)
show heap.push(h,7),heap.push(h,4)
```

```output
true false
```

### heap.peek

```tripol
func heap.peek(h:ints) ->int
```

EN · Read the smallest value of a nonempty heap.
ES · Lee el menor valor de un montículo que contiene elementos.

```tripol
import tripol.heap

h=heap.create(3)
heap.push(h,7)
heap.push(h,4)
show heap.peek(h)
```

```output
4
```

### heap.pop

```tripol
func heap.pop(h:ints) ->int
```

EN · Remove and return the smallest value of a nonempty heap.
ES · Retira y devuelve el menor valor de un montículo que contiene elementos.

```tripol
import tripol.heap

h=heap.create(2)
heap.push(h,7)
heap.push(h,4)
show heap.pop(h),heap.pop(h)
```

```output
4 7
```

## tripol.image — 6 functions, 0 methods

### image.flip_x

```tripol
func image.flip_x(pixels:ints,w:int,h:int) ->ints
```

EN · Return a horizontally mirrored image.
ES · Devuelve una imagen reflejada horizontalmente.

```tripol
import tripol.image

p = [1, 2, 3, 4]
show image.flip_x(p, 2, 2)
```

```output
[2, 1, 4, 3]
```

### image.flip_y

```tripol
func image.flip_y(pixels:ints,w:int,h:int) ->ints
```

EN · Return a vertically mirrored image.
ES · Devuelve una imagen reflejada verticalmente.

```tripol
import tripol.image

p = [1, 2, 3, 4]
show image.flip_y(p, 2, 2)
```

```output
[3, 4, 1, 2]
```

### image.crop

```tripol
func image.crop(pixels:ints,w:int,h:int,x:int,y:int,cw:int,ch:int) ->ints
```

EN · Copy a rectangular area into an independent image.
ES · Copia un área rectangular a una imagen independiente.

```tripol
import tripol.image

p = [1, 2, 3, 4]
show image.crop(p, 2, 2, 1, 0, 1, 2)
```

```output
[2, 4]
```

### image.grayscale

```tripol
func image.grayscale(pixels:ints) ->ints
```

EN · Convert RGB pixels to grayscale using weighted channels.
ES · Convierte píxeles RGB a escala de grises ponderando los canales.

```tripol
import tripol.image

p = [0, 16777215]
show image.grayscale(p)
```

```output
[0, 16777215]
```

### image.ppm

```tripol
func image.ppm(pixels:ints,w:int,h:int) ->string
```

EN · Encode a small RGB image in ASCII PPM (P3) format.
ES · Codifica una imagen RGB pequeña en formato PPM ASCII (P3).

```tripol
import tripol.image

p = [16711680]
show image.ppm(p, 1, 1)
```

### image.save_ppm

```tripol
func image.save_ppm(path:string,pixels:ints,w:int,h:int) ->int
```

EN · Save a small image as an ASCII PPM file.
ES · Guarda una imagen pequeña como archivo PPM ASCII.

```tripol
import tripol.image

p = [16711680]
show image.save_ppm("demo.ppm", p, 1, 1) > 0
```

```output
true
```

## tripol.io — 2 functions, 0 methods

### io.read

```tripol
func io.read(path:string,limit=65536) ->ints
```

EN · Read raw bytes from a path up to the specified limit.
ES · Lee los bytes de una ruta hasta el límite indicado.

```tripol
import tripol.io

data=ints(2)
data[0]=255
io.write("data.bin",data)
show io.read("data.bin",2)
```

```output
[255, 0]
```

### io.write

```tripol
func io.write(path:string,data:ints) ->int
```

EN · Write raw byte values to the specified path and return the byte count.
ES · Escribe los bytes en la ruta indicada y devuelve la cantidad escrita.

```tripol
import tripol.io

data=ints(2)
data[0]=255
show io.write("data.bin",data)
```

```output
2
```

## tripol.json — 19 functions, 4 methods

### json.quote

```tripol
func json.quote(s:string) -> string
```

EN · Escape text and surround it with JSON quotes.
ES · Escapa un texto y lo rodea de comillas JSON.

```tripol
import tripol.json

show json.quote("Hola \"TRIPOL\"")
```

```output
"Hola \"TRIPOL\""
```

### json.integer

```tripol
func json.integer(n:int) -> string
```

EN · Convert an integer to JSON numeric text.
ES · Convierte un entero en texto numérico JSON.

```tripol
import tripol.json

show json.integer(-42)
```

```output
-42
```

### json.boolean

```tripol
func json.boolean(b:bool) -> string
```

EN · Convert a boolean into JSON text.
ES · Convierte un booleano en texto JSON.

```tripol
import tripol.json

show json.boolean(true)
show json.boolean(false)
```

```output
true
false
```

### json.pair

```tripol
func json.pair(key:string,value:string) -> string
```

EN · Create a JSON object containing one string property.
ES · Crea un objeto JSON con una propiedad de texto.

```tripol
import tripol.json

show json.pair("name", "TRIPOL")
```

```output
{"name":"TRIPOL"}
```

### json.integers

```tripol
func json.integers(a:ints) -> string
```

EN · Convert an integer array into JSON array text.
ES · Convierte un arreglo de enteros en texto de arreglo JSON.

```tripol
import tripol.json

numbers = [1, 2, 3]
show json.integers(numbers)
```

```output
[1,2,3]
```

### json.ws

```tripol
func json.ws(s:string,i:int,n:int) ->int
```

EN · Skip JSON whitespace from a byte offset.
ES · Salta los espacios en blanco JSON desde un índice de bytes.

```tripol
import tripol.json

s = "  42"
show json.ws(s, 0, len(s))
```

```output
2
```

### json.hex

```tripol
func json.hex(b:int) ->bool
```

EN · Check whether a byte is an ASCII hexadecimal digit.
ES · Comprueba si un byte es un dígito hexadecimal ASCII.

```tripol
import tripol.json

show json.hex(65)
show json.hex(71)
```

```output
true
false
```

### json.digit

```tripol
func json.digit(b:int) ->bool
```

EN · Check whether a byte is an ASCII decimal digit.
ES · Comprueba si un byte es un dígito decimal ASCII.

```tripol
import tripol.json

show json.digit(57)
show json.digit(65)
```

```output
true
false
```

### json.quoted

```tripol
func json.quoted(s:string,i:int,n:int) ->int
```

EN · Scan a JSON quoted string and return the byte offset immediately after it.
ES · Analiza una cadena JSON entre comillas y devuelve el índice de bytes justo después de ella.

```tripol
import tripol.json

s = "\"hola\""
show json.quoted(s, 0, len(s))
```

```output
6
```

### json.string_equals

```tripol
func json.string_equals(raw:string,value:string) ->bool
```

EN · Compare a quoted JSON string to UTF-8 text after interpreting JSON escapes.
ES · Compara una cadena JSON entre comillas con texto UTF-8 después de interpretar sus escapes.

```tripol
import tripol.json

raw = "\"caf\\u00e9\\/\\ud83d\\ude00\""
show json.string_equals(raw, "café/😀")
show json.string_equals(raw, "cafe/😀")
```

```output
true
false
```

### json.unquote

```tripol
func json.unquote(raw:string) ->string
```

EN · Decode JSON escapes and Unicode surrogate pairs.
ES · Decodifica escapes JSON y pares de sustitutos Unicode.

```tripol
import tripol.json

show json.unquote("\"caf\\u00e9 \\ud83d\\ude00\"")
```

```output
café 😀
```

### json.literal

```tripol
func json.literal(s:string,i:int,n:int,w:string) ->int
```

EN · Match a literal token at the current byte offset.
ES · Comprueba si un literal coincide desde el índice de bytes indicado.

```tripol
import tripol.json

s = "true"
show json.literal(s, 0, len(s), "true")
show json.literal(s, 0, len(s), "null")
```

```output
4
-1
```

### json.number

```tripol
func json.number(s:string,i:int,n:int) ->int
```

EN · Scan a JSON number and return where it ends, without converting it to a number.
ES · Analiza un número JSON y devuelve dónde termina, sin convertirlo a un número.

```tripol
import tripol.json

s = "-12.5"
show json.number(s, 0, len(s))
```

```output
5
```

### json.value

```tripol
func json.value(s:string,i:int,n:int,depth:int) ->int
```

EN · Scan one JSON value (object, array, number, string, boolean or null).
ES · Analiza un valor JSON (objeto, arreglo, número, texto, booleano o null).

```tripol
import tripol.json

s = "[1,2]"
show json.value(s, 0, len(s), 0)
```

```output
5
```

### json.valid

```tripol
func json.valid(s:string) ->bool
```

EN · Check whether the entire string contains valid JSON.
ES · Comprueba si toda la cadena contiene JSON válido.

```tripol
import tripol.json

show json.valid("{\"score\":100}")
show json.valid("{score:100}")
```

```output
true
false
```

### json.get_raw

```tripol
func json.get_raw(s:string,key:string) ->string
```

EN · Read the original JSON text of a top-level property.
ES · Lee el texto JSON original de una propiedad del objeto principal.

```tripol
import tripol.json

profile = "{\"name\":\"TRIPOL\",\"score\":100}"
show json.get_raw(profile, "name")
show json.get_raw(profile, "score")
```

```output
"TRIPOL"
100
```

### json.get_raw_large

```tripol
func json.get_raw_large(s:string,key:string) ->string
```

EN · Read a top-level property from a larger JSON document.
ES · Lee una propiedad del objeto principal de un documento JSON más grande.

```tripol
import tripol.json

event = "{\"data\":{\"score\":100}}"
show json.get_raw_large(event, "data")
```

```output
{"score":100}
```

### json.fields

```tripol
func json.fields(s:string,keys:string_list) ->Fields
```

EN · Validate an object once and retain ranges for the requested keys.
ES · Valida el objeto una vez y conserva los rangos de las claves solicitadas.

```tripol
import tripol.json

projected = json.fields("{\"id\":42,\"name\":\"TRIPOL\"}", list(["id", "name"]))
show projected.raw(0)
```

```output
42
```

### json.object

```tripol
func json.object() ->Object
```

EN · Create an empty typed JSON object.
ES · Crea un objeto JSON tipado vacío.

```tripol
import tripol.json

obj=json.object()
show obj.encode()
```

```output
{}
```

### json.Fields.raw

```tripol
func json.Fields.raw(index:int) ->string
```

EN · Read the raw JSON value at a zero-based selector index.
ES · Lee el valor JSON crudo en el índice de un selector, empezando desde cero.

```tripol
import tripol.json

projected = json.fields("{\"id\":42,\"name\":\"TRIPOL\"}", list(["id", "name"]))
show projected.raw(0)
```

```output
42
```

### json.Object.set

```tripol
func json.Object.set(key:string,value:string) ->bool
func json.Object.set(key:string,value:int) ->bool
func json.Object.set(key:string,value:bool) ->bool
func json.Object.set(key:string,value:Object) ->bool
```

EN · Store a string, integer, boolean or nested object by key.
ES · Guarda texto, entero, booleano u objeto anidado por clave.

```tripol
import tripol.json

obj=json.object()
show obj.set("n",42)
```

```output
true
```

### json.Object.encode

```tripol
func json.Object.encode() ->string
```

EN · Serialize the current object as JSON text.
ES · Serializa el objeto como texto JSON.

```tripol
import tripol.json

obj=json.object()
obj.set("n",42)
show obj.encode()
```

```output
{"n":42}
```

### json.Object.with

```tripol
func json.Object.with(key:string,value:string) ->Object
func json.Object.with(key:string,value:int) ->Object
func json.Object.with(key:string,value:bool) ->Object
func json.Object.with(key:string,value:Object) ->Object
```

EN · Set a field and return the object for chaining.
ES · Asigna un campo y devuelve el objeto para encadenar.

```tripol
import tripol.json

obj=json.object().with("status",true)
show obj.encode()
```

```output
{"status":true}
```

## tripol.math — 70 functions, 0 methods

### math.square

```tripol
func math.square(n:int) -> int
```

EN · Multiply a number by itself.
ES · Multiplica un número por sí mismo.

```tripol
import tripol.math

show math.square(5)
```

```output
25
```

### math.cube

```tripol
func math.cube(n:int) -> int
```

EN · Multiply a number by itself three times.
ES · Multiplica un número por sí mismo tres veces.

```tripol
import tripol.math

show math.cube(3)
```

```output
27
```

### math.clamp

```tripol
func math.clamp(n:int, low:int, high:int) -> int
func math.clamp(n:float,low:float,high:float) ->float
```

EN · Keep a number within two limits. Integer and float overloads.
ES · Mantiene un número entre dos límites. Sobrecargas de enteros y decimales.

```tripol
import tripol.math

show math.clamp(120, 0, 100)
```

```output
100
```

### math.power

```tripol
func math.power(base:int, exponent:int) -> int
```

EN · Raise an integer to a nonnegative exponent.
ES · Eleva un entero a un exponente no negativo.

```tripol
import tripol.math

show math.power(2, 4)
```

```output
16
```

### math.gcd

```tripol
func math.gcd(a:int, b:int) -> int
```

EN · Find the greatest common divisor of two integers.
ES · Calcula el máximo común divisor de dos enteros.

```tripol
import tripol.math

show math.gcd(12, 18)
```

```output
6
```

### math.root

```tripol
func math.root(x:float) -> float
```

EN · Calculate the square root of a nonnegative decimal.
ES · Calcula la raíz cuadrada de un decimal no negativo.

```tripol
import tripol.math

show math.root(81.0)
```

```output
9.000000
```

### math.pi

```tripol
func math.pi() -> float
```

EN · Return the mathematical constant pi.
ES · Devuelve la constante matemática pi.

```tripol
import tripol.math

show math.pi()
```

```output
3.141593
```

### math.percent

```tripol
func math.percent(value:float, rate:float) -> float
```

EN · Calculate a percentage of a number.
ES · Calcula un porcentaje de un número.

```tripol
import tripol.math

show math.percent(200.0, 10.0)
```

```output
20.000000
```

### math.sqrt_value

```tripol
func math.sqrt_value(x:float) -> float
```

EN · Calculate a square root, just like math.root.
ES · Calcula una raíz cuadrada, igual que math.root.

```tripol
import tripol.math

show math.sqrt_value(25.0)
```

```output
5.000000
```

### math.absolute

```tripol
func math.absolute(n:int) -> int
func math.absolute(n:float) ->float
```

EN · Return the distance of an integer from zero. Integer and float overloads.
ES · Devuelve la distancia de un entero respecto a cero. Sobrecargas de enteros y decimales.

```tripol
import tripol.math

show math.absolute(-8)
```

```output
8
```

### math.minimum

```tripol
func math.minimum(a:int,b:int) -> int
func math.minimum(a:float,b:float) ->float
```

EN · Return the smaller integer. Integer and float overloads.
ES · Devuelve el menor de dos enteros. Sobrecargas de enteros y decimales.

```tripol
import tripol.math

show math.minimum(3, 8)
```

```output
3
```

### math.maximum

```tripol
func math.maximum(a:int,b:int) -> int
func math.maximum(a:float,b:float) ->float
```

EN · Return the larger integer. Integer and float overloads.
ES · Devuelve el mayor de dos enteros. Sobrecargas de enteros y decimales.

```tripol
import tripol.math

show math.maximum(3, 8)
```

```output
8
```

### math.e

```tripol
func math.e() ->float
```

EN · Euler's number
ES · Número de Euler

```tripol
import tripol.math

show math.approximately(math.e(),2.718281828459045)
```

```output
true
```

### math.tau

```tripol
func math.tau() ->float
```

EN · Two times pi
ES · Dos veces pi

```tripol
import tripol.math

show math.approximately(math.tau(),2.0*math.pi())
```

```output
true
```

### math.phi

```tripol
func math.phi() ->float
```

EN · Golden ratio
ES · Proporción áurea

```tripol
import tripol.math

show math.approximately(math.phi(),1.618033988749895)
```

```output
true
```

### math.epsilon

```tripol
func math.epsilon() ->float
```

EN · Binary64 machine epsilon
ES · Épsilon de precisión binary64

```tripol
import tripol.math

show math.epsilon()==0.0000000000000002220446049250313
```

```output
true
```

### math.infinity

```tripol
func math.infinity() ->float
```

EN · Positive infinity for classification
ES · Infinito positivo para clasificación

```tripol
import tripol.math

show not math.is_finite(math.infinity())
```

```output
true
```

### math.nan

```tripol
func math.nan() ->float
```

EN · Quiet NaN for classification
ES · NaN silencioso para clasificación

```tripol
import tripol.math

show math.is_nan(math.nan())
```

```output
true
```

### math.is_nan

```tripol
func math.is_nan(x:float) ->bool
```

EN · Detect NaN from binary64 bits
ES · Detecta NaN mediante sus bits

```tripol
import tripol.math

show math.is_nan(math.nan())
```

```output
true
```

### math.is_finite

```tripol
func math.is_finite(x:float) ->bool
```

EN · Detect finite values
ES · Detecta valores finitos

```tripol
import tripol.math

show math.is_finite(1.0)
```

```output
true
```

### math.approximately

```tripol
func math.approximately(a:float,b:float,tolerance=0.000000001) ->bool
```

EN · Compare with absolute tolerance
ES · Compara con tolerancia absoluta

```tripol
import tripol.math

show math.approximately(0.1+0.2,0.3)
```

```output
true
```

### math.trunc

```tripol
func math.trunc(x:float) ->float
```

EN · Truncate toward zero
ES · Trunca hacia cero

```tripol
import tripol.math

show math.trunc(-2.9)==-2.0
```

```output
true
```

### math.floor

```tripol
func math.floor(x:float) ->float
```

EN · Round down
ES · Redondea hacia abajo

```tripol
import tripol.math

show math.floor(-2.1)==-3.0
```

```output
true
```

### math.ceil

```tripol
func math.ceil(x:float) ->float
```

EN · Round up
ES · Redondea hacia arriba

```tripol
import tripol.math

show math.ceil(-2.1)==-2.0
```

```output
true
```

### math.round

```tripol
func math.round(x:float) ->float
```

EN · Round nearest, ties away from zero
ES · Redondea al más cercano, mitades lejos de cero

```tripol
import tripol.math

show math.round(-2.5)==-3.0
```

```output
true
```

### math.sign

```tripol
func math.sign(x:float) ->int
func math.sign(x:int) ->int
```

EN · Return -1, 0 or 1
ES · Devuelve -1, 0 o 1

```tripol
import tripol.math

show math.sign(-2.5)==-1
```

```output
true
```

### math.mod

```tripol
func math.mod(n:int,divisor:int) ->int
```

EN · Nonnegative integer remainder
ES · Resto entero no negativo

```tripol
import tripol.math

show math.mod(-7,3)==2
```

```output
true
```

### math.fraction

```tripol
func math.fraction(x:float) ->float
```

EN · Signed fractional part
ES · Parte fraccionaria con signo

```tripol
import tripol.math

show math.fraction(-2.5)==-0.5
```

```output
true
```

### math.reciprocal

```tripol
func math.reciprocal(x:float) ->float
```

EN · Multiplicative inverse
ES · Inverso multiplicativo

```tripol
import tripol.math

show math.reciprocal(4.0)==0.25
```

```output
true
```

### math.radians

```tripol
func math.radians(x:float) ->float
```

EN · Degrees to radians
ES · Convierte grados a radianes

```tripol
import tripol.math

show math.approximately(math.radians(180.0),math.pi())
```

```output
true
```

### math.degrees

```tripol
func math.degrees(x:float) ->float
```

EN · Radians to degrees
ES · Convierte radianes a grados

```tripol
import tripol.math

show math.approximately(math.degrees(math.pi()),180.0)
```

```output
true
```

### math.sin

```tripol
func math.sin(x:float) ->float
```

EN · Sine in radians
ES · Seno en radianes

```tripol
import tripol.math

show math.approximately(math.sin(math.pi()/6.0),0.5)
```

```output
true
```

### math.cos

```tripol
func math.cos(x:float) ->float
```

EN · Cosine in radians
ES · Coseno en radianes

```tripol
import tripol.math

show math.approximately(math.cos(math.pi()/3.0),0.5)
```

```output
true
```

### math.tan

```tripol
func math.tan(x:float) ->float
```

EN · Tangent in radians
ES · Tangente en radianes

```tripol
import tripol.math

show math.approximately(math.tan(math.pi()/4.0),1.0)
```

```output
true
```

### math.atan

```tripol
func math.atan(x:float) ->float
```

EN · Arctangent in radians
ES · Arcotangente en radianes

```tripol
import tripol.math

show math.approximately(math.atan(1.0),math.pi()/4.0)
```

```output
true
```

### math.atan2

```tripol
func math.atan2(y:float,x:float) ->float
```

EN · Quadrant-aware angle from y,x
ES · Ángulo según cuadrante desde y,x

```tripol
import tripol.math

show math.approximately(math.atan2(1.0,-1.0),3.0*math.pi()/4.0)
```

```output
true
```

### math.asin

```tripol
func math.asin(x:float) ->float
```

EN · Arcsine in radians
ES · Arcoseno en radianes

```tripol
import tripol.math

show math.approximately(math.asin(0.5),math.pi()/6.0)
```

```output
true
```

### math.acos

```tripol
func math.acos(x:float) ->float
```

EN · Arccosine in radians
ES · Arcocoseno en radianes

```tripol
import tripol.math

show math.approximately(math.acos(0.5),math.pi()/3.0)
```

```output
true
```

### math.ln

```tripol
func math.ln(x:float) ->float
```

EN · Natural logarithm
ES · Logaritmo natural

```tripol
import tripol.math

show math.approximately(math.ln(math.e()),1.0)
```

```output
true
```

### math.log2

```tripol
func math.log2(x:float) ->float
```

EN · Base-two logarithm
ES · Logaritmo en base dos

```tripol
import tripol.math

show math.approximately(math.log2(1024.0),10.0)
```

```output
true
```

### math.log10

```tripol
func math.log10(x:float) ->float
```

EN · Base-ten logarithm
ES · Logaritmo en base diez

```tripol
import tripol.math

show math.approximately(math.log10(1000.0),3.0)
```

```output
true
```

### math.log

```tripol
func math.log(x:float,base:float) ->float
```

EN · Logarithm in a given base
ES · Logaritmo en una base indicada

```tripol
import tripol.math

show math.approximately(math.log(81.0,3.0),4.0)
```

```output
true
```

### math.exp

```tripol
func math.exp(x:float) ->float
```

EN · Natural exponential
ES · Exponencial natural

```tripol
import tripol.math

show math.approximately(math.exp(1.0),math.e())
```

```output
true
```

### math.pow

```tripol
func math.pow(base:float,exponent:float) ->float
func math.pow(base:int,exponent:int) ->int
func math.pow(base:float,exponent:int) ->float
func math.pow(base:int,exponent:float) ->float
```

EN · Integer or floating-point power
ES · Potencia entera o decimal

```tripol
import tripol.math

show math.pow(2,10)==1024 and math.approximately(math.pow(2.0,0.5),sqrt(2.0))
```

```output
true
```

### math.nth_root

```tripol
func math.nth_root(x:float,n:int) ->float
```

EN · Positive-degree real root
ES · Raíz real de grado positivo

```tripol
import tripol.math

show math.approximately(math.nth_root(81.0,4),3.0)
```

```output
true
```

### math.cbrt

```tripol
func math.cbrt(x:float) ->float
```

EN · Real cube root
ES · Raíz cúbica real

```tripol
import tripol.math

show math.approximately(math.cbrt(-27.0),-3.0)
```

```output
true
```

### math.sinh

```tripol
func math.sinh(x:float) ->float
```

EN · Hyperbolic sine
ES · Seno hiperbólico

```tripol
import tripol.math

show math.approximately(math.sinh(1.0),1.1752011936438014)
```

```output
true
```

### math.cosh

```tripol
func math.cosh(x:float) ->float
```

EN · Hyperbolic cosine
ES · Coseno hiperbólico

```tripol
import tripol.math

show math.approximately(math.cosh(1.0),1.5430806348152437)
```

```output
true
```

### math.tanh

```tripol
func math.tanh(x:float) ->float
```

EN · Hyperbolic tangent
ES · Tangente hiperbólica

```tripol
import tripol.math

show math.approximately(math.tanh(1.0),0.7615941559557649)
```

```output
true
```

### math.hypot

```tripol
func math.hypot(x:float,y:float) ->float
```

EN · Scaled Euclidean norm
ES · Norma euclidiana escalada

```tripol
import tripol.math

show math.hypot(3.0,4.0)==5.0
```

```output
true
```

### math.factorial

```tripol
func math.factorial(n:int) ->int
```

EN · Checked factorial, 0..20
ES · Factorial verificado, 0..20

```tripol
import tripol.math

show math.factorial(5)==120
```

```output
true
```

### math.fibonacci

```tripol
func math.fibonacci(n:int) ->int
```

EN · Fibonacci number, 0..92
ES · Número de Fibonacci, 0..92

```tripol
import tripol.math

show math.fibonacci(20)==6765
```

```output
true
```

### math.lcm

```tripol
func math.lcm(a:int,b:int) ->int
```

EN · Least common multiple
ES · Mínimo común múltiplo

```tripol
import tripol.math

show math.lcm(12,18)==36
```

```output
true
```

### math.is_even

```tripol
func math.is_even(n:int) ->bool
```

EN · Test even integer
ES · Comprueba entero par

```tripol
import tripol.math

show math.is_even(42)
```

```output
true
```

### math.is_odd

```tripol
func math.is_odd(n:int) ->bool
```

EN · Test odd integer
ES · Comprueba entero impar

```tripol
import tripol.math

show math.is_odd(-7)
```

```output
true
```

### math.is_prime

```tripol
func math.is_prime(n:int) ->bool
```

EN · Test primality by trial division
ES · Comprueba primalidad por división de prueba

```tripol
import tripol.math

show math.is_prime(97)
```

```output
true
```

### math.next_prime

```tripol
func math.next_prime(n:int) ->int
```

EN · Strictly next prime
ES · Siguiente primo estrictamente mayor

```tripol
import tripol.math

show math.next_prime(97)==101
```

```output
true
```

### math.divisors

```tripol
func math.divisors(n:int) ->list
```

EN · Sorted positive divisors
ES · Divisores positivos ordenados

```tripol
import tripol.math

d=math.divisors(12)
show len(d),d[0],d[5]
```

```output
6 1 12
```

### math.combinations

```tripol
func math.combinations(n:int,k:int) ->int
```

EN · Checked binomial coefficient
ES · Coeficiente binomial verificado

```tripol
import tripol.math

show math.combinations(5,2)==10
```

```output
true
```

### math.permutations

```tripol
func math.permutations(n:int,k:int) ->int
```

EN · Checked ordered selections
ES · Selecciones ordenadas verificadas

```tripol
import tripol.math

show math.permutations(5,3)==60
```

```output
true
```

### math.lerp

```tripol
func math.lerp(a:float,b:float,t:float) ->float
```

EN · Linear interpolation
ES · Interpolación lineal

```tripol
import tripol.math

show math.lerp(0.0,100.0,0.5)==50.0
```

```output
true
```

### math.inverse_lerp

```tripol
func math.inverse_lerp(a:float,b:float,value:float) ->float
```

EN · Position within an interval
ES · Posición relativa en un intervalo

```tripol
import tripol.math

show math.inverse_lerp(0.0,100.0,25.0)==0.25
```

```output
true
```

### math.smoothstep

```tripol
func math.smoothstep(t:float) ->float
```

EN · Clamped cubic easing
ES · Suavizado cúbico acotado

```tripol
import tripol.math

show math.smoothstep(0.5)==0.5
```

```output
true
```

### math.smootherstep

```tripol
func math.smootherstep(t:float) ->float
```

EN · Clamped quintic easing
ES · Suavizado quíntico acotado

```tripol
import tripol.math

show math.smootherstep(0.5)==0.5
```

```output
true
```

### math.remap

```tripol
func math.remap(value:float,old_min:float,old_max:float,new_min:float,new_max:float) ->float
```

EN · Map a value between ranges
ES · Transforma un valor entre rangos

```tripol
import tripol.math

show math.remap(5.0,0.0,10.0,0.0,100.0)==50.0
```

```output
true
```

### math.distance

```tripol
func math.distance(x:float,y:float,u:float,v:float) ->float
```

EN · Euclidean distance in 2D
ES · Distancia euclidiana 2D

```tripol
import tripol.math

show math.distance(0.0,0.0,3.0,4.0)==5.0
```

```output
true
```

### math.distance3d

```tripol
func math.distance3d(x:float,y:float,z:float,u:float,v:float,w:float) ->float
```

EN · Euclidean distance in 3D
ES · Distancia euclidiana 3D

```tripol
import tripol.math

show math.distance3d(0.0,0.0,0.0,0.0,3.0,4.0)==5.0
```

```output
true
```

### math.wrap

```tripol
func math.wrap(value:float,low:float,high:float) ->float
```

EN · Wrap into a half-open interval
ES · Envuelve en un intervalo semiabierto

```tripol
import tripol.math

show math.wrap(-1.0,0.0,10.0)==9.0
```

```output
true
```

### math.move_toward

```tripol
func math.move_toward(value:float,target:float,step:float) ->float
```

EN · Move toward target without overshoot
ES · Avanza al objetivo sin sobrepasarlo

```tripol
import tripol.math

show math.move_toward(0.0,10.0,3.0)==3.0
```

```output
true
```

### math.angle

```tripol
func math.angle(x:float,y:float,u:float,v:float) ->float
```

EN · Direction between points in radians
ES · Dirección entre puntos en radianes

```tripol
import tripol.math

show math.approximately(math.angle(0.0,0.0,1.0,1.0),math.pi()/4.0)
```

```output
true
```

## tripol.matrix — 6 functions, 0 methods

### matrix.size

```tripol
func matrix.size(rows:int,cols:int) ->int
```

EN · Calculate the number of elements in a valid matrix shape.
ES · Calcula cuántos elementos tiene una matriz de dimensiones válidas.

```tripol
import tripol.matrix

show matrix.size(2, 3)
```

```output
6
```

### matrix.zeros

```tripol
func matrix.zeros(rows:int,cols:int) ->ints
```

EN · Create a flat zero-filled integer matrix.
ES · Crea una matriz plana de enteros llena de ceros.

```tripol
import tripol.matrix

show matrix.zeros(2, 2)
```

```output
[0, 0, 0, 0]
```

### matrix.identity

```tripol
func matrix.identity(n:int) ->ints
```

EN · Create a square identity matrix in row-major order.
ES · Crea una matriz identidad cuadrada ordenada por filas.

```tripol
import tripol.matrix

show matrix.identity(2)
```

```output
[1, 0, 0, 1]
```

### matrix.transpose

```tripol
func matrix.transpose(a:ints,rows:int,cols:int) ->ints
```

EN · Swap rows and columns of a flat matrix.
ES · Intercambia filas y columnas de una matriz plana.

```tripol
import tripol.matrix

a = [1, 2, 3, 4, 5, 6]
show matrix.transpose(a, 2, 3)
```

```output
[1, 4, 2, 5, 3, 6]
```

### matrix.add

```tripol
func matrix.add(a:ints,b:ints) ->ints
```

EN · Add matching elements of two equally sized matrices.
ES · Suma elementos correspondientes de dos matrices de igual tamaño.

```tripol
import tripol.matrix

a = [1, 2]
b = [3, 4]
show matrix.add(a, b)
```

```output
[4, 6]
```

### matrix.dot

```tripol
func matrix.dot(a:ints,b:ints) ->int
```

EN · Calculate the dot product of two integer vectors.
ES · Calcula el producto escalar de dos vectores enteros.

```tripol
import tripol.matrix

a = [1, 2]
b = [3, 4]
show matrix.dot(a, b)
```

```output
11
```

## tripol.memory — 4 functions, 0 methods

### memory.capacity

```tripol
func memory.capacity() ->int
```

EN · Report the target's arena capacity in bytes.
ES · Informa la capacidad de la arena de memoria del destino en bytes.

```tripol
import tripol.memory

show memory.capacity()
```

### memory.used

```tripol
func memory.used() ->int
```

EN · Report the currently charged arena bytes.
ES · Informa los bytes de arena actualmente utilizados.

```tripol
import tripol.memory

a = ints(10)
show memory.used()
```

### memory.committed

```tripol
func memory.committed() ->int
```

EN · Report committed arena bytes, according to the target.
ES · Informa los bytes comprometidos de la arena según el destino.

```tripol
import tripol.memory

show memory.committed()
```

### memory.available

```tripol
func memory.available() ->int
```

EN · Report arena capacity minus usage.
ES · Informa la capacidad de arena menos su uso.

```tripol
import tripol.memory

show memory.available()
```

## tripol.network — 6 functions, 5 methods

### network.ipv4

```tripol
func network.ipv4(a:int,b:int,c:int,d:int) ->int
```

EN · Pack four IPv4 octets into an unsigned 32-bit integer.
ES · Empaqueta cuatro octetos IPv4 en un entero de 32 bits sin signo.

```tripol
import tripol.network

show network.ipv4(127, 0, 0, 1)
```

```output
2130706433
```

### network.exchange

```tripol
func network.exchange(address:int,port:int,request:string) ->string
```

EN · Send a TCP request and read text until the peer closes.
ES · Envía una petición TCP y lee texto hasta que el otro extremo cierra.

```tripol
import tripol.network

response = network.exchange(network.loopback(), 8080, "hello")
show response
```

### network.loopback

```tripol
func network.loopback() ->int
```

EN · Return the packed address 127.0.0.1.
ES · Devuelve la dirección empaquetada 127.0.0.1.

```tripol
import tripol.network

show network.loopback()
```

```output
2130706433
```

### network.datagram

```tripol
func network.datagram(address:string,port:int,data:string,timeout=1000) ->SocketTask
```

EN · Send a UTF-8 datagram and await a reply from the same peer.
ES · Envía un datagrama UTF-8 y espera una respuesta del mismo destino.

```tripol
import tripol.network

job = network.datagram("127.0.0.1", 9000, "ping", 500)
show job.wait().data
```

### network.datagram_hex

```tripol
func network.datagram_hex(address:string,port:int,data:string,timeout=1000) ->SocketTask
```

EN · Exchange binary datagrams represented as lowercase hexadecimal.
ES · Intercambia datagramas binarios en hexadecimal minúsculo.

```tripol
import tripol.network

job = network.datagram_hex("127.0.0.1", 9000, "0001ff", 500)
show job.wait().data
```

### network.tcp

```tripol
func network.tcp(address:string,port:int,data:string,timeout=5000) ->SocketTask
```

EN · Write to a TCP socket, half-close and read a UTF-8 reply until EOF.
ES · Escribe en un socket TCP, cierra la escritura y lee texto UTF-8 hasta EOF.

```tripol
import tripol.network

job = network.tcp("127.0.0.1", 9000, "ping", 500)
show job.wait().data
```

### network.SocketResult.ok

```tripol
func network.SocketResult.ok() ->bool
```

EN · Check whether the result succeeded.
ES · Comprueba si el resultado fue correcto.

```tripol
import tripol.network

job = network.datagram("127.0.0.1", 9000, "ping", 500)
reply = job.wait()
show reply.ok()
```

### network.SocketTask.poll

```tripol
func network.SocketTask.poll() ->SocketResult
```

EN · Check the task once and consume its final result when available.
ES · Consulta una vez y recoge el resultado final cuando esté disponible.

```tripol
import tripol.network

job = network.datagram("127.0.0.1", 9000, "ping", 500)
show job.poll().error
```

### network.SocketTask.wait

```tripol
func network.SocketTask.wait() ->SocketResult
```

EN · Collect the result while allowing the scheduler to run other tasks.
ES · Recoge el resultado y permite que el planificador ejecute otras tareas.

```tripol
import tripol.network

job = network.datagram("127.0.0.1", 9000, "ping", 500)
show job.wait().data
```

### network.SocketTask.cancel

```tripol
func network.SocketTask.cancel() ->bool
```

EN · Request cancellation and keep the result available to collect.
ES · Solicita la cancelación y deja el resultado disponible para recogerlo.

```tripol
import tripol.network

job = network.datagram("127.0.0.1", 9000, "ping", 500)
show job.cancel()
```

### network.SocketTask.close

```tripol
func network.SocketTask.close() ->bool
```

EN · Abandon the exchange and release its queue slot.
ES · Abandona el intercambio y libera su ranura.

```tripol
import tripol.network

job = network.datagram("127.0.0.1", 9000, "ping", 500)
show job.close()
```

## tripol.path — 6 functions, 0 methods

### path.separator

```tripol
func path.separator(b:int) ->bool
```

EN · Check whether a byte is a slash or backslash.
ES · Comprueba si un byte representa una barra normal o invertida.

```tripol
import tripol.path

show path.separator(47)
show path.separator(92)
```

```output
true
true
```

### path.last_separator

```tripol
func path.last_separator(s:string) ->int
```

EN · Find the final separator's byte index, or -1.
ES · Busca el índice por bytes del último separador, o -1.

```tripol
import tripol.path

show path.last_separator("a/b.txt")
```

```output
1
```

### path.basename

```tripol
func path.basename(s:string) ->string
```

EN · Return the last path component.
ES · Devuelve el último componente de una ruta.

```tripol
import tripol.path

show path.basename("docs/main.tri")
```

```output
main.tri
```

### path.dirname

```tripol
func path.dirname(s:string) ->string
```

EN · Return the path before the last separator.
ES · Devuelve la ruta anterior al último separador.

```tripol
import tripol.path

show path.dirname("docs/main.tri")
```

```output
docs
```

### path.extension

```tripol
func path.extension(s:string) ->string
```

EN · Return the last filename extension, including its dot.
ES · Devuelve la última extensión del nombre, incluyendo el punto.

```tripol
import tripol.path

show path.extension("main.tri")
```

```output
.tri
```

### path.join

```tripol
func path.join(a:string,b:string) ->string
```

EN · Join path text with a slash when needed.
ES · Une textos de ruta con una barra cuando hace falta.

```tripol
import tripol.path

show path.join("docs", "main.tri")
```

```output
docs/main.tri
```

## tripol.process — 3 functions, 0 methods

### process.id

```tripol
func process.id() ->int
```

EN · Read the operating system identifier of the current native process.
ES · Lee el identificador que el sistema operativo asignó al proceso nativo actual.

```tripol
import tripol.process

show process.id()>0
```

### process.platform

```tripol
func process.platform() ->string
```

EN · Return the current target name for the running program.
ES · Devuelve el nombre del destino en el que se ejecuta el programa.

```tripol
import tripol.process

show process.platform()!="unknown"
```

```output
true
```

### process.exit

```tripol
func process.exit(code=0) ->int
```

EN · End the current native process with the given status code.
ES · Termina el proceso nativo actual con el código indicado.

```tripol
import tripol.process

show "Done"
process.exit(0)
```

## tripol.profiler — 2 functions, 0 methods

### profiler.start

```tripol
func profiler.start() ->int
```

EN · Start measuring monotonic elapsed time in nanoseconds.
ES · Inicia una medición de tiempo monotónico en nanosegundos.

```tripol
import tripol.profiler

start = profiler.start()
show profiler.elapsed(start) >= 0
```

```output
true
```

### profiler.elapsed

```tripol
func profiler.elapsed(started:int) ->int
```

EN · Return elapsed nanoseconds since a profiler timestamp.
ES · Devuelve los nanosegundos transcurridos desde una marca del perfilador.

```tripol
import tripol.profiler

start = profiler.start()
total = 0
for i in range(100) {total += i}
show total
show profiler.elapsed(start)
```

## tripol.queue — 7 functions, 0 methods

### queue.create

```tripol
func queue.create(limit=32) ->ints
```

EN · Create an empty bounded FIFO queue.
ES · Crea una cola FIFO vacía de capacidad fija.

```tripol
import tripol.queue

q = queue.create(3)
show queue.size(q)
```

```output
0
```

### queue.capacity

```tripol
func queue.capacity(q:ints) ->int
```

EN · Return the maximum number of stored integers.
ES · Devuelve la cantidad máxima de enteros almacenados.

```tripol
import tripol.queue

q = queue.create(3)
show queue.capacity(q)
```

```output
3
```

### queue.size

```tripol
func queue.size(q:ints) ->int
```

EN · Return the number of stored integers.
ES · Devuelve la cantidad de enteros almacenados.

```tripol
import tripol.queue

q = queue.create(3)
queue.push(q, 10)
show queue.size(q)
```

```output
1
```

### queue.push

```tripol
func queue.push(q:ints,value:int) ->bool
```

EN · Add an integer; return false when the container is full.
ES · Añade un entero; devuelve false cuando el contenedor está lleno.

```tripol
import tripol.queue

q = queue.create(3)
show queue.push(q, 10)
```

```output
true
```

### queue.peek

```tripol
func queue.peek(q:ints) ->int
```

EN · Read the oldest value without removing it.
ES · Lee el valor más antiguo sin eliminarlo.

```tripol
import tripol.queue

q = queue.create(3)
queue.push(q, 10)
queue.push(q, 20)
show queue.peek(q)
```

```output
10
```

### queue.pop

```tripol
func queue.pop(q:ints) ->int
```

EN · Remove and return the oldest value.
ES · Elimina y devuelve el valor más antiguo.

```tripol
import tripol.queue

q = queue.create(3)
queue.push(q, 10)
queue.push(q, 20)
show queue.pop(q)
```

```output
10
```

### queue.clear

```tripol
func queue.clear(q:ints) ->int
```

EN · Remove all logical entries and return the previous count.
ES · Elimina todas las entradas lógicas y devuelve la cantidad anterior.

```tripol
import tripol.queue

q = queue.create(3)
queue.push(q, 10)
queue.push(q, 20)
show queue.clear(q)
show queue.size(q)
```

```output
2
0
```

## tripol.random — 41 functions, 6 methods

### random.next

```tripol
func random.next(seed:int) -> int
```

EN · Advance the deterministic pseudorandom seed.
ES · Avanza la semilla pseudoaleatoria determinista.

```tripol
import tripol.random

show random.next(1)
```

```output
48271
```

### random.unit

```tripol
func random.unit(seed:int) -> float
func random.unit() ->float
```

EN · Legacy seeded Park–Miller unit or global Xoshiro unit in [0,1).
ES · Unidad Park–Miller con semilla o unidad Xoshiro global en [0,1).

```tripol
import tripol.random

show random.unit(1) > 0.0
```

```output
true
```

### random.bounded

```tripol
func random.bounded(seed:int,limit:int) -> int
```

EN · Generate a deterministic integer from 0 to limit-1.
ES · Genera un entero determinista desde 0 hasta limit-1.

```tripol
import tripol.random

show random.bounded(1, 10)
```

```output
0
```

### random.seed

```tripol
func random.seed(value:int) ->int
```

EN · Set the global seed
ES · Establece la semilla global

```tripol
import tripol.random

show random.seed(42)
```

```output
42
```

### random.reset

```tripol
func random.reset() ->int
```

EN · Replay the last global seed
ES · Reinicia la última semilla global

```tripol
import tripol.random

random.seed(42)
a=random.int(1,100)
random.reset()
show a==random.int(1,100)
```

```output
true
```

### random.int

```tripol
func random.int(low:int,high:int) ->int
```

EN · Unbiased inclusive integer interval
ES · Intervalo entero inclusivo sin sesgo de módulo

```tripol
import tripol.random

random.seed(42)
show random.int(5,5)==5
```

```output
true
```

### random.float

```tripol
func random.float(low:float,high:float) ->float
```

EN · Uniform decimal interval
ES · Intervalo decimal uniforme

```tripol
import tripol.random

random.seed(42)
x=random.float(0.0,1.0)
show x>=0.0 and x<=1.0
```

```output
true
```

### random.bool

```tripol
func random.bool() ->bool
```

EN · Random boolean
ES · Booleano aleatorio

```tripol
import tripol.random

random.seed(42)
a=random.bool()
random.reset()
show a==random.bool()
```

```output
true
```

### random.range

```tripol
func random.range(low:int,high:int) ->int
func random.range(low:float,high:float) ->float
```

EN · Integer or decimal interval
ES · Intervalo entero o decimal

```tripol
import tripol.random

random.seed(42)
show random.range(4,4)==4,random.range(2.0,2.0)==2.0
```

```output
true true
```

### random.sign

```tripol
func random.sign() ->int
```

EN · Random -1 or 1
ES · Signo aleatorio -1 o 1

```tripol
import tripol.random

random.seed(42)
x=random.sign()
show x==-1 or x==1
```

```output
true
```

### random.digit

```tripol
func random.digit() ->int
```

EN · Random digit 0..9
ES · Dígito aleatorio 0..9

```tripol
import tripol.random

random.seed(42)
x=random.digit()
show x>=0 and x<=9
```

```output
true
```

### random.chance

```tripol
func random.chance(percent:float) ->bool
func random.chance(percent:int) ->bool
```

EN · Percent probability 0..100
ES · Probabilidad porcentual 0..100

```tripol
import tripol.random

show random.chance(0),random.chance(100)
```

```output
false true
```

### random.bernoulli

```tripol
func random.bernoulli(p:float) ->bool
```

EN · Bernoulli probability 0..1
ES · Probabilidad Bernoulli 0..1

```tripol
import tripol.random

show random.bernoulli(0.0),random.bernoulli(1.0)
```

```output
false true
```

### random.uniform

```tripol
func random.uniform(low:float,high:float) ->float
```

EN · Uniform decimal distribution
ES · Distribución decimal uniforme

```tripol
import tripol.random

show random.uniform(2.0,2.0)==2.0
```

```output
true
```

### random.normal

```tripol
func random.normal(mean=0.0,deviation=1.0) ->float
```

EN · Box–Muller normal distribution
ES · Distribución normal Box–Muller

```tripol
import tripol.random

random.seed(42)
show random.normal(10.0,0.0)==10.0
```

```output
true
```

### random.exponential

```tripol
func random.exponential(rate:float) ->float
```

EN · Exponential distribution with positive rate
ES · Distribución exponencial con tasa positiva

```tripol
import tripol.random

random.seed(42)
show random.exponential(2.0)>=0.0
```

```output
true
```

### random.binomial

```tripol
func random.binomial(trials:int,p:float) ->int
```

EN · Binomial count of successes
ES · Número binomial de éxitos

```tripol
import tripol.random

show random.binomial(10,1.0)==10
```

```output
true
```

### random.poisson

```tripol
func random.poisson(lambda:float) ->int
```

EN · Poisson count (lambda 0..30)
ES · Conteo de Poisson (lambda 0..30)

```tripol
import tripol.random

show random.poisson(0.0)
```

```output
0
```

### random.triangular

```tripol
func random.triangular(low:float,high:float,mode:float) ->float
```

EN · Triangular distribution
ES · Distribución triangular

```tripol
import tripol.random

random.seed(42)
x=random.triangular(0.0,1.0,0.5)
show x>=0.0 and x<=1.0
```

```output
true
```

### random.permutation

```tripol
func random.permutation(n:int) ->list
```

EN · Fisher–Yates permutation of indices
ES · Permutación Fisher–Yates de índices

```tripol
import tripol.random

random.seed(42)
p=random.permutation(5)
p.sort()
show p
```

```output
[0, 1, 2, 3, 4]
```

### random.unique_ints

```tripol
func random.unique_ints(low:int,high:int,count:int) ->list
```

EN · Sample unique integers
ES · Muestra de enteros únicos

```tripol
import tripol.random

random.seed(42)
p=random.unique_ints(5,7,3)
p.sort()
show p
```

```output
[5, 6, 7]
```

### random.weighted_choice

```tripol
func random.weighted_choice(weights:float_list) ->int
func random.weighted_choice(items:list,weights:float_list) ->int
func random.weighted_choice(items:string_list,weights:float_list) ->string
func random.weighted_choice(items:float_list,weights:float_list) ->float
func random.weighted_choice(items:bool_list,weights:float_list) ->bool
```

EN · Select by nonnegative weights; one argument returns an index
ES · Elige según pesos no negativos; un argumento devuelve índice

```tripol
import tripol.random

items=list(["a","b"])
weights=list([0.0,1.0])
show random.weighted_choice(items,weights)
```

```output
b
```

### random.choice

```tripol
func random.choice(items:list) ->int
func random.choice(items:string_list) ->string
func random.choice(items:float_list) ->float
func random.choice(items:bool_list) ->bool
```

EN · Choose one element of a typed list
ES · Elige un elemento de una lista tipada

```tripol
import tripol.random

show random.choice(list(["Ada"]))
```

```output
Ada
```

### random.choices

```tripol
func random.choices(items:list,count:int) ->list
func random.choices(items:string_list,count:int) ->string_list
func random.choices(items:float_list,count:int) ->float_list
func random.choices(items:bool_list,count:int) ->bool_list
```

EN · Sample with replacement
ES · Selecciona con reemplazo

```tripol
import tripol.random

show random.choices(list([7]),3)
```

```output
[7, 7, 7]
```

### random.shuffle

```tripol
func random.shuffle(items:list) ->list
func random.shuffle(items:string_list) ->string_list
func random.shuffle(items:float_list) ->float_list
func random.shuffle(items:bool_list) ->bool_list
```

EN · Return a shuffled copy of a list
ES · Devuelve una copia mezclada de una lista

```tripol
import tripol.random

random.seed(42)
a=list([1,2,3])
b=random.shuffle(a)
b.sort()
show b,a
```

```output
[1, 2, 3] [1, 2, 3]
```

### random.sample

```tripol
func random.sample(items:list,count:int) ->list
func random.sample(items:string_list,count:int) ->string_list
func random.sample(items:float_list,count:int) ->float_list
func random.sample(items:bool_list,count:int) ->bool_list
```

EN · Sample positions without replacement
ES · Selecciona posiciones sin reemplazo

```tripol
import tripol.random

random.seed(42)
a=random.sample(list([1,2,3]),3)
a.sort()
show a
```

```output
[1, 2, 3]
```

### random.letter

```tripol
func random.letter() ->string
```

EN · Random ASCII letter
ES · Letra ASCII aleatoria

```tripol
import tripol.random

show len(random.letter())
```

```output
1
```

### random.lowercase

```tripol
func random.lowercase() ->string
```

EN · Random lowercase ASCII letter
ES · Letra ASCII minúscula aleatoria

```tripol
import tripol.random

show len(random.lowercase())
```

```output
1
```

### random.uppercase

```tripol
func random.uppercase() ->string
```

EN · Random uppercase ASCII letter
ES · Letra ASCII mayúscula aleatoria

```tripol
import tripol.random

show len(random.uppercase())
```

```output
1
```

### random.string

```tripol
func random.string(length:int,alphabet="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ") ->string
```

EN · Random string from an ASCII alphabet
ES · Texto aleatorio de alfabeto ASCII

```tripol
import tripol.random

show random.string(4,"x")
```

```output
xxxx
```

### random.alphanumeric

```tripol
func random.alphanumeric(length:int) ->string
```

EN · Random ASCII alphanumeric text
ES · Texto alfanumérico ASCII aleatorio

```tripol
import tripol.random

show len(random.alphanumeric(8))
```

```output
8
```

### random.hex

```tripol
func random.hex(length:int) ->string
```

EN · Random lowercase hexadecimal text
ES · Texto hexadecimal en minúsculas aleatorio

```tripol
import tripol.random

show len(random.hex(8))
```

```output
8
```

### random.dice

```tripol
func random.dice(sides=6) ->int
```

EN · Roll an inclusive die
ES · Lanza un dado inclusivo

```tripol
import tripol.random

show random.dice(1)
```

```output
1
```

### random.coin

```tripol
func random.coin() ->string
```

EN · Return heads or tails
ES · Devuelve heads o tails

```tripol
import tripol.random

random.seed(42)
x=random.coin()
show x=="heads" or x=="tails"
```

```output
true
```

### random.color

```tripol
func random.color() ->int
```

EN · Packed RGB24 color
ES · Color RGB24 empaquetado

```tripol
import tripol.random

random.seed(42)
x=random.color()
show x>=0 and x<=16777215
```

```output
true
```

### random.angle

```tripol
func random.angle() ->float
```

EN · Uniform angle in radians
ES · Ángulo uniforme en radianes

```tripol
import tripol.random

random.seed(42)
x=random.angle()
show x>=0.0 and x<6.283185307179586
```

```output
true
```

### random.point2d

```tripol
func random.point2d(low:float,high:float) ->float_list
```

EN · Uniform 2D point
ES · Punto uniforme 2D

```tripol
import tripol.random

p=random.point2d(1.0,1.0)
show len(p),p[0]==1.0,p[1]==1.0
```

```output
2 true true
```

### random.point3d

```tripol
func random.point3d(low:float,high:float) ->float_list
```

EN · Uniform 3D point
ES · Punto uniforme 3D

```tripol
import tripol.random

p=random.point3d(1.0,1.0)
show len(p),p[2]==1.0
```

```output
3 true
```

### random.direction2d

```tripol
func random.direction2d() ->float_list
```

EN · Uniform unit direction in 2D
ES · Dirección unitaria uniforme 2D

```tripol
import tripol.random

random.seed(42)
p=random.direction2d()
show len(p),p[0]*p[0]+p[1]*p[1]>0.999999
```

```output
2 true
```

### random.direction3d

```tripol
func random.direction3d() ->float_list
```

EN · Uniform unit direction on a sphere
ES · Dirección unitaria uniforme en una esfera

```tripol
import tripol.random

random.seed(42)
p=random.direction3d()
show len(p),p[0]*p[0]+p[1]*p[1]+p[2]*p[2]>0.999999
```

```output
3 true
```

### random.generator

```tripol
func random.generator(value:int) ->Generator
```

EN · Create an independent seeded generator
ES · Crea un generador independiente con semilla

```tripol
import tripol.random

g=random.generator(42)
h=random.generator(42)
show g.int(1,100)==h.int(1,100)
```

```output
true
```

### random.Generator.seed

```tripol
func random.Generator.seed(value:int) ->int
```

EN · Reseed independent generator
ES · Cambia la semilla independiente

```tripol
import tripol.random

g=random.generator(42)
show g.seed(7)
```

```output
7
```

### random.Generator.reset

```tripol
func random.Generator.reset() ->int
```

EN · Replay independent seed
ES · Reinicia la semilla independiente

```tripol
import tripol.random

g=random.generator(42)
a=g.int(1,100)
g.reset()
show a==g.int(1,100)
```

```output
true
```

### random.Generator.int

```tripol
func random.Generator.int(low:int,high:int) ->int
```

EN · Unbiased integer interval
ES · Intervalo entero sin sesgo

```tripol
import tripol.random

g=random.generator(42)
show g.int(3,3)
```

```output
3
```

### random.Generator.unit

```tripol
func random.Generator.unit() ->float
```

EN · Independent decimal in [0,1)
ES · Decimal independiente en [0,1)

```tripol
import tripol.random

g=random.generator(42)
x=g.unit()
show x>=0.0 and x<1.0
```

```output
true
```

### random.Generator.float

```tripol
func random.Generator.float(low:float,high:float) ->float
```

EN · Independent uniform decimal interval
ES · Intervalo decimal uniforme independiente

```tripol
import tripol.random

g=random.generator(42)
show g.float(3.0,3.0)==3.0
```

```output
true
```

### random.Generator.bool

```tripol
func random.Generator.bool() ->bool
```

EN · Independent random boolean
ES · Booleano aleatorio independiente

```tripol
import tripol.random

g=random.generator(42)
a=g.bool()
g.reset()
show a==g.bool()
```

```output
true
```

## tripol.regex — 2 functions, 0 methods

### regex.valid

```tripol
func regex.valid(pattern:string) ->bool
```

EN · Check if a pattern uses the supported literal, dot and star syntax.
ES · Comprueba si el patrón usa la sintaxis admitida de literales, punto y asterisco.

```tripol
import tripol.regex

show regex.valid("ab.*")
```

```output
true
```

### regex.matches

```tripol
func regex.matches(pattern:string,value:string) ->bool
```

EN · Match the complete string against a bounded byte-oriented pattern.
ES · Compara toda la cadena con un patrón acotado que opera sobre bytes.

```tripol
import tripol.regex

show regex.matches("ab.*","abacus")
```

```output
true
```

## tripol.search — 4 functions, 0 methods

### search.linear

```tripol
func search.linear(a:ints, value:int) -> int
```

EN · Find the first occurrence of a value, or -1.
ES · Busca la primera aparición de un valor, o -1.

```tripol
import tripol.search

a = [8, 3, 8]
show search.linear(a, 8)
```

```output
0
```

### search.lower_bound

```tripol
func search.lower_bound(a:ints, value:int) -> int
```

EN · Find the insertion index in an ascending sorted array.
ES · Busca el índice de inserción en un arreglo ordenado ascendentemente.

```tripol
import tripol.search

a = [1, 3, 5]
show search.lower_bound(a, 4)
```

```output
2
```

### search.binary

```tripol
func search.binary(a:ints, value:int) -> int
```

EN · Find a value in an ascending sorted array, or -1.
ES · Busca un valor en un arreglo ordenado ascendentemente, o -1.

```tripol
import tripol.search

a = [1, 3, 5]
show search.binary(a, 5)
```

```output
2
```

### search.last

```tripol
func search.last(a:ints,value:int) -> int
```

EN · Find the last occurrence of a value, or -1.
ES · Busca la última aparición de un valor, o -1.

```tripol
import tripol.search

a = [8, 3, 8]
show search.last(a, 8)
```

```output
2
```

## tripol.sequences — 4 functions, 0 methods

### sequences.arithmetic

```tripol
func sequences.arithmetic(n:int,start:int,step:int) ->ints
```

EN · Create a sequence by adding a constant step.
ES · Crea una secuencia sumando un paso constante.

```tripol
import tripol.sequences

show sequences.arithmetic(4, 2, 3)
```

```output
[2, 5, 8, 11]
```

### sequences.fibonacci

```tripol
func sequences.fibonacci(n:int) ->ints
```

EN · Create the first n Fibonacci numbers, beginning at zero.
ES · Crea los primeros n números de Fibonacci empezando por cero.

```tripol
import tripol.sequences

show sequences.fibonacci(7)
```

```output
[0, 1, 1, 2, 3, 5, 8]
```

### sequences.factorial

```tripol
func sequences.factorial(n:int) ->int
```

EN · Calculate n factorial for integers from 0 to 20.
ES · Calcula el factorial de un entero de 0 a 20.

```tripol
import tripol.sequences

show sequences.factorial(5)
```

```output
120
```

### sequences.triangular

```tripol
func sequences.triangular(n:int) ->int
```

EN · Calculate the sum of integers from 1 to n.
ES · Calcula la suma de enteros desde 1 hasta n.

```tripol
import tripol.sequences

show sequences.triangular(5)
```

```output
15
```

## tripol.simd — 1 functions, 0 methods

### simd.equal

```tripol
func simd.equal(a:ints,b:ints) ->bool
```

EN · Compare lengths and contents of two integer arrays.
ES · Compara la longitud y el contenido de dos arreglos de enteros.

```tripol
import tripol.simd

a = [1, 2]
b = [1, 2]
show simd.equal(a, b)
```

```output
true
```

## tripol.sort — 4 functions, 0 methods

### sort.sift

```tripol
func sort.sift(a:ints, root:int, size:int) -> int
```

EN · Restore the max-heap property below a selected root in a dynamic array.
ES · Restaura la propiedad de montículo máximo bajo una raíz en un arreglo dinámico.

```tripol
import tripol.sort

a = ints(3)
a[0] = 1
a[1] = 3
a[2] = 2
sort.sift(a, 0, 3)
show a
```

```output
[3, 1, 2]
```

### sort.ascending

```tripol
func sort.ascending(a:ints) -> ints
```

EN · Return a sorted copy from smallest to largest.
ES · Devuelve una copia ordenada de menor a mayor.

```tripol
import tripol.sort

a = [3, 1, 2]
show sort.ascending(a)
```

```output
[1, 2, 3]
```

### sort.descending

```tripol
func sort.descending(a:ints) -> ints
```

EN · Return a sorted copy from largest to smallest.
ES · Devuelve una copia ordenada de mayor a menor.

```tripol
import tripol.sort

a = [3, 1, 2]
show sort.descending(a)
```

```output
[3, 2, 1]
```

### sort.sorted

```tripol
func sort.sorted(a:ints) -> bool
```

EN · Check whether an array is sorted in ascending order.
ES · Comprueba si un arreglo está ordenado ascendentemente.

```tripol
import tripol.sort

a = [1, 2, 3]
show sort.sorted(a)
```

```output
true
```

## tripol.stack — 7 functions, 0 methods

### stack.create

```tripol
func stack.create(limit=32) ->ints
```

EN · Create an empty bounded LIFO stack.
ES · Crea una pila LIFO vacía de capacidad fija.

```tripol
import tripol.stack

s = stack.create(3)
show stack.size(s)
```

```output
0
```

### stack.capacity

```tripol
func stack.capacity(s:ints) ->int
```

EN · Return the maximum number of stored integers.
ES · Devuelve la cantidad máxima de enteros almacenados.

```tripol
import tripol.stack

s = stack.create(3)
show stack.capacity(s)
```

```output
3
```

### stack.size

```tripol
func stack.size(s:ints) ->int
```

EN · Return the number of stored integers.
ES · Devuelve la cantidad de enteros almacenados.

```tripol
import tripol.stack

s = stack.create(3)
stack.push(s, 10)
show stack.size(s)
```

```output
1
```

### stack.push

```tripol
func stack.push(s:ints,value:int) ->bool
```

EN · Add an integer; return false when the container is full.
ES · Añade un entero; devuelve false cuando el contenedor está lleno.

```tripol
import tripol.stack

s = stack.create(3)
show stack.push(s, 10)
```

```output
true
```

### stack.peek

```tripol
func stack.peek(s:ints) ->int
```

EN · Read the last inserted value without removing it.
ES · Lee el último valor insertado sin eliminarlo.

```tripol
import tripol.stack

s = stack.create(3)
stack.push(s, 10)
stack.push(s, 20)
show stack.peek(s)
```

```output
20
```

### stack.pop

```tripol
func stack.pop(s:ints) ->int
```

EN · Remove and return the last inserted value.
ES · Elimina y devuelve el último valor insertado.

```tripol
import tripol.stack

s = stack.create(3)
stack.push(s, 10)
stack.push(s, 20)
show stack.pop(s)
```

```output
20
```

### stack.clear

```tripol
func stack.clear(s:ints) ->int
```

EN · Remove all logical entries and return the previous count.
ES · Elimina todas las entradas lógicas y devuelve la cantidad anterior.

```tripol
import tripol.stack

s = stack.create(3)
stack.push(s, 10)
stack.push(s, 20)
show stack.clear(s)
show stack.size(s)
```

```output
2
0
```

## tripol.stats — 61 functions, 11 methods

### stats.mean

```tripol
func stats.mean(a:ints) ->float
func stats.mean(a:float_list) ->float
```

EN · Calculate the arithmetic average of a nonempty array.
ES · Calcula el promedio aritmético de un arreglo no vacío.

```tripol
import tripol.stats

a = [2, 4, 6]
show stats.mean(a)
```

```output
4.000000
```

### stats.accumulator

```tripol
func stats.accumulator() ->StatsAccumulator
```

EN · Create a constant-space streaming statistics accumulator
ES · Crea un acumulador estadístico de memoria constante

```tripol
import tripol.stats

s=stats.accumulator()
s.add(10)
s.add(20)
show s.mean()
```

```output
15.000000
```

### stats.total

```tripol
func stats.total(a:ints) -> int
func stats.total(a:float_list) ->float
```

EN · Sum all array elements.
ES · Suma todos los elementos del arreglo.

```tripol
import tripol.stats

a = [2, 4, 6]
show stats.total(a)
```

```output
12
```

### stats.minimum

```tripol
func stats.minimum(a:ints) -> int
func stats.minimum(a:float_list) ->float
```

EN · Find the smallest element of a nonempty array.
ES · Busca el menor elemento de un arreglo no vacío.

```tripol
import tripol.stats

a = [2, 4, 6]
show stats.minimum(a)
```

```output
2
```

### stats.maximum

```tripol
func stats.maximum(a:ints) -> int
func stats.maximum(a:float_list) ->float
```

EN · Find the largest element of a nonempty array.
ES · Busca el mayor elemento de un arreglo no vacío.

```tripol
import tripol.stats

a = [2, 4, 6]
show stats.maximum(a)
```

```output
6
```

### stats.predict

```tripol
func stats.predict(model:LinearModel,x:float) ->float
func stats.predict(model:LinearModel,x:int) ->float
```

EN · Predict from a fitted linear model
ES · Predice usando un modelo lineal ajustado

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
m=stats.linear_regression(a,b)
show stats.predict(m,6)
```

```output
12.000000
```

### stats.variance

```tripol
func stats.variance(a:ints) ->float
func stats.variance(a:float_list) ->float
```

EN · Calculate population variance (divide by n).
ES · Calcula la varianza poblacional (divide entre n).

```tripol
import tripol.stats

a = [2, 4]
show stats.variance(a)
```

```output
1.000000
```

### stats.deviation

```tripol
func stats.deviation(a:ints) ->float
func stats.deviation(a:float_list) ->float
```

EN · Calculate population standard deviation.
ES · Calcula la desviación estándar poblacional.

```tripol
import tripol.stats

a = [2, 4]
show stats.deviation(a)
```

```output
1.000000
```

### stats.sample_variance

```tripol
func stats.sample_variance(a:ints) ->float
func stats.sample_variance(a:float_list) ->float
```

EN · Sample variance with n-1 denominator
ES · Varianza muestral con denominador n-1

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.sample_variance(a)
```

```output
2.500000
```

### stats.sample_deviation

```tripol
func stats.sample_deviation(a:ints) ->float
func stats.sample_deviation(a:float_list) ->float
```

EN · Sample standard deviation
ES · Desviación estándar muestral

```tripol
import tripol.stats

b=[1,3]
show stats.sample_deviation(b)
```

```output
1.414214
```

### stats.quantile

```tripol
func stats.quantile(a:ints,q:float) ->float
func stats.quantile(a:float_list,q:float) ->float
```

EN · Interpolated quantile 0..1
ES · Cuantil interpolado 0..1

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.quantile(a,0.25)
```

```output
2.000000
```

### stats.percentile

```tripol
func stats.percentile(a:ints,p:float) ->float
func stats.percentile(a:float_list,p:float) ->float
```

EN · Interpolated percentile 0..100
ES · Percentil interpolado 0..100

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.percentile(a,75.0)
```

```output
4.000000
```

### stats.median

```tripol
func stats.median(a:ints) ->float
func stats.median(a:float_list) ->float
```

EN · Type-7 interpolated median
ES · Mediana interpolada tipo 7

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.median(a)
```

```output
3.000000
```

### stats.mode

```tripol
func stats.mode(a:ints) ->int
func stats.mode(a:float_list) ->float
```

EN · Most frequent value; ties choose smallest
ES · Moda; en empate elige el menor

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.mode(a)
```

```output
1
```

### stats.range

```tripol
func stats.range(a:ints) ->float
func stats.range(a:float_list) ->float
```

EN · Maximum minus minimum as float
ES · Máximo menos mínimo como decimal

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.range(a)
```

```output
4.000000
```

### stats.midrange

```tripol
func stats.midrange(a:ints) ->float
func stats.midrange(a:float_list) ->float
```

EN · Midpoint of extrema
ES · Punto medio de los extremos

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.midrange(a)
```

```output
3.000000
```

### stats.geometric_mean

```tripol
func stats.geometric_mean(a:ints) ->float
func stats.geometric_mean(a:float_list) ->float
```

EN · Geometric mean of nonnegative values
ES · Media geométrica de valores no negativos

```tripol
import tripol.stats

b=[4,4,4]
show stats.geometric_mean(b)
```

```output
4.000000
```

### stats.harmonic_mean

```tripol
func stats.harmonic_mean(a:ints) ->float
func stats.harmonic_mean(a:float_list) ->float
```

EN · Harmonic mean of positive values
ES · Media armónica de valores positivos

```tripol
import tripol.stats

b=[4,4,4]
show stats.harmonic_mean(b)
```

```output
4.000000
```

### stats.weighted_mean

```tripol
func stats.weighted_mean(a:ints,weights:float_list) ->float
func stats.weighted_mean(a:float_list,weights:float_list) ->float
```

EN · Mean with nonnegative float weights
ES · Media con pesos decimales no negativos

```tripol
import tripol.stats

a=[1,2,3,4,5]
w=list([1.0,1.0,1.0,1.0,1.0])
show stats.weighted_mean(a,w)
```

```output
3.000000
```

### stats.trimmed_mean

```tripol
func stats.trimmed_mean(a:ints,fraction:float) ->float
func stats.trimmed_mean(a:float_list,fraction:float) ->float
```

EN · Mean after removing floor(n*fraction) values at each end
ES · Media tras descartar floor(n*fracción) valores en cada extremo

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.trimmed_mean(a,0.2)
```

```output
3.000000
```

### stats.rms

```tripol
func stats.rms(a:ints) ->float
func stats.rms(a:float_list) ->float
```

EN · Scaled root mean square
ES · Media cuadrática escalada

```tripol
import tripol.stats

b=[3,3,3]
show stats.rms(b)
```

```output
3.000000
```

### stats.summary

```tripol
func stats.summary(a:ints) ->Summary
func stats.summary(a:float_list) ->Summary
```

EN · Return summary record with count, total, mean, median, extrema, variance and deviation
ES · Devuelve resumen con conteo, suma, media, mediana, extremos, varianza y desviación

```tripol
import tripol.stats

a=[1,2,3,4,5]
s=stats.summary(a)
show s.count,s.mean,s.variance
```

```output
5 3.000000 2.000000
```

### stats.mean_absolute_deviation

```tripol
func stats.mean_absolute_deviation(a:ints) ->float
func stats.mean_absolute_deviation(a:float_list) ->float
```

EN · Mean absolute deviation from mean
ES · Desviación absoluta media respecto de la media

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.mean_absolute_deviation(a)
```

```output
1.200000
```

### stats.median_absolute_deviation

```tripol
func stats.median_absolute_deviation(a:ints) ->float
func stats.median_absolute_deviation(a:float_list) ->float
```

EN · Median absolute deviation from median
ES · Desviación absoluta mediana respecto de la mediana

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.median_absolute_deviation(a)
```

```output
1.000000
```

### stats.standard_error

```tripol
func stats.standard_error(a:ints) ->float
func stats.standard_error(a:float_list) ->float
```

EN · Sample deviation divided by square root of n
ES · Desviación muestral dividida por raíz de n

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.standard_error(a)
```

```output
0.707107
```

### stats.coefficient_variation

```tripol
func stats.coefficient_variation(a:ints) ->float
func stats.coefficient_variation(a:float_list) ->float
```

EN · Population deviation / absolute mean
ES · Desviación poblacional / valor absoluto de media

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.coefficient_variation(a)
```

```output
0.471405
```

### stats.skewness

```tripol
func stats.skewness(a:ints) ->float
func stats.skewness(a:float_list) ->float
```

EN · Population standardized third moment
ES · Tercer momento poblacional estandarizado

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.skewness(a)
```

```output
0.000000
```

### stats.kurtosis

```tripol
func stats.kurtosis(a:ints) ->float
func stats.kurtosis(a:float_list) ->float
```

EN · Population excess kurtosis
ES · Exceso de curtosis poblacional

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.kurtosis(a)
```

```output
-1.300000
```

### stats.z_score

```tripol
func stats.z_score(a:ints,value:float) ->float
func stats.z_score(a:ints,value:int) ->float
func stats.z_score(a:float_list,value:float) ->float
func stats.z_score(a:float_list,value:int) ->float
```

EN · Standard score of an observation
ES · Puntuación estándar de una observación

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.z_score(a,3)
```

```output
0.000000
```

### stats.z_scores

```tripol
func stats.z_scores(a:ints) ->float_list
func stats.z_scores(a:float_list) ->float_list
```

EN · Standardize observations in original order
ES · Estandariza observaciones en orden original

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=stats.z_scores(a)
show b[2]
```

```output
0.000000
```

### stats.standardize

```tripol
func stats.standardize(a:ints) ->float_list
func stats.standardize(a:float_list) ->float_list
```

EN · Population z-score normalization
ES · Normalización poblacional z-score

```tripol
import tripol.stats

a=[1,2,3,4,5]
v=stats.standardize(a)
show v[2]
```

```output
0.000000
```

### stats.quartiles

```tripol
func stats.quartiles(a:ints) ->float_list
func stats.quartiles(a:float_list) ->float_list
```

EN · Q1, median and Q3
ES · Q1, mediana y Q3

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.quartiles(a)
```

```output
[2.000000, 3.000000, 4.000000]
```

### stats.iqr

```tripol
func stats.iqr(a:ints) ->float
func stats.iqr(a:float_list) ->float
```

EN · Interquartile range
ES · Rango intercuartílico

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.iqr(a)
```

```output
2.000000
```

### stats.frequency

```tripol
func stats.frequency(a:ints,value:int) ->int
func stats.frequency(a:float_list,value:float) ->int
```

EN · Count exact matches
ES · Cuenta coincidencias exactas

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.frequency(a,2)
```

```output
1
```

### stats.relative_frequency

```tripol
func stats.relative_frequency(a:ints,value:int) ->float
func stats.relative_frequency(a:float_list,value:float) ->float
```

EN · Frequency divided by observation count
ES · Frecuencia dividida por número de observaciones

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.relative_frequency(a,2)
```

```output
0.200000
```

### stats.histogram

```tripol
func stats.histogram(a:ints,bins:int) ->ints
func stats.histogram(a:float_list,bins:int) ->ints
```

EN · Equal-width histogram counts, maximum included
ES · Conteos de histograma de ancho igual, máximo incluido

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.histogram(a,2)
```

```output
[2, 3]
```

### stats.outliers

```tripol
func stats.outliers(a:ints,factor=1.5) ->list
func stats.outliers(a:float_list,factor=1.5) ->float_list
```

EN · Tukey-fence outliers, original order
ES · Valores atípicos según cercas de Tukey, orden original

```tripol
import tripol.stats

b=[1,1,2,3,100]
show stats.outliers(b)
```

```output
[100]
```

### stats.covariance

```tripol
func stats.covariance(a:ints,b:ints) ->float
func stats.covariance(a:float_list,b:float_list) ->float
```

EN · Population covariance of paired observations
ES · Covarianza poblacional de observaciones emparejadas

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.covariance(a,b)
```

```output
4.000000
```

### stats.sample_covariance

```tripol
func stats.sample_covariance(a:ints,b:ints) ->float
func stats.sample_covariance(a:float_list,b:float_list) ->float
```

EN · Sample covariance of paired observations
ES · Covarianza muestral de observaciones emparejadas

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.sample_covariance(a,b)
```

```output
5.000000
```

### stats.correlation

```tripol
func stats.correlation(a:ints,b:ints) ->float
func stats.correlation(a:float_list,b:float_list) ->float
```

EN · Pearson correlation
ES · Correlación de Pearson

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.correlation(a,b)
```

```output
1.000000
```

### stats.spearman

```tripol
func stats.spearman(a:ints,b:ints) ->float
func stats.spearman(a:float_list,b:float_list) ->float
```

EN · Spearman correlation with average tied ranks
ES · Correlación de Spearman con rangos promedio para empates

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.spearman(a,b)
```

```output
1.000000
```

### stats.linear_regression

```tripol
func stats.linear_regression(a:ints,b:ints) ->LinearModel
func stats.linear_regression(a:float_list,b:float_list) ->LinearModel
```

EN · Ordinary least squares with intercept
ES · Mínimos cuadrados ordinarios con intercepto

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
m=stats.linear_regression(a,b)
show m.predict(6)
```

```output
12.000000
```

### stats.slope

```tripol
func stats.slope(a:ints,b:ints) ->float
func stats.slope(a:float_list,b:float_list) ->float
```

EN · Least squares slope
ES · Pendiente de mínimos cuadrados

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.slope(a,b)
```

```output
2.000000
```

### stats.intercept

```tripol
func stats.intercept(a:ints,b:ints) ->float
func stats.intercept(a:float_list,b:float_list) ->float
```

EN · Least squares intercept
ES · Intercepto de mínimos cuadrados

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.intercept(a,b)
```

```output
0.000000
```

### stats.r_squared

```tripol
func stats.r_squared(a:ints,b:ints) ->float
func stats.r_squared(a:float_list,b:float_list) ->float
```

EN · Coefficient of determination
ES · Coeficiente de determinación

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.r_squared(a,b)
```

```output
1.000000
```

### stats.residuals

```tripol
func stats.residuals(a:ints,b:ints) ->float_list
func stats.residuals(a:float_list,b:float_list) ->float_list
```

EN · Observed minus fitted values
ES · Observaciones menos valores ajustados

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.residuals(a,b)
```

```output
[0.000000, 0.000000, 0.000000, 0.000000, 0.000000]
```

### stats.moving_average

```tripol
func stats.moving_average(a:ints,window:int) ->float_list
func stats.moving_average(a:float_list,window:int) ->float_list
```

EN · Full-window simple moving average
ES · Media móvil simple de ventanas completas

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.moving_average(a,3)
```

```output
[2.000000, 3.000000, 4.000000]
```

### stats.weighted_moving_average

```tripol
func stats.weighted_moving_average(a:ints,window:int) ->float_list
func stats.weighted_moving_average(a:float_list,window:int) ->float_list
```

EN · Full-window linearly weighted moving average
ES · Media móvil linealmente ponderada de ventanas completas

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.weighted_moving_average(a,2)
```

```output
[1.666667, 2.666667, 3.666667, 4.666667]
```

### stats.exponential_average

```tripol
func stats.exponential_average(a:ints,alpha:float) ->float_list
func stats.exponential_average(a:float_list,alpha:float) ->float_list
```

EN · Exponential moving average, initialized from first value
ES · Media móvil exponencial inicializada con primer valor

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.exponential_average(a,0.5)
```

```output
[1.000000, 1.500000, 2.250000, 3.125000, 4.062500]
```

### stats.growth_rate

```tripol
func stats.growth_rate(a:ints) ->float_list
func stats.growth_rate(a:float_list) ->float_list
```

EN · Consecutive percentage growth
ES · Crecimiento porcentual consecutivo

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.growth_rate(a)
```

```output
[100.000000, 50.000000, 33.333333, 25.000000]
```

### stats.difference

```tripol
func stats.difference(a:ints) ->float_list
func stats.difference(a:float_list) ->float_list
```

EN · Consecutive differences
ES · Diferencias consecutivas

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.difference(a)
```

```output
[1.000000, 1.000000, 1.000000, 1.000000]
```

### stats.cumulative_mean

```tripol
func stats.cumulative_mean(a:ints) ->float_list
func stats.cumulative_mean(a:float_list) ->float_list
```

EN · Running arithmetic mean
ES · Media aritmética acumulativa

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.cumulative_mean(a)
```

```output
[1.000000, 1.500000, 2.000000, 2.500000, 3.000000]
```

### stats.normalize

```tripol
func stats.normalize(a:ints) ->float_list
func stats.normalize(a:float_list) ->float_list
```

EN · Min-max normalization; constant input yields zeros
ES · Normalización min-max; entrada constante da ceros

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.normalize(a)
```

```output
[0.000000, 0.250000, 0.500000, 0.750000, 1.000000]
```

### stats.mae

```tripol
func stats.mae(a:ints,b:ints) ->float
func stats.mae(a:float_list,b:float_list) ->float
```

EN · Mean absolute prediction error
ES · Error absoluto medio de predicción

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.mae(a,b)
```

```output
3.000000
```

### stats.mse

```tripol
func stats.mse(a:ints,b:ints) ->float
func stats.mse(a:float_list,b:float_list) ->float
```

EN · Mean squared prediction error
ES · Error cuadrático medio de predicción

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.mse(a,b)
```

```output
11.000000
```

### stats.rmse

```tripol
func stats.rmse(a:ints,b:ints) ->float
func stats.rmse(a:float_list,b:float_list) ->float
```

EN · Root mean squared prediction error
ES · Raíz del error cuadrático medio

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.rmse(a,b)
```

```output
3.316625
```

### stats.mape

```tripol
func stats.mape(a:ints,b:ints) ->float
func stats.mape(a:float_list,b:float_list) ->float
```

EN · Mean absolute percentage error, nonzero actuals
ES · Error porcentual absoluto medio, valores reales no nulos

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.mape(a,b)
```

```output
100.000000
```

### stats.accuracy

```tripol
func stats.accuracy(a:ints,b:ints) ->float
func stats.accuracy(a:bool_list,b:bool_list) ->float
```

EN · Binary classification accuracy
ES · Exactitud de clasificación binaria

```tripol
import tripol.stats

actual=[1,1,0,0]
pred=[1,0,1,0]
show stats.accuracy(actual,pred)
```

```output
0.500000
```

### stats.precision

```tripol
func stats.precision(a:ints,b:ints) ->float
func stats.precision(a:bool_list,b:bool_list) ->float
```

EN · Binary positive predictive value
ES · Precisión de clasificación binaria

```tripol
import tripol.stats

actual=[1,1,0,0]
pred=[1,0,1,0]
show stats.precision(actual,pred)
```

```output
0.500000
```

### stats.recall

```tripol
func stats.recall(a:ints,b:ints) ->float
func stats.recall(a:bool_list,b:bool_list) ->float
```

EN · Binary sensitivity
ES · Sensibilidad de clasificación binaria

```tripol
import tripol.stats

actual=[1,1,0,0]
pred=[1,0,1,0]
show stats.recall(actual,pred)
```

```output
0.500000
```

### stats.f1_score

```tripol
func stats.f1_score(a:ints,b:ints) ->float
func stats.f1_score(a:bool_list,b:bool_list) ->float
```

EN · Binary F1 score
ES · Puntuación F1 binaria

```tripol
import tripol.stats

actual=[1,1,0,0]
pred=[1,0,1,0]
show stats.f1_score(actual,pred)
```

```output
0.500000
```

### stats.LinearModel.predict

```tripol
func stats.LinearModel.predict(x:float) ->float
func stats.LinearModel.predict(x:int) ->float
```

EN · Predict from fitted model
ES · Predice con un modelo ajustado

```tripol
import tripol.stats

a=[1,2,3]
b=[2,4,6]
m=stats.linear_regression(a,b)
show m.predict(4)
```

```output
8.000000
```

### stats.StatsAccumulator.add

```tripol
func stats.StatsAccumulator.add(value:float) ->int
func stats.StatsAccumulator.add(value:int) ->int
```

EN · Add an observation online
ES · Añade una observación en línea

```tripol
import tripol.stats

s=stats.accumulator()
show s.add(5),s.add(6.0)
```

```output
1 2
```

### stats.StatsAccumulator.count

```tripol
func stats.StatsAccumulator.count() ->int
```

EN · Read observation count
ES · Lee el número de observaciones

```tripol
import tripol.stats

s=stats.accumulator()
s.add(10)
show s.count()
```

```output
1
```

### stats.StatsAccumulator.mean

```tripol
func stats.StatsAccumulator.mean() ->float
```

EN · Read running mean
ES · Lee la media acumulada

```tripol
import tripol.stats

s=stats.accumulator()
s.add(10)
s.add(20)
show s.mean()
```

```output
15.000000
```

### stats.StatsAccumulator.total

```tripol
func stats.StatsAccumulator.total() ->float
```

EN · Read compensated total
ES · Lee la suma compensada

```tripol
import tripol.stats

s=stats.accumulator()
s.add(10)
s.add(20)
show s.total()
```

```output
30.000000
```

### stats.StatsAccumulator.variance

```tripol
func stats.StatsAccumulator.variance() ->float
```

EN · Read population variance
ES · Lee la varianza poblacional

```tripol
import tripol.stats

s=stats.accumulator()
s.add(1)
s.add(3)
show s.variance()
```

```output
1.000000
```

### stats.StatsAccumulator.sample_variance

```tripol
func stats.StatsAccumulator.sample_variance() ->float
```

EN · Read sample variance
ES · Lee la varianza muestral

```tripol
import tripol.stats

s=stats.accumulator()
s.add(1)
s.add(3)
show s.sample_variance()
```

```output
2.000000
```

### stats.StatsAccumulator.deviation

```tripol
func stats.StatsAccumulator.deviation() ->float
```

EN · Read population standard deviation
ES · Lee la desviación estándar poblacional

```tripol
import tripol.stats

s=stats.accumulator()
s.add(1)
s.add(3)
show s.deviation()
```

```output
1.000000
```

### stats.StatsAccumulator.minimum

```tripol
func stats.StatsAccumulator.minimum() ->float
```

EN · Read running minimum
ES · Lee el mínimo acumulado

```tripol
import tripol.stats

s=stats.accumulator()
s.add(3)
s.add(1)
show s.minimum()
```

```output
1.000000
```

### stats.StatsAccumulator.maximum

```tripol
func stats.StatsAccumulator.maximum() ->float
```

EN · Read running maximum
ES · Lee el máximo acumulado

```tripol
import tripol.stats

s=stats.accumulator()
s.add(3)
s.add(1)
show s.maximum()
```

```output
3.000000
```

### stats.StatsAccumulator.reset

```tripol
func stats.StatsAccumulator.reset() ->bool
```

EN · Clear observations and moments
ES · Reinicia observaciones y momentos

```tripol
import tripol.stats

s=stats.accumulator()
s.add(1)
show s.reset(),s.count()
```

```output
true 0
```

## tripol.stream — 6 functions, 0 methods

### stream.create

```tripol
func stream.create() ->ints
```

EN · Allocate a byte cursor positioned at the start of an array.
ES · Crea un cursor de bytes situado al comienzo de un arreglo.

```tripol
import tripol.stream

cursor=stream.create()
show stream.position(cursor)
```

```output
0
```

### stream.position

```tripol
func stream.position(cursor:ints) ->int
```

EN · Read the cursor's zero-based byte offset.
ES · Lee la posición en bytes del cursor, a partir de cero.

```tripol
import tripol.stream

cursor=stream.create()
show stream.position(cursor)
```

```output
0
```

### stream.remaining

```tripol
func stream.remaining(cursor:ints,data:ints) ->int
```

EN · Count bytes available from the current offset to the end of the data.
ES · Cuenta los bytes disponibles desde la posición actual hasta el final de los datos.

```tripol
import tripol.stream

cursor=stream.create()
data=ints(3)
show stream.remaining(cursor,data)
```

```output
3
```

### stream.seek

```tripol
func stream.seek(cursor:ints,data:ints,offset:int) ->int
```

EN · Set the cursor to an offset within the data, including the end.
ES · Coloca el cursor en una posición de los datos, incluido el final.

```tripol
import tripol.stream

cursor=stream.create()
data=ints(3)
show stream.seek(cursor,data,2)
```

```output
2
```

### stream.read_byte

```tripol
func stream.read_byte(cursor:ints,data:ints) ->int
```

EN · Read a byte and advance the cursor by one.
ES · Lee un byte y avanza el cursor una posición.

```tripol
import tripol.stream

cursor=stream.create()
data=ints(1)
data[0]=255
show stream.read_byte(cursor,data)
```

```output
255
```

### stream.read_u16

```tripol
func stream.read_u16(cursor:ints,data:ints) ->int
```

EN · Read two bytes as a little-endian unsigned integer and advance the cursor.
ES · Lee dos bytes como un entero sin signo en orden little-endian y avanza el cursor.

```tripol
import tripol.stream

cursor=stream.create()
data=ints(2)
data[0]=52
data[1]=18
show stream.read_u16(cursor,data)
```

```output
4660
```

## tripol.system — 5 functions, 0 methods

### system.platform

```tripol
func system.platform() -> string
```

EN · Return the current target platform name.
ES · Devuelve el nombre de la plataforma de ejecución.

```tripol
import tripol.system

show system.platform()
```

### system.architecture

```tripol
func system.architecture() -> string
```

EN · Return the target architecture name.
ES · Devuelve el nombre de la arquitectura de ejecución.

```tripol
import tripol.system

show system.architecture()
```

### system.compiler

```tripol
func system.compiler() -> string
```

EN · Return the compiler version string.
ES · Devuelve el texto con la versión del compilador.

```tripol
import tripol.system

show system.compiler()
```

### system.is_windows

```tripol
func system.is_windows() -> bool
```

EN · Check whether the target is Windows.
ES · Comprueba si el destino es Windows.

```tripol
import tripol.system

show system.is_windows()
```

### system.is_linux

```tripol
func system.is_linux() -> bool
```

EN · Check whether the target is Linux.
ES · Comprueba si el destino es Linux.

```tripol
import tripol.system

show system.is_linux()
```

## tripol.testing — 4 functions, 0 methods

### testing.equal_int

```tripol
func testing.equal_int(actual:int,expected:int) ->bool
```

EN · Assert that two integers are equal; return true when they match.
ES · Comprueba que dos enteros sean iguales; devuelve true si coinciden.

```tripol
import tripol.testing

show testing.equal_int(2 + 3, 5)
```

```output
true
```

### testing.equal_text

```tripol
func testing.equal_text(actual:string,expected:string) ->bool
```

EN · Assert that two strings are equal.
ES · Comprueba que dos textos sean iguales.

```tripol
import tripol.testing

show testing.equal_text("TRI" + "POL", "TRIPOL")
```

```output
true
```

### testing.equal_bool

```tripol
func testing.equal_bool(actual:bool,expected:bool) ->bool
```

EN · Assert that two boolean values are equal.
ES · Comprueba que dos valores booleanos sean iguales.

```tripol
import tripol.testing

show testing.equal_bool(5 > 2, true)
```

```output
true
```

### testing.near

```tripol
func testing.near(actual:float,expected:float,tolerance:float) ->bool
```

EN · Assert that a decimal is within a nonnegative tolerance of the expected value.
ES · Comprueba que un decimal esté dentro de una tolerancia no negativa del valor esperado.

```tripol
import tripol.testing

show testing.near(3.14, 3.141, 0.01)
```

```output
true
```

## tripol.text — 50 functions, 0 methods

### text.size

```tripol
func text.size(s:string) -> int
```

EN · Count UTF-8 bytes, not necessarily visible characters.
ES · Cuenta bytes UTF-8, no necesariamente caracteres visibles.

```tripol
import tripol.text

show text.size("TRIPOL")
```

```output
6
```

### text.empty

```tripol
func text.empty(s:string) -> bool
```

EN · Check whether a string is empty.
ES · Comprueba si una cadena está vacía.

```tripol
import tripol.text

show text.empty("")
```

```output
true
```

### text.from_int

```tripol
func text.from_int(n:int) -> string
```

EN · Convert an integer to text.
ES · Convierte un entero en texto.

```tripol
import tripol.text

show text.from_int(42)
```

```output
42
```

### text.to_int

```tripol
func text.to_int(s:string) -> int
```

EN · Convert valid integer text into a number.
ES · Convierte texto entero válido en un número.

```tripol
import tripol.text

show text.to_int("42") + 1
```

```output
43
```

### text.part

```tripol
func text.part(s:string, start:int, end:int) -> string
```

EN · Copy bytes from start (included) to end (excluded).
ES · Copia bytes desde start (incluido) hasta end (excluido).

```tripol
import tripol.text

show text.part("TRIPOL", 0, 3)
```

```output
TRI
```

### text.starts_with

```tripol
func text.starts_with(s:string, prefix:string) -> bool
```

EN · Check whether text begins with a prefix.
ES · Comprueba si un texto comienza por un prefijo.

```tripol
import tripol.text

show text.starts_with("TRIPOL", "TRI")
```

```output
true
```

### text.ends_with

```tripol
func text.ends_with(s:string, suffix:string) -> bool
```

EN · Check whether text ends with a suffix.
ES · Comprueba si un texto termina con un sufijo.

```tripol
import tripol.text

show text.ends_with("main.tri", ".tri")
```

```output
true
```

### text.index_of

```tripol
func text.index_of(s:string,needle:string) ->int
```

EN · Find the first byte index of a substring, or -1.
ES · Encuentra el primer índice por bytes de un fragmento, o -1.

```tripol
import tripol.text

show text.index_of("TRIPOL", "POL")
```

```output
3
```

### text.contains

```tripol
func text.contains(s:string,needle:string) ->bool
```

EN · Check whether text contains a substring.
ES · Comprueba si un texto contiene un fragmento.

```tripol
import tripol.text

show text.contains("Hello TRIPOL", "TRIPOL")
```

```output
true
```

### text.length

```tripol
func text.length(s:string) ->int
```

EN · Count Unicode scalar values
ES · Cuenta valores escalares Unicode

```tripol
import tripol.text

show text.length("aé😀")
```

```output
3
```

### text.valid_utf8

```tripol
func text.valid_utf8(s:string) ->bool
```

EN · Validate UTF-8
ES · Valida UTF-8

```tripol
import tripol.text

show text.valid_utf8("España")
```

```output
true
```

### text.last_index_of

```tripol
func text.last_index_of(s:string,needle:string) ->int
```

EN · Find the last byte index
ES · Busca el último índice por bytes

```tripol
import tripol.text

show text.last_index_of("ababa","ba")
```

```output
3
```

### text.count

```tripol
func text.count(s:string,needle:string) ->int
```

EN · Count non-overlapping matches
ES · Cuenta coincidencias no solapadas

```tripol
import tripol.text

show text.count("aaaa","aa")
```

```output
2
```

### text.replace

```tripol
func text.replace(s:string,needle:string,value:string) ->string
```

EN · Replace all matches
ES · Reemplaza todas las coincidencias

```tripol
import tripol.text

show text.replace("a-b-a","a","x")
```

```output
x-b-x
```

### text.replace_first

```tripol
func text.replace_first(s:string,needle:string,value:string) ->string
```

EN · Replace first match
ES · Reemplaza la primera coincidencia

```tripol
import tripol.text

show text.replace_first("aba","a","x")
```

```output
xba
```

### text.replace_last

```tripol
func text.replace_last(s:string,needle:string,value:string) ->string
```

EN · Replace last match
ES · Reemplaza la última coincidencia

```tripol
import tripol.text

show text.replace_last("aba","a","x")
```

```output
abx
```

### text.remove

```tripol
func text.remove(s:string,needle:string) ->string
```

EN · Remove all matches
ES · Elimina todas las coincidencias

```tripol
import tripol.text

show text.remove("a-b","-")
```

```output
ab
```

### text.insert

```tripol
func text.insert(s:string,index:int,value:string) ->string
```

EN · Insert at a byte boundary
ES · Inserta en un límite de bytes

```tripol
import tripol.text

show text.insert("ab",1,"X")
```

```output
aXb
```

### text.before

```tripol
func text.before(s:string,delimiter:string) ->string
```

EN · Text before delimiter
ES · Texto antes del delimitador

```tripol
import tripol.text

show text.before("a:b",":")
```

```output
a
```

### text.after

```tripol
func text.after(s:string,delimiter:string) ->string
```

EN · Text after delimiter
ES · Texto después del delimitador

```tripol
import tripol.text

show text.after("a:b",":")
```

```output
b
```

### text.between

```tripol
func text.between(s:string,left:string,right:string) ->string
```

EN · Text between delimiters
ES · Texto entre delimitadores

```tripol
import tripol.text

show text.between("[ok]","[","]")
```

```output
ok
```

### text.trim_start

```tripol
func text.trim_start(s:string) ->string
```

EN · Trim leading whitespace
ES · Elimina espacios iniciales

```tripol
import tripol.text

show text.trim_start("  hola")
```

```output
hola
```

### text.trim_end

```tripol
func text.trim_end(s:string) ->string
```

EN · Trim trailing whitespace
ES · Elimina espacios finales

```tripol
import tripol.text

show text.trim_end("hola  ")
```

```output
hola
```

### text.trim

```tripol
func text.trim(s:string) ->string
```

EN · Trim both ends
ES · Elimina espacios exteriores

```tripol
import tripol.text

show text.trim("  hola  ")
```

```output
hola
```

### text.is_blank

```tripol
func text.is_blank(s:string) ->bool
```

EN · Check blank or empty text
ES · Comprueba texto vacío o en blanco

```tripol
import tripol.text

show text.is_blank("  ")
```

```output
true
```

### text.reverse

```tripol
func text.reverse(s:string) ->string
```

EN · Reverse Unicode scalars
ES · Invierte valores escalares Unicode

```tripol
import tripol.text

show text.reverse("aé😀")
```

```output
😀éa
```

### text.repeat_text

```tripol
func text.repeat_text(s:string,times:int) ->string
```

EN · Repeat a string
ES · Repite una cadena

```tripol
import tripol.text

show text.repeat_text("ab",3)
```

```output
ababab
```

### text.split

```tripol
func text.split(s:string,delimiter:string) ->string_list
```

EN · Split into a string list
ES · Separa en una lista de textos

```tripol
import tripol.text

parts=text.split("a,b",",")
show len(parts),parts[0],parts[1]
```

```output
2 a b
```

### text.join

```tripol
func text.join(items:string_list,delimiter="") ->string
```

EN · Join a string list
ES · Une una lista de textos

```tripol
import tripol.text

parts=text.split("a,b",",")
show text.join(parts,"-")
```

```output
a-b
```

### text.words

```tripol
func text.words(s:string) ->string_list
```

EN · Split on whitespace
ES · Separa palabras por espacios

```tripol
import tripol.text

parts=text.words("  uno dos ")
show len(parts),parts[0],parts[1]
```

```output
2 uno dos
```

### text.lines

```tripol
func text.lines(s:string) ->string_list
```

EN · Split CR/LF/CRLF lines
ES · Separa líneas CR/LF/CRLF

```tripol
import tripol.text

parts=text.lines("a\nb")
show len(parts),parts[0],parts[1]
```

```output
2 a b
```

### text.word_count

```tripol
func text.word_count(s:string) ->int
```

EN · Count whitespace-separated words
ES · Cuenta palabras separadas por espacios

```tripol
import tripol.text

show text.word_count("uno dos")
```

```output
2
```

### text.line_count

```tripol
func text.line_count(s:string) ->int
```

EN · Count lines
ES · Cuenta líneas

```tripol
import tripol.text

show text.line_count("a\nb")
```

```output
2
```

### text.normalize_spaces

```tripol
func text.normalize_spaces(s:string) ->string
```

EN · Collapse whitespace
ES · Normaliza espacios

```tripol
import tripol.text

show text.normalize_spaces("  a  b " )
```

```output
a b
```

### text.truncate

```tripol
func text.truncate(s:string,width:int) ->string
```

EN · Keep at most N Unicode scalars
ES · Conserva como máximo N escalares Unicode

```tripol
import tripol.text

show text.truncate("aé😀",2)
```

```output
aé
```

### text.pad_start

```tripol
func text.pad_start(s:string,width:int,pad=" ") ->string
```

EN · Pad at the start
ES · Rellena al inicio

```tripol
import tripol.text

show text.pad_start("x",3,"0")
```

```output
00x
```

### text.pad_end

```tripol
func text.pad_end(s:string,width:int,pad=" ") ->string
```

EN · Pad at the end
ES · Rellena al final

```tripol
import tripol.text

show text.pad_end("x",3,".")
```

```output
x..
```

### text.center

```tripol
func text.center(s:string,width:int,pad=" ") ->string
```

EN · Center with padding
ES · Centra con relleno

```tripol
import tripol.text

show text.center("x",3,"-")
```

```output
-x-
```

### text.upper

```tripol
func text.upper(s:string) ->string
```

EN · Uppercase per Unicode scalar
ES · Convierte a mayúsculas por escalar Unicode

```tripol
import tripol.text

show text.upper("España")
```

```output
ESPAÑA
```

### text.lower

```tripol
func text.lower(s:string) ->string
```

EN · Lowercase per Unicode scalar
ES · Convierte a minúsculas por escalar Unicode

```tripol
import tripol.text

show text.lower("ÁÉÑ")
```

```output
áéñ
```

### text.capitalize

```tripol
func text.capitalize(s:string) ->string
```

EN · Uppercase first scalar and lowercase the rest
ES · Capitaliza el primer escalar y convierte el resto a minúsculas

```tripol
import tripol.text

show text.capitalize("hOLA")
```

```output
Hola
```

### text.title

```tripol
func text.title(s:string) ->string
```

EN · Capitalize whitespace-separated words
ES · Capitaliza palabras separadas por espacios

```tripol
import tripol.text

show text.title("hola MUNDO")
```

```output
Hola Mundo
```

### text.is_numeric

```tripol
func text.is_numeric(s:string) ->bool
```

EN · Check Unicode decimal digits
ES · Comprueba dígitos decimales Unicode

```tripol
import tripol.text

show text.is_numeric("123")
```

```output
true
```

### text.is_alpha

```tripol
func text.is_alpha(s:string) ->bool
```

EN · Check Unicode letters
ES · Comprueba letras Unicode

```tripol
import tripol.text

show text.is_alpha("España")
```

```output
true
```

### text.is_alphanumeric

```tripol
func text.is_alphanumeric(s:string) ->bool
```

EN · Check Unicode letters and decimal digits
ES · Comprueba letras y dígitos decimales Unicode

```tripol
import tripol.text

show text.is_alphanumeric("A1")
```

```output
true
```

### text.is_upper

```tripol
func text.is_upper(s:string) ->bool
```

EN · Check uppercase cased text
ES · Comprueba texto con mayúsculas

```tripol
import tripol.text

show text.is_upper("Á")
```

```output
true
```

### text.is_lower

```tripol
func text.is_lower(s:string) ->bool
```

EN · Check lowercase cased text
ES · Comprueba texto con minúsculas

```tripol
import tripol.text

show text.is_lower("ñ")
```

```output
true
```

### text.equals_ignore_case

```tripol
func text.equals_ignore_case(s:string,other:string) ->bool
```

EN · Compare scalar lowercase forms
ES · Compara formas minúsculas por escalar

```tripol
import tripol.text

show text.equals_ignore_case("HOLA","hola")
```

```output
true
```

### text.remove_accents

```tripol
func text.remove_accents(s:string) ->string
```

EN · Remove supported Latin accents
ES · Elimina acentos latinos compatibles

```tripol
import tripol.text

show text.remove_accents("Árbol")
```

```output
Arbol
```

### text.slug

```tripol
func text.slug(s:string) ->string
```

EN · Create an ASCII lowercase URL slug
ES · Crea un slug ASCII en minúsculas

```tripol
import tripol.text

show text.slug("Mi canción")
```

```output
mi-cancion
```

## tripol.thread — 3 functions, 0 methods

### thread.supported

```tripol
func thread.supported() ->bool
```

EN · Check whether the Windows native worker is available on the target.
ES · Comprueba si el destino ofrece el trabajador nativo de Windows.

```tripol
import tripol.thread

show thread.supported()
```

```output
false
```

### thread.sum

```tripol
func thread.sum(data:ints) ->int
```

EN · Sum integers with checked arithmetic in a joined Windows worker.
ES · Suma enteros con aritmética comprobada en un trabajador de Windows al que se espera antes de continuar.

```tripol
import tripol.thread

data=ints(2)
data[0]=3
data[1]=4
show thread.sum(data)
```

### thread.sleep

```tripol
func thread.sleep(milliseconds:int) ->int
```

EN · Wait for the given number of milliseconds under the target's limits.
ES · Espera la cantidad de milisegundos indicada dentro de los límites del destino.

```tripol
import tripol.thread

show thread.sleep(0)
```

```output
0
```

## tripol.time — 17 functions, 10 methods

### time.now_ms

```tripol
func time.now_ms() -> int
```

EN · Read a monotonic timestamp in milliseconds.
ES · Lee una marca de tiempo monotónica en milisegundos.

```tripol
import tripol.time

show time.now_ms()
```

### time.elapsed

```tripol
func time.elapsed(start:int) -> int
```

EN · Calculate milliseconds elapsed since a previous timestamp.
ES · Calcula los milisegundos transcurridos desde una marca anterior.

```tripol
import tripol.time

start = time.now_ms()
show time.elapsed(start) >= 0
```

```output
true
```

### time.sleep

```tripol
func time.sleep(ms:int) -> int
func time.sleep(value:int,unit:string) ->int
```

EN · Pause execution for a number of milliseconds.
ES · Pausa la ejecución durante varios milisegundos.

```tripol
import tripol.time

time.sleep(100)
show "Ready"
```

```output
Ready
```

### time.seconds

```tripol
func time.seconds(ms:int) -> float
```

EN · Convert milliseconds into decimal seconds.
ES · Convierte milisegundos en segundos decimales.

```tripol
import tripol.time

show time.seconds(2500)
```

```output
2.500000
```

### time.now_ns

```tripol
func time.now_ns() -> int
```

EN · Read a high-resolution monotonic timestamp in nanoseconds.
ES · Lee una marca monotónica de alta resolución en nanosegundos.

```tripol
import tripol.time

show time.now_ns()
```

### time.elapsed_ns

```tripol
func time.elapsed_ns(start:int) -> int
```

EN · Calculate nanoseconds elapsed since a previous timestamp.
ES · Calcula los nanosegundos transcurridos desde una marca anterior.

```tripol
import tripol.time

start = time.now_ns()
show time.elapsed_ns(start) >= 0
```

```output
true
```

### time.to_ms

```tripol
func time.to_ms(value:int,unit="s") ->int
```

EN · Convert an integer duration to milliseconds, checking overflow.
ES · Convierte una duración entera a milisegundos y comprueba el desbordamiento.

```tripol
import tripol.time

show time.to_ms(2, unit: "min")
```

```output
120000
```

### time.minutes

```tripol
func time.minutes(ms:int) ->float
```

EN · Convert milliseconds to decimal minutes.
ES · Convierte milisegundos a minutos decimales.

```tripol
import tripol.time

show time.minutes(120000)
```

```output
2.000000
```

### time.hours

```tripol
func time.hours(ms:int) ->float
```

EN · Convert milliseconds to decimal hours.
ES · Convierte milisegundos a horas decimales.

```tripol
import tripol.time

show time.hours(7200000)
```

```output
2.000000
```

### time.days

```tripol
func time.days(ms:int) ->float
```

EN · Convert milliseconds to decimal days of 24 hours.
ES · Convierte milisegundos a días decimales de 24 horas.

```tripol
import tripol.time

show time.days(86400000)
```

```output
1.000000
```

### time.convert

```tripol
func time.convert(ms:int,unit:string) ->float
```

EN · Convert milliseconds to ms, s, min, h or d.
ES · Convierte milisegundos a ms, s, min, h o d.

```tripol
import tripol.time

show time.convert(1500, "s")
```

```output
1.500000
```

### time.format

```tripol
func time.format(ms:int,style="clock") ->string
```

EN · Format a nonnegative duration, truncating fractional seconds; hours are not wrapped.
ES · Formatea una duración no negativa, truncando segundos fraccionarios y sin reiniciar las horas.

```tripol
import tripol.time

show time.format(3661000)
show time.format(3661000, style: "human")
```

```output
01:01:01
1h 1m 1s
```

### time.deadline

```tripol
func time.deadline(value:int,unit="ms") ->int
```

EN · Create a monotonic deadline in milliseconds.
ES · Crea un plazo monotónico en milisegundos.

```tripol
import tripol.time

show time.deadline(0) <= time.now_ms()
```

```output
true
```

### time.remaining

```tripol
func time.remaining(until:int) ->int
```

EN · Return milliseconds remaining, clamped to zero.
ES · Devuelve milisegundos restantes, con mínimo cero.

```tripol
import tripol.time

show time.remaining(time.now_ms())
```

```output
0
```

### time.expired

```tripol
func time.expired(until:int) ->bool
```

EN · Check if a monotonic deadline has passed.
ES · Comprueba si venció un plazo monotónico.

```tripol
import tripol.time

show time.expired(time.now_ms())
```

```output
true
```

### time.timer

```tripol
func time.timer() ->Timer
```

EN · Create and start a monotonic stopwatch.
ES · Crea e inicia un cronómetro monotónico.

```tripol
import tripol.time

t=time.timer()
show t.running()
```

```output
true
```

### time.countdown

```tripol
func time.countdown(value:int,unit="ms") ->Countdown
```

EN · Start a countdown with a nonnegative duration.
ES · Inicia una cuenta regresiva con duración no negativa.

```tripol
import tripol.time

c=time.countdown(0)
show c.finished()
```

```output
true
```

### time.Timer.elapsed

```tripol
func time.Timer.elapsed() ->int
```

EN · Read accumulated milliseconds, excluding pauses.
ES · Lee los milisegundos acumulados, sin contar las pausas.

```tripol
import tripol.time

t=time.timer()
show t.elapsed()>=0
```

```output
true
```

### time.Timer.seconds

```tripol
func time.Timer.seconds() ->float
```

EN · Read accumulated decimal seconds.
ES · Lee los segundos decimales acumulados.

```tripol
import tripol.time

t=time.timer()
show t.seconds()>=0.0
```

```output
true
```

### time.Timer.running

```tripol
func time.Timer.running() ->bool
```

EN · Check whether the stopwatch is running.
ES · Comprueba si el cronómetro está en marcha.

```tripol
import tripol.time

t=time.timer()
show t.running()
```

```output
true
```

### time.Timer.pause

```tripol
func time.Timer.pause() ->bool
```

EN · Pause once; return false if already paused.
ES · Pausa una vez; devuelve false si ya estaba pausado.

```tripol
import tripol.time

t=time.timer()
show t.pause(),t.pause()
```

```output
true false
```

### time.Timer.resume

```tripol
func time.Timer.resume() ->bool
```

EN · Resume once; return false if already running.
ES · Reanuda una vez; devuelve false si ya estaba activo.

```tripol
import tripol.time

t=time.timer()
t.pause()
show t.resume(),t.resume()
```

```output
true false
```

### time.Timer.reset

```tripol
func time.Timer.reset() ->bool
```

EN · Clear elapsed time and restart the stopwatch.
ES · Borra el tiempo acumulado y reinicia el cronómetro.

```tripol
import tripol.time

t=time.timer()
t.pause()
show t.reset(),t.running()
```

```output
true true
```

### time.Countdown.remaining

```tripol
func time.Countdown.remaining() ->int
```

EN · Read milliseconds left, clamped to zero.
ES · Lee milisegundos restantes, con mínimo cero.

```tripol
import tripol.time

c=time.countdown(0)
show c.remaining()
```

```output
0
```

### time.Countdown.finished

```tripol
func time.Countdown.finished() ->bool
```

EN · Check whether the countdown has expired.
ES · Comprueba si terminó la cuenta regresiva.

```tripol
import tripol.time

c=time.countdown(0)
show c.finished()
```

```output
true
```

### time.Countdown.elapsed

```tripol
func time.Countdown.elapsed() ->int
```

EN · Read elapsed milliseconds, capped at the original duration.
ES · Lee milisegundos transcurridos, limitados a la duración original.

```tripol
import tripol.time

c=time.countdown(0)
show c.elapsed()
```

```output
0
```

### time.Countdown.reset

```tripol
func time.Countdown.reset() ->bool
```

EN · Restart with the original duration.
ES · Reinicia con la duración original.

```tripol
import tripol.time

c=time.countdown(0)
show c.reset(),c.finished()
```

```output
true true
```

## tripol.ui — 7 functions, 0 methods

### ui.message

```tripol
func ui.message(title:string, message:string) ->bool
```

EN · Show an informational dialog and report whether it was acknowledged.
ES · Muestra un diálogo informativo e indica si fue aceptado.

```tripol
import tripol.ui

show ui.message("TRIPOL", "Hello!")
```

### ui.confirm

```tripol
func ui.confirm(title:string, message:string) ->bool
```

EN · Ask a yes/no question and return true for Yes.
ES · Hace una pregunta de sí o no y devuelve true al elegir Sí.

```tripol
import tripol.ui

show ui.confirm("Continue?", "Start the demo?")
```

### ui.form

```tripol
func ui.form(title:string,label:string,button:string) ->string
```

EN · Open a modal form and read text entered by the user.
ES · Abre un formulario modal y lee el texto introducido.

```tripol
import tripol.ui

name = ui.form("Profile", "Name", "Save")
show name
```

### ui.warning

```tripol
func ui.warning(title:string,message:string) ->bool
```

EN · Show a warning dialog.
ES · Muestra un diálogo de advertencia.

```tripol
import tripol.ui

show ui.warning("Warning", "Check your input")
```

### ui.error

```tripol
func ui.error(title:string,message:string) ->bool
```

EN · Show an error dialog.
ES · Muestra un diálogo de error.

```tripol
import tripol.ui

show ui.error("Error", "Invalid input")
```

### ui.retry

```tripol
func ui.retry(title:string,message:string) ->bool
```

EN · Ask whether to retry; return true when Retry is selected.
ES · Pregunta si se desea reintentar; devuelve true al elegir Reintentar.

```tripol
import tripol.ui

show ui.retry("Retry", "Try again?")
```

### ui.choose

```tripol
func ui.choose(title:string,message:string) ->int
```

EN · Display Yes, No and Cancel choices and return the selected code.
ES · Muestra las opciones Sí, No y Cancelar y devuelve el código elegido.

```tripol
import tripol.ui

choice = ui.choose("Save", "Save changes?")
show choice
```

## tripol.utf8 — 5 functions, 0 methods

### utf8.continuation

```tripol
func utf8.continuation(b:int) ->bool
```

EN · Check whether a byte is a UTF-8 continuation byte.
ES · Comprueba si el valor corresponde a un byte de continuación UTF-8.

```tripol
import tripol.utf8

show utf8.continuation(169)
```

```output
true
```

### utf8.width_at

```tripol
func utf8.width_at(s:string,i:int) ->int
```

EN · Return the byte width of the UTF-8 scalar at a byte offset, or zero for an invalid sequence.
ES · Devuelve el ancho en bytes del carácter Unicode en la posición indicada o cero si la secuencia es inválida.

```tripol
import tripol.utf8

show utf8.width_at("é",0)
```

```output
2
```

### utf8.valid

```tripol
func utf8.valid(s:string) ->bool
```

EN · Validate all UTF-8 sequences in the text.
ES · Valida todas las secuencias UTF-8 del texto.

```tripol
import tripol.utf8

show utf8.valid("café")
```

```output
true
```

### utf8.count

```tripol
func utf8.count(s:string) ->int
```

EN · Count the Unicode scalar values in valid UTF-8 text.
ES · Cuenta los valores escalares Unicode de un texto UTF-8 válido.

```tripol
import tripol.utf8

show utf8.count("café")
```

```output
4
```

### utf8.scalar_at

```tripol
func utf8.scalar_at(s:string,i:int) ->int
```

EN · Decode the Unicode scalar beginning at the given byte offset.
ES · Decodifica el carácter Unicode que comienza en la posición en bytes indicada.

```tripol
import tripol.utf8

show utf8.scalar_at("é",0)
```

```output
233
```

## tripol.validate — 6 functions, 0 methods

### validate.digit

```tripol
func validate.digit(n:int) -> bool
```

EN · Check whether an ASCII byte represents a digit.
ES · Comprueba si un byte ASCII representa un dígito.

```tripol
import tripol.validate

show validate.digit(57)
```

```output
true
```

### validate.letter

```tripol
func validate.letter(n:int) -> bool
```

EN · Check whether an ASCII byte represents an English letter.
ES · Comprueba si un byte ASCII representa una letra inglesa.

```tripol
import tripol.validate

show validate.letter(65)
```

```output
true
```

### validate.whitespace

```tripol
func validate.whitespace(n:int) -> bool
```

EN · Check for space, tab, line feed or carriage return.
ES · Comprueba si es espacio, tabulador, salto de línea o retorno de carro.

```tripol
import tripol.validate

show validate.whitespace(32)
```

```output
true
```

### validate.integer

```tripol
func validate.integer(s:string) -> bool
```

EN · Check the spelling of a signed integer, without checking its numeric range.
ES · Comprueba la escritura de un entero con signo, sin comprobar su rango numérico.

```tripol
import tripol.validate

show validate.integer("-42")
show validate.integer("3.5")
```

```output
true
false
```

### validate.ascii

```tripol
func validate.ascii(s:string) -> bool
```

EN · Check whether every byte is in the ASCII range.
ES · Comprueba si todos los bytes pertenecen al rango ASCII.

```tripol
import tripol.validate

show validate.ascii("TRIPOL")
show validate.ascii("á")
```

```output
true
false
```

### validate.identifier

```tripol
func validate.identifier(s:string) -> bool
```

EN · Check an ASCII identifier beginning with a letter or underscore.
ES · Comprueba un identificador ASCII que comienza por letra o guion bajo.

```tripol
import tripol.validate

show validate.identifier("player_1")
show validate.identifier("1player")
```

```output
true
false
```

## tripol.vector — 7 functions, 0 methods

### vector.dot2

```tripol
func vector.dot2(x:float,y:float,u:float,v:float) ->float
```

EN · Calculate the 2D dot product.
ES · Calcula el producto escalar de dos vectores 2D.

```tripol
import tripol.vector

show vector.dot2(1.0, 2.0, 3.0, 4.0)
```

```output
11.000000
```

### vector.cross2

```tripol
func vector.cross2(x:float,y:float,u:float,v:float) ->float
```

EN · Calculate the signed scalar 2D cross product.
ES · Calcula el producto cruzado escalar con signo de dos vectores 2D.

```tripol
import tripol.vector

show vector.cross2(1.0, 0.0, 0.0, 1.0)
```

```output
1.000000
```

### vector.length2

```tripol
func vector.length2(x:float,y:float) ->float
```

EN · Calculate the length of a 2D vector.
ES · Calcula la longitud de un vector 2D.

```tripol
import tripol.vector

show vector.length2(3.0, 4.0)
```

```output
5.000000
```

### vector.distance2

```tripol
func vector.distance2(x:float,y:float,u:float,v:float) ->float
```

EN · Calculate the distance between two 2D points.
ES · Calcula la distancia entre dos puntos 2D.

```tripol
import tripol.vector

show vector.distance2(0.0, 0.0, 3.0, 4.0)
```

```output
5.000000
```

### vector.normalized_x

```tripol
func vector.normalized_x(x:float,y:float) ->float
```

EN · Return the x component after normalizing a nonzero vector.
ES · Devuelve la componente x después de normalizar un vector no nulo.

```tripol
import tripol.vector

show vector.normalized_x(3.0, 4.0)
```

```output
0.600000
```

### vector.normalized_y

```tripol
func vector.normalized_y(x:float,y:float) ->float
```

EN · Return the y component after normalizing a nonzero vector.
ES · Devuelve la componente y después de normalizar un vector no nulo.

```tripol
import tripol.vector

show vector.normalized_y(3.0, 4.0)
```

```output
0.800000
```

### vector.scale

```tripol
func vector.scale(a:ints,k:int) ->ints
```

EN · Return a new integer array multiplied by a scalar.
ES · Devuelve un arreglo nuevo de enteros multiplicados por un escalar.

```tripol
import tripol.vector

a = [1, 2, 3]
show vector.scale(a, 2)
```

```output
[2, 4, 6]
```

## tripol.web — 18 functions, 45 methods

### web.get_raw

```tripol
func web.get_raw(address:int,port:int,host:string,path:string) ->string
```

EN · Send a legacy HTTP/1.0 request and return the raw message.
ES · Hace una petición HTTP/1.0 antigua y devuelve el mensaje completo.

```tripol
import tripol.web

show web.get_raw(2130706433,8765,"localhost","/health")
```

### web.status

```tripol
func web.status(response:string) ->int
```

EN · Extract the status from a raw HTTP/1.x message.
ES · Extrae el estado de un mensaje HTTP/1.x sin procesar.

```tripol
import tripol.web

show web.status("HTTP/1.0 200 OK\r\n\r\nHello")
```

```output
200
```

### web.body

```tripol
func web.body(response:string) ->string
```

EN · Extract the body of a raw HTTP/1.x message.
ES · Extrae el cuerpo de un mensaje HTTP/1.x.

```tripol
import tripol.web

show web.body("HTTP/1.0 200 OK\r\n\r\nHello")
```

```output
Hello
```

### web.request

```tripol
func web.request(method:string,url:string) ->Request
```

EN · Build a request from a method and URL.
ES · Construye una petición a partir del método y la URL.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.method
```

```output
GET
```

### web.secure_request

```tripol
func web.secure_request(method:string,url:string) ->Request
```

EN · Build a request that requires HTTPS.
ES · Construye una petición que exige HTTPS.

```tripol
import tripol.web

r=web.secure_request("GET","https://example.com/")
show r.url
```

```output
https://example.com/
```

### web.parse_response

```tripol
func web.parse_response(raw:string) ->Response
```

EN · Decode the launcher response into a Response object.
ES · Decodifica el resultado del lanzador en un objeto Response.

```tripol
import tripol.web

r=web.parse_response("{\"status\":200,\"text\":\"{\\\"ok\\\":true}\",\"headers\":{\"x-test\":\"ready\"}}")
show r.status
```

```output
200
```

### web.client

```tripol
func web.client() ->Client
```

EN · Create a client with connection pooling and optional cookies.
ES · Crea un cliente con conexiones reutilizadas y cookies opcionales.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
show c.timeout(5000)
```

```output
true
```

### web.secure_client

```tripol
func web.secure_client() ->Client
```

EN · Create a client restricted to HTTPS.
ES · Crea un cliente restringido a HTTPS.

```tripol
import tripol.web

c=web.secure_client()
show c.base_url("https://example.com")
```

```output
true
```

### web.secure_get

```tripol
func web.secure_get(url:string) ->Response
func web.secure_get(host:string,path:string) ->string
```

EN · Get a full HTTPS URL or use the original host/path call.
ES · Consulta una URL HTTPS completa o usa la llamada antigua de host y ruta.

```tripol
import tripol.web

r=web.secure_get("https://example.com/")
show r.status
```

### web.get

```tripol
func web.get(url:string) ->Response
```

EN · Read a resource.
ES · Lee un recurso.

```tripol
import tripol.web

r=web.get("http://127.0.0.1:8765/health")
show r.status
```

### web.delete

```tripol
func web.delete(url:string) ->Response
```

EN · Send a DELETE request.
ES · Envía una petición DELETE.

```tripol
import tripol.web

r=web.delete("http://127.0.0.1:8765/health")
show r.status
```

### web.head

```tripol
func web.head(url:string) ->Response
```

EN · Fetch resource headers without its body.
ES · Consulta los encabezados de un recurso.

```tripol
import tripol.web

r=web.head("http://127.0.0.1:8765/health")
show r.status
```

### web.options

```tripol
func web.options(url:string) ->Response
```

EN · Send an OPTIONS request.
ES · Envía una petición OPTIONS.

```tripol
import tripol.web

r=web.options("http://127.0.0.1:8765/health")
show r.status
```

### web.post

```tripol
func web.post(url:string,body:string) ->Response
func web.post(url:string,body:json.Object) ->Response
```

EN · Send JSON in a POST.
ES · Envía JSON en una petición POST.

```tripol
import tripol.web

r=web.post("http://127.0.0.1:8765/echo", {"name":"Alex","active":true})
show r.status
```

### web.put

```tripol
func web.put(url:string,body:string) ->Response
```

EN · Send JSON in a PUT.
ES · Envía JSON en una petición PUT.

```tripol
import tripol.web

r=web.put("http://127.0.0.1:8765/echo", "{}")
show r.status
```

### web.patch

```tripol
func web.patch(url:string,body:string) ->Response
```

EN · Send JSON in a PATCH.
ES · Envía JSON en una petición PATCH.

```tripol
import tripol.web

r=web.patch("http://127.0.0.1:8765/echo", "{}")
show r.status
```

### web.download

```tripol
func web.download(url:string,path:string) ->Response
func web.download(url:string,path:string,callback:func(Progress)->void) ->Response
```

EN · Stream a file to a new path with optional progress updates.
ES · Transmite un archivo a una ruta nueva con progreso opcional.

```tripol
import tripol.web

r=web.download("http://127.0.0.1:8765/health","health.json",func(progress) {show progress.percent})
show r.ok()
```

### web.group

```tripol
func web.group() ->TaskGroup
```

EN · Create an empty group of HTTP tasks.
ES · Crea un grupo vacío de tareas HTTP.

```tripol
import tripol.web

group=web.group()
task=async {web.get("http://127.0.0.1:8765/health")}
group.add(task)
responses=await group
show responses[0].status
```

### web.Response.ok

```tripol
func web.Response.ok() ->bool
```

EN · Check for a successful 2xx result.
ES · Comprueba si el resultado es 2xx.

```tripol
import tripol.web

r=web.parse_response("{\"status\":200,\"text\":\"{\\\"ok\\\":true}\",\"headers\":{\"x-test\":\"ready\"}}")
show r.ok()
```

```output
true
```

### web.Response.json

```tripol
func web.Response.json() ->string
```

EN · Read the validated response body as JSON text.
ES · Lee el cuerpo validado como texto JSON.

```tripol
import tripol.web

r=web.parse_response("{\"status\":200,\"text\":\"{\\\"ok\\\":true}\",\"headers\":{\"x-test\":\"ready\"}}")
show r.json()
```

```output
{"ok":true}
```

### web.Response.header

```tripol
func web.Response.header(name:string) ->string
```

EN · Read the first value of a response header.
ES · Lee el primer valor de un encabezado.

```tripol
import tripol.web

r=web.parse_response("{\"status\":200,\"text\":\"{\\\"ok\\\":true}\",\"headers\":{\"x-test\":\"ready\"}}")
show r.header("X-Test")
```

```output
ready
```

### web.Request.header

```tripol
func web.Request.header(name:string,value:string) ->bool
```

EN · Add a header to a request.
ES · Añade un encabezado a la petición.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.header("Accept","application/json")
```

```output
true
```

### web.Request.query

```tripol
func web.Request.query(name:string,value:string) ->bool
```

EN · Append a URL-encoded query value.
ES · Añade un valor codificado a la consulta.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.query("q","a & b")
```

```output
true
```

### web.Request.form

```tripol
func web.Request.form(name:string,value:string) ->bool
```

EN · Append a URL-encoded or multipart field.
ES · Añade un campo codificado en URL o multipart.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.form("name","Alex")
```

```output
true
```

### web.Request.file

```tripol
func web.Request.file(name:string,path:string) ->bool
```

EN · Add a local file part to a multipart upload.
ES · Añade un archivo local a una subida multipart.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.file("report","report.txt")
```

```output
true
```

### web.Request.bearer

```tripol
func web.Request.bearer(token:string) ->bool
```

EN · Set Bearer authorization.
ES · Configura la autorización Bearer.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.bearer("fixture-token")
```

```output
true
```

### web.Request.basic

```tripol
func web.Request.basic(user:string,password:string) ->bool
```

EN · Set HTTP Basic authorization.
ES · Configura la autorización HTTP Basic.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.basic("demo","demo")
```

```output
true
```

### web.Request.api_key

```tripol
func web.Request.api_key(name:string,value:string) ->bool
```

EN · Set an API key header.
ES · Configura un encabezado de clave API.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.api_key("X-API-Key","fixture")
```

```output
true
```

### web.Request.timeout

```tripol
func web.Request.timeout(milliseconds:int) ->bool
```

EN · Set the timeout in milliseconds.
ES · Configura el tiempo de espera en milisegundos.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.timeout(5000)
```

```output
true
```

### web.Request.redirects

```tripol
func web.Request.redirects(policy="same-origin") ->bool
```

EN · Choose no redirects or same-origin GET and HEAD redirects.
ES · Elige sin redirecciones o redirecciones GET y HEAD del mismo origen.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.redirects("same-origin")
```

```output
true
```

### web.Request.retries

```tripol
func web.Request.retries(count=1) ->bool
```

EN · Set the number of safe retries for bodyless reads.
ES · Configura los reintentos seguros de lecturas sin cuerpo.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.retries(2)
```

```output
true
```

### web.Request.text

```tripol
func web.Request.text(value:string) ->bool
```

EN · Set a plain text request body.
ES · Configura un cuerpo de texto.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.text("Hola")
```

```output
true
```

### web.Request.json

```tripol
func web.Request.json(value:string) ->bool
func web.Request.json(value:json.Object) ->bool
```

EN · Set a JSON string or typed object as the body.
ES · Configura una cadena JSON u objeto tipado como cuerpo.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.json({"active":true})
```

```output
true
```

### web.Request.download_to

```tripol
func web.Request.download_to(path:string) ->bool
```

EN · Set a destination for a streaming GET.
ES · Configura un destino para un GET por flujo.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.download_to("health.json")
```

```output
true
```

### web.Request.send

```tripol
func web.Request.send() ->Response
func web.Request.send(callback:func(Progress)->void) ->Response
```

EN · Send the prepared request and wait for its response.
ES · Envía la petición preparada y espera su respuesta.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
response=r.send()
show response.status
```

### web.Request.start

```tripol
func web.Request.start() ->Task
```

EN · Execute the request in the launcher background.
ES · Ejecuta la petición en segundo plano en el lanzador.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
task=r.start()
response=task.await()
show response.status
```

### web.Task.poll

```tripol
func web.Task.poll() ->Response
```

EN · Collect a completed response without blocking.
ES · Recoge una respuesta terminada sin bloquear.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
task=r.start()
response=task.poll()
show response.error
```

### web.Task.await

```tripol
func web.Task.await() ->Response
```

EN · Wait for a response and collect it once.
ES · Espera la respuesta y recógela una vez.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
task=r.start()
response=task.await()
show response.status
```

### web.Task.cancel

```tripol
func web.Task.cancel() ->bool
```

EN · Request cancellation of a job.
ES · Solicita la cancelación de la tarea.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
task=r.start()
show task.cancel()
task.await()
```

### web.Task.progress

```tripol
func web.Task.progress() ->Progress
```

EN · Read the bytes transferred and the expected total.
ES · Lee los bytes transferidos y el total esperado.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
task=r.start()
progress=task.progress()
show progress.bytes
task.await()
```

### web.Client.base_url

```tripol
func web.Client.base_url(url:string) ->bool
```

EN · Set the base URL of the client.
ES · Configura la URL base del cliente.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
show c.base_url("https://example.com/")
```

```output
true
```

### web.Client.cookies

```tripol
func web.Client.cookies(enabled=true) ->bool
```

EN · Enable or disable cookies before opening a session.
ES · Habilita o deshabilita cookies antes de abrir la sesión.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
show c.cookies(false)
```

```output
true
```

### web.Client.cookie_file

```tripol
func web.Client.cookie_file(path:string) ->bool
```

EN · Save expiring cookies in an isolated file for the base origin.
ES · Guarda cookies con caducidad en un archivo aislado para el origen base.

```tripol
import tripol.web

c=web.client()
c.base_url("https://example.com")
show c.cookie_file("private-cookies.json")
```

```output
true
```

### web.Client.timeout

```tripol
func web.Client.timeout(milliseconds:int) ->bool
```

EN · Set the default timeout in milliseconds.
ES · Configura el tiempo de espera predeterminado.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
show c.timeout(5000)
```

```output
true
```

### web.Client.bearer

```tripol
func web.Client.bearer(token:string) ->bool
```

EN · Set the client Bearer credential.
ES · Configura la credencial Bearer del cliente.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
show c.bearer("fixture-token")
```

```output
true
```

### web.Client.basic

```tripol
func web.Client.basic(user:string,password:string) ->bool
```

EN · Set the client Basic credential.
ES · Configura la credencial Basic del cliente.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
show c.basic("demo","demo")
```

```output
true
```

### web.Client.api_key

```tripol
func web.Client.api_key(name:string,value:string) ->bool
```

EN · Set the client API key header.
ES · Configura el encabezado de clave API del cliente.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
show c.api_key("X-API-Key","fixture")
```

```output
true
```

### web.Client.redirects

```tripol
func web.Client.redirects(policy="same-origin") ->bool
```

EN · Set the default redirect policy.
ES · Configura la política de redirección.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
show c.redirects("same-origin")
```

```output
true
```

### web.Client.retries

```tripol
func web.Client.retries(count=1) ->bool
```

EN · Set the client retry count for safe methods.
ES · Configura los reintentos para métodos seguros.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
show c.retries(2)
```

```output
true
```

### web.Client.metrics

```tripol
func web.Client.metrics() ->ClientMetrics
```

EN · Read request, error, connection, transfer and elapsed time counters for this client.
ES · Consulta contadores de peticiones, errores, conexiones, transferencia y latencia para este cliente.

```tripol
import tripol.web

c=web.client()
r=c.get("http://127.0.0.1:8765/health")
stats=c.metrics()
show stats.completed,stats.connections
c.close()
```

### web.Client.request

```tripol
func web.Client.request(method:string,url:string) ->Request
```

EN · Prepare a request using the client defaults.
ES · Prepara una petición con los valores predeterminados del cliente.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
r=c.request("GET","/health")
response=r.send()
show response.status
c.close()
```

### web.Client.close

```tripol
func web.Client.close() ->bool
```

EN · Close the connection pool and cancel its jobs.
ES · Cierra las conexiones y cancela las tareas del cliente.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
r=c.get("/health")
show c.close()
```

### web.Client.get

```tripol
func web.Client.get(url:string) ->Response
```

EN · Read a resource. Reuse the client session.
ES · Lee un recurso. Reutiliza la sesión.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
r=c.get("http://127.0.0.1:8765/health")
show r.status
c.close()
```

### web.Client.delete

```tripol
func web.Client.delete(url:string) ->Response
```

EN · Send a DELETE request. Reuse the client session.
ES · Envía una petición DELETE. Reutiliza la sesión.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
r=c.delete("http://127.0.0.1:8765/health")
show r.status
c.close()
```

### web.Client.head

```tripol
func web.Client.head(url:string) ->Response
```

EN · Fetch resource headers without its body. Reuse the client session.
ES · Consulta los encabezados de un recurso. Reutiliza la sesión.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
r=c.head("http://127.0.0.1:8765/health")
show r.status
c.close()
```

### web.Client.options

```tripol
func web.Client.options(url:string) ->Response
```

EN · Send an OPTIONS request. Reuse the client session.
ES · Envía una petición OPTIONS. Reutiliza la sesión.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
r=c.options("http://127.0.0.1:8765/health")
show r.status
c.close()
```

### web.Client.post

```tripol
func web.Client.post(url:string,body:string) ->Response
func web.Client.post(url:string,body:json.Object) ->Response
```

EN · Send JSON in a POST. Reuse the client session.
ES · Envía JSON en una petición POST. Reutiliza la sesión.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
r=c.post("http://127.0.0.1:8765/echo", {"name":"Alex","active":true})
show r.status
c.close()
```

### web.Client.put

```tripol
func web.Client.put(url:string,body:string) ->Response
```

EN · Send JSON in a PUT. Reuse the client session.
ES · Envía JSON en una petición PUT. Reutiliza la sesión.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
r=c.put("http://127.0.0.1:8765/echo", "{}")
show r.status
c.close()
```

### web.Client.patch

```tripol
func web.Client.patch(url:string,body:string) ->Response
```

EN · Send JSON in a PATCH. Reuse the client session.
ES · Envía JSON en una petición PATCH. Reutiliza la sesión.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
r=c.patch("http://127.0.0.1:8765/echo", "{}")
show r.status
c.close()
```

### web.Task.id

```tripol
func web.Task.id() ->int
```

EN · Return the current job identifier.
ES · Devuelve el identificador de la tarea actual.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
task=r.start()
show task.id()
task.await()
```

### web.TaskGroup.add

```tripol
func web.TaskGroup.add(job:Task) ->bool
```

EN · Add a submitted task once.
ES · Añade una tarea iniciada una sola vez.

```tripol
import tripol.web

g=web.group()
t=async {web.get("http://127.0.0.1:8765/health")}
show g.add(t)
responses=await g
```

### web.TaskGroup.cancel

```tripol
func web.TaskGroup.cancel() ->int
```

EN · Request cancellation for every outstanding task.
ES · Solicita la cancelación de cada tarea pendiente.

```tripol
import tripol.web

g=web.group()
t=async {web.get("http://127.0.0.1:8765/health")}
g.add(t)
show g.cancel()
responses=await g
```

### web.TaskGroup.await

```tripol
func web.TaskGroup.await() ->list[Response]
```

EN · Collect responses in insertion order.
ES · Recoge las respuestas en el orden de alta.

```tripol
import tripol.web

g=web.group()
t=async {web.get("http://127.0.0.1:8765/health")}
g.add(t)
responses=await g
show responses[0].status
```

# Additional official guides

---

## Source: docs/genesis.md

# self — compiler

The production Go compiler builds a native stage written in TRIPOL. self emits Linux x86-64 ELF and experimental Windows PE32+ console executables. It now supports integer functions (up to 8 int parameters), local integer variables, recursion, forward and mutual calls, if/else-if/else, while, for/range, checked + - * / %, and repeated show. A function must end in a return; an earlier return in a branch is permitted. Global variable capture, a complete type system are not supported. Boolean conditions have short-circuit operators. Up to 32 function declarations, 32 slots per frame, 4096 source bytes, 16 statement nesting levels. Declarations must precede control flow in each frame. Loop counters are immutable and scoped.

## Direct binary output

```sh
tripol build compiler/direct.tri --target linux -o genesis-stage
printf 'examples/projects/genesis_functions.tri\ngenesis-demo\n' | ./genesis-stage
chmod +x genesis-demo
./genesis-demo
```

On Windows build the stage with `--target windows -o genesis-stage.exe` then run it and enter the source and output paths on separate lines. The stage prints bytes written and produces an ELF for Linux x86-64. Choose a new output path. Both the direct driver and the hex transport (`compiler/file.tri` with `tripc self`) reject existing destinations, including paths that resolve to the source file.

Expected output of genesis_functions.tri: 0, 5, 10, ..., 45, each on its own line. Full self-compilation and additional language features remain future work.

## Windows PE R1

```cmd
tripol build compiler/windows.tri --target windows -o genesis-win.exe
genesis-win.exe
```
Enter `examples/projects/genesis_functions.tri` and a new output path such as `genesis-demo.exe` on separate lines. Run `genesis-demo.exe`. Expected ten lines from 0 to 45 in steps of 5. The compiler emits PE32+ directly, with RX code and a RW import table for GetStdHandle, WriteFile and ExitProcess. Linux can host this stage as well. The generated programs use kernel32 and a fixed image base. General Windows APIs and full self-hosting remain future work.

### self additional control flow

The declaration pass now builds the function signature table before emitting code. Calls target stable native jump stubs patched to actual function bodies, enabling forward calls and mutual recursion. Conditions support integer comparisons, boolean literals, `not`, `and`, `or` (also !, &&, ||), short-circuit evaluation and boolean grouping; `else if` chains are supported. Booleans are now first-class scalar values in local variables, parameters and function returns; `show` remains integer-only in this stage. Integer and boolean expressions now pass through a separate bounded AST; statements still lower directly from tokens, functions cannot access main's local slots, and self-compilation is not yet possible. See examples/projects/genesis_control.tri.

### Loop control

`break` exits the nearest `while` or `for` loop. `continue` rechecks a `while` condition or advances a `for` counter. Both are available inside nested conditionals. self rejects loop control outside a loop.

## Integer expression AST

`compiler/ast.tri` represents literals, variable references, unary negation, checked arithmetic, calls and linked argument nodes in a bounded integer array (1024 nodes per expression). Parsing is separate from native code emission. The backend preserves left-to-right argument evaluation, precedence and checked overflow/division. Existing mutable integer variables support `+=`, `-=`, `*=`, `/=`, `%=`; range counters remain immutable. `examples/projects/genesis_ast.tri` exercises the AST on both native targets. This is not yet a full program AST or a self-hosting compiler.

### Typed scalar expressions

self now infers int/bool local types and checks assignment, function parameters/returns, arithmetic, comparisons and conditions during compilation. Boolean equality and short-circuit operators use the same AST as arithmetic, including grouped expressions. Boolean values can be returned or passed to functions, but cannot be printed directly yet; use an integer-returning function or branch. Integer range counters remain immutable. `examples/projects/genesis_types.tri` demonstrates the two scalar types. Strings, arrays, records and full program AST remain pending.

---

## Source: docs/update.md

# TRIPOL update — first stage

Interactive commands can print a notice on stderr when a newer numbered release is available. Checks are cached for 24 hours (including failed offline attempts), with a 700 ms HTTP deadline on a cache miss. Redirected output, CI, benchmarks, machine-oriented commands and --version are unaffected. Set TRIPOL_NO_UPDATE=1 to disable automatic checks. Explicit commands still work.

- `tripol update --check`: refresh the official GitHub release list and report status.
- `tripol update`: download the platform-specific official distribution into a private cache directory, validate its exact published size and GitHub SHA-256 digest, then print installation instructions.
- No installation, execution or source-code changes occur automatically. Windows setup remains unsigned. Numbered public pre-releases are eligible because TRIPOL is a public preview; drafts and unrecognized version tags are excluded.

No tokens are required. Release checks contact api.github.com and explicit downloads contact GitHub release assets. No source files are sent. The cache holds public release metadata. SHA-256 detects changes to the downloaded asset relative to GitHub's release metadata; it does not replace code signing.

New in compiler: interactive transfer progress, `tripol update --download-only` (verified download without installation instructions), and `tripol update --history` (local verified download receipts, not installed-version history). Default `tripol update` still prints manual installation instructions. Automated installation, backup and rollback are not yet implemented. Receipts contain public asset name/digest and local path; they remain on the user's machine.

## update transaction (0.27.1)

`tripol update --install` downloads the official compiler (raw Windows asset or Linux archive), verifies SHA-256, asks for confirmation and replaces only the managed per-user compiler. Interactive default update offers installation when a supported asset is available; `--download-only` never installs. Windows copies the current compiler to a temporary worker and waits for the parent to exit before replacement. The worker reports the result in its printed local log. Linux extracts only the known regular `tripol` member; other paths, special files and oversized archives are rejected. The candidate and installed binary are probed using --version. An exclusive lock prevents simultaneous replacement. The previous executable and its digest are retained in a .tripol-rollback-* directory next to the installation; `tripol update --rollback` confirms before restoring the newest intact backup. If a verification step fails the original is restored when possible; if restoration is blocked, the error identifies the preserved original. Close other TRIPOL processes. Portable/system/symlink installs remain manual. No admin rights or PATH changes are requested. Unsigned Windows binaries remain experimental; digests are from official release metadata, not independent code signing. The 0.27.0 updater requires manual installation of 0.27.1, and the worker is used for subsequent releases.

---

## Source: docs/ecosystem-release.md

# Public ecosystem release / Publicación

Repository: https://github.com/tripollang/Tripol

## Release

After the ecosystem PR is reviewed and merged, open Actions → Public ecosystem → Run workflow on `main`. The workflow scans reachable Git history, tests builds on Linux and Windows, builds the unsigned Windows setup, Linux compiler archive and VSIX, and creates a **draft pre-release** with SHA-256 checksums. Review the actual logs, artifacts and unsigned installer before publishing the draft. Never replace existing release assets silently. If the workflow is not available, follow [build.md](build.md).

## VS Code Marketplace

The repository includes an extension package. Install its VSIX locally for testing. To publish publicly, create/verify a Visual Studio Marketplace publisher and set `vscode/package.json` publisher to that owned ID; use `vsce publish` from a trusted machine with a scoped token stored outside source. Do not expose tokens in CI or logs.

## Community

An administrator must enable Discussions in repository Settings → General → Features → Discussions. Suggested categories: Announcements, Q&A, Ideas, Show and tell. Use the existing code of conduct and security policy. The API connector cannot change this setting.

## Security

The workflow scans Git history of all fetched refs with Gitleaks in redacted mode; it does not scan every external artifact, release, Actions log, unreachable commit or binary. Review those separately. Enable GitHub secret scanning and push protection if available in Settings. Rotate any exposed credentials immediately, even after deleting them from a file. Never publish a real secret in a ticket or discussion. Keep private vulnerability reporting enabled where available.

---

## Source: docs/public-release.md

# Public preview release gate

- [ ] Synchronize the complete  snapshot and verify the remote tree matches it.
- [ ] Review all branches, tags, history, releases, artifacts and logs for secrets, personal information and material not authorized for publication; revoke any leaked credentials. A current-tree scan is not a history audit.
- [ ] Confirm all public files are authorized for Apache-2.0 distribution; keep private research outside this repository.
- [ ] Verify Windows and Linux CI, then run live Discord and graphics smoke tests on an isolated test server; no credentials in CI logs.
- [ ] Publish verified installer/portable/source archives with SHA-256 checksums as a pre-release, not v1.0. Installer is unsigned.
- [ ] Enable branch protection, required CI, private vulnerability reporting and community discussions where available.
- [ ] Change visibility in Settings only after approval of these checks. Public Git history may be copied permanently.

The current repository is a private staging area until the maintainer completes these steps. No claim of a public release or full audit is made by this checklist.

---

## Source: docs/open-core.md

# Open ecosystem and licensing

The buildable compiler, runtime, official libraries, examples, tests and documentation in this repository are distributed under Apache-2.0 unless a file explicitly states another compatible license. Anyone may use, modify and redistribute them under the license, including commercial use. Preserve required notices. The project remains free to download and build.

Future private research may live in a separate TRIPOL Labs repository under independent terms. No such repository or proprietary dependency is required by the public compiler. Code already distributed under Apache-2.0 remains available under that license; private research is not represented as open source. A source-available or closed component must be labeled separately. Changes to this policy must not remove rights previously granted.

---

## Source: docs/website.md

# Website / GitHub Pages

The public website is maintained exclusively on the [gh-pages branch](https://github.com/tripollang/Tripol/tree/gh-pages), not in main. Its public URL is https://tripollang.github.io/Tripol/.

## Local preview

Clone the website branch into a separate directory:

```sh
git clone --branch gh-pages --single-branch https://github.com/tripollang/Tripol.git tripol-website
cd tripol-website
python -m http.server 8000
```

Open http://localhost:8000. The branch includes static files, documentation and versioned downloads. The installation scripts verify pinned SHA-256 hashes; Windows setup is unsigned.

## Deployment

In Settings > Pages, use Deploy from a branch > gh-pages > /(root). Keep changes to the website on gh-pages and compiler changes on main. Before publishing a new version, regenerate verified downloads and checksums, update installer hashes and links, and test both platforms. Never commit secrets. GitHub Releases and website downloads must be verified independently; no automatic synchronization is implied.

---

# Guided web lessons / Lecciones guiadas

---

## Lesson 1 — docs/learn-hello.html

LESSON 01 OF 14 (ES: LECCIÓN 01 DE 14)

### Hello world (ES: Hola mundo)
Write and run your first TRIPOL program. (ES: Escribe y ejecuta tu primer programa en TRIPOL.)

#### Your first program (ES: Tu primer programa)
The show instruction writes values to the console. Text is written between double quotes. No imports or main function are needed for a simple program. (ES: La instrucción show escribe valores en la consola. El texto se escribe entre comillas dobles. No necesitas importar bibliotecas ni declarar una función main para un programa sencillo.)

```tripol
show "Hello, TRIPOL!"
```

Expected output (ES: Resultado esperado)

```output
Hello, TRIPOL!
```

#### Several values and comments (ES: Varios valores y comentarios)
Use commas to show several values separated by spaces. A new show instruction starts a new output line. Comments begin with // or # and are ignored. (ES: Utiliza comas para mostrar varios valores separados por espacios. Una nueva instrucción show comienza otra línea. Los comentarios empiezan con // o # y se ignoran.)

```tripol
// My first program
show "TRIPOL", 42
# Another line
show "Ready"
```

Expected output (ES: Resultado esperado)

```output
TRIPOL 42
Ready
```

#### Run a file locally (ES: Ejecutar un archivo localmente)
Save your program as main.tri. With TRIPOL installed, open a terminal in the folder and run these commands. The browser examples can be opened with Try it instead. (ES: Guarda el programa como main.tri. Con TRIPOL instalado, abre una terminal en esa carpeta y ejecuta estos comandos. Para los ejemplos del navegador, utiliza Probar.)
Native TRIPOL · local execution (ES: TRIPOL nativo · ejecución local)

```cmd
tripol run main.tri
tripol build main.tri
```

Important (ES: Importante)The build command produces a native executable; it does not require Python or Go for users of the distribution. (ES: El comando build genera un ejecutable nativo; los usuarios de la distribución no necesitan Python ni Go.)

Installation and quick start (ES: Instalación e inicio rápido)

---

## Lesson 2 — docs/learn-variables.html

LESSON 02 OF 14 (ES: LECCIÓN 02 DE 14)

### Variables (ES: Variables)
Store values, update them and define constants. (ES: Guarda valores, modifícalos y define constantes.)

#### Create a variable (ES: Crear una variable)
A bare assignment creates a mutable local if it does not exist, or updates it if it does. TRIPOL infers the type from the assigned value. let explicitly declares a mutable binding. (ES: Una asignación directa crea una variable local mutable si no existe, o la actualiza si ya existe. TRIPOL deduce el tipo del valor asignado. let declara explícitamente una variable mutable.)

```tripol
score = 10
let bonus = 5
score = score + bonus
show score
```

Expected output (ES: Resultado esperado)

```output
15
```

#### Update a value (ES: Modificar un valor)
Use = to replace a value and compound assignments such as += or -= to update it. A variable cannot change its type after declaration. (ES: Usa = para reemplazar un valor y asignaciones compuestas como += o -= para actualizarlo. Una variable no puede cambiar de tipo después de declararse.)

```tripol
health = 100
health -= 20
health += 5
show health
```

Expected output (ES: Resultado esperado)

```output
85
```

#### Constants and scope (ES: Constantes y ámbito)
const prevents reassignment of its binding. Names are ASCII identifiers; avoid shadowing. A constant reference is not a guarantee that all shared data are immutable. (ES: const impide reasignar el nombre declarado. Los nombres son identificadores ASCII; no se admite ocultar una variable con otra del mismo nombre. Una referencia constante no garantiza que todos los datos compartidos sean inmutables.)

```tripol
const max_health = 100
health = 75
show health, max_health
```

Expected output (ES: Resultado esperado)

```output
75 100
```

Important (ES: Importante)Do not assign to max_health after its declaration. (ES: No asignes un nuevo valor a max_health después de declararla.)

---

## Lesson 3 — docs/learn-types.html

LESSON 03 OF 14 (ES: LECCIÓN 03 DE 14)

### Data types (ES: Tipos de datos)
Learn int, float, bool and string. (ES: Aprende int, float, bool y string.)

#### Four scalar types (ES: Cuatro tipos escalares)
int is a checked signed 64-bit integer; float is an IEEE binary64 decimal approximation; bool is true or false; string is immutable UTF-8 byte-oriented text. (ES: int es un entero de 64 bits con signo y comprobaciones; float es un número de coma flotante IEEE binary64; bool es true o false; string es texto inmutable orientado a bytes UTF-8.)

```tripol
age = 16
price = 2.5
active = true
name = "TRIPOL"
show age, price, active, name
```

Expected output (ES: Resultado esperado)

```output
16 2.500000 true TRIPOL
```

#### Explicit conversion (ES: Conversión explícita)
Integer and float arithmetic require matching types. Use float(n) to convert an integer, text(n) to format an integer, and parse_int(s) for valid integer text. (ES: La aritmética de int y float exige tipos iguales. Usa float(n) para convertir un entero, text(n) para convertirlo en texto y parse_int(s) para interpretar texto entero válido.)

```tripol
show float(9) / 2.0
show "Score: " + text(42)
show parse_int("42") + 1
```

Expected output (ES: Resultado esperado)

```output
4.500000
Score: 42
43
```

Important (ES: Importante)For untrusted integer text use errors.int_or or errors.is_int; invalid parse_int input may fail. (ES: Para texto entero no comprobado utiliza errors.int_or o errors.is_int; parse_int puede fallar con datos inválidos.)

Safe integer conversion (ES: Conversión segura de enteros)

#### Other data types (ES: Otros tipos de datos)
TRIPOL also supports fixed integer arrays, runtime-sized ints, typed growable lists and named structures. Learn these in the following lessons. (ES: TRIPOL también admite arreglos enteros fijos, ints de tamaño determinado en ejecución, listas dinámicas tipadas y estructuras con nombre. Aprende estos tipos en las siguientes lecciones.)

```tripol
numbers = [10, 20, 30]
show numbers[0]
```

Expected output (ES: Resultado esperado)

```output
10
```

---

## Lesson 4 — docs/learn-operators.html

LESSON 04 OF 14 (ES: LECCIÓN 04 DE 14)

### Operators (ES: Operadores)
Arithmetic, comparisons, logic and precedence. (ES: Aritmética, comparaciones, lógica y prioridad.)

#### Arithmetic (ES: Aritmética)
Use + for addition, - for subtraction or negation, * for multiplication, / for division, and % for integer remainder. These operators need no library import. (ES: Utiliza + para sumar, - para restar o negar, * para multiplicar, / para dividir y % para el residuo entero. No necesitan importar una biblioteca.)

```tripol
show 7 + 3, 7 - 3, 7 * 3
show 7 / 3, 7 % 3
```

Expected output (ES: Resultado esperado)

```output
10 4 21
2 1
```

#### Signed division and remainder (ES: División y residuo con negativos)
Integer division truncates toward zero. The remainder follows the sign of the dividend (or is zero). Use floats for decimal division. (ES: La división entera trunca hacia cero. El residuo tiene el signo del dividendo (o es cero). Usa float para una división decimal.)

```tripol
show -7 / 3, -7 % 3
show 7 / -3, 7 % -3
show -7 / -3, -7 % -3
```

Expected output (ES: Resultado esperado)

```output
-2 -1
-2 1
2 -1
```

```tripol
show 7.0 / 3.0
show float(7) / 3.0
```

Expected output (ES: Resultado esperado)

```output
2.333333
2.333333
```

Important (ES: Importante)Division or remainder by zero and signed integer overflow are checked errors. (ES: La división o residuo entre cero y el desbordamiento de enteros con signo son errores comprobados.)

#### Comparison and logic (ES: Comparaciones y lógica)
Compare using ==, !=, <, >, <= and >=. Combine boolean expressions with and, or, and not; and/or short-circuit. (ES: Compara con ==, !=, <, >, <= y >=. Combina expresiones booleanas con and, or y not; and/or usan cortocircuito.)

```tripol
show 7 == 7, 7 != 3
show 7 > 3, 7 < 3
show 7 >= 7, 3 <= 7
show true and false, true or false, not true
```

Expected output (ES: Resultado esperado)

```output
true true
true false
true true
false true false
```

#### Precedence and updates (ES: Prioridad y asignaciones)
Multiplication, division and remainder take precedence over addition and subtraction. Parentheses override the order. +=, -=, *=, /= and %= modify an existing mutable integer variable. (ES: Multiplicación, división y residuo tienen prioridad sobre suma y resta. Los paréntesis cambian el orden. +=, -=, *=, /= y %= modifican una variable entera mutable.)

```tripol
show 2 + 3 * 4
show (2 + 3) * 4
```

Expected output (ES: Resultado esperado)

```output
14
20
```

```tripol
n = 10
n += 5
n -= 2
n *= 3
n /= 2
n %= 4
show n
```

Expected output (ES: Resultado esperado)

```output
3
```

Important (ES: Importante)For powers, roots and percentages see the math library. (ES: Para potencias, raíces y porcentajes consulta la biblioteca math.)

Complete math reference (ES: Referencia completa de matemáticas)

---

## Lesson 5 — docs/learn-conditions.html

LESSON 05 OF 14 (ES: LECCIÓN 05 DE 14)

### Conditionals (ES: Condicionales)
Choose what your program does with if, else if and else. (ES: Decide qué hace tu programa con if, else if y else.)

#### if (ES: if)
An if block executes only when its boolean condition is true. Use braces for the block. (ES: Un bloque if se ejecuta únicamente cuando su condición booleana es true. Usa llaves para delimitarlo.)

```tripol
score = 80
if score >= 60 {
    show "Passed"
}
```

Expected output (ES: Resultado esperado)

```output
Passed
```

#### else and else if (ES: else y else if)
else runs when the earlier condition is false. else if checks another condition; the first matching branch wins. (ES: else se ejecuta si la condición anterior es falsa. else if comprueba otra condición; se ejecuta la primera rama que coincide.)

```tripol
score = 75
if score >= 90 {
    show "Excellent"
} else if score >= 60 {
    show "Passed"
} else {
    show "Try again"
}
```

Expected output (ES: Resultado esperado)

```output
Passed
```

#### Combine conditions (ES: Combinar condiciones)
Use and when both conditions must be true, or when at least one must be true, and not to reverse a boolean. (ES: Usa and cuando ambas condiciones deben ser verdaderas, or cuando al menos una debe ser verdadera y not para invertir un booleano.)

```tripol
age = 16
allowed = true
if age >= 13 and allowed {
    show "Welcome"
} else {
    show "Unavailable"
}
```

Expected output (ES: Resultado esperado)

```output
Welcome
```

---

## Lesson 6 — docs/learn-loops.html

LESSON 06 OF 14 (ES: LECCIÓN 06 DE 14)

### Loops (ES: Bucles)
Repeat work with for, while and repeat. (ES: Repite tareas con for, while y repeat.)

#### for and range (ES: for y range)
range(end) starts at zero; range(start,end) starts at start. The end is excluded. for also iterates collection values. (ES: range(end) comienza en cero; range(start,end) comienza en start. El límite final se excluye. for también recorre valores de colecciones.)

```tripol
for i in range(1, 4) {
    show i
}
```

Expected output (ES: Resultado esperado)

```output
1
2
3
```

```tripol
numbers = [10, 20, 30]
for i, value in numbers {
    show i, value
}
```

Expected output (ES: Resultado esperado)

```output
0 10
1 20
2 30
```

#### while (ES: while)
while repeats while its boolean condition is true. Update the condition's variables so a finite loop can finish. (ES: while repite mientras la condición booleana sea verdadera. Actualiza las variables de la condición para que un bucle finito pueda terminar.)

```tripol
n = 0
while n < 3 {
    n += 1
}
show n
```

Expected output (ES: Resultado esperado)

```output
3
```

#### repeat (ES: repeat)
repeat executes its body a specified number of times. (ES: repeat ejecuta su bloque una cantidad determinada de veces.)

```tripol
total = 0
repeat 3 {
    total += 2
}
show total
```

Expected output (ES: Resultado esperado)

```output
6
```

#### break and continue (ES: break y continue)
break exits the current loop; continue skips the rest of the current iteration. (ES: break termina el bucle actual; continue salta el resto de la iteración actual.)

```tripol
for i in range(5) {
    if i == 2 {continue}
    if i == 4 {break}
    show i
}
```

Expected output (ES: Resultado esperado)

```output
0
1
3
```

---

## Lesson 7 — docs/learn-functions.html

LESSON 07 OF 14 (ES: LECCIÓN 07 DE 14)

### Functions (ES: Funciones)
Create reusable code with parameters, returns and defaults. (ES: Crea código reutilizable con parámetros, retornos y valores predeterminados.)

#### Define and call a function (ES: Definir y llamar una función)
func declares a named function. Parameters receive arguments, -> specifies a return type, and return sends a value back. Declare functions before the program statements in these examples. (ES: func declara una función con nombre. Los parámetros reciben argumentos, -> indica el tipo de retorno y return devuelve un valor. En estos ejemplos declara las funciones antes de las instrucciones del programa.)

```tripol
func add(a:int, b:int)->int {
    return a + b
}
show add(4, 5)
```

Expected output (ES: Resultado esperado)

```output
9
```

#### Optional parameters (ES: Parámetros opcionales)
Trailing scalar parameters may have constant default values. Required parameters come first; omit optional arguments to use their defaults. Calls are positional. (ES: Los parámetros escalares finales pueden tener valores predeterminados constantes. Los obligatorios van primero; omite los opcionales para usar sus valores predeterminados. Las llamadas son posicionales.)

```tripol
func greet(name="Guest")->string {
    return "Hello " + name
}
show greet()
show greet("Ada")
```

Expected output (ES: Resultado esperado)

```output
Hello Guest
Hello Ada
```

#### Short functions and inference (ES: Funciones cortas e inferencia)
Use => for a single returning expression. Current TRIPOL can infer simple scalar signatures, but explicit annotations are useful for a stable contract. Functions have no globals or closures. (ES: Usa => para una única expresión de retorno. TRIPOL puede inferir firmas escalares sencillas, pero los tipos explícitos son útiles para definir un contrato estable. Las funciones no tienen globales ni cierres.)

```tripol
func twice(n:int)->int => n * 2
show twice(21)
```

Expected output (ES: Resultado esperado)

```output
42
```

---

## Lesson 8 — docs/learn-arrays.html

LESSON 08 OF 14 (ES: LECCIÓN 08 DE 14)

### Arrays (ES: Arreglos)
Create, index, change and iterate integer arrays. (ES: Crea, consulta, modifica y recorre arreglos de enteros.)

#### Fixed arrays (ES: Arreglos fijos)
A literal like [10,20,30] creates a fixed integer array. Indexes begin at zero; len counts elements. Its length cannot grow. (ES: Un literal como [10,20,30] crea un arreglo entero fijo. Los índices comienzan en cero; len cuenta los elementos. Su longitud no puede crecer.)

```tripol
a = [10, 20, 30]
show a[0], len(a)
a[1] += 5
show a
```

Expected output (ES: Resultado esperado)

```output
10 3
[10, 25, 30]
```

Important (ES: Importante)Accessing an index outside the array is an error. (ES: Acceder a un índice fuera del arreglo es un error.)

#### Runtime-sized arrays (ES: Arreglos de tamaño en ejecución)
ints(n) creates an integer array of n zero-initialized elements. Its length is chosen at runtime but remains fixed. Assignment of dynamic arrays shares their backing reference. (ES: ints(n) crea un arreglo entero de n elementos inicializados en cero. Su longitud se decide en ejecución, pero permanece fija. La asignación de arreglos dinámicos comparte su referencia.)

```tripol
a = ints(3)
for i in range(3) {
    a[i] = i * 2
}
show a, sum(a)
```

Expected output (ES: Resultado esperado)

```output
[0, 2, 4] 6
```

#### Array utilities (ES: Utilidades de arreglos)
Import arrays or collections for operations such as sum, copying and appending into a new array. Mutating library functions generally require a dynamic array. (ES: Importa arrays o collections para operaciones como sumar, copiar o añadir a un arreglo nuevo. Las funciones de biblioteca que modifican el arreglo generalmente requieren uno dinámico.)

```tripol
import tripol.collections

a = [1, 2]
b = collections.append(a, 3)
show a
show b
```

Expected output (ES: Resultado esperado)

```output
[1, 2]
[1, 2, 3]
```

Important (ES: Importante)For a collection that grows in place through a handle, use list(). (ES: Para una colección que crece mediante una referencia estable, utiliza list().)

Array library (ES: Biblioteca arrays) · Collection library (ES: Biblioteca collections)

---

## Lesson 9 — docs/learn-lists.html

LESSON 09 OF 14 (ES: LECCIÓN 09 DE 14)

### Lists (ES: Listas)
Use growable, homogeneous collections. (ES: Utiliza colecciones dinámicas de un mismo tipo.)

#### Create and grow a list (ES: Crear y ampliar una lista)
list() creates an empty integer list. list([values]) initializes a list from homogeneous scalar values. add appends an element and returns the new size. (ES: list() crea una lista de enteros vacía. list([valores]) inicializa una lista con valores escalares del mismo tipo. add añade un elemento y devuelve el nuevo tamaño.)

```tripol
numbers = list([10, 20, 30])
numbers.add(40)
show numbers
show numbers.get(3), len(numbers)
```

Expected output (ES: Resultado esperado)

```output
[10, 20, 30, 40]
40 4
```

#### Read, update and remove (ES: Leer, modificar y eliminar)
Use zero-based indexing, get, set and remove_at. remove_at returns the removed element. clear resets the logical length; size and capacity report current size and reserved capacity. (ES: Usa índices desde cero, get, set y remove_at. remove_at devuelve el elemento eliminado. clear reinicia la longitud lógica; size y capacity indican el tamaño actual y la capacidad reservada.)

```tripol
numbers = list([10, 20, 30])
numbers[0] += 5
show numbers.remove_at(1)
show numbers
```

Expected output (ES: Resultado esperado)

```output
20
[15, 30]
```

#### Typed lists (ES: Listas tipadas)
Nonempty homogeneous initializers infer string, boolean or float lists as well. For empty typed lists, use string_list(), bool_list() or float_list(). Mixed element types are rejected. (ES: Los inicializadores no vacíos y homogéneos también permiten inferir listas de texto, booleanos o decimales. Para listas tipadas vacías utiliza string_list(), bool_list() o float_list(). No se pueden mezclar tipos.)

```tripol
names = list(["Ada", "Alex"])
names.add("Sam")
show names[2]
```

Expected output (ES: Resultado esperado)

```output
Sam
```

Important (ES: Importante)Lists are distinct from ints. Array-only library functions do not accept lists. Aliases share one list handle; integer, boolean and string lists have contains, remove and sort; float lists do not have these methods in R1. (ES: Las listas son distintas de ints. Las funciones exclusivas de arreglos no aceptan listas. Los alias comparten una referencia; las listas de enteros, booleanos y textos tienen contains, remove y sort; las de float no incluyen esos métodos en R1.)

---

## Lesson 10 — docs/learn-strings.html

LESSON 10 OF 14 (ES: LECCIÓN 10 DE 14)

### Strings (ES: Strings)
Build, inspect and interpolate immutable text. (ES: Crea, consulta e interpola textos inmutables.)

#### Text and concatenation (ES: Texto y concatenación)
Write text inside double quotes and join strings with +. Use escape sequences such as \n and \" for a newline or quotation mark. (ES: Escribe texto entre comillas dobles y une cadenas con +. Utiliza secuencias de escape como \n y \" para saltos de línea o comillas.)

```tripol
name = "TRIPOL"
show "Hello " + name
```

Expected output (ES: Resultado esperado)

```output
Hello TRIPOL
```

```tripol
show "Line 1\nLine 2"
```

Expected output (ES: Resultado esperado)

```output
Line 1
Line 2
```

#### Interpolation (ES: Interpolación)
An f-prefixed string inserts int, bool or string expressions between braces. Double braces escape literal braces. Float interpolation is not currently supported. (ES: Una cadena con prefijo f inserta expresiones int, bool o string entre llaves. Las llaves dobles representan llaves literales. Actualmente no se admite interpolar float.)

```tripol
name = "Alex"
score = 42
show f"{name}: {score}"
show f"Total: {2 + 3}"
```

Expected output (ES: Resultado esperado)

```output
Alex: 42
Total: 5
```

#### Bytes and text helpers (ES: Bytes y utilidades de texto)
len measures UTF-8 bytes rather than visible characters. The text library provides byte slicing, prefix/suffix tests and substring search. Slicing inside a multibyte character can produce invalid text. (ES: len mide bytes UTF-8 en vez de caracteres visibles. La biblioteca text ofrece recortes por bytes, comprobaciones de prefijos y sufijos y búsqueda de fragmentos. Recortar dentro de un carácter multibyte puede producir texto inválido.)

```tripol
import tripol.text

show len("á")
show text.part("TRIPOL", 0, 3)
show text.contains("TRIPOL", "POL")
```

Expected output (ES: Resultado esperado)

```output
2
TRI
true
```

Important (ES: Importante)Strings are immutable; create a new value instead of changing an individual byte. (ES: Las cadenas son inmutables; crea un nuevo valor en lugar de modificar un byte individual.)

Text library (ES: Biblioteca text)

---

## Lesson 11 — docs/learn-structs.html

LESSON 11 OF 14 (ES: LECCIÓN 11 DE 14)

### Structures (ES: Estructuras)
Group named fields with struct. (ES: Agrupa campos con nombre mediante struct.)

#### Declare a structure (ES: Declarar una estructura)
A struct describes named, typed fields. Construct an instance by calling its name with positional field values. Use dot notation to read and write fields. (ES: Un struct describe campos con nombre y tipo. Crea una instancia llamando a su nombre con los valores en orden. Utiliza un punto para leer y escribir campos.)

```tripol
struct Player {name:string;score:int}
p = Player("Alex", 10)
p.score = 20
show p.name, p.score
```

Expected output (ES: Resultado esperado)

```output
Alex 20
```

#### Default fields (ES: Campos predeterminados)
Trailing scalar fields may have constant defaults. You can omit them when calling the constructor. (ES: Los campos escalares finales pueden tener valores predeterminados constantes. Puedes omitirlos al llamar al constructor.)

```tripol
struct Player {name:string="Alex";score:int=0}
p = Player()
p.score = 100
show f"{p.name}: {p.score}"
```

Expected output (ES: Resultado esperado)

```output
Alex: 100
```

#### Reference semantics (ES: Semántica de referencia)
Assigning a structure to another variable shares the same instance. Fields can be scalar values or ints; nested named records and methods are not supported in this version. (ES: Asignar una estructura a otra variable comparte la misma instancia. Los campos pueden contener escalares o ints; esta versión no admite estructuras con nombre anidadas ni métodos.)

```tripol
struct Counter {value:int}
a = Counter(1)
b = a
b.value = 7
show a.value
```

Expected output (ES: Resultado esperado)

```output
7
```

---

## Lesson 12 — docs/learn-exceptions.html

LESSON 12 OF 14 (ES: LECCIÓN 12 DE 14)

### Error handling (ES: Manejo de errores)
Recover from selected failures with try, catch, finally and throw. (ES: Recupérate de fallos seleccionados con try, catch, finally y throw.)

#### Catch an arithmetic error (ES: Capturar un error aritmético)
On the native compiler, try runs protected code and catch receives the numeric error code if a recoverable failure occurs. Arithmetic errors use code 10; bounds errors use 11; failed assertions use 12. (ES: En el compilador nativo, try ejecuta código protegido y catch recibe el código numérico si ocurre un fallo recuperable. Los errores aritméticos usan 10; los de índices 11; las aserciones fallidas 12.)
Native TRIPOL · local execution (ES: TRIPOL nativo · ejecución local)

```tripol
a = 10
b = 0
try {
    show a / b
} catch code {
    show code
}
```

Expected output (ES: Resultado esperado)

```output
10
```

#### finally and throw (ES: finally y throw)
finally is optional and runs after success or recoverable unwinding. throw raises an application exception; use codes 100–255. Values outside that range normalize to 100. (ES: finally es opcional y se ejecuta tras el éxito o durante una recuperación. throw genera una excepción de aplicación; utiliza códigos de 100 a 255. Los valores fuera del rango se normalizan a 100.)
Native TRIPOL · local execution (ES: TRIPOL nativo · ejecución local)

```tripol
try {
    throw 101
} catch code {
    show code
} finally {
    show "Finished"
}
```

Expected output (ES: Resultado esperado)

```output
101
Finished
```

#### Prevent errors (ES: Prevenir errores)
Check values before dangerous operations. The errors library offers fallback helpers that avoid selected arithmetic and parsing failures without using exceptions. (ES: Comprueba los valores antes de operaciones peligrosas. La biblioteca errors ofrece funciones con valores alternativos que evitan algunos fallos aritméticos y de conversión sin utilizar excepciones.)

```tripol
import tripol.errors

show errors.div_or(10, 0, -1)
show errors.int_or("abc", 7)
```

Expected output (ES: Resultado esperado)

```output
-1
7
```

Important (ES: Importante)try/catch/finally/throw are native features not yet supported by web. Native I/O, allocation and OS faults are not generally recoverable. return inside protected blocks is rejected. (ES: try/catch/finally/throw son funciones nativas aún no disponibles en web. Los fallos nativos de E/S, asignación de memoria y sistema operativo no suelen ser recuperables. return dentro de bloques protegidos se rechaza.)

Technical error guide (ES: Guía técnica de errores) · Error library (ES: Biblioteca errors)

---

## Lesson 13 — docs/learn-memory.html

LESSON 13 OF 14 (ES: LECCIÓN 13 DE 14)

### Memory (ES: Memoria)
Understand temporary allocation and scratch regions. (ES: Comprende las asignaciones temporales y las regiones scratch.)

#### The arena (ES: La arena de memoria)
Native TRIPOL stores ordinary arena allocations until program exit unless it can reclaim a proven temporary scope. The native arena reserves 256 MiB of virtual space; this is not total RAM or a promise of free physical memory. (ES: TRIPOL nativo conserva las asignaciones normales de la arena hasta terminar el programa, salvo cuando puede recuperar un ámbito temporal comprobado. La arena nativa reserva 256 MiB virtuales; no es la RAM total ni una garantía de memoria física disponible.)

```tripol
import tripol.memory

show memory.capacity()
show memory.used()
show memory.available()
```

Important (ES: Importante)The browser adapter reports a smaller logical budget, not actual process memory. Values depend on the target and program. (ES: El adaptador web informa un presupuesto lógico menor, no la memoria real del proceso. Los valores dependen del destino y del programa.)

#### Temporary memory with scratch (ES: Memoria temporal con scratch)
scratch saves and restores the allocation frontier. Allocate temporary arrays or strings inside it; only permitted outer scalar values can be updated and survive the block. (ES: scratch guarda y restaura el límite de asignación. Reserva arreglos o textos temporales dentro del bloque; solo los escalares externos permitidos pueden modificarse y sobrevivir al bloque.)
Native TRIPOL · local execution (ES: TRIPOL nativo · ejecución local)

```tripol
total = 0
repeat 3 {
    scratch {
        values = ints(100)
        values[0] = 7
        total += values[0]
    }
}
show total
```

Expected output (ES: Resultado esperado)

```output
21
```

#### Lifetime rules (ES: Reglas de duración)
Scratch locals cannot escape. Outer strings are read-only and outer aggregates cannot be accessed inside the region. Control flow cannot leave the protected region. Scratch does not undo file writes or other external side effects, and retained memory is not securely erased. (ES: Las variables locales de scratch no pueden escapar. Los textos externos son de solo lectura y no se puede acceder a agregados externos dentro de la región. El control de flujo no puede salir de la región protegida. scratch no deshace escrituras de archivos ni otros efectos externos, y la memoria retenida no se borra de forma segura.)
Important (ES: Importante)scratch lifetime semantics require native TRIPOL; web does not implement full scratch parity. General garbage collection is not available. (ES: La semántica de duración de scratch requiere TRIPOL nativo; web no ofrece paridad completa. No hay recolector de basura general.)

Memory library (ES: Biblioteca memory)

---

## Lesson 14 — docs/learn-modules.html

LESSON 14 OF 14 (ES: LECCIÓN 14 DE 14)

### Modules (ES: Módulos)
Import standard libraries and create your own reusable modules. (ES: Importa bibliotecas estándar y crea tus propios módulos reutilizables.)

#### Import a standard library (ES: Importar una biblioteca estándar)
Place import statements before declarations and program instructions. Standard library imports use tripol.name; call functions with their module prefix. (ES: Coloca import antes de las declaraciones e instrucciones del programa. Las bibliotecas estándar se importan con tripol.nombre; llama las funciones usando el prefijo del módulo.)

```tripol
import tripol.math

show math.square(7)
```

Expected output (ES: Resultado esperado)

```output
49
```

Standard library catalog (ES: Catálogo de bibliotecas)

#### Create a local library (ES: Crear una biblioteca local)
Create two files in the same project directory. Local .tri modules can contain function definitions and imports, not top-level executable statements. Imported local functions share the top-level namespace and are called without a prefix. (ES: Crea dos archivos en el mismo directorio del proyecto. Los módulos .tri locales pueden contener funciones e importaciones, no instrucciones ejecutables de nivel superior. Las funciones locales importadas comparten el espacio de nombres y se llaman sin prefijo.)
helpers.tri
Native TRIPOL · local execution (ES: TRIPOL nativo · ejecución local)

```tripol
func double(n:int)->int {
    return n * 2
}
```

main.tri
Native TRIPOL · local execution (ES: TRIPOL nativo · ejecución local)

```tripol
import "helpers.tri"

show double(21)
```

Expected output (ES: Resultado esperado)

```output
42
```

Native TRIPOL · local execution (ES: TRIPOL nativo · ejecución local)

```cmd
tripol run main.tri
```

Important (ES: Importante)Paths are relative to the importing file and must stay inside the project. Local module examples need real project files; the browser compiler does not provide them yet. (ES: Las rutas son relativas al archivo que importa y deben permanecer dentro del proyecto. Los ejemplos de módulos locales necesitan archivos reales; el compilador web todavía no los proporciona.)

#### Package your code with pkg (ES: Empaquetar código con pkg)
pkg installs a local .tri library as a named package with a version and source hash in the lockfile. Use the helpers.tri file from the previous example and run these commands in the native project. (ES: pkg instala una biblioteca .tri local como paquete con nombre, versión y hash de código en el archivo de bloqueo. Utiliza helpers.tri del ejemplo anterior y ejecuta estos comandos en el proyecto nativo.)
Native TRIPOL · local execution (ES: TRIPOL nativo · ejecución local)

```cmd
tripc pkg add helpers helpers.tri --version 1.0.0
tripc pkg list
tripc pkg verify
```

main.tri
Native TRIPOL · local execution (ES: TRIPOL nativo · ejecución local)

```tripol
import vault.helpers

show helpers.double(21)
```

Expected output (ES: Resultado esperado)

```output
42
```

Important (ES: Importante)pkg is local and has no public remote package registry. Only use trusted code; keep the lockfile and local package cache for reproducible offline builds. (ES: pkg es local y no dispone de un registro público remoto. Utiliza únicamente código de confianza; conserva el archivo de bloqueo y la caché local para compilaciones reproducibles sin conexión.)

Build and package reference (ES: Referencia de compilación y paquetes)

---

End of TRIPOL v0.28.0 AI reference.
