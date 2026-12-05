# TRIPOL — AI Reference

**Official reference for AI assistants / Referencia oficial para asistentes de IA**

A programming language for building native applications, automation tools and modern software with clear syntax.

TRIPOL is a free and open-source, statically checked programming language under Apache 2.0. The current public release is **v0.33.0 (SYNTAX R4)**. The detailed signatures and examples below retain the v0.31 compatibility catalog; for the expanded native v0.32 libraries, use the [official v0.32 reference](https://github.com/tripollang/Tripol/blob/v0.33.0/docs/standard-library-v032.md). The v0.32.1 CLI section describes the published terminal customization options.

TRIPOL es un lenguaje gratuito y de código abierto con comprobación estática de tipos. La versión pública es v0.33.0 (SYNTAX R4). El catálogo detallado de firmas y ejemplos conserva la base de compatibilidad v0.31; consulta la referencia oficial v0.32 para las bibliotecas nativas ampliadas. La sección de CLI v0.32.1 documenta las opciones publicadas de personalización.

[Release and downloads](https://github.com/tripollang/Tripol/releases/tag/v0.33.0) · [Documentation](https://tripollang.github.io/Tripol/docs/) · [Library catalog](https://tripollang.github.io/Tripol/docs/libraries-v031.html) · [Playground](https://tripollang.github.io/Tripol/playground/?engine=independent)

## 1. Instructions for AI assistants / Instrucciones para asistentes de IA

- Generate readable TRIPOL code using only documented syntax, module names, functions, methods and overloads. Treat the signatures in this document as API declarations, not source code to paste into a program.
- Use `tripc` for compilation, checking and execution; use `tripol.web` for HTTP and HTTPS. Do not assume undocumented libraries or generic capabilities beyond SYNTAX R4, parallel execution, automatic garbage collection or platform capabilities that are not documented here.
- Prefer the simplest correct code. Use annotations when inference is ambiguous. Put imports at the beginning of a source file.
- Distinguish native execution, browser compilation, offline fixtures and connected integrations. Do not claim execution or production readiness without evidence.
- Use the bundled `tripol-net-run` launcher for native networking and Discord. Never put tokens or other credentials in source, logs or shared binaries.
- Run `tripc check` and applicable tests before claiming generated code works. Catalog examples can require input, local fixtures, devices or authorized external services.

- Escribe código legible, utiliza exclusivamente las firmas documentadas y anota tipos cuando sea necesario. No inventes APIs ni confundas las capacidades del navegador con las nativas. No afirmes que un programa fue probado si no lo ejecutaste. Protege las credenciales y usa servicios autorizados.

## 2. Release scope and tooling / Alcance y herramientas

| Item / Elemento | v0.31.0 |
| --- | --- |
| Standard libraries / Bibliotecas estándar | 56 |
| Public functions / Funciones públicas | 733 |
| Methods / Métodos | 307 |
| Signature variants / Variantes de firmas | 1,206 |
| API examples / Ejemplos de API compilados en CI | 1,040 |
| Playground examples / Ejemplos del Playground | 287 browser + 10 native-only |
| Native targets / Destinos nativos | Windows PE32+ and Linux ELF64, x86-64 |
| Browser target / Destino web | WebAssembly with TRIPOL host ABI |
| License / Licencia | Apache 2.0 |

The native compiler is self-hosted and written in TRIPOL. The browser compiler is also written in TRIPOL. Native binaries do not require a language virtual machine. Networking and some platform operations require the bundled native transport or documented system dependencies.

El compilador nativo se recompila a sí mismo; el compilador del navegador también está escrito en TRIPOL. Los ejecutables nativos no requieren una máquina virtual del lenguaje. Algunas operaciones requieren el transporte nativo y dependencias del sistema.

### Installation / Instalación

Download the official Windows Setup EXE, portable ZIP or Linux archive from the release link. Verify SHA-256 using the published checksums. Keep `stdlib/`, the compiler and its bundled launcher together; on Windows retain the distributed DLLs. Linux uses the documented runtime dependencies and TLS certificate store.

Descarga el instalador o paquete oficial y verifica SHA-256. Conserva juntos el compilador, `stdlib/` y el lanzador. Setup instala por usuario y no está firmado con Authenticode. El canal oficial firmado Ed25519 todavía no está activo: instala las versiones manualmente a partir de las descargas verificadas.

### CLI

```sh
tripc --version
tripc new Hello
cd Hello
tripc check main.tri
tripc run main.tri
tripc build main.tri
```

```sh
tripc build main.tri --target windows --profile balanced -o hello.exe
tripc build main.tri --target linux --profile balanced -o hello
tripc build main.tri --target wasm --profile compact -o hello.wasm
```

Use a new output path for each build. The native distribution searches for the standard library beside the executable or in the working directory; use `--stdlib DIR` or `TRIPOL_STDLIB` for a different location.

| Command / Comando | Purpose / Propósito |
| --- | --- |
| `tripc check main.tri` | Validate source without running it / Validar código |
| `tripc build main.tri` | Build a native executable / Compilar |
| `tripc run main.tri` | Compile and execute / Compilar y ejecutar |
| `tripc test main.tri` | Isolated test execution / Ejecutar pruebas |
| `tripc fmt main.tri` | Write formatted source to stdout / Formatear |
| `tripc ir main.tri` | Inspect bound program representation / Inspeccionar |
| `tripc compile-report main.tri --json` | Compilation diagnostics and metrics / Informe |
| `tripc bench main.tri --runs 5` | Wall-clock execution timing / Medir ejecución |
| `tripc libs` | List libraries / Listar bibliotecas |
| `tripc docs math` | Inspect library documentation / Consultar biblioteca |
| `tripc lsp` | Native JSON-RPC language server / Servidor de lenguaje |

### Terminal customization / Personalización de la terminal (v0.32.1)

The native CLI adds a gray animated spinner, real build-stage progress, success indicators and source diagnostics. These options are available in v0.32.1 and not in the older v0.32.0 package. Keep the bundled presentation module beside the compiler; if it is absent, the CLI uses static progress.

La CLI nativa incorpora un indicador animado gris, etapas reales de compilación, indicadores de éxito y diagnósticos de código. Las siguientes opciones están disponibles en v0.32.1, no en el paquete anterior v0.32.0.

| Option / Opción | Behavior / Comportamiento | Commands / Comandos |
| --- | --- | --- |
| Default / Predeterminado | Animations and colors in supported interactive terminals / Animaciones y colores en terminales interactivas compatibles | `build`, `check`, `test` |
| `--no-animation` | Static progress / Progreso estático | `build`, `check`, `test` |
| `--no-color` | No colors / Sin colores | `build`, `check`, `test` |
| `--quiet` | Minimal output; retains errors / Salida mínima; conserva errores | `build`, `check` |
| `--verbose` | Detailed progress, also for redirected output / Progreso detallado, también con salida redirigida | `build`, `check` |

```sh
tripc build main.tri --no-animation
tripc build main.tri --no-color
tripc build main.tri --quiet
tripc build main.tri --verbose
tripc check main.tri --no-color
tripc test --no-animation
```

`--quiet` and `--verbose` are mutually exclusive. CI and redirected streams disable animation by default; `NO_COLOR` disables color. Do not rely on animated terminal output for machine parsing; use `compile-report --json` for structured measurements. The `run`, `update` and package commands retain their ordinary presentation.

[CLI documentation / Documentación de la CLI](https://tripollang.github.io/Tripol/docs/build.html#terminal-customization)

### Native compilation profiles / Perfiles

| Profile / Perfil | Behavior / Comportamiento |
| --- | --- |
| `compact` | Emit reachable function bodies / Emitir cuerpos alcanzables |
| `balanced` | Checked constant folding and shorter immediates / Plegado de constantes comprobadas |
| `fast` | Selective scalar inlining and optimized immediates / Integración selectiva de funciones |
| `debug` | Retain all checked function bodies / Conservar cuerpos comprobados |

All four profiles preserve arithmetic and bounds checks. A faster execution profile does not necessarily compile faster. General-purpose debugger support is not implied by the profile name.

## 3. Language guide / Guía del lenguaje

### Source, variables and types / Fuentes, variables y tipos

Files use `.tri` and UTF-8 (optional initial BOM). Imports precede declarations and statements. Use `import tripol.math`, a quoted local source path, or `import vault.name` for a locked local package. Comments start with `//` or `#`; newline or semicolon separates statements; blocks use braces.

Bare assignment creates or updates a mutable binding. `let` can specify a type and `const` prevents rebinding, not mutation of shared aggregates. Types include checked signed 64-bit `int`, `bool`, binary64 `float`, immutable `string`, integer arrays, named records, homogeneous lists and typed optionals. Incompatible types require explicit conversion or a correct annotation. Identifiers are ASCII; string literals and comments may contain Unicode.

Los archivos usan UTF-8; las declaraciones y los bloques conservan la sintaxis de TRIPOL. Los tipos se comprueban estáticamente. No confundas `const` con inmutabilidad profunda ni asumas conversiones implícitas arbitrarias.

```tripol
show "¡Hola, TRIPOL!"
```

No main function or imports are required for a simple program. Use `show` for console output and `input()` for a line of text.

### Control flow and functions / Control de flujo y funciones

Use `if`, `else if`, `else`, `while`, `for`, `repeat`, `break`, `continue`. Boolean `and`, `or` and `not` short circuit. Functions can have explicit parameter and result types, inferred monomorphic signatures, defaults, final-expression returns, explicit returns and static overloads. Ambiguous inference and some recursive calls need annotations. Named arguments follow positional arguments and evaluate once in written order.

```tripol
func multiply(a:int,b:int)->int {
 return a*b
}
for i in range(10) {
 show multiply(i,5)
}
```

```tripol
func first(n:int)->int {
 return second(n)+1
}
func second(n:int)->int {
 if n==0 {return 0}
 return first(n-1)
}
x=2
if false and 1/0==0 {show 99} else if (x+1)>2 and not (x==0 or false) {show first(3)} else {show 88}
if true or 1/0==0 {show 42}
while x>0 and true {show x;x=x-1}
```

A named function reference can be passed as a callback; `&name` is supported. Inline `func(...) { ... }` callbacks can infer types from the expected signature. Use `->void` for an unused result where appropriate. Do not assume arbitrary polymorphism.

### Arrays, lists and dictionaries / Arreglos, listas y diccionarios

- `[10,20,30]` is an integer array literal. `ints(n)` creates a runtime-length integer array. Indexing is checked and begins at zero.
- `list([10,20,30])` creates a growable homogeneous list; use `list[T]` for typed lists, including nested lists and records. An empty typed list can be declared with `let points:list[Point]=list()` after defining `Point`.
- `add`, `get`, `size` and indexed access are list operations. Use the supported operations for the element type; do not assume all search or sort operations work on every type.
- A literal dictionary has a static set of literal keys and inferred field types. It is not a general dynamic map; use `tripol.dictionary` for the documented string-to-integer map.
- Lists and records are references. Assigning one to another binding can share the same object.

### Records, typed JSON and optional values / Estructuras, JSON tipado y opcionales

`struct` defines a record. Typed lists can contain records and nested lists. Named arguments select fields or parameters with defaults. An optional `T?` uses `null` and `some(value)`; `.has()`, `.unwrap()` and lazy `.or_else(value)` inspect it.

`json.decode(Type, raw)` validates a declared record schema, including nested records, lists, scalar values, defaults and optional fields. Invalid required values, missing required fields and malformed input raise errors. `json.encode(Type, value)` serializes declared fields. Cyclic data and unsupported values are not general-purpose JSON objects.

```tripol
import tripol.json

struct Row {
    title:string
    values:list[int]
}

struct Report {
    ready:bool
    rows:list[Row]
}

report=json.decode(Report, "{\"ready\":true,\"rows\":[{\"title\":\"Temperatura\",\"values\":[20,21]}]}")
rows=report.rows
for row in rows {
    show row.title,row.values.get(0),row.values.get(1)
}
```

```tripol
import tripol.json

struct Player {
    name:string
    health:int = 100
    speed:float = 1.5
    points:int? = null
}

player = json.decode(Player, "{\"name\":\"Alex\"}")
show player.name, player.health, player.speed
show player.points.or_else(0)

other = Player(speed: 2.75, name: "Lina", points: some(7))
show json.encode(Player, other)

bonus = 3
adjusted = func(points:int) { points + bonus }
bonus = 10
show adjusted(7)
```

A closure snapshots scalar values when created and retains references to captured records and lists. Mutating a shared object is visible through aliases; a captured binding cannot be rebound. Las capturas escalares se copian; los agregados capturados conservan su identidad.

### Strings and Unicode / Cadenas y Unicode

String literals use double quotes. `f"Hello {name}"` interpolates supported scalar expressions; double braces escape literal braces. `len(text)` measures bytes; `utf8.count(text)` counts Unicode scalar values, not grapheme clusters. Keep text handling consistent with the documented library API. The Windows console uses Unicode APIs; redirected text preserves UTF-8. Input and output still have documented runtime limits.

### Exceptions and temporary memory / Excepciones y memoria temporal

Use `assert condition, "message"` to check invariants. Recoverable native arithmetic, bounds and assertion failures can be handled with `try { ... } catch code { ... } finally { ... }`. Explicit `throw` is supported. Do not expect exceptions to recover from arbitrary OS faults.

`scratch { ... }` establishes a temporary allocation region. The native compiler preserves references published to longer-lived storage and reclaims the remaining temporary allocations on exit, including recoverable unwinding. Aliases remain valid. The retained arena prefix can include unused objects. It is not a general garbage collector or a sandbox for I/O. Do not start, await or join local tasks inside scratch or use control flow that jumps out of it.

## 4. Native asynchronous execution / Asincronía nativa

`async func` and `async { ... }` create `task[T]` handles. `await` drives the cooperative FIFO scheduler on the program thread; CPU-heavy tasks do not automatically execute on different cores. Awaiting a homogeneous list returns results in list order. Task failures propagate through the ordinary exception mechanism.

```tripol
struct Counter {
    value:int
}

async func process(counter:Counter, step:int) {
    counter.value=counter.value+step
    counter.value
}

counter=Counter(10)
first=process(counter,2)
second=async {
    value=await first
    value*2
}

show "Procesando..."
jobs=list([first,second])
results=await jobs
show results[0],results[1],counter.value
```

| API | Contract / Contrato |
| --- | --- |
| `task_step()` | Advance one queued task; false when empty |
| `task_limit(n)` | Set the local queued/running task limit (1–256) |
| `await job`, `job.await()` | Wait for result or propagate failure |
| `job.ready()` | Check completion, failure or cancellation |
| `job.cancel()` | Cancel a queued task |
| `job.request_cancel()` | Request cooperative cancellation |
| `task_checkpoint()` | Check cancellation in an active task |
| `job.timeout(ms)` | Set queued-task deadline |
| `jobs.join()` | Ordered results, cancel unfinished siblings on failure |

The scheduler can recycle exclusively awaited handles and capture buffers when safe; aliased results retain their identity. Network tasks use the native launcher. Do not promise parallel CPU execution or preemptive cancellation of arbitrary running code.

[Memory and tasks](https://github.com/tripollang/Tripol/blob/v0.31.0/docs/memory-async.md)

## 5. HTTP and HTTPS — tripol.web

Use `tripol.web` as the standard HTTP/HTTPS API. Use `tripol.network` for the documented low-level TCP/UDP operations. The native launcher performs networking, certificate and hostname verification, redirects and HTTP/2 negotiation when available. The browser can construct requests and inspect offline response fixtures but does not expose arbitrary OS networking.

```tripol
import tripol.web

response = web.get("https://example.com")
show response.status
show response.text
```


```powershell
tripc build main.tri --target windows -o web-demo.exe
tripol-net-run.exe .\\web-demo.exe
```

```sh
tripc build main.tri --target linux -o web-demo
tripol-net-run ./web-demo
```

Use `web.secure_request` and `web.secure_client` to require HTTPS. Reuse clients where appropriate; inspect `response.status`, `response.error`, `response.ok()` and close the client after use. Never log credentials.

```tripol
import tripol.web

client = web.secure_client()
client.base_url("https://example.com")
client.cookies()
client.timeout(5000)
request = client.request("GET", "/")
request.header("Accept", "text/html")
response = await request.send()
show response.ok()
show client.metrics().completed
client.close()
```
Exact signatures, overloads, response methods and examples appear in the complete library catalog below.

## 6. Discord applications / Aplicaciones de Discord

`tripol.discord` is an optional integration library. Use the bundled launcher on supported native platforms. Keep `DISCORD_TOKEN` in the process environment and never hard-code credentials. Use an authorized bot and server, required intents and least-privilege permissions. Connected-server validation remains pending; local Gateway/TLS testing is not a guarantee of live latency.

The final `ctx.reply(value)` in an inferred interaction callback returns the response payload; alternatively send it with `ctx.respond(payload)`. A discarded payload expression does not send a response. Use a single initial acknowledgement, then edit or follow up using the documented API. Button, selector, modal and slash callback registrations must match their IDs.

### Slash command and Components V2

```tripol
import tripol.discord

bot = discord.bot()

func info(ctx) {
    panel = discord.container("#FFFFFF")
    panel.text("# TRIPOL")
    panel.text("Mi lenguaje de programacion")
    panel.separator()
    panel.button("Aceptar", "accept", "primary")
    panel.link("GitHub", "https://github.com/tripollang/Tripol")
    ctx.reply(panel)
}

bot.slash("info", "Informacion del bot", info)

bot.on_button("accept", func(ctx) {
    ctx.reply("Gracias!", true)
})

bot.start()
```

```powershell
tripc build bot.tri --target windows -o bot.exe
tripol-net-run.exe .\\bot.exe
```

On Linux build for `--target linux` and run `tripol-net-run ./bot`. Set the token in the environment first, through a trusted local mechanism.

### Deferred HTTP and interactive callbacks / HTTP diferido y callbacks interactivos

The compiler supports automatic top-level HTTP continuations after acknowledgement. Use `await web.get(url)` or `await request.send()` and edit the deferred reply. Preserve the documented restrictions on scalar state across waits and use explicit continuations for unsupported control-flow patterns.

```tripol
import tripol.discord
import tripol.web

func dashboard(status:int)->discord.Components {
    panel=discord.components()
    panel.text("# Panel de TRIPOL")
    panel.text("Estado HTTP: "+text(status))
    panel.button("Actualizar","dash-refresh","primary")
    panel.button("Abrir formulario","dash-form","secondary")
    menu=discord.select("dash-provider")
    menu.placeholder("Selecciona una consulta")
    menu.option("Página de ejemplo","example")
    menu.option("httpbin","httpbin")
    panel.select(menu)
    return panel
}

bot=discord.bot()

bot.slash("panel","Abre el panel interactivo",func(ctx) {
    ctx.reply(dashboard(200),true)
})

bot.slash("estado","Comprueba una página",func(ctx) {
    ctx.respond(ctx.defer(true))
    response=await web.get("https://example.com")
    ctx.edit_reply("Estado: "+text(response.status))
})

bot.on_button("dash-refresh",func(ctx) {
    ctx.respond(ctx.ack())
    response=await web.get("https://example.com")
    ctx.edit_reply(dashboard(response.status))
})

bot.on_select("dash-provider",func(ctx) {
    choices=ctx.values()
    url="https://example.com"
    if choices.size()>0 and choices[0]=="httpbin" {url="https://httpbin.org/status/200"}
    request=web.request("GET",url)
    request.timeout(5000)
    ctx.respond(ctx.defer(true))
    response=await request.send()
    ctx.edit_reply("Consulta completada con estado "+text(response.status))
})

bot.on_button("dash-form",func(ctx) {
    form=discord.modal("dash-notes","Prueba de formulario")
    form.text("notes","Notas",2,true,1,250)
    ctx.open_modal(form)
})

bot.on_modal("dash-notes",func(ctx) {
    ctx.respond(ctx.defer(true))
    response=await web.get("https://example.com")
    ctx.edit_reply("Formulario recibido. Estado del servicio: "+text(response.status))
})

bot.start()
```

Register command permissions, cooldowns and restrictions before starting the bot. Use the documented `ctx.can()`, `ctx.bot_can()` and `ctx.can_moderate()` checks for privileged actions. The launcher enforces moderation hierarchy and supports persistent cooldowns. Respect rate limits, reconnect and Resume behavior; avoid retry storms.

[Discord API v0.31](https://tripollang.github.io/Tripol/docs/libraries/discord-v031.html) · [Native transport](https://github.com/tripollang/Tripol/blob/v0.31.0/docs/native-transport.md)

## 7. Vault, editor, FFI and WebAssembly / Herramientas

### Local packages / Paquetes locales

Vault verifies pinned package sources with SHA-256 and validates dependencies, duplicates and cycles before publishing a lockfile. Package operations are local/offline. Install dependencies first; use `import vault.name` to import a locked package.

```sh
tripc pkg add geometry_extra ./geometry_extra.tri --version 1.0.0
tripc pkg update geometry_extra ./geometry_extra_1_1.tri --version 1.1.0
tripc pkg list
tripc pkg verify
tripc pkg install --from ./offline
tripc pkg remove geometry_extra
```

[Vault guide](https://github.com/tripollang/Tripol/blob/v0.31.0/docs/vault.md)

### VS Code and language server / Editor y servidor de lenguaje

Install the VSIX from the release. In a trusted workspace, enable `tripol.nativeLanguageServer` and set `tripol.nativeCompilerPath` if needed. The native LSP supports diagnostics, module and declaration completion, hover signatures, definitions, symbols, parameter help and formatting. Advanced references, safe renaming and interruption of analysis in progress remain unavailable.

### Native FFI

`ffi_open(path)` loads a trusted library by absolute path; `ffi_symbol(handle, name)` resolves a symbol; `ffi_call(symbol, "result(parameters)", args...)` invokes supported fixed-arity C signatures; `ffi_close(handle)` releases it. Check zero handles and addresses before use. Synchronous C callbacks use `ffi_callback(&function, signature)` with named functions without captures. The supported ABI includes scalar values, bounded UTF-16 reads and documented flat C records. Foreign threads and arbitrary foreign types are not supported. Borrowed UTF-8 memory is read-only; respect foreign ownership and lifetimes.

[FFI signatures and examples](https://github.com/tripollang/Tripol/blob/v0.31.0/docs/ffi.md)

### Browser and WebAssembly / Navegador

Use the independent Playground for supported examples or compile with `tripc build main.tri --target wasm --profile compact -o main.wasm`. The module uses the TRIPOL host ABI rather than providing a standalone OS executable. Native asynchronous tasks, OS network services, native windows and FFI have platform restrictions. An offline example that constructs a request does not perform network I/O.

### Updates / Actualizaciones

The updater supports Ed25519 signature verification, SHA-256 file validation and transactional activation and rollback through `tripol-net-run --tripc` when a trusted signed feed is configured. The official production feed is not active. Never bypass TLS, signature or hash checks; install published packages manually until it is configured.

## 8. Standard library index / Índice de bibliotecas

The following counts are unique functions and methods, not overload counts. The reference includes every current entry, its documented signatures, bilingual description and catalog example. Example-specific native requirements, input and expected output are preserved.

| Library | Functions | Methods | Signature variants |
| --- | ---: | ---: | ---: |
| `tripol.arrays` | 50 | 0 | 52 |
| `tripol.atomic` | 4 | 0 | 4 |
| `tripol.audio` | 6 | 0 | 6 |
| `tripol.binary` | 8 | 0 | 8 |
| `tripol.bits` | 6 | 0 | 6 |
| `tripol.bitset` | 6 | 0 | 6 |
| `tripol.buffer` | 8 | 0 | 8 |
| `tripol.checksum` | 3 | 0 | 3 |
| `tripol.cli` | 5 | 0 | 5 |
| `tripol.collections` | 6 | 0 | 6 |
| `tripol.colors` | 8 | 0 | 8 |
| `tripol.compression` | 3 | 0 | 3 |
| `tripol.console` | 3 | 0 | 3 |
| `tripol.convert` | 60 | 0 | 97 |
| `tripol.crypto` | 3 | 0 | 3 |
| `tripol.csv` | 3 | 0 | 3 |
| `tripol.datetime` | 18 | 20 | 41 |
| `tripol.dictionary` | 8 | 0 | 8 |
| `tripol.discord` | 99 | 206 | 325 |
| `tripol.encoding` | 4 | 0 | 4 |
| `tripol.env` | 1 | 0 | 1 |
| `tripol.errors` | 7 | 0 | 7 |
| `tripol.events` | 14 | 0 | 14 |
| `tripol.files` | 5 | 0 | 5 |
| `tripol.geometry` | 6 | 0 | 6 |
| `tripol.heap` | 6 | 0 | 6 |
| `tripol.image` | 6 | 0 | 6 |
| `tripol.io` | 2 | 0 | 2 |
| `tripol.json` | 19 | 4 | 29 |
| `tripol.math` | 70 | 0 | 78 |
| `tripol.matrix` | 6 | 0 | 6 |
| `tripol.memory` | 4 | 0 | 4 |
| `tripol.network` | 6 | 5 | 11 |
| `tripol.path` | 6 | 0 | 6 |
| `tripol.process` | 3 | 0 | 3 |
| `tripol.profiler` | 2 | 0 | 2 |
| `tripol.queue` | 7 | 0 | 7 |
| `tripol.random` | 41 | 6 | 66 |
| `tripol.regex` | 2 | 0 | 2 |
| `tripol.search` | 4 | 0 | 4 |
| `tripol.sequences` | 4 | 0 | 4 |
| `tripol.simd` | 1 | 0 | 1 |
| `tripol.sort` | 4 | 0 | 4 |
| `tripol.stack` | 7 | 0 | 7 |
| `tripol.stats` | 61 | 11 | 136 |
| `tripol.stream` | 6 | 0 | 6 |
| `tripol.system` | 5 | 0 | 5 |
| `tripol.testing` | 4 | 0 | 4 |
| `tripol.text` | 50 | 0 | 50 |
| `tripol.thread` | 3 | 0 | 3 |
| `tripol.time` | 17 | 10 | 28 |
| `tripol.ui` | 7 | 0 | 7 |
| `tripol.utf8` | 5 | 0 | 5 |
| `tripol.validate` | 6 | 0 | 6 |
| `tripol.vector` | 7 | 0 | 7 |
| `tripol.web` | 18 | 45 | 69 |

## 9. Complete API reference / Referencia completa de API

### tripol.arrays — 50 functions, 0 methods

#### arrays.make

```tripol
func arrays.make(n:int, value:int) -> ints
```

EN · Create an array filled with a single value.

ES · Crea un arreglo lleno del mismo valor.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

show arrays.make(3, 7)
```

**Expected output / Salida esperada:**

```output
[7, 7, 7]
```

#### arrays.total

```tripol
func arrays.total(a:ints) -> int
```

EN · Sum every integer in an array.

ES · Suma todos los enteros de un arreglo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a = [1, 2, 3]
show arrays.total(a)
```

**Expected output / Salida esperada:**

```output
6
```

#### arrays.count

```tripol
func arrays.count(a:ints, value:int) -> int
```

EN · Count occurrences of a value.

ES · Cuenta las apariciones de un valor.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a = [2, 5, 2]
show arrays.count(a, 2)
```

**Expected output / Salida esperada:**

```output
2
```

#### arrays.contains

```tripol
func arrays.contains(a:ints, value:int) -> bool
```

EN · Check whether a value appears in an array.

ES · Comprueba si un valor aparece en un arreglo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a = [1, 2, 3]
show arrays.contains(a, 2)
```

**Expected output / Salida esperada:**

```output
true
```

#### arrays.reversed

```tripol
func arrays.reversed(a:ints) -> ints
```

EN · Return a new array in reverse order.

ES · Devuelve un arreglo nuevo en orden inverso.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a = [1, 2, 3]
show arrays.reversed(a)
```

**Expected output / Salida esperada:**

```output
[3, 2, 1]
```

#### arrays.copy

```tripol
func arrays.copy(a:ints) -> ints
```

EN · Create an independent copy of an array.

ES · Crea una copia independiente de un arreglo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a = [1, 2]
b = arrays.copy(a)
b[0] = 9
show a, b
```

**Expected output / Salida esperada:**

```output
[1, 2] [9, 2]
```

#### arrays.length

```tripol
func arrays.length(a:ints) -> int
```

EN · Count elements in an array.

ES · Cuenta los elementos de un arreglo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a = [10, 20, 30]
show arrays.length(a)
```

**Expected output / Salida esperada:**

```output
3
```

#### arrays.copy_into

```tripol
func arrays.copy_into(destination:ints, source:ints) -> bool
```

EN · Copy values into an existing dynamic array of equal length.

ES · Copia valores a un arreglo dinámico existente de igual longitud.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Returns false if lengths differ; the destination is unchanged.

ES · Devuelve false si las longitudes difieren; el destino no cambia.

```tripol
import tripol.arrays

source = [4, 7]
destination = ints(2)
show arrays.copy_into(destination, source)
show destination
```

**Expected output / Salida esperada:**

```output
true
[4, 7]
```

#### arrays.zeros

```tripol
func arrays.zeros(n:int) ->ints
```

EN · Zero-filled array

ES · Array de ceros

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

show arrays.zeros(3)
```

**Expected output / Salida esperada:**

```output
[0, 0, 0]
```

#### arrays.ones

```tripol
func arrays.ones(n:int) ->ints
```

EN · One-filled array

ES · Array de unos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

show arrays.ones(3)
```

**Expected output / Salida esperada:**

```output
[1, 1, 1]
```

#### arrays.range

```tripol
func arrays.range(start:int,end:int,step=1) ->ints
func arrays.range(end:int) ->ints
```

EN · Half-open integer sequence, positive or negative step

ES · Secuencia entera semiabierta, paso positivo o negativo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

show arrays.range(5),arrays.range(5,-1,-2)
```

**Expected output / Salida esperada:**

```output
[0, 1, 2, 3, 4] [5, 3, 1]
```

#### arrays.repeat

```tripol
func arrays.repeat(a:ints,times:int) ->ints
func arrays.repeat(value:int,times:int) ->ints
```

EN · Repeat an array or scalar

ES · Repite un array o un entero

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[1,2]
show arrays.repeat(a,2),arrays.repeat(7,3)
```

**Expected output / Salida esperada:**

```output
[1, 2, 1, 2] [7, 7, 7]
```

#### arrays.concat

```tripol
func arrays.concat(a:ints,b:ints) ->ints
```

EN · Join arrays in independent storage

ES · Une arrays en almacenamiento independiente

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[1,2]
b=[3,4]
show arrays.concat(a,b)
```

**Expected output / Salida esperada:**

```output
[1, 2, 3, 4]
```

#### arrays.slice

```tripol
func arrays.slice(a:ints,start:int,end:int) ->ints
```

EN · Copy a half-open slice

ES · Copia una sección semiabierta

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[1,2,3,4]
show arrays.slice(a,1,3)
```

**Expected output / Salida esperada:**

```output
[2, 3]
```

#### arrays.from_list

```tripol
func arrays.from_list(a:list) ->ints
```

EN · Copy integer list to array

ES · Copia una lista de enteros a array

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

show arrays.from_list(list([1,2,3]))
```

**Expected output / Salida esperada:**

```output
[1, 2, 3]
```

#### arrays.to_list

```tripol
func arrays.to_list(a:ints) ->list
```

EN · Copy array to growable integer list

ES · Copia un array a lista ampliable

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[1,2,3]
b=arrays.to_list(a)
b.add(4)
show b
```

**Expected output / Salida esperada:**

```output
[1, 2, 3, 4]
```

#### arrays.index_of

```tripol
func arrays.index_of(a:ints,value:int) ->int
```

EN · First matching index or -1

ES · Primer índice coincidente o -1

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[3,1,3]
show arrays.index_of(a,3)
```

**Expected output / Salida esperada:**

```output
0
```

#### arrays.last_index_of

```tripol
func arrays.last_index_of(a:ints,value:int) ->int
```

EN · Last matching index or -1

ES · Último índice coincidente o -1

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[3,1,3]
show arrays.last_index_of(a,3)
```

**Expected output / Salida esperada:**

```output
2
```

#### arrays.find_all

```tripol
func arrays.find_all(a:ints,value:int) ->ints
```

EN · All matching indices

ES · Todos los índices coincidentes

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[3,1,3]
show arrays.find_all(a,3)
```

**Expected output / Salida esperada:**

```output
[0, 2]
```

#### arrays.first

```tripol
func arrays.first(a:ints) ->int
```

EN · First element; rejects empty arrays

ES · Primer elemento; rechaza arrays vacíos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[3,1,2]
show arrays.first(a)
```

**Expected output / Salida esperada:**

```output
3
```

#### arrays.last

```tripol
func arrays.last(a:ints) ->int
```

EN · Last element; rejects empty arrays

ES · Último elemento; rechaza arrays vacíos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[3,1,2]
show arrays.last(a)
```

**Expected output / Salida esperada:**

```output
2
```

#### arrays.min

```tripol
func arrays.min(a:ints) ->int
```

EN · Minimum signed integer

ES · Menor entero con signo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[3,1,2]
show arrays.min(a)
```

**Expected output / Salida esperada:**

```output
1
```

#### arrays.max

```tripol
func arrays.max(a:ints) ->int
```

EN · Maximum signed integer

ES · Mayor entero con signo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[3,1,2]
show arrays.max(a)
```

**Expected output / Salida esperada:**

```output
3
```

#### arrays.binary_search

```tripol
func arrays.binary_search(a:ints,value:int) ->int
```

EN · First match in sorted ascending input, or -1

ES · Primera coincidencia en orden ascendente o -1

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[1,2,2,3]
show arrays.binary_search(a,2)
```

**Expected output / Salida esperada:**

```output
1
```

#### arrays.fill

```tripol
func arrays.fill(a:ints,value:int) ->int
```

EN · Fill dynamic array in place; return length

ES · Rellena array dinámico; devuelve longitud

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=arrays.zeros(3)
show arrays.fill(a,7),a
```

**Expected output / Salida esperada:**

```output
3 [7, 7, 7]
```

#### arrays.fill_range

```tripol
func arrays.fill_range(a:ints,start:int,end:int,value:int) ->int
```

EN · Fill half-open interval in place

ES · Rellena intervalo semiabierto en el mismo array

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=arrays.zeros(4)
show arrays.fill_range(a,1,3,7),a
```

**Expected output / Salida esperada:**

```output
2 [0, 7, 7, 0]
```

#### arrays.reverse_in_place

```tripol
func arrays.reverse_in_place(a:ints) ->int
```

EN · Reverse dynamic array in place

ES · Invierte el array dinámico sin copiar

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=arrays.range(1,4)
show arrays.reverse_in_place(a),a
```

**Expected output / Salida esperada:**

```output
3 [3, 2, 1]
```

#### arrays.swap

```tripol
func arrays.swap(a:ints,i:int,j:int) ->bool
```

EN · Swap two valid indices in place

ES · Intercambia dos índices válidos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=arrays.range(1,4)
show arrays.swap(a,0,2),a
```

**Expected output / Salida esperada:**

```output
true [3, 2, 1]
```

#### arrays.replace

```tripol
func arrays.replace(a:ints,old:int,value:int) ->bool
```

EN · Replace first occurrence in place

ES · Reemplaza primera coincidencia

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=arrays.make(3,1)
show arrays.replace(a,1,9),a
```

**Expected output / Salida esperada:**

```output
true [9, 1, 1]
```

#### arrays.replace_all

```tripol
func arrays.replace_all(a:ints,old:int,value:int) ->int
```

EN · Replace all occurrences, returning count

ES · Reemplaza todas las coincidencias y devuelve cantidad

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=arrays.make(3,1)
show arrays.replace_all(a,1,9),a
```

**Expected output / Salida esperada:**

```output
3 [9, 9, 9]
```

#### arrays.rotate

```tripol
func arrays.rotate(a:ints,steps:int) ->ints
```

EN · Right-rotated copy, negative steps rotate left

ES · Copia rotada a la derecha; paso negativo a la izquierda

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[1,2,3]
show arrays.rotate(a,1)
```

**Expected output / Salida esperada:**

```output
[3, 1, 2]
```

#### arrays.sort

```tripol
func arrays.sort(a:ints) ->int
```

EN · Sort dynamic array in place, return length

ES · Ordena array dinámico en el mismo almacenamiento

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=arrays.range(3,0,-1)
show arrays.sort(a),a
```

**Expected output / Salida esperada:**

```output
3 [1, 2, 3]
```

#### arrays.sorted

```tripol
func arrays.sorted(a:ints) ->ints
```

EN · Return independent ascending copy

ES · Devuelve copia ascendente independiente

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[3,1,2]
show arrays.sorted(a),a
```

**Expected output / Salida esperada:**

```output
[1, 2, 3] [3, 1, 2]
```

#### arrays.is_sorted

```tripol
func arrays.is_sorted(a:ints) ->bool
```

EN · Check ascending order

ES · Comprueba orden ascendente

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[1,2,2]
show arrays.is_sorted(a)
```

**Expected output / Salida esperada:**

```output
true
```

#### arrays.unique

```tripol
func arrays.unique(a:ints) ->ints
```

EN · Keep first occurrence of each value

ES · Conserva primera aparición de cada valor

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[3,1,3,2,1]
show arrays.unique(a)
```

**Expected output / Salida esperada:**

```output
[3, 1, 2]
```

#### arrays.equal

```tripol
func arrays.equal(a:ints,b:ints) ->bool
```

EN · Exact integer-array equality

ES · Igualdad exacta de arrays enteros

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[1,2]
b=[1,2]
show arrays.equal(a,b)
```

**Expected output / Salida esperada:**

```output
true
```

#### arrays.add

```tripol
func arrays.add(a:ints,b:ints) ->ints
```

EN · Checked elementwise addition

ES · Suma verificada elemento a elemento

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[1,2]
b=[3,4]
show arrays.add(a,b)
```

**Expected output / Salida esperada:**

```output
[4, 6]
```

#### arrays.subtract

```tripol
func arrays.subtract(a:ints,b:ints) ->ints
```

EN · Checked elementwise subtraction

ES · Resta verificada elemento a elemento

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[1,2]
b=[3,4]
show arrays.subtract(a,b)
```

**Expected output / Salida esperada:**

```output
[-2, -2]
```

#### arrays.multiply

```tripol
func arrays.multiply(a:ints,b:ints) ->ints
```

EN · Checked elementwise multiplication

ES · Multiplicación verificada elemento a elemento

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[1,2]
b=[3,4]
show arrays.multiply(a,b)
```

**Expected output / Salida esperada:**

```output
[3, 8]
```

#### arrays.dot

```tripol
func arrays.dot(a:ints,b:ints) ->int
```

EN · Checked dot product

ES · Producto escalar verificado

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[1,2]
b=[3,4]
show arrays.dot(a,b)
```

**Expected output / Salida esperada:**

```output
11
```

#### arrays.map

```tripol
func arrays.map(a:ints,transform:func(int)->int) ->ints
```

EN · Apply integer callback to each element

ES · Transforma cada elemento con callback entero

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[1,2,3]
show arrays.map(a,func(n) {return n*2})
```

**Expected output / Salida esperada:**

```output
[2, 4, 6]
```

#### arrays.filter

```tripol
func arrays.filter(a:ints,predicate:func(int)->bool) ->ints
```

EN · Keep elements matching callback

ES · Conserva elementos que cumplen callback

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[1,2,3,4]
show arrays.filter(a,func(n) {return n>=3})
```

**Expected output / Salida esperada:**

```output
[3, 4]
```

#### arrays.reduce

```tripol
func arrays.reduce(a:ints,initial:int,combine:func(int,int)->int) ->int
```

EN · Left fold with explicit initial value

ES · Reducción de izquierda a derecha con valor inicial

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[1,2,3]
show arrays.reduce(a,0,func(x,y) {return x+y})
```

**Expected output / Salida esperada:**

```output
6
```

#### arrays.any

```tripol
func arrays.any(a:ints,predicate:func(int)->bool) ->bool
```

EN · True if any callback result is true

ES · Verdadero si alguna coincidencia cumple

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[1,2,3]
show arrays.any(a,func(n) {return n==2})
```

**Expected output / Salida esperada:**

```output
true
```

#### arrays.all

```tripol
func arrays.all(a:ints,predicate:func(int)->bool) ->bool
```

EN · True if every callback result is true

ES · Verdadero si todas las coincidencias cumplen

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[1,2,3]
show arrays.all(a,func(n) {return n>0})
```

**Expected output / Salida esperada:**

```output
true
```

#### arrays.take

```tripol
func arrays.take(a:ints,count:int) ->ints
```

EN · Copy first count elements

ES · Copia primeros elementos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[1,2,3]
show arrays.take(a,2)
```

**Expected output / Salida esperada:**

```output
[1, 2]
```

#### arrays.drop

```tripol
func arrays.drop(a:ints,count:int) ->ints
```

EN · Copy remaining elements after count

ES · Copia elementos restantes tras descartar

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[1,2,3]
show arrays.drop(a,1)
```

**Expected output / Salida esperada:**

```output
[2, 3]
```

#### arrays.prefix_sum

```tripol
func arrays.prefix_sum(a:ints) ->ints
```

EN · Checked inclusive prefix sums

ES · Sumas acumuladas inclusivas verificadas

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[1,2,3]
show arrays.prefix_sum(a)
```

**Expected output / Salida esperada:**

```output
[1, 3, 6]
```

#### arrays.cumulative_product

```tripol
func arrays.cumulative_product(a:ints) ->ints
```

EN · Checked inclusive cumulative products

ES · Productos acumulados inclusivos verificados

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

a=[2,3,4]
show arrays.cumulative_product(a)
```

**Expected output / Salida esperada:**

```output
[2, 6, 24]
```

#### arrays.is_empty

```tripol
func arrays.is_empty(a:ints) ->bool
```

EN · Check whether array length is zero

ES · Comprueba si la longitud es cero

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.arrays

show arrays.is_empty(arrays.zeros(0))
```

**Expected output / Salida esperada:**

```output
true
```

### tripol.atomic — 4 functions, 0 methods

#### atomic.load

```tripol
func atomic.load(data:ints,index:int) ->int
```

EN · Read the signed integer at an aligned array index.

ES · Lee el entero con signo en un índice alineado del arreglo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.atomic

a=ints(1)
a[0]=7
show atomic.load(a,0)
```

**Expected output / Salida esperada:**

```output
7
```

#### atomic.exchange

```tripol
func atomic.exchange(data:ints,index:int,value:int) ->int
```

EN · Replace the indexed value and return its previous value.

ES · Reemplaza el valor del índice y devuelve el anterior.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.atomic

a=ints(1)
a[0]=7
show atomic.exchange(a,0,9),a[0]
```

**Expected output / Salida esperada:**

```output
7 9
```

#### atomic.compare_exchange

```tripol
func atomic.compare_exchange(data:ints,index:int,expected:int,value:int) ->bool
```

EN · Replace the value only if it equals the expected value.

ES · Reemplaza el valor solo si coincide con el esperado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.atomic

a=ints(1)
show atomic.compare_exchange(a,0,0,9),a[0]
```

**Expected output / Salida esperada:**

```output
true 9
```

#### atomic.add

```tripol
func atomic.add(data:ints,index:int,delta:int) ->int
```

EN · Add a signed delta with overflow checking and return the new value.

ES · Suma un incremento con comprobación de desbordamiento y devuelve el valor nuevo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.atomic

a=ints(1)
show atomic.add(a,0,4)
```

**Expected output / Salida esperada:**

```output
4
```

### tripol.audio — 6 functions, 0 methods

#### audio.wav_mono

```tripol
func audio.wav_mono(samples:ints,rate=22050) ->ints
```

EN · Encode signed 16-bit mono samples as a PCM WAV byte array at the specified sample rate.

ES · Codifica muestras mono de 16 bits con signo en un arreglo PCM WAV a la frecuencia indicada.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.audio

a=ints(1)
show len(audio.wav_mono(a))
```

**Expected output / Salida esperada:**

```output
46
```

#### audio.square_wave

```tripol
func audio.square_wave(hz:int,milliseconds:int,rate=22050,amplitude=5000) ->ints
```

EN · Generate samples for a square wave using frequency, duration, sample rate and amplitude.

ES · Genera muestras de onda cuadrada con frecuencia, duración, frecuencia de muestreo y amplitud.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.audio

show len(audio.square_wave(440,10,8000))
```

**Expected output / Salida esperada:**

```output
80
```

#### audio.save_wav

```tripol
func audio.save_wav(path:string,samples:ints,rate=22050) ->int
```

EN · Write PCM samples to the given WAV path and return the byte count.

ES · Escribe muestras PCM en la ruta WAV y devuelve el número de bytes.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.audio

a=ints(1)
show audio.save_wav("tone.wav",a)
```

**Expected output / Salida esperada:**

```output
46
```

#### audio.playback_supported

```tripol
func audio.playback_supported() ->bool
```

EN · Check whether the current target provides native WAV playback.

ES · Comprueba si el destino actual ofrece reproducción WAV nativa.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.audio

show audio.playback_supported()
```

**Expected output / Salida esperada:**

```output
false
```

#### audio.play_file

```tripol
func audio.play_file(path:string) ->bool
```

EN · Play a WAV file from its path on a supported Windows host.

ES · Reproduce un archivo WAV por su ruta en Windows compatible.

**Example environment / Entorno:** Windows native / Nativo Windows.

EN · Requires native Windows.

ES · Requiere Windows nativo.

```tripol
import tripol.audio

a=ints(1)
audio.save_wav("tone.wav",a)
show audio.play_file("tone.wav")
```

#### audio.beep

```tripol
func audio.beep(hz:int,milliseconds:int) ->bool
```

EN · Play a brief system tone with the specified frequency and duration.

ES · Reproduce un tono breve con la frecuencia y duración indicadas.

**Example environment / Entorno:** Windows native / Nativo Windows.

EN · Requires native Windows.

ES · Requiere Windows nativo.

```tripol
import tripol.audio

show audio.beep(440,100)
```

### tripol.binary — 8 functions, 0 methods

#### binary.is_byte

```tripol
func binary.is_byte(value:int) ->bool
```

EN · Check if an integer fits in one byte.

ES · Comprueba si un entero cabe en un byte.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.binary

show binary.is_byte(255)
show binary.is_byte(256)
```

**Expected output / Salida esperada:**

```output
true
false
```

#### binary.valid

```tripol
func binary.valid(data:ints) ->bool
```

EN · Check whether all elements are bytes from 0 to 255.

ES · Comprueba si todos los elementos son bytes de 0 a 255.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.binary

a = [0, 128, 255]
show binary.valid(a)
```

**Expected output / Salida esperada:**

```output
true
```

#### binary.read_u16_le

```tripol
func binary.read_u16_le(data:ints,offset:int) ->int
```

EN · Read a 16-bit unsigned number in little-endian order.

ES · Lee un entero sin signo de 16 bits en orden little-endian.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.binary

a = [1, 2]
show binary.read_u16_le(a, 0)
```

**Expected output / Salida esperada:**

```output
513
```

#### binary.read_u32_le

```tripol
func binary.read_u32_le(data:ints,offset:int) ->int
```

EN · Read four bytes as a little-endian unsigned integer.

ES · Lee cuatro bytes como entero sin signo en orden little-endian.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.binary

a = [1, 2, 0, 0]
show binary.read_u32_le(a, 0)
```

**Expected output / Salida esperada:**

```output
513
```

#### binary.u16_le

```tripol
func binary.u16_le(value:int) ->ints
```

EN · Encode an unsigned 16-bit value with the least significant byte first.

ES · Codifica un entero sin signo de 16 bits con el byte menos significativo primero.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.binary

show binary.u16_le(513)
```

**Expected output / Salida esperada:**

```output
[1, 2]
```

#### binary.u32_le

```tripol
func binary.u32_le(value:int) ->ints
```

EN · Encode an unsigned 32-bit value into four little-endian bytes.

ES · Codifica un entero sin signo de 32 bits en cuatro bytes little-endian.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.binary

show binary.u32_le(65536)
```

**Expected output / Salida esperada:**

```output
[0, 0, 1, 0]
```

#### binary.read_u16_be

```tripol
func binary.read_u16_be(data:ints,offset:int) ->int
```

EN · Read two bytes with the most significant byte first.

ES · Lee dos bytes con el byte más significativo primero.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.binary

a = [2, 1]
show binary.read_u16_be(a, 0)
```

**Expected output / Salida esperada:**

```output
513
```

#### binary.u16_be

```tripol
func binary.u16_be(value:int) ->ints
```

EN · Encode an unsigned 16-bit value in big-endian order.

ES · Codifica un entero sin signo de 16 bits en orden big-endian.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.binary

show binary.u16_be(513)
```

**Expected output / Salida esperada:**

```output
[2, 1]
```

### tripol.bits — 6 functions, 0 methods

#### bits.mask

```tripol
func bits.mask(index:int) ->int
```

EN · Create a number with only one bit set.

ES · Crea un número con un único bit activado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.bits

show bits.mask(3)
```

**Expected output / Salida esperada:**

```output
8
```

#### bits.test

```tripol
func bits.test(n:int,index:int) ->bool
```

EN · Check whether a bit is set.

ES · Comprueba si un bit está activado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.bits

show bits.test(8, 3)
```

**Expected output / Salida esperada:**

```output
true
```

#### bits.set

```tripol
func bits.set(n:int,index:int) ->int
```

EN · Turn on a bit without changing other bits.

ES · Activa un bit sin modificar los demás.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.bits

show bits.set(1, 2)
```

**Expected output / Salida esperada:**

```output
5
```

#### bits.clear

```tripol
func bits.clear(n:int,index:int) ->int
```

EN · Turn off a bit.

ES · Desactiva un bit.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.bits

show bits.clear(7, 1)
```

**Expected output / Salida esperada:**

```output
5
```

#### bits.toggle

```tripol
func bits.toggle(n:int,index:int) ->int
```

EN · Reverse the state of a bit.

ES · Invierte el estado de un bit.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.bits

show bits.toggle(5, 2)
```

**Expected output / Salida esperada:**

```output
1
```

#### bits.count

```tripol
func bits.count(n:int) ->int
```

EN · Count the number of set bits.

ES · Cuenta los bits activados.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.bits

show bits.count(7)
```

**Expected output / Salida esperada:**

```output
3
```

### tripol.bitset — 6 functions, 0 methods

#### bitset.create

```tripol
func bitset.create(count:int) ->ints
```

EN · Create an empty compact set with a fixed number of bit positions.

ES · Crea un conjunto compacto vacío con una cantidad fija de posiciones.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.bitset

b = bitset.create(100)
show bitset.count(b)
```

**Expected output / Salida esperada:**

```output
0
```

#### bitset.capacity

```tripol
func bitset.capacity(a:ints) ->int
```

EN · Return the number of addressable bit positions.

ES · Devuelve la cantidad de posiciones de bits disponibles.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.bitset

b = bitset.create(100)
show bitset.capacity(b)
```

**Expected output / Salida esperada:**

```output
100
```

#### bitset.contains

```tripol
func bitset.contains(a:ints,index:int) ->bool
```

EN · Check whether an indexed bit is set.

ES · Comprueba si está activado un bit por su índice.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.bitset

b = bitset.create(100)
bitset.add(b, 65)
show bitset.contains(b, 65)
```

**Expected output / Salida esperada:**

```output
true
```

#### bitset.add

```tripol
func bitset.add(a:ints,index:int) ->bool
```

EN · Set a bit and return true only if it was previously unset.

ES · Activa un bit y devuelve true solo si antes estaba desactivado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.bitset

b = bitset.create(100)
show bitset.add(b, 65)
show bitset.add(b, 65)
```

**Expected output / Salida esperada:**

```output
true
false
```

#### bitset.remove

```tripol
func bitset.remove(a:ints,index:int) ->bool
```

EN · Clear a bit and return whether it was previously set.

ES · Desactiva un bit y devuelve si antes estaba activado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.bitset

b = bitset.create(100)
bitset.add(b, 65)
show bitset.remove(b, 65)
```

**Expected output / Salida esperada:**

```output
true
```

#### bitset.count

```tripol
func bitset.count(a:ints) ->int
```

EN · Count the active bits in the set.

ES · Cuenta los bits activados en el conjunto.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.bitset

b = bitset.create(100)
bitset.add(b, 1)
bitset.add(b, 65)
show bitset.count(b)
```

**Expected output / Salida esperada:**

```output
2
```

### tripol.buffer — 8 functions, 0 methods

#### buffer.create

```tripol
func buffer.create(initial=4) ->ints
```

EN · Create an empty growable integer buffer with an initial capacity.

ES · Crea un búfer dinámico de enteros vacío con capacidad inicial.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.buffer

b = buffer.create(2)
show buffer.size(b)
```

**Expected output / Salida esperada:**

```output
0
```

#### buffer.capacity

```tripol
func buffer.capacity(b:ints) ->int
```

EN · Return the number of storage positions currently allocated.

ES · Devuelve cuántas posiciones de almacenamiento están reservadas.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.buffer

b = buffer.create(4)
show buffer.capacity(b)
```

**Expected output / Salida esperada:**

```output
4
```

#### buffer.size

```tripol
func buffer.size(b:ints) ->int
```

EN · Return the number of stored values.

ES · Devuelve cuántos valores contiene el búfer.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.buffer

b = buffer.create()
b = buffer.push(b, 10)
show buffer.size(b)
```

**Expected output / Salida esperada:**

```output
1
```

#### buffer.push

```tripol
func buffer.push(b:ints,value:int) ->ints
```

EN · Append an integer and grow storage when necessary.

ES · Añade un entero y amplía el almacenamiento si hace falta.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Always reassign the returned buffer.

ES · Reasigna siempre el búfer devuelto.

```tripol
import tripol.buffer

b = buffer.create(1)
b = buffer.push(b, 10)
b = buffer.push(b, 20)
show buffer.values(b)
```

**Expected output / Salida esperada:**

```output
[10, 20]
```

#### buffer.get

```tripol
func buffer.get(b:ints,index:int) ->int
```

EN · Read an element at a zero-based index.

ES · Lee un elemento por su índice, empezando en cero.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.buffer

b = buffer.create()
b = buffer.push(b, 42)
show buffer.get(b, 0)
```

**Expected output / Salida esperada:**

```output
42
```

#### buffer.set

```tripol
func buffer.set(b:ints,index:int,value:int) ->int
```

EN · Replace an existing element and return the new value.

ES · Reemplaza un elemento existente y devuelve el nuevo valor.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.buffer

b = buffer.create()
b = buffer.push(b, 1)
show buffer.set(b, 0, 9)
```

**Expected output / Salida esperada:**

```output
9
```

#### buffer.pop

```tripol
func buffer.pop(b:ints) ->int
```

EN · Remove and return the last stored integer.

ES · Elimina y devuelve el último entero guardado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · The buffer must not be empty.

ES · El búfer no debe estar vacío.

```tripol
import tripol.buffer

b = buffer.create()
b = buffer.push(b, 7)
show buffer.pop(b)
```

**Expected output / Salida esperada:**

```output
7
```

#### buffer.values

```tripol
func buffer.values(b:ints) ->ints
```

EN · Copy the logical contents into a new array.

ES · Copia el contenido lógico a un arreglo nuevo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.buffer

b = buffer.create()
b = buffer.push(b, 5)
show buffer.values(b)
```

**Expected output / Salida esperada:**

```output
[5]
```

### tripol.checksum — 3 functions, 0 methods

#### checksum.adler32

```tripol
func checksum.adler32(s:string) ->int
```

EN · Calculate the Adler-32 checksum of the UTF-8 bytes.

ES · Calcula la suma de comprobación Adler-32 de los bytes UTF-8.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.checksum

show checksum.adler32("abc")
```

**Expected output / Salida esperada:**

```output
38600999
```

#### checksum.sum8

```tripol
func checksum.sum8(s:string) ->int
```

EN · Sum bytes modulo 256.

ES · Suma los bytes módulo 256.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.checksum

show checksum.sum8("abc")
```

**Expected output / Salida esperada:**

```output
38
```

#### checksum.sum16

```tripol
func checksum.sum16(s:string) ->int
```

EN · Sum bytes modulo 65536.

ES · Suma los bytes módulo 65536.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.checksum

show checksum.sum16("abc")
```

**Expected output / Salida esperada:**

```output
294
```

### tripol.cli — 5 functions, 0 methods

#### cli.option_name

```tripol
func cli.option_name(name:string) ->bool
```

EN · Validate an option name without the leading two dashes.

ES · Valida un nombre de opción sin los dos guiones iniciales.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.cli

show cli.option_name("retries")
```

**Expected output / Salida esperada:**

```output
true
```

#### cli.find_option

```tripol
func cli.find_option(line:string,name:string) ->int
```

EN · Find the byte offset of the last named option in the input text, or return -1.

ES · Busca la posición en bytes de la última opción indicada o devuelve -1.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.cli

show cli.find_option("build --fast","fast")
```

**Expected output / Salida esperada:**

```output
6
```

#### cli.has

```tripol
func cli.has(line:string,name:string) ->bool
```

EN · Check for a named option in whitespace-delimited input text.

ES · Comprueba si aparece la opción indicada en texto separado por espacios.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.cli

show cli.has("--fast --count=3","fast")
```

**Expected output / Salida esperada:**

```output
true
```

#### cli.value

```tripol
func cli.value(line:string,name:string,fallback="") ->string
```

EN · Read the last value assigned to the named option, using a fallback when absent.

ES · Lee el último valor de la opción indicada o usa el valor por defecto si falta.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.cli

show cli.value("--mode=fast","mode","slow")
```

**Expected output / Salida esperada:**

```output
fast
```

#### cli.integer

```tripol
func cli.integer(line:string,name:string,fallback=0) ->int
```

EN · Read an integer option or use the given fallback value.

ES · Lee una opción entera o usa el valor por defecto indicado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.cli

show cli.integer("--count=3","count",1)
```

**Expected output / Salida esperada:**

```output
3
```

### tripol.collections — 6 functions, 0 methods

#### collections.append

```tripol
func collections.append(a:ints,value:int) ->ints
```

EN · Return a new array with an extra element at the end.

ES · Devuelve un arreglo nuevo con un elemento adicional al final.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · The original array is not modified.

ES · El arreglo original no cambia.

```tripol
import tripol.collections

a = [1, 2]
show collections.append(a, 3)
```

**Expected output / Salida esperada:**

```output
[1, 2, 3]
```

#### collections.concat

```tripol
func collections.concat(a:ints,b:ints) ->ints
```

EN · Join two arrays into a new one.

ES · Une dos arreglos en uno nuevo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.collections

a = [1, 2]
b = [3, 4]
show collections.concat(a, b)
```

**Expected output / Salida esperada:**

```output
[1, 2, 3, 4]
```

#### collections.part

```tripol
func collections.part(a:ints,start:int,end:int) ->ints
```

EN · Copy a range, including start but excluding end.

ES · Copia un intervalo, incluyendo start pero excluyendo end.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.collections

a = [10, 20, 30, 40]
show collections.part(a, 1, 3)
```

**Expected output / Salida esperada:**

```output
[20, 30]
```

#### collections.remove_at

```tripol
func collections.remove_at(a:ints,index:int) ->ints
```

EN · Copy an array without an indexed element.

ES · Copia un arreglo sin el elemento indicado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.collections

a = [10, 20, 30]
show collections.remove_at(a, 1)
```

**Expected output / Salida esperada:**

```output
[10, 30]
```

#### collections.insert

```tripol
func collections.insert(a:ints,index:int,value:int) ->ints
```

EN · Make a new array with a value inserted at an index.

ES · Crea un arreglo nuevo insertando un valor en un índice.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.collections

a = [10, 30]
show collections.insert(a, 1, 20)
```

**Expected output / Salida esperada:**

```output
[10, 20, 30]
```

#### collections.equal

```tripol
func collections.equal(a:ints,b:ints) ->bool
```

EN · Check whether two arrays contain the same ordered values.

ES · Comprueba si dos arreglos contienen los mismos valores en el mismo orden.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.collections

a = [1, 2]
b = [1, 2]
show collections.equal(a, b)
```

**Expected output / Salida esperada:**

```output
true
```

### tripol.colors — 8 functions, 0 methods

#### colors.rgb

```tripol
func colors.rgb(r:int,g:int,b:int) ->int
```

EN · Pack red, green and blue channels into one RGB24 integer.

ES · Empaqueta los canales rojo, verde y azul en un entero RGB24.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.colors

show colors.rgb(255, 0, 0)
```

**Expected output / Salida esperada:**

```output
16711680
```

#### colors.valid

```tripol
func colors.valid(c:int) ->bool
```

EN · Check whether a number is a valid RGB24 color.

ES · Comprueba si un número representa un color RGB24 válido.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.colors

show colors.valid(16777215)
```

**Expected output / Salida esperada:**

```output
true
```

#### colors.red

```tripol
func colors.red(c:int) ->int
```

EN · Extract the red channel.

ES · Extrae el canal rojo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.colors

show colors.red(colors.rgb(10, 20, 30))
```

**Expected output / Salida esperada:**

```output
10
```

#### colors.green

```tripol
func colors.green(c:int) ->int
```

EN · Extract the green channel.

ES · Extrae el canal verde.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.colors

show colors.green(colors.rgb(10, 20, 30))
```

**Expected output / Salida esperada:**

```output
20
```

#### colors.blue

```tripol
func colors.blue(c:int) ->int
```

EN · Extract the blue channel.

ES · Extrae el canal azul.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.colors

show colors.blue(colors.rgb(10, 20, 30))
```

**Expected output / Salida esperada:**

```output
30
```

#### colors.invert

```tripol
func colors.invert(c:int) ->int
```

EN · Invert all three RGB channels.

ES · Invierte los tres canales RGB.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.colors

show colors.invert(0)
```

**Expected output / Salida esperada:**

```output
16777215
```

#### colors.gray

```tripol
func colors.gray(v:int) ->int
```

EN · Create a gray color with equal RGB channels.

ES · Crea un color gris con los tres canales iguales.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.colors

show colors.gray(1)
```

**Expected output / Salida esperada:**

```output
65793
```

#### colors.mix

```tripol
func colors.mix(a:int,b:int,percent:int) ->int
```

EN · Blend two colors using an integer percentage from 0 to 100.

ES · Mezcla dos colores usando un porcentaje entero de 0 a 100.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.colors

show colors.mix(0, 255, 50)
```

**Expected output / Salida esperada:**

```output
127
```

### tripol.compression — 3 functions, 0 methods

#### compression.rle_encode

```tripol
func compression.rle_encode(a:ints) ->ints
```

EN · Replace runs of equal integers with value/count pairs.

ES · Reemplaza secuencias de enteros iguales por parejas valor/cantidad.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.compression

a = [7, 7, 7, 2]
show compression.rle_encode(a)
```

**Expected output / Salida esperada:**

```output
[7, 3, 2, 1]
```

#### compression.rle_valid

```tripol
func compression.rle_valid(a:ints) ->bool
```

EN · Check whether RLE pairs can be safely decoded.

ES · Comprueba si las parejas RLE se pueden decodificar correctamente.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.compression

a = [7, 3, 2, 1]
show compression.rle_valid(a)
```

**Expected output / Salida esperada:**

```output
true
```

#### compression.rle_decode

```tripol
func compression.rle_decode(a:ints) ->ints
```

EN · Expand RLE value/count pairs into the original array.

ES · Expande las parejas RLE valor/cantidad al arreglo original.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Decoded length is limited to 65535 integers.

ES · La longitud decodificada se limita a 65535 enteros.

```tripol
import tripol.compression

a = [7, 3, 2, 1]
show compression.rle_decode(a)
```

**Expected output / Salida esperada:**

```output
[7, 7, 7, 2]
```

### tripol.console — 3 functions, 0 methods

#### console.ask

```tripol
func console.ask(prompt:string) -> string
```

EN · Display a prompt and read a line of text.

ES · Muestra una pregunta y lee una línea de texto.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Enter Ada when prompted; output includes the prompt and Ada.

ES · Introduce Ada cuando se solicite; la salida incluye la pregunta y Ada.

```tripol
import tripol.console

name = console.ask("Name:")
show name
```

**Input / Entrada:**

```text
Ada
```

#### console.ask_int

```tripol
func console.ask_int(prompt:string) -> int
```

EN · Display a prompt and read an integer.

ES · Muestra una pregunta y lee un entero.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Enter 16 to obtain 17 after the prompt.

ES · Introduce 16 para obtener 17 después de la pregunta.

```tripol
import tripol.console

age = console.ask_int("Age:")
show age + 1
```

**Input / Entrada:**

```text
16
```

#### console.line

```tripol
func console.line(message:string) -> int
```

EN · Print a line and return zero.

ES · Imprime una línea y devuelve cero.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.console

console.line("Hola TRIPOL")
```

**Expected output / Salida esperada:**

```output
Hola TRIPOL
```

### tripol.convert — 60 functions, 0 methods

#### convert.celsius_to_fahrenheit

```tripol
func convert.celsius_to_fahrenheit(c:float) -> float
```

EN · Convert Celsius to Fahrenheit.

ES · Convierte grados Celsius a Fahrenheit.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.celsius_to_fahrenheit(20.0)
```

**Expected output / Salida esperada:**

```output
68.000000
```

#### convert.fahrenheit_to_celsius

```tripol
func convert.fahrenheit_to_celsius(f:float) -> float
```

EN · Convert Fahrenheit to Celsius.

ES · Convierte grados Fahrenheit a Celsius.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.fahrenheit_to_celsius(68.0)
```

**Expected output / Salida esperada:**

```output
20.000000
```

#### convert.km_to_miles

```tripol
func convert.km_to_miles(k:float) -> float
```

EN · Convert kilometers to miles.

ES · Convierte kilómetros a millas.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.km_to_miles(1.609344)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### convert.miles_to_km

```tripol
func convert.miles_to_km(m:float) -> float
```

EN · Convert miles to kilometers.

ES · Convierte millas a kilómetros.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.miles_to_km(1.0)
```

**Expected output / Salida esperada:**

```output
1.609344
```

#### convert.kg_to_lb

```tripol
func convert.kg_to_lb(k:float) -> float
```

EN · Convert kilograms to pounds.

ES · Convierte kilogramos a libras.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.kg_to_lb(0.45359237)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### convert.lb_to_kg

```tripol
func convert.lb_to_kg(l:float) -> float
```

EN · Convert pounds to kilograms.

ES · Convierte libras a kilogramos.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.lb_to_kg(1.0)
```

**Expected output / Salida esperada:**

```output
0.453592
```

#### convert.celsius_to_kelvin

```tripol
func convert.celsius_to_kelvin(c:float) -> float
```

EN · Convert Celsius to kelvin.

ES · Convierte grados Celsius a kelvin.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.celsius_to_kelvin(0.0)
```

**Expected output / Salida esperada:**

```output
273.150000
```

#### convert.kelvin_to_celsius

```tripol
func convert.kelvin_to_celsius(k:float) -> float
```

EN · Convert kelvin to Celsius.

ES · Convierte kelvin a grados Celsius.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.kelvin_to_celsius(273.15)
```

**Expected output / Salida esperada:**

```output
0.000000
```

#### convert.try_int

```tripol
func convert.try_int(value:string) ->int?
func convert.try_int(value:int) ->int?
func convert.try_int(value:bool) ->int?
func convert.try_int(value:float) ->int?
```

EN · Optional integer conversion; null on invalid input

ES · Conversión entera opcional; null si falla

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.try_int("bad").or_else(7),convert.try_int("42").unwrap()
```

**Expected output / Salida esperada:**

```output
7 42
```

#### convert.to_int

```tripol
func convert.to_int(value:string) ->int
func convert.to_int(value:float) ->int
func convert.to_int(value:int) ->int
func convert.to_int(value:bool) ->int
```

EN · Convert to checked int64, truncating decimals

ES · Convierte a int64 verificado, truncando decimales

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.to_int("150"),convert.to_int(-3.9),convert.to_int(true)
```

**Expected output / Salida esperada:**

```output
150 -3 1
```

#### convert.try_float

```tripol
func convert.try_float(value:string) ->float?
func convert.try_float(value:float) ->float?
func convert.try_float(value:int) ->float?
func convert.try_float(value:bool) ->float?
```

EN · Optional finite decimal conversion

ES · Conversión decimal finita opcional

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.try_float("bad").has(),convert.try_float("0.5").unwrap()
```

**Expected output / Salida esperada:**

```output
false 0.500000
```

#### convert.to_float

```tripol
func convert.to_float(value:string) ->float
func convert.to_float(value:int) ->float
func convert.to_float(value:float) ->float
func convert.to_float(value:bool) ->float
```

EN · Convert to finite binary64

ES · Convierte a decimal binary64 finito

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.to_float("3.14"),convert.to_float(2)
```

**Expected output / Salida esperada:**

```output
3.140000 2.000000
```

#### convert.to_string

```tripol
func convert.to_string(value:string) ->string
func convert.to_string(value:int) ->string
func convert.to_string(value:bool) ->string
func convert.to_string(value:float) ->string
```

EN · Convert to text; decimal output is exact

ES · Convierte a texto; la expansión decimal es exacta

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.to_string(2026),convert.to_string(0.5),convert.to_string(true)
```

**Expected output / Salida esperada:**

```output
2026 0.5 true
```

#### convert.try_bool

```tripol
func convert.try_bool(value:string) ->bool?
func convert.try_bool(value:bool) ->bool?
func convert.try_bool(value:int) ->bool?
func convert.try_bool(value:float) ->bool?
```

EN · Optional boolean conversion

ES · Conversión booleana opcional

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.try_bool("maybe").has(),convert.try_bool("yes").unwrap()
```

**Expected output / Salida esperada:**

```output
false true
```

#### convert.to_bool

```tripol
func convert.to_bool(value:string) ->bool
func convert.to_bool(value:bool) ->bool
func convert.to_bool(value:int) ->bool
func convert.to_bool(value:float) ->bool
```

EN · Convert recognized text or finite scalar to boolean

ES · Convierte texto reconocido o escalar finito a booleano

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.to_bool("YES"),convert.to_bool(0)
```

**Expected output / Salida esperada:**

```output
true false
```

#### convert.type_of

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

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.type_of(42),convert.type_of(0.5),convert.type_of(true)
```

**Expected output / Salida esperada:**

```output
int float bool
```

#### convert.to_base

```tripol
func convert.to_base(value:int,base:int) ->string
```

EN · Format a signed integer in base 2..36

ES · Formatea entero con signo en base 2..36

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.to_base(35,36)
```

**Expected output / Salida esperada:**

```output
Z
```

#### convert.from_base

```tripol
func convert.from_base(value:string,base:int) ->int
```

EN · Parse a checked signed integer in base 2..36

ES · Lee entero verificado con signo en base 2..36

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.from_base("Z",36)
```

**Expected output / Salida esperada:**

```output
35
```

#### convert.to_binary

```tripol
func convert.to_binary(value:int) ->string
```

EN · Signed binary numeral

ES · Numeral binario con signo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.to_binary(255)
```

**Expected output / Salida esperada:**

```output
11111111
```

#### convert.from_binary

```tripol
func convert.from_binary(value:string) ->int
```

EN · Read a signed binary numeral

ES · Lee un numeral binario con signo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.from_binary("11111111")
```

**Expected output / Salida esperada:**

```output
255
```

#### convert.to_hex

```tripol
func convert.to_hex(value:int) ->string
```

EN · Uppercase signed hexadecimal numeral

ES · Numeral hexadecimal con signo en mayúsculas

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.to_hex(255)
```

**Expected output / Salida esperada:**

```output
FF
```

#### convert.from_hex

```tripol
func convert.from_hex(value:string) ->int
```

EN · Read case-insensitive hexadecimal

ES · Lee hexadecimal sin distinguir mayúsculas

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.from_hex("ff")
```

**Expected output / Salida esperada:**

```output
255
```

#### convert.to_octal

```tripol
func convert.to_octal(value:int) ->string
```

EN · Signed octal numeral

ES · Numeral octal con signo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.to_octal(255)
```

**Expected output / Salida esperada:**

```output
377
```

#### convert.from_octal

```tripol
func convert.from_octal(value:string) ->int
```

EN · Read signed octal numeral

ES · Lee un numeral octal con signo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.from_octal("377")
```

**Expected output / Salida esperada:**

```output
255
```

#### convert.meters_to_feet

```tripol
func convert.meters_to_feet(v:float) ->float
```

EN · Meters to feet

ES · Metros a pies

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.meters_to_feet(0.3048)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### convert.feet_to_meters

```tripol
func convert.feet_to_meters(v:float) ->float
```

EN · Feet to meters

ES · Pies a metros

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.feet_to_meters(1.0)
```

**Expected output / Salida esperada:**

```output
0.304800
```

#### convert.cm_to_inches

```tripol
func convert.cm_to_inches(v:float) ->float
```

EN · Centimeters to inches

ES · Centímetros a pulgadas

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.cm_to_inches(2.54)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### convert.inches_to_cm

```tripol
func convert.inches_to_cm(v:float) ->float
```

EN · Inches to centimeters

ES · Pulgadas a centímetros

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.inches_to_cm(1.0)
```

**Expected output / Salida esperada:**

```output
2.540000
```

#### convert.meters_to_km

```tripol
func convert.meters_to_km(v:float) ->float
```

EN · Meters to kilometers

ES · Metros a kilómetros

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.meters_to_km(1000.0)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### convert.km_to_meters

```tripol
func convert.km_to_meters(v:float) ->float
```

EN · Kilometers to meters

ES · Kilómetros a metros

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.km_to_meters(1.0)
```

**Expected output / Salida esperada:**

```output
1000.000000
```

#### convert.grams_to_kg

```tripol
func convert.grams_to_kg(v:float) ->float
```

EN · Grams to kilograms

ES · Gramos a kilogramos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.grams_to_kg(1000.0)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### convert.kg_to_grams

```tripol
func convert.kg_to_grams(v:float) ->float
```

EN · Kilograms to grams

ES · Kilogramos a gramos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.kg_to_grams(1.0)
```

**Expected output / Salida esperada:**

```output
1000.000000
```

#### convert.liters_to_gallons

```tripol
func convert.liters_to_gallons(v:float) ->float
```

EN · Liters to US liquid gallons

ES · Litros a galones líquidos estadounidenses

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.liters_to_gallons(3.785411784)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### convert.gallons_to_liters

```tripol
func convert.gallons_to_liters(v:float) ->float
```

EN · US liquid gallons to liters

ES · Galones líquidos estadounidenses a litros

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.gallons_to_liters(1.0)
```

**Expected output / Salida esperada:**

```output
3.785412
```

#### convert.bytes_to_kb

```tripol
func convert.bytes_to_kb(v:float) ->float
```

EN · Bytes to decimal KB

ES · Bytes a KB decimal

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.bytes_to_kb(1000.0)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### convert.kb_to_bytes

```tripol
func convert.kb_to_bytes(v:float) ->float
```

EN · Decimal KB to bytes

ES · KB decimal a bytes

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.kb_to_bytes(1.0)
```

**Expected output / Salida esperada:**

```output
1000.000000
```

#### convert.bytes_to_mb

```tripol
func convert.bytes_to_mb(v:float) ->float
```

EN · Bytes to decimal MB

ES · Bytes a MB decimal

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.bytes_to_mb(1000000.0)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### convert.mb_to_bytes

```tripol
func convert.mb_to_bytes(v:float) ->float
```

EN · Decimal MB to bytes

ES · MB decimal a bytes

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.mb_to_bytes(1.0)
```

**Expected output / Salida esperada:**

```output
1000000.000000
```

#### convert.bytes_to_gb

```tripol
func convert.bytes_to_gb(v:float) ->float
```

EN · Bytes to decimal GB

ES · Bytes a GB decimal

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.bytes_to_gb(1000000000.0)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### convert.gb_to_bytes

```tripol
func convert.gb_to_bytes(v:float) ->float
```

EN · Decimal GB to bytes

ES · GB decimal a bytes

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.gb_to_bytes(1.0)
```

**Expected output / Salida esperada:**

```output
1000000000.000000
```

#### convert.bytes_to_tb

```tripol
func convert.bytes_to_tb(v:float) ->float
```

EN · Bytes to decimal TB

ES · Bytes a TB decimal

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.bytes_to_tb(1000000000000.0)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### convert.tb_to_bytes

```tripol
func convert.tb_to_bytes(v:float) ->float
```

EN · Decimal TB to bytes

ES · TB decimal a bytes

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.tb_to_bytes(1.0)
```

**Expected output / Salida esperada:**

```output
1000000000000.000000
```

#### convert.bytes_to_bits

```tripol
func convert.bytes_to_bits(v:float) ->float
```

EN · Bytes to bits

ES · Bytes a bits

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.bytes_to_bits(1.0)
```

**Expected output / Salida esperada:**

```output
8.000000
```

#### convert.bits_to_bytes

```tripol
func convert.bits_to_bytes(v:float) ->float
```

EN · Bits to bytes

ES · Bits a bytes

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.bits_to_bytes(8.0)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### convert.kmh_to_mph

```tripol
func convert.kmh_to_mph(v:float) ->float
```

EN · Kilometers/hour to miles/hour

ES · Kilómetros/hora a millas/hora

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.kmh_to_mph(1.609344)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### convert.mph_to_kmh

```tripol
func convert.mph_to_kmh(v:float) ->float
```

EN · Miles/hour to kilometers/hour

ES · Millas/hora a kilómetros/hora

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.mph_to_kmh(1.0)
```

**Expected output / Salida esperada:**

```output
1.609344
```

#### convert.ms_to_kmh

```tripol
func convert.ms_to_kmh(v:float) ->float
```

EN · Meters/second to kilometers/hour

ES · Metros/segundo a kilómetros/hora

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.ms_to_kmh(1.0)
```

**Expected output / Salida esperada:**

```output
3.600000
```

#### convert.kmh_to_ms

```tripol
func convert.kmh_to_ms(v:float) ->float
```

EN · Kilometers/hour to meters/second

ES · Kilómetros/hora a metros/segundo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.kmh_to_ms(3.6)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### convert.hours_to_seconds

```tripol
func convert.hours_to_seconds(v:float) ->float
```

EN · Hours to seconds

ES · Horas a segundos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.hours_to_seconds(1.0)
```

**Expected output / Salida esperada:**

```output
3600.000000
```

#### convert.seconds_to_hours

```tripol
func convert.seconds_to_hours(v:float) ->float
```

EN · Seconds to hours

ES · Segundos a horas

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.seconds_to_hours(3600.0)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### convert.fahrenheit_to_kelvin

```tripol
func convert.fahrenheit_to_kelvin(v:float) ->float
```

EN · Fahrenheit to Kelvin

ES · Fahrenheit a Kelvin

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.fahrenheit_to_kelvin(32.0)
```

**Expected output / Salida esperada:**

```output
273.150000
```

#### convert.kelvin_to_fahrenheit

```tripol
func convert.kelvin_to_fahrenheit(v:float) ->float
```

EN · Kelvin to Fahrenheit

ES · Kelvin a Fahrenheit

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.kelvin_to_fahrenheit(273.15)
```

**Expected output / Salida esperada:**

```output
32.000000
```

#### convert.length

```tripol
func convert.length(value:float,from:string,to:string) ->float
func convert.length(value:int,from:string,to:string) ->float
```

EN · Convert length using mm, cm, m, km, in, ft, yd, mi, nmi

ES · Convierte longitud entre mm, cm, m, km, in, ft, yd, mi, nmi

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.length(5,"km","m")
```

**Expected output / Salida esperada:**

```output
5000.000000
```

#### convert.mass

```tripol
func convert.mass(value:float,from:string,to:string) ->float
func convert.mass(value:int,from:string,to:string) ->float
```

EN · Convert mass using mg, g, kg, t, oz, lb

ES · Convierte masa entre mg, g, kg, t, oz, lb

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.mass(2,"kg","g")
```

**Expected output / Salida esperada:**

```output
2000.000000
```

#### convert.volume

```tripol
func convert.volume(value:float,from:string,to:string) ->float
func convert.volume(value:int,from:string,to:string) ->float
```

EN · Convert mL, L, m3 and US liquid measures gal, qt, pt, cup, floz

ES · Convierte mL, L, m3 y medidas líquidas estadounidenses

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.volume(2,"L","mL")
```

**Expected output / Salida esperada:**

```output
2000.000000
```

#### convert.speed

```tripol
func convert.speed(value:float,from:string,to:string) ->float
func convert.speed(value:int,from:string,to:string) ->float
```

EN · Convert m/s, km/h, mph, ft/s or kn

ES · Convierte m/s, km/h, mph, ft/s o kn

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.speed(36,"km/h","m/s")
```

**Expected output / Salida esperada:**

```output
10.000000
```

#### convert.storage

```tripol
func convert.storage(value:float,from:string,to:string) ->float
func convert.storage(value:int,from:string,to:string) ->float
```

EN · Convert decimal and binary storage units, bit and B

ES · Convierte unidades digitales decimales y binarias, bit y B

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.storage(5,"GB","MB"),convert.storage(5,"GiB","MiB")
```

**Expected output / Salida esperada:**

```output
5000.000000 5120.000000
```

#### convert.duration

```tripol
func convert.duration(value:float,from:string,to:string) ->float
func convert.duration(value:int,from:string,to:string) ->float
```

EN · Convert ns, us, ms, s, min, h, d, wk

ES · Convierte ns, us, ms, s, min, h, d, wk

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.duration(2,"h","s")
```

**Expected output / Salida esperada:**

```output
7200.000000
```

#### convert.angle

```tripol
func convert.angle(value:float,from:string,to:string) ->float
func convert.angle(value:int,from:string,to:string) ->float
```

EN · Convert rad, deg, turn and grad

ES · Convierte rad, deg, turn y grad

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.angle(180,"deg","rad")
```

**Expected output / Salida esperada:**

```output
3.141593
```

#### convert.temperature

```tripol
func convert.temperature(value:float,from:string,to:string) ->float
func convert.temperature(value:int,from:string,to:string) ->float
```

EN · Convert C, F or K

ES · Convierte C, F o K

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.convert

show convert.temperature(30,"C","F")
```

**Expected output / Salida esperada:**

```output
86.000000
```

### tripol.crypto — 3 functions, 0 methods

#### crypto.sha256_bytes

```tripol
func crypto.sha256_bytes(data:ints) ->ints
```

EN · Hash byte values with SHA-256 and return the 32 digest bytes.

ES · Calcula SHA-256 sobre los bytes y devuelve los 32 bytes del resumen.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.crypto

data=ints(1)
data[0]=97
show len(crypto.sha256_bytes(data))
```

**Expected output / Salida esperada:**

```output
32
```

#### crypto.sha256

```tripol
func crypto.sha256(data:ints) ->string
```

EN · Hash a byte array with SHA-256 and return its hexadecimal digest.

ES · Calcula SHA-256 sobre el arreglo de bytes y devuelve el resumen hexadecimal.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.crypto

data=ints(1)
data[0]=97
show crypto.sha256(data)
```

**Expected output / Salida esperada:**

```output
ca978112ca1bbdcafac231b39a23dc4da786eff8147c4e72b9807785afee48bb
```

#### crypto.sha256_text

```tripol
func crypto.sha256_text(value:string) ->string
```

EN · Hash the UTF-8 bytes of a string and return the hexadecimal SHA-256 digest.

ES · Calcula SHA-256 sobre los bytes UTF-8 del texto y devuelve el resumen hexadecimal.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.crypto

show crypto.sha256_text("abc")
```

**Expected output / Salida esperada:**

```output
ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
```

### tripol.csv — 3 functions, 0 methods

#### csv.escape

```tripol
func csv.escape(field:string) ->string
```

EN · Quote one CSV field and double any embedded double quote.

ES · Entrecomilla un campo CSV y duplica las comillas dobles internas.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.csv

show csv.escape("a,b")
```

**Expected output / Salida esperada:**

```output
"a,b"
```

#### csv.fields

```tripol
func csv.fields(record:string) ->int
```

EN · Count fields in one comma-separated record, returning -1 for invalid quoting.

ES · Cuenta los campos de un registro separado por comas y devuelve -1 si las comillas son inválidas.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.csv

show csv.fields("\"a,b\",c")
```

**Expected output / Salida esperada:**

```output
2
```

#### csv.valid

```tripol
func csv.valid(record:string) ->bool
```

EN · Validate a single CSV record, including quoted fields.

ES · Valida un registro CSV, incluidos los campos entrecomillados.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.csv

show csv.valid("a,b,c")
```

**Expected output / Salida esperada:**

```output
true
```

### tripol.datetime — 18 functions, 20 methods

#### datetime.leap

```tripol
func datetime.leap(y:int) ->bool
```

EN · Check whether a year has 366 days.

ES · Comprueba si un año es bisiesto y tiene 366 días.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

show datetime.leap(2024)
```

**Expected output / Salida esperada:**

```output
true
```

#### datetime.days_in_month

```tripol
func datetime.days_in_month(y:int,m:int) ->int
```

EN · Count the days in a month and year.

ES · Devuelve cuántos días tiene un mes de un año concreto.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

show datetime.days_in_month(2024, 2)
```

**Expected output / Salida esperada:**

```output
29
```

#### datetime.valid

```tripol
func datetime.valid(y:int,m:int,d:int) ->bool
```

EN · Check whether a date exists.

ES · Comprueba si una fecha es válida.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

show datetime.valid(2024, 2, 29)
```

**Expected output / Salida esperada:**

```output
true
```

#### datetime.day_of_year

```tripol
func datetime.day_of_year(y:int,m:int,d:int) ->int
```

EN · Find the position of a day within its year.

ES · Devuelve la posición de un día dentro de su año.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

show datetime.day_of_year(2024, 2, 1)
```

**Expected output / Salida esperada:**

```output
32
```

#### datetime.ordinal

```tripol
func datetime.ordinal(y:int,m:int,d:int) ->int
```

EN · Return the day number counted from year 1.

ES · Devuelve el número de día contado desde el año 1.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · January 1 of year 1 is day 1; Gregorian years 1–9999.

ES · El 1 de enero del año 1 es el día 1; años gregorianos de 1 a 9999.

```tripol
import tripol.datetime

show datetime.ordinal(1, 1, 1)
show datetime.ordinal(1, 1, 2)
```

**Expected output / Salida esperada:**

```output
1
2
```

#### datetime.weekday

```tripol
func datetime.weekday(y:int,m:int,d:int) ->int
```

EN · Return a weekday number, with Monday = 1.

ES · Devuelve el número del día de la semana, con lunes = 1.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

show datetime.weekday(2024, 1, 1)
```

**Expected output / Salida esperada:**

```output
1
```

#### datetime.days_between

```tripol
func datetime.days_between(y1:int,m1:int,d1:int,y2:int,m2:int,d2:int) ->int
```

EN · Calculate the signed difference in days between dates.

ES · Calcula la diferencia con signo en días entre fechas.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

show datetime.days_between(2024, 1, 1, 2024, 1, 3)
```

**Expected output / Salida esperada:**

```output
2
```

#### datetime.valid_time

```tripol
func datetime.valid_time(hour:int,minute:int,second:int) ->bool
```

EN · Validate time fields

ES · Valida campos horarios

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

show datetime.valid_time(23,59,59)
```

**Expected output / Salida esperada:**

```output
true
```

#### datetime.valid_offset

```tripol
func datetime.valid_offset(offset_minutes:int) ->bool
```

EN · Validate UTC offset in minutes

ES · Valida desplazamiento UTC en minutos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

show datetime.valid_offset(-300)
```

**Expected output / Salida esperada:**

```output
true
```

#### datetime.create

```tripol
func datetime.create(year:int,month:int,day:int,hour=0,minute=0,second=0,offset_minutes=0) ->DateTime
```

EN · Create a date/time object

ES · Crea un objeto de fecha y hora

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.create(2024,2,29)
show d.iso()
```

**Expected output / Salida esperada:**

```output
2024-02-29T00:00:00Z
```

#### datetime.from_ordinal

```tripol
func datetime.from_ordinal(value:int) ->DateTime
```

EN · Convert a Gregorian ordinal

ES · Convierte un ordinal gregoriano

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.from_ordinal(1)
show d.iso()
```

**Expected output / Salida esperada:**

```output
0001-01-01T00:00:00Z
```

#### datetime.from_unix

```tripol
func datetime.from_unix(value:int,offset_minutes=0) ->DateTime
func datetime.from_unix(value:int,zone:string) ->DateTime
```

EN · Convert Unix seconds

ES · Convierte segundos Unix

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.from_unix(0,-300)
show d.iso()
```

**Expected output / Salida esperada:**

```output
1969-12-31T19:00:00-05:00
```

#### datetime.parse

```tripol
func datetime.parse(value:string) ->DateTime
```

EN · Parse an ISO date/time

ES · Interpreta fecha y hora ISO

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.parse("2024-02-29")
show d.iso()
```

**Expected output / Salida esperada:**

```output
2024-02-29T00:00:00Z
```

#### datetime.timezone_offset

```tripol
func datetime.timezone_offset(value:int,zone:string) ->int
```

EN · Get named zone offset at an instant

ES · Obtiene desplazamiento de zona en un instante

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

show datetime.timezone_offset(1704067200,"America/Bogota")
```

**Expected output / Salida esperada:**

```output
-300
```

#### datetime.now

```tripol
func datetime.now(zone="UTC") ->DateTime
func datetime.now(offset_minutes:int) ->DateTime
```

EN · Read the wall clock

ES · Lee el reloj civil

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.now("America/Bogota")
show d.offset_minutes
```

**Expected output / Salida esperada:**

```output
-300
```

#### datetime.today

```tripol
func datetime.today(zone="UTC") ->DateTime
func datetime.today(offset_minutes:int) ->DateTime
```

EN · Read the current calendar date at midnight

ES · Lee fecha actual a medianoche

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.today()
show d.hour,d.minute,d.second
```

**Expected output / Salida esperada:**

```output
0 0 0
```

#### datetime.utc

```tripol
func datetime.utc() ->DateTime
```

EN · Read the UTC wall clock

ES · Lee el reloj UTC

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.utc()
show d.offset_minutes
```

**Expected output / Salida esperada:**

```output
0
```

#### datetime.unix

```tripol
func datetime.unix() ->int
```

EN · Read current Unix seconds

ES · Lee segundos Unix actuales

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

show datetime.unix()>0
```

**Expected output / Salida esperada:**

```output
true
```

#### datetime.DateTime.to_unix

```tripol
func datetime.DateTime.to_unix() ->int
```

EN · Convert to Unix seconds

ES · Convierte a segundos Unix

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show datetime.parse("1970-01-01").to_unix()
```

**Expected output / Salida esperada:**

```output
0
```

#### datetime.DateTime.format

```tripol
func datetime.DateTime.format(pattern="YYYY-MM-DD HH:mm:ss") ->string
```

EN · Format date and time

ES · Formatea fecha y hora

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.format("DD/MM/YYYY")
```

**Expected output / Salida esperada:**

```output
29/02/2024
```

#### datetime.DateTime.iso

```tripol
func datetime.DateTime.iso() ->string
```

EN · Format an ISO date/time

ES · Formatea fecha y hora ISO

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.iso()
```

**Expected output / Salida esperada:**

```output
2024-02-29T12:00:00Z
```

#### datetime.DateTime.weekday

```tripol
func datetime.DateTime.weekday() ->int
```

EN · Weekday, Monday=1

ES · Día de la semana, lunes=1

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.weekday()
```

**Expected output / Salida esperada:**

```output
4
```

#### datetime.DateTime.day_of_year

```tripol
func datetime.DateTime.day_of_year() ->int
```

EN · Day of year

ES · Día del año

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.day_of_year()
```

**Expected output / Salida esperada:**

```output
60
```

#### datetime.DateTime.is_weekend

```tripol
func datetime.DateTime.is_weekend() ->bool
```

EN · Check weekend

ES · Comprueba fin de semana

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.is_weekend()
```

**Expected output / Salida esperada:**

```output
false
```

#### datetime.DateTime.is_leap_year

```tripol
func datetime.DateTime.is_leap_year() ->bool
```

EN · Check leap year

ES · Comprueba año bisiesto

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.is_leap_year()
```

**Expected output / Salida esperada:**

```output
true
```

#### datetime.DateTime.add_days

```tripol
func datetime.DateTime.add_days(days:int) ->DateTime
```

EN · Add calendar days

ES · Suma días de calendario

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.add_days(1).iso()
```

**Expected output / Salida esperada:**

```output
2024-03-01T12:00:00Z
```

#### datetime.DateTime.add_months

```tripol
func datetime.DateTime.add_months(months:int) ->DateTime
```

EN · Add calendar months

ES · Suma meses de calendario

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.add_months(1).iso()
```

**Expected output / Salida esperada:**

```output
2024-03-29T12:00:00Z
```

#### datetime.DateTime.add_years

```tripol
func datetime.DateTime.add_years(years:int) ->DateTime
```

EN · Add calendar years

ES · Suma años de calendario

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.add_years(1).iso()
```

**Expected output / Salida esperada:**

```output
2025-02-28T12:00:00Z
```

#### datetime.DateTime.add_seconds

```tripol
func datetime.DateTime.add_seconds(seconds:int) ->DateTime
```

EN · Add seconds

ES · Suma segundos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.add_seconds(1).iso()
```

**Expected output / Salida esperada:**

```output
2024-02-29T12:00:01Z
```

#### datetime.DateTime.add_minutes

```tripol
func datetime.DateTime.add_minutes(minutes:int) ->DateTime
```

EN · Add minutes

ES · Suma minutos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.add_minutes(1).iso()
```

**Expected output / Salida esperada:**

```output
2024-02-29T12:01:00Z
```

#### datetime.DateTime.add_hours

```tripol
func datetime.DateTime.add_hours(hours:int) ->DateTime
```

EN · Add hours

ES · Suma horas

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.add_hours(1).iso()
```

**Expected output / Salida esperada:**

```output
2024-02-29T13:00:00Z
```

#### datetime.DateTime.diff_days

```tripol
func datetime.DateTime.diff_days(other:DateTime) ->int
```

EN · Signed local calendar day difference

ES · Diferencia de días locales con signo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.diff_days(d.add_days(2))
```

**Expected output / Salida esperada:**

```output
2
```

#### datetime.DateTime.diff_seconds

```tripol
func datetime.DateTime.diff_seconds(other:DateTime) ->int
```

EN · Signed elapsed second difference

ES · Diferencia de segundos con signo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.diff_seconds(d.add_seconds(2))
```

**Expected output / Salida esperada:**

```output
2
```

#### datetime.DateTime.compare

```tripol
func datetime.DateTime.compare(other:DateTime) ->int
```

EN · Compare two instants

ES · Compara dos instantes

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.compare(d.add_days(1))
```

**Expected output / Salida esperada:**

```output
-1
```

#### datetime.DateTime.start_of_month

```tripol
func datetime.DateTime.start_of_month() ->DateTime
```

EN · First day of month at midnight

ES · Primer día del mes a medianoche

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.start_of_month().iso()
```

**Expected output / Salida esperada:**

```output
2024-02-01T00:00:00Z
```

#### datetime.DateTime.end_of_month

```tripol
func datetime.DateTime.end_of_month() ->DateTime
```

EN · Last day of month at 23:59:59

ES · Último día del mes a las 23:59:59

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.end_of_month().iso()
```

**Expected output / Salida esperada:**

```output
2024-02-29T23:59:59Z
```

#### datetime.DateTime.with_offset

```tripol
func datetime.DateTime.with_offset(offset_minutes:int) ->DateTime
```

EN · Convert to another fixed UTC offset

ES · Convierte a otro desplazamiento UTC fijo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.with_offset(-300).iso()
```

**Expected output / Salida esperada:**

```output
2024-02-29T07:00:00-05:00
```

#### datetime.DateTime.in_zone

```tripol
func datetime.DateTime.in_zone(zone:string) ->DateTime
```

EN · Convert to a supported named zone

ES · Convierte a una zona horaria compatible

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.datetime

d=datetime.create(2024,2,29,hour:12)
show d.in_zone("America/New_York").iso()
```

**Expected output / Salida esperada:**

```output
2024-02-29T07:00:00-05:00
```

### tripol.dictionary — 8 functions, 0 methods

#### dictionary.create

```tripol
func dictionary.create(capacity=32) ->ints
```

EN · Create a fixed-capacity map from text keys to integers.

ES · Crea un mapa de capacidad fija con claves de texto y valores enteros.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.dictionary

d = dictionary.create(2)
show dictionary.size(d)
```

**Expected output / Salida esperada:**

```output
0
```

#### dictionary.capacity

```tripol
func dictionary.capacity(d:ints) ->int
```

EN · Return the maximum number of entries.

ES · Devuelve la cantidad máxima de entradas.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.dictionary

d = dictionary.create(4)
show dictionary.capacity(d)
```

**Expected output / Salida esperada:**

```output
4
```

#### dictionary.locate

```tripol
func dictionary.locate(d:ints,key:string) ->int
```

EN · Find the internal slot offset of a key, or -1.

ES · Busca el desplazamiento interno de una clave, o -1.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Prefer get() or contains() for everyday use.

ES · Prefiere get() o contains() en el uso cotidiano.

```tripol
import tripol.dictionary

d = dictionary.create(2)
show dictionary.locate(d, "score")
```

**Expected output / Salida esperada:**

```output
-1
```

#### dictionary.contains

```tripol
func dictionary.contains(d:ints,key:string) ->bool
```

EN · Check if a key exists.

ES · Comprueba si existe una clave.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.dictionary

d = dictionary.create(2)
dictionary.set(d, "score", 42)
show dictionary.contains(d, "score")
```

**Expected output / Salida esperada:**

```output
true
```

#### dictionary.get

```tripol
func dictionary.get(d:ints,key:string,fallback=0) ->int
```

EN · Read an integer by key, returning a fallback if missing.

ES · Lee un entero por su clave, devolviendo un valor alternativo si falta.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.dictionary

d = dictionary.create(2)
show dictionary.get(d, "score", -1)
```

**Expected output / Salida esperada:**

```output
-1
```

#### dictionary.size

```tripol
func dictionary.size(d:ints) ->int
```

EN · Count occupied entries.

ES · Cuenta las entradas ocupadas.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.dictionary

d = dictionary.create(2)
dictionary.set(d, "score", 42)
show dictionary.size(d)
```

**Expected output / Salida esperada:**

```output
1
```

#### dictionary.set

```tripol
func dictionary.set(d:ints,key:string,value:int) ->bool
```

EN · Insert or update an integer; return false if full and the key is new.

ES · Inserta o actualiza un entero; devuelve false si está lleno y la clave es nueva.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Keys must contain 1–32 UTF-8 bytes.

ES · Las claves deben tener entre 1 y 32 bytes UTF-8.

```tripol
import tripol.dictionary

d = dictionary.create(2)
show dictionary.set(d, "score", 42)
show dictionary.get(d, "score")
```

**Expected output / Salida esperada:**

```output
true
42
```

#### dictionary.remove

```tripol
func dictionary.remove(d:ints,key:string) ->bool
```

EN · Remove an existing key; return false if absent.

ES · Elimina una clave existente; devuelve false si no existe.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.dictionary

d = dictionary.create(2)
dictionary.set(d, "score", 42)
show dictionary.remove(d, "score")
show dictionary.size(d)
```

**Expected output / Salida esperada:**

```output
true
0
```

### tripol.discord — 99 functions, 206 methods

#### discord.gateway

```tripol
func discord.gateway() ->string
```

EN · Discover the public Discord Gateway address without a bot token.

ES · Consulta la dirección pública del Gateway de Discord sin utilizar un token.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an Internet connection and native HTTPS support. The response is JSON.

ES · Requiere conexión a Internet y HTTPS nativo. La respuesta es JSON.

```tripol
import tripol.discord

show discord.gateway()
```

#### discord.api_host

```tripol
func discord.api_host() ->string
```

EN · Get the hostname used by the Discord API.

ES · Obtiene el nombre del servidor de la API de Discord.

**Example environment / Entorno:** Native / Nativo.

```tripol
import tripol.discord

show discord.api_host()
```

**Expected output / Salida esperada:**

```output
discord.com
```

#### discord.token

```tripol
func discord.token() ->string
```

EN · Read DISCORD_TOKEN from the local environment.

ES · Lee DISCORD_TOKEN desde el entorno local.

**Example environment / Entorno:** Native / Nativo.

EN · Set DISCORD_TOKEN locally. This example checks that a token exists without revealing it. Never print the token itself.

ES · Configura DISCORD_TOKEN localmente. El ejemplo comprueba que existe sin revelarlo. Nunca imprimas el token.

```tripol
import tripol.discord

secret = discord.token()
show len(secret) > 0
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.channel_path

```tripol
func discord.channel_path(channel:string) ->string
```

EN · Build the API path used to access messages in a channel.

ES · Construye la ruta de la API que permite acceder a los mensajes de un canal.

**Example environment / Entorno:** Native / Nativo.

EN · The channel ID must contain 1–20 digits. This example does not contact Discord.

ES · El ID debe contener entre 1 y 20 dígitos. Este ejemplo no contacta con Discord.

```tripol
import tripol.discord

show discord.channel_path("123")
```

**Expected output / Salida esperada:**

```output
/api/v10/channels/123/messages
```

#### discord.send

```tripol
func discord.send(channel:string,message:string) ->bool
```

EN · Send a message using the token stored in the local environment.

ES · Envía un mensaje usando el token configurado en el entorno local.

**Example environment / Entorno:** Native / Nativo.

EN · Replace the channel ID and set DISCORD_TOKEN. Requires permission to send messages. Message: 1–512 UTF-8 bytes.

ES · Sustituye el ID y configura DISCORD_TOKEN. Requiere permiso para enviar mensajes. Mensaje: 1–512 bytes UTF-8.

```tripol
import tripol.discord

show discord.send("YOUR_CHANNEL_ID", "Hola!")
```

#### discord.latest

```tripol
func discord.latest(channel:string) ->string
```

EN · Fetch the newest message in a channel as JSON.

ES · Obtiene el mensaje más reciente de un canal como JSON.

**Example environment / Entorno:** Native / Nativo.

EN · Set DISCORD_TOKEN and replace the ID. The bot needs access to the channel and message history.

ES · Configura DISCORD_TOKEN y sustituye el ID. El bot necesita acceso al canal y al historial.

```tripol
import tripol.discord

message = discord.latest("YOUR_CHANNEL_ID")
show len(message) > 0
```

#### discord.message_id

```tripol
func discord.message_id(message:string) ->int
```

EN · Extract a numeric ID from a message JSON object.

ES · Extrae el ID numérico de un mensaje JSON.

**Example environment / Entorno:** Native / Nativo.

EN · Returns zero if the ID is absent, invalid or outside the integer range.

ES · Devuelve cero si el ID falta, no es válido o está fuera del rango entero.

```tripol
import tripol.discord

message = "{\"id\":\"123\"}"
show discord.message_id(message)
```

**Expected output / Salida esperada:**

```output
123
```

#### discord.matches

```tripol
func discord.matches(message:string,command:string) ->bool
```

EN · Check whether a message is an exact command from a non-bot, non-webhook author.

ES · Comprueba si un mensaje coincide exactamente con un comando y no procede de un bot ni webhook.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Compares the decoded message text.

ES · Compara el texto del mensaje después de interpretar los escapes JSON.

```tripol
import tripol.discord

message = "{\"content\":\"!caf\\u00e9\",\"author\":{\"bot\":false}}"
show discord.matches(message, "!café")
show discord.matches(message, "!adios")
```

**Expected output / Salida esperada:**

```output
true
false
```

#### discord.listen

```tripol
func discord.listen(channel:string,command:string,response:string) ->int
```

EN · Start a legacy bot loop for one command in one channel.

ES · Inicia un bot antiguo que escucha un único comando en un canal.

**Example environment / Entorno:** Native / Nativo.

EN · Native Windows REST polling; needs DISCORD_TOKEN and channel permissions. Polls the latest message every 2500 ms; use run() for Gateway bots. Stop with Ctrl+C.

ES · Sondeo REST en Windows nativo; requiere DISCORD_TOKEN y permisos. Consulta el último mensaje cada 2500 ms; usa run() para bots Gateway. Detén con Ctrl+C.

```tripol
import tripol.discord

discord.listen("YOUR_CHANNEL_ID", "!hola", "Hola!")
```

#### discord.login

```tripol
func discord.login(secret:string) ->bool
```

EN · Configure the bot using a token supplied to the function.

ES · Configura el bot utilizando un token recibido por la función.

**Example environment / Entorno:** Native / Nativo.

EN · Set DISCORD_TOKEN locally. Prefer login_env() for everyday use; never hardcode secrets. Configuration does not validate the token with Discord.

ES · Configura DISCORD_TOKEN localmente. Prefiere login_env() para uso habitual; nunca escribas secretos en el código. Configurar no valida el token con Discord.

```tripol
import tripol.discord

secret = discord.token()
show discord.login(secret)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.login_env

```tripol
func discord.login_env() ->bool
```

EN · Load the bot token from DISCORD_TOKEN into private local configuration.

ES · Carga el token de DISCORD_TOKEN en la configuración privada local.

**Example environment / Entorno:** Native / Nativo.

EN · Set a valid-format token locally before running. This does not open a network connection.

ES · Configura localmente un token con formato válido. Esto no abre una conexión de red.

```tripol
import tripol.discord

show discord.login_env()
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.channel

```tripol
func discord.channel(id:string) ->bool
```

EN · Select the channel filter for incoming Gateway commands and the destination for say().

ES · Selecciona el filtro de canal para comandos Gateway y el destino de say().

**Example environment / Entorno:** Native / Nativo.

EN · The example only configures a numeric ID; use a real channel ID when connecting.

ES · El ejemplo solo configura un ID numérico; usa un ID real al conectarte.

```tripol
import tripol.discord

show discord.channel("123")
show discord.has_channel()
```

**Expected output / Salida esperada:**

```output
true
true
```

#### discord.reply

```tripol
func discord.reply(command:string,response:string) ->bool
```

EN · Register or replace the response to an exact command.

ES · Registra o reemplaza la respuesta de un comando exacto.

**Example environment / Entorno:** Native / Nativo.

EN · Maximum 16 commands; command 1–128 bytes, response 1–512 bytes.

ES · Máximo 16 comandos; comando de 1–128 bytes, respuesta de 1–512 bytes.

```tripol
import tripol.discord

discord.reply("!hola", "Hola!")
show discord.preview("!hola")
```

**Expected output / Salida esperada:**

```output
Hola!
```

#### discord.reset

```tripol
func discord.reset() ->bool
```

EN · Clear the local bot configuration, including token, commands and channel.

ES · Borra la configuración local del bot, incluidos token, comandos y canal.

**Example environment / Entorno:** Native / Nativo.

EN · Does not delete anything on Discord.

ES · No elimina nada en Discord.

```tripol
import tripol.discord

discord.reply("!hola", "Hola!")
show discord.reset()
show discord.preview("!hola") == ""
```

**Expected output / Salida esperada:**

```output
true
true
```

#### discord.configured

```tripol
func discord.configured() ->bool
```

EN · Check whether a token has been stored in the local bot configuration.

ES · Comprueba si hay un token guardado en la configuración local.

**Example environment / Entorno:** Native / Nativo.

EN · A true result does not guarantee the token is accepted by Discord.

ES · Un resultado true no garantiza que Discord acepte el token.

```tripol
import tripol.discord

discord.reset()
show discord.configured()
```

**Expected output / Salida esperada:**

```output
false
```

#### discord.preview

```tripol
func discord.preview(command:string) ->string
```

EN · Look up a registered command response without sending a message.

ES · Consulta una respuesta registrada sin enviar un mensaje.

**Example environment / Entorno:** Native / Nativo.

```tripol
import tripol.discord

discord.reply("!hola", "Hola!")
show discord.preview("!hola")
```

**Expected output / Salida esperada:**

```output
Hola!
```

#### discord.dispatch

```tripol
func discord.dispatch(message:string) ->string
```

EN · Find the registered response to a raw message JSON without making a network request.

ES · Busca la respuesta registrada para un mensaje JSON sin realizar peticiones de red.

**Example environment / Entorno:** Native / Nativo.

EN · Bot and webhook messages are ignored.

ES · Se ignoran mensajes de bots y webhooks.

```tripol
import tripol.discord

discord.reply("!hola", "Hola!")
message = "{\"id\":\"123\",\"content\":\"!hola\",\"author\":{\"bot\":false}}"
show discord.dispatch(message)
```

**Expected output / Salida esperada:**

```output
Hola!
```

#### discord.send_to

```tripol
func discord.send_to(id:string,message:string) ->bool
```

EN · Send a message to a specific channel using the configured token.

ES · Envía un mensaje a un canal concreto utilizando el token configurado.

**Example environment / Entorno:** Native / Nativo.

EN · Replace the ID, configure DISCORD_TOKEN and grant the bot channel permissions.

ES · Sustituye el ID, configura DISCORD_TOKEN y concede permisos al bot.

```tripol
import tripol.discord

discord.login_env()
show discord.send_to("YOUR_CHANNEL_ID", "Hola!")
```

#### discord.has_channel

```tripol
func discord.has_channel() ->bool
```

EN · Check whether a channel has been selected.

ES · Comprueba si hay un canal seleccionado.

**Example environment / Entorno:** Native / Nativo.

```tripol
import tripol.discord

discord.channel("123")
show discord.has_channel()
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.all_channels

```tripol
func discord.all_channels() ->bool
```

EN · Remove the channel filter so Gateway replies can work in permitted channels.

ES · Elimina el filtro para responder en canales permitidos mediante Gateway.

**Example environment / Entorno:** Native / Nativo.

EN · say() and welcome messages still require a selected channel.

ES · say() y los mensajes de bienvenida siguen necesitando un canal seleccionado.

```tripol
import tripol.discord

discord.channel("123")
show discord.all_channels()
show discord.has_channel()
```

**Expected output / Salida esperada:**

```output
true
false
```

#### discord.say

```tripol
func discord.say(message:string) ->bool
```

EN · Send a message to the currently selected channel.

ES · Envía un mensaje al canal seleccionado.

**Example environment / Entorno:** Native / Nativo.

EN · Requires login, a real channel ID and permission to send messages.

ES · Requiere iniciar sesión, un ID real y permiso para enviar mensajes.

```tripol
import tripol.discord

discord.login_env()
discord.channel("YOUR_CHANNEL_ID")
show discord.say("Hola!")
```

#### discord.parse_latest

```tripol
func discord.parse_latest(result:string) ->string
```

EN · Extract the first message object from a JSON array returned by REST.

ES · Extrae el primer objeto de mensaje de un arreglo JSON devuelto por REST.

**Example environment / Entorno:** Native / Nativo.

```tripol
import tripol.discord

result = "[{\"id\":\"123\"},{\"id\":\"456\"}]"
show discord.parse_latest(result)
```

**Expected output / Salida esperada:**

```output
{"id":"123"}
```

#### discord.run_rest

```tripol
func discord.run_rest() ->int
```

EN · Start the legacy REST polling loop using the configured channel and commands.

ES · Inicia el bucle antiguo de sondeo REST con el canal y comandos configurados.

**Example environment / Entorno:** Native / Nativo.

EN · Native Windows. Requires a selected channel, token and permissions. Polls the newest message; stop with Ctrl+C.

ES · Windows nativo. Requiere canal, token y permisos. Consulta el último mensaje; detén con Ctrl+C.

```tripol
import tripol.discord

discord.login_env()
discord.channel("YOUR_CHANNEL_ID")
discord.reply("!hola", "Hola!")
discord.run_rest()
```

#### discord.setup

```tripol
func discord.setup(secret:string,id:string) ->bool
```

EN · Configure the token and channel in one call.

ES · Configura el token y el canal en una sola llamada.

**Example environment / Entorno:** Native / Nativo.

EN · Configure DISCORD_TOKEN locally; replace 123 with the real ID for live use. No network connection is opened.

ES · Configura DISCORD_TOKEN localmente; sustituye 123 por el ID real para conectarte. No abre una conexión.

```tripol
import tripol.discord

secret = discord.token()
show discord.setup(secret, "123")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.status

```tripol
func discord.status(value:string) ->bool
```

EN · Choose the presence status sent when the bot identifies itself to Discord.

ES · Elige el estado de presencia que se envía al identificarse el bot.

**Example environment / Entorno:** Native / Nativo.

EN · Allowed: online, idle, dnd, invisible. Configure before run().

ES · Permitidos: online, idle, dnd, invisible. Configura antes de run().

```tripol
import tripol.discord

show discord.status("idle")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.activity

```tripol
func discord.activity(value:string) ->bool
```

EN · Choose the activity text displayed by the bot when connecting.

ES · Elige el texto de actividad que muestra el bot al conectarse.

**Example environment / Entorno:** Native / Nativo.

EN · Maximum 128 UTF-8 bytes; empty text clears the activity.

ES · Máximo 128 bytes UTF-8; el texto vacío elimina la actividad.

```tripol
import tripol.discord

show discord.activity("Programando con TRIPOL")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.welcome

```tripol
func discord.welcome(value:string) ->bool
```

EN · Set a message to send once the Gateway is ready.

ES · Configura un mensaje que se envía cuando el Gateway está listo.

**Example environment / Entorno:** Native / Nativo.

EN · Maximum 512 bytes. Select a real channel before run(); empty text disables the greeting.

ES · Máximo 512 bytes. Selecciona un canal real antes de run(); el texto vacío desactiva el saludo.

```tripol
import tripol.discord

discord.channel("123")
show discord.welcome("Bot listo!")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.connected

```tripol
func discord.connected() ->bool
```

EN · Check the local Gateway ready state.

ES · Comprueba si el Gateway está listo según su estado local.

**Example environment / Entorno:** Native / Nativo.

EN · This is a local state check, not a fresh network test.

ES · Comprueba el estado local, no realiza una prueba de red nueva.

```tripol
import tripol.discord

discord.reset()
show discord.connected()
```

**Expected output / Salida esperada:**

```output
false
```

#### discord.ping

```tripol
func discord.ping() ->int
```

EN · Get the most recent Gateway heartbeat round-trip time in milliseconds.

ES · Obtiene la última latencia de heartbeat del Gateway en milisegundos.

**Example environment / Entorno:** Native / Nativo.

EN · Returns -1 until a heartbeat acknowledgement is recorded.

ES · Devuelve -1 hasta que se registra una confirmación de heartbeat.

```tripol
import tripol.discord

discord.reset()
show discord.ping()
```

**Expected output / Salida esperada:**

```output
-1
```

#### discord.identify_payload

```tripol
func discord.identify_payload(intents=33281) ->string
```

EN · Build the Gateway identification JSON, including the private token.

ES · Construye el JSON de identificación del Gateway, que incluye el token privado.

**Example environment / Entorno:** Native / Nativo.

EN · Advanced helper. The payload contains the token: never print, log or share it. run() calls this internally. Supported intent sets are 33281 for guild text commands and 1 for GUILDS only.

ES · Función avanzada. El resultado contiene el token: nunca lo imprimas, registres ni compartas. run() lo utiliza internamente. Admite 33281 para comandos de texto y 1 para solo GUILDS.

```tripol
import tripol.discord

discord.login_env()
payload = discord.identify_payload()
show len(payload) > 0
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.heartbeat_payload

```tripol
func discord.heartbeat_payload(sequence:int) ->string
```

EN · Build the JSON heartbeat for a Gateway sequence number.

ES · Construye el JSON de heartbeat para un número de secuencia.

**Example environment / Entorno:** Native / Nativo.

EN · Advanced protocol helper; run() sends heartbeats automatically.

ES · Función avanzada del protocolo; run() envía heartbeats automáticamente.

```tripol
import tripol.discord

show discord.heartbeat_payload(7)
show discord.heartbeat_payload(-1)
```

**Expected output / Salida esperada:**

```output
{"op":1,"d":7}
{"op":1,"d":null}
```

#### discord.event_channel

```tripol
func discord.event_channel(event:string) ->string
```

EN · Extract the channel ID of a MESSAGE_CREATE Gateway event and apply the channel filter.

ES · Extrae el ID de canal de un evento Gateway MESSAGE_CREATE y aplica el filtro de canal.

**Example environment / Entorno:** Native / Nativo.

```tripol
import tripol.discord

event = "{\"op\":0,\"t\":\"MESSAGE_CREATE\",\"d\":{\"channel_id\":\"123\",\"content\":\"!hola\",\"author\":{\"bot\":false}}}"
show discord.event_channel(event)
```

**Expected output / Salida esperada:**

```output
123
```

#### discord.gateway_reply

```tripol
func discord.gateway_reply(event:string) ->string
```

EN · Resolve a registered reply from a Gateway event without opening a connection.

ES · Busca la respuesta registrada para un evento Gateway sin abrir una conexión.

**Example environment / Entorno:** Native / Nativo.

EN · Ignores bots, webhooks and events outside the configured channel filter.

ES · Ignora bots, webhooks y eventos fuera del filtro de canal.

```tripol
import tripol.discord

discord.reply("!hola", "Hola!")
event = "{\"op\":0,\"t\":\"MESSAGE_CREATE\",\"d\":{\"channel_id\":\"123\",\"content\":\"!hola\",\"author\":{\"bot\":false}}}"
show discord.gateway_reply(event)
```

**Expected output / Salida esperada:**

```output
Hola!
```

#### discord.ignore_message

```tripol
func discord.ignore_message(message:Message) ->string
```

EN · Return an empty response for the default message handler.

ES · Devuelve texto vacío para el manejador predeterminado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

m = discord.Message("","","123","456")
show discord.ignore_message(m) == ""
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.event_id

```tripol
func discord.event_id(raw:string) ->string
```

EN · Extract a numeric Discord ID from a quoted JSON value.

ES · Extrae un ID numérico de Discord a partir de un valor JSON entre comillas.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.event_id("\"123\"")
```

**Expected output / Salida esperada:**

```output
123
```

#### discord.dispatch_message

```tripol
func discord.dispatch_message(event:string,handler:func(Message)->string) ->string
```

EN · Validate a MESSAGE_CREATE event and invoke a typed message callback.

ES · Valida un evento MESSAGE_CREATE y ejecuta un callback tipado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

func answer(m:discord.Message)->string {
    if m.matches("hola") {return m.reply("¡Hola, " + m.author_id + "!")}
    return ""
}
show discord.dispatch_message("{\"op\":0,\"t\":\"MESSAGE_CREATE\",\"d\":{\"channel_id\":\"123\",\"content\":\"hola\",\"author\":{\"id\":\"456\"}}}", &answer)
```

**Expected output / Salida esperada:**

```output
¡Hola, 456!
```

#### discord.run

```tripol
func discord.run(intents=33281) ->int
```

EN · Start the bot and keep it connected to Discord to answer registered commands.

ES · Inicia el bot y lo mantiene conectado a Discord para responder comandos registrados.

**Example environment / Entorno:** Native / Nativo.

EN · Windows and Linux x86-64. Set DISCORD_TOKEN and enable Message Content Intent for text commands. Linux supports bounded reconnect and Resume.

ES · Windows y Linux x86-64. Configura DISCORD_TOKEN y activa Message Content Intent para comandos de texto. Linux admite reconexión acotada y Resume.

```tripol
import tripol.discord

discord.login_env()
discord.status("online")
discord.activity("TRIPOL")
discord.reply("!hola", "Hola!")
discord.run()
```

#### discord.run_handler

```tripol
func discord.run_handler(handler:func(Message)->string,intents=33281) ->int
```

EN · Run the configured Gateway with a typed message handler.

ES · Ejecuta el Gateway configurado con un manejador de mensajes tipado.

**Example environment / Entorno:** Native / Nativo.

EN · Run on Windows or Linux x86-64 with DISCORD_TOKEN configured.

ES · Ejecuta en Windows o Linux x86-64 con DISCORD_TOKEN configurado.

```tripol
import tripol.discord

func answer(m:discord.Message)->string {
    if m.matches("hola") {return m.reply("¡Hola, " + m.author_id + "!")}
    return ""
}
discord.login_env()
discord.run_handler(&answer)
```

#### discord.run_session

```tripol
func discord.run_session(handler:func(Message)->string,intents:int,keys:string_list,handlers:list[func(Interaction)->string]) ->int
```

EN · Run a configured Gateway with a message and interaction registry.

ES · Ejecuta un Gateway con sus manejadores de mensajes e interacciones.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an authorized Discord bot and a native run on Linux or Windows.

ES · Requiere un bot autorizado de Discord y ejecución nativa en Linux o Windows.

```tripol
import tripol.discord

discord.login_env()
discord.run_session(&discord.ignore_message,1,string_list(),discord.empty_interactions())
```

#### discord.bot

```tripol
func discord.bot() ->Bot
```

EN · Create a bot with its own command table and presence settings.

ES · Crea un bot con su propia tabla de comandos y configuración de presencia.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline on native TRIPOL and Web Engine R3.

ES · Funciona sin conexión en TRIPOL nativo y Web Engine R3.

```tripol
import tripol.discord

bot = discord.bot()
bot.command("hola", "¡Hola!")
show bot.preview("hola")
```

**Expected output / Salida esperada:**

```output
¡Hola!
```

#### discord.ignore_gateway_event

```tripol
func discord.ignore_gateway_event(event:GatewayEvent) ->bool
```

EN · Return false for an event without an active handler.

ES · Devuelve false si un evento carece de manejador activo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

event=discord.GatewayEvent("MESSAGE_DELETE",8,"321","123","","{\"id\":\"999\"}")
show discord.ignore_gateway_event(event)
```

**Expected output / Salida esperada:**

```output
false
```

#### discord.events

```tripol
func discord.events() ->GatewayEvents
```

EN · Create an independent registry for Gateway events and intents.

ES · Crea un registro independiente para eventos e intents del Gateway.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

registry=discord.events()
show registry.intent_mask()
```

**Expected output / Salida esperada:**

```output
1
```

#### discord.gateway_intent

```tripol
func discord.gateway_intent(name:string) ->int
```

EN · Look up the bit index of an official Gateway intent.

ES · Consulta la posición del bit de un intent oficial del Gateway.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.gateway_intent("GUILD_MEMBERS")
```

**Expected output / Salida esperada:**

```output
1
```

#### discord.gateway_event_name

```tripol
func discord.gateway_event_name(name:string) ->string
```

EN · Translate a member alias or validate an uppercase dispatch name.

ES · Traduce un alias de miembros o valida un nombre de evento en mayúsculas.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.gateway_event_name("member_join")
```

**Expected output / Salida esperada:**

```output
GUILD_MEMBER_ADD
```

#### discord.deliver_gateway_event

```tripol
func discord.deliver_gateway_event(event:string,name:string,handler:func(GatewayEvent)->bool) ->bool
```

EN · Invoke a typed handler for a matching Gateway dispatch.

ES · Ejecuta un callback tipado para un evento del Gateway que coincide.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

func ready(event:discord.GatewayEvent)->bool {return event.name=="READY"}
show discord.deliver_gateway_event("{\"op\":0,\"t\":\"READY\",\"s\":1,\"d\":{}}","READY",&ready)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.embed

```tripol
func discord.embed() ->Embed
```

EN · Create an empty Discord embed builder.

ES · Crea un constructor de embeds de Discord vacío.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline on native TRIPOL and Web Engine R3.

ES · Funciona sin conexión en TRIPOL nativo y Web Engine R3.

```tripol
import tripol.discord

embed = discord.embed()
embed.title("Bienvenido")
show embed.payload()
```

**Expected output / Salida esperada:**

```output
{"embeds":[{"title":"Bienvenido"}],"allowed_mentions":{"parse":[]}}
```

#### discord.rgb_color

```tripol
func discord.rgb_color(value:string) ->int
```

EN · Convert a #RRGGBB color into its RGB integer.

ES · Convierte un color #RRGGBB a su entero RGB.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.rgb_color("#FFFFFF")
```

**Expected output / Salida esperada:**

```output
16777215
```

#### discord.attachment_name_valid

```tripol
func discord.attachment_name_valid(filename:string) ->bool
```

EN · Check the filename used by a Discord attachment reference.

ES · Valida el nombre utilizado en una referencia a un adjunto de Discord.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.attachment_name_valid("report.txt")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.attachment_url

```tripol
func discord.attachment_url(filename:string) ->string
```

EN · Build a reference to a file uploaded in the same message.

ES · Crea una referencia a un archivo adjunto al mismo mensaje.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.attachment_url("report.txt")
```

**Expected output / Salida esperada:**

```output
attachment://report.txt
```

#### discord.attachment_media_url

```tripol
func discord.attachment_media_url(value:string) ->bool
```

EN · Accept an HTTP URL or a valid message attachment reference.

ES · Valida una URL HTTP o una referencia a un archivo adjunto.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.attachment_media_url("attachment://report.txt")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.upload_envelope

```tripol
func discord.upload_envelope(payload:string,paths:string_list) ->string
```

EN · Serialize a payload and a list of paths for the launcher.

ES · Serializa un payload y una lista de rutas para el lanzador.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.upload_envelope("{}",list(["report.txt"]))
```

**Expected output / Salida esperada:**

```output
{"payload":{},"files":["report.txt"]}
```

#### discord.send_attachments

```tripol
func discord.send_attachments(channel_id:string,payload:string,paths:string_list) ->string
```

EN · Stream files and a Discord message payload to a channel.

ES · Envía archivos y el payload de un mensaje a un canal.

**Example environment / Entorno:** Native / Nativo.

EN · Multipart uploads use the native Windows or Linux launcher.

ES · Los envíos multipart usan el lanzador nativo de Windows o Linux.

```tripol
import tripol.discord

show discord.send_attachments("123",discord.interaction_message("Informe"),list(["report.txt"]))
```

#### discord.media_url

```tripol
func discord.media_url(value:string) ->bool
```

EN · Validate the HTTP and HTTPS URL format supported by Discord builders.

ES · Valida el formato HTTP y HTTPS admitido por los constructores de Discord.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.media_url("https://example.org/image.png")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.components

```tripol
func discord.components() ->Components
```

EN · Create a Components V2 message builder.

ES · Crea un constructor de mensajes Components V2.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

layout = discord.components()
layout.text("Hola")
show layout.payload()
```

**Expected output / Salida esperada:**

```output
{"flags":32768,"components":[{"type":10,"content":"Hola"}],"allowed_mentions":{"parse":[]}}
```

#### discord.container

```tripol
func discord.container(color="#FFFFFF") ->Components
```

EN · Create a Components V2 panel with an accent color.

ES · Crea un panel Components V2 con color de acento.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

panel=discord.container("#FFFFFF")
show panel.text("Hola")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.interaction_message

```tripol
func discord.interaction_message(content:string,ephemeral=false) ->string
```

EN · Build a text message for edits or follow-ups, with mentions disabled.

ES · Prepara un mensaje de texto para edición o seguimiento con las menciones desactivadas.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.interaction_message("Hola", true)
```

**Expected output / Salida esperada:**

```output
{"content":"Hola","flags":64,"allowed_mentions":{"parse":[]}}
```

#### discord.cancel_http

```tripol
func discord.cancel_http(receipt:int) ->bool
```

EN · Cancel an upstream request owned by a deferred Discord reply.

ES · Cancela la petición de una respuesta diferida de Discord.

**Example environment / Entorno:** Native / Nativo.

EN · Use the native launcher for a real receipt. Calling with 0 returns false.

ES · Usa el lanzador nativo para un recibo real. Con 0 devuelve false.

```tripol
import tripol.discord

show discord.cancel_http(0)
```

**Expected output / Salida esperada:**

```output
false
```

#### discord.interaction_option

```tripol
func discord.interaction_option(data:string,name:string,focused=false) ->string
```

EN · Read the JSON object for a named or focused option, including within a subcommand.

ES · Lee el objeto JSON de una opción o del campo activo, incluso dentro de un subcomando.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.interaction_option("{\"type\":1,\"name\":\"order\",\"options\":[{\"type\":2,\"name\":\"drinks\",\"options\":[{\"type\":1,\"name\":\"find\",\"options\":[{\"name\":\"query\",\"type\":3,\"value\":\"ca\",\"focused\":true}]}]}]}","",true)
```

**Expected output / Salida esperada:**

```output
{"name":"query","type":3,"value":"ca","focused":true}
```

#### discord.first_command_option

```tripol
func discord.first_command_option(data:string) ->string
```

EN · Read the first option object in interaction or subcommand data.

ES · Lee el primer objeto de opción en los datos de una interacción o subcomando.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.first_command_option("{\"type\":1,\"name\":\"order\",\"options\":[{\"type\":2,\"name\":\"drinks\",\"options\":[{\"type\":1,\"name\":\"find\",\"options\":[{\"name\":\"query\",\"type\":3,\"value\":\"ca\",\"focused\":true}]}]}]}")
```

**Expected output / Salida esperada:**

```output
{"type":2,"name":"drinks","options":[{"type":1,"name":"find","options":[{"name":"query","type":3,"value":"ca","focused":true}]}]}
```

#### discord.ignore_interaction

```tripol
func discord.ignore_interaction(context:Interaction) ->string
```

EN · Return an empty response for an unused callback.

ES · Devuelve texto vacío para un callback sin respuesta.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.Interaction(3,"hola","123","456","789","123","567","{\"values\":[\"42\",\"43\"]}",true)
show discord.ignore_interaction(ctx)==""
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.empty_interactions

```tripol
func discord.empty_interactions() ->list[func(Interaction)->string]
```

EN · Create an empty typed list for interaction handlers.

ES · Crea una lista tipada vacía para callbacks de interacción.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

handlers=discord.empty_interactions()
show handlers.size()
```

**Expected output / Salida esperada:**

```output
0
```

#### discord.interaction_selector

```tripol
func discord.interaction_selector(event:string) ->string
```

EN · Read the dispatch key from an interaction event.

ES · Lee la clave de despacho de un evento de interacción.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.interaction_selector("{\"op\":0,\"t\":\"INTERACTION_CREATE\",\"d\":{\"id\":\"123\",\"token\":\"fixture-token\",\"type\":2,\"data\":{\"type\":1,\"name\":\"hola\",\"options\":[{\"type\":3,\"name\":\"text\",\"value\":\"Ana\"}]}}}")
```

**Expected output / Salida esperada:**

```output
s"hola"/
```

#### discord.interaction_key_end

```tripol
func discord.interaction_key_end(key:string) ->int
```

EN · Locate the start of a command route’s guild suffix.

ES · Localiza dónde comienza el sufijo de servidor en una ruta de comando.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.interaction_key_end("ushow/321")
```

**Expected output / Salida esperada:**

```output
5
```

#### discord.interaction_matches

```tripol
func discord.interaction_matches(key:string,selector:string) ->bool
```

EN · Compare a registered key with a Discord interaction selector.

ES · Compara una clave registrada con el selector de un evento.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.interaction_matches("shola", "s\"hola\"")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.interaction_context

```tripol
func discord.interaction_context(payload:string,key:string) ->Interaction
```

EN · Build an offline interaction context from the event data and a dispatch key.

ES · Crea un contexto de interacción sin conexión a partir de los datos del evento y una clave de despacho.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":2,\"id\":\"123\"}","shola")
show ctx.id,ctx.name
```

**Expected output / Salida esperada:**

```output
123 hola
```

#### discord.dispatch_interaction

```tripol
func discord.dispatch_interaction(event:string,key:string,handler:func(Interaction)->string) ->string
```

EN · Invoke a typed callback and build its initial response.

ES · Ejecuta el callback tipado y construye su respuesta inicial.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

func answer(ctx:discord.Interaction)->string {return ctx.reply("Hola, "+ctx.option_text("text"),true)}
show discord.dispatch_interaction("{\"op\":0,\"t\":\"INTERACTION_CREATE\",\"d\":{\"id\":\"123\",\"token\":\"fixture-token\",\"type\":2,\"data\":{\"type\":1,\"name\":\"hola\",\"options\":[{\"type\":3,\"name\":\"text\",\"value\":\"Ana\"}]}}}","shola",&answer)
```

**Expected output / Salida esperada:**

```output
{"type":4,"data":{"content":"Hola, Ana","flags":64,"allowed_mentions":{"parse":[]}}}
```

#### discord.deliver_interaction

```tripol
func discord.deliver_interaction(event:string,key:string,handler:func(Interaction)->string,policy="") ->bool
```

EN · Send the returned response to the interaction callback endpoint.

ES · Envía la respuesta devuelta al endpoint de la interacción.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an authorized Discord bot and a native run on Linux or Windows.

ES · Requiere un bot autorizado de Discord y ejecución nativa en Linux o Windows.

```tripol
import tripol.discord

func answer(ctx:discord.Interaction)->string {return ctx.reply("Hola, "+ctx.option_text("text"),true)}
discord.deliver_interaction("{\"op\":0,\"t\":\"INTERACTION_CREATE\",\"d\":{\"id\":\"123\",\"token\":\"fixture-token\",\"type\":2,\"data\":{\"type\":1,\"name\":\"hola\",\"options\":[{\"type\":3,\"name\":\"text\",\"value\":\"Ana\"}]}}}","shola",&answer)
```

#### discord.slash_name

```tripol
func discord.slash_name(name:string) ->bool
```

EN · Validate the supported slash name syntax.

ES · Valida la sintaxis admitida para un nombre slash.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.slash_name("hola-2")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.permissions_bitset_valid

```tripol
func discord.permissions_bitset_valid(value:string) ->bool
```

EN · Check the canonical decimal format of a permission bitset.

ES · Comprueba el formato decimal canónico de una máscara de permisos.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.permissions_bitset_valid("8192")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.permission_index

```tripol
func discord.permission_index(name:string) ->int
```

EN · Find the bit index of a named Discord permission.

ES · Obtén el índice del bit de un permiso de Discord.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.permission_index("manage_messages")
```

**Expected output / Salida esperada:**

```output
13
```

#### discord.command_permission_payload

```tripol
func discord.command_permission_payload(default_permissions:string) ->string
```

EN · Serialize default application command permissions.

ES · Serializa los permisos predeterminados de un comando de aplicación.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.command_permission_payload("8192")
```

**Expected output / Salida esperada:**

```output
,"default_member_permissions":"8192"
```

#### discord.cooldown_bucket

```tripol
func discord.cooldown_bucket(command:string,scope:string,subject="",guild_id="") ->CooldownBucket
```

EN · Select a cooldown record by command, scope and subject.

ES · Selecciona un cooldown por comando, ámbito y sujeto.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

bucket=discord.cooldown_bucket("work","user","456")
show bucket.remaining()
```

#### discord.slash_is_current

```tripol
func discord.slash_is_current(remote:string,definition:string) ->bool
```

EN · Compare a local slash definition with the remote command array.

ES · Compara una definición slash local con el arreglo remoto.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.slash_is_current("[{\"name\":\"hola\",\"description\":\"Saluda\",\"type\":1}]","{\"name\":\"hola\",\"description\":\"Saluda\",\"type\":1}")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.sync_slash_commands

```tripol
func discord.sync_slash_commands(specs:string_list,guilds:string_list) ->bool
```

EN · Synchronize application commands in the specified scopes.

ES · Sincroniza comandos de aplicación en los ámbitos indicados.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an authorized Discord bot and a native run on Linux or Windows.

ES · Requiere un bot autorizado de Discord y ejecución nativa en Linux o Windows.

```tripol
import tripol.discord

discord.login_env()
specs=string_list(["{\"name\":\"hola\",\"description\":\"Saluda\",\"type\":1}"])
show discord.sync_slash_commands(specs,string_list([""]))
```

#### discord.interaction_values

```tripol
func discord.interaction_values(values:string) ->string_list
```

EN · Decode a list of selected string values.

ES · Decodifica una lista de valores de texto seleccionados.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

values=discord.interaction_values("[\"Ada\"]")
show values[0]
```

**Expected output / Salida esperada:**

```output
Ada
```

#### discord.modal_field_value

```tripol
func discord.modal_field_value(node:string,id:string,property:string,depth:int) ->string
```

EN · Find a property in a submitted modal component by custom ID.

ES · Busca una propiedad de un campo entregado por su ID.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.Interaction(5,"hola","123","456","789","123","567","{\"components\":[{\"type\":18,\"component\":{\"custom_id\":\"topic\",\"value\":\"Hola\"}},{\"type\":18,\"component\":{\"custom_id\":\"file\",\"values\":[\"42\"]}}]}",false)
show discord.modal_field_value(ctx.data_json,"topic","value",0)
```

**Expected output / Salida esperada:**

```output
"Hola"
```

#### discord.modal

```tripol
func discord.modal(id:string,title:string) ->Modal
```

EN · Create a modal with a custom ID and a title.

ES · Crea un formulario con ID y título.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

form=discord.modal("sample","Cuéntanos")
form.text("topic","Tema")
show len(form.payload())>0
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.select

```tripol
func discord.select(id:string,kind="string",minimum=1,maximum=1) ->Select
```

EN · Create a String, User, Role, Mentionable or Channel Select.

ES · Crea un selector de texto, usuario, rol, mencionable o canal.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

menu=discord.select("choice","string",0,1)
menu.option("Azul","b")
show len(menu.payload())>0
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.timestamp_valid

```tripol
func discord.timestamp_valid(value:string) ->bool
```

EN · Validate a calendar date and time with an RFC 3339 offset.

ES · Valida una fecha con zona horaria RFC 3339.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.timestamp_valid("2028-02-29T10:15:30Z")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.embeds

```tripol
func discord.embeds() ->Embeds
```

EN · Create a batch of up to ten traditional embeds.

ES · Crea un lote de hasta diez embeds tradicionales.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

e=discord.embed()
e.title("Hola")
batch=discord.embeds()
batch.add(e)
show len(batch.payload())>0
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.slash_options

```tripol
func discord.slash_options() ->SlashOptions
```

EN · Create a builder for flat application command options.

ES · Crea un constructor de opciones planas para comandos.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

opts=discord.slash_options()
show opts.payload()
```

**Expected output / Salida esperada:**

```output
[]
```

#### discord.command_choices

```tripol
func discord.command_choices() ->CommandChoices
```

EN · Create a typed choice list for a command or autocomplete callback.

ES · Crea una lista tipada de elecciones para un comando o autocompletado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

choices=discord.command_choices()
show choices.payload()
```

**Expected output / Salida esperada:**

```output
[]
```

#### discord.slash_number_signature

```tripol
func discord.slash_number_signature(value:string) ->string
```

EN · Normalize equivalent Discord number spellings for command sync.

ES · Normaliza representaciones equivalentes de números para sincronizar comandos.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.slash_number_signature("1.250")==discord.slash_number_signature("125e-2")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.slash_choice_signature

```tripol
func discord.slash_choice_signature(choices:string) ->string
```

EN · Normalize a Discord choice list for comparison when syncing commands.

ES · Normaliza una lista de elecciones para compararla al sincronizar comandos.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.slash_choice_signature("[{\"value\":10,\"name\":\"D\\u00edez\"}]")
```

**Expected output / Salida esperada:**

```output
"Díez":1e1;
```

#### discord.slash_option_signature

```tripol
func discord.slash_option_signature(options:string,depth=0) ->string
```

EN · Normalize supported slash option fields for comparison.

ES · Normaliza los campos de opciones slash para compararlos.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

opts=discord.slash_options()
opts.add("text","Nombre","string",true)
show len(discord.slash_option_signature(opts.payload()))>0
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.file_types_payload

```tripol
func discord.file_types_payload(types:string_list) ->string
```

EN · Serialize attachment extension filters.

ES · Serializa filtros por extensión de adjuntos.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.file_types_payload(list(["image",".pdf"]))
```

**Expected output / Salida esperada:**

```output
["image",".pdf"]
```

#### discord.emoji_payload

```tripol
func discord.emoji_payload(emoji:string) ->string
```

EN · Serialize a Unicode, custom or animated Discord emoji.

ES · Serializa un emoji Unicode, personalizado o animado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.emoji_payload("✅")
```

**Expected output / Salida esperada:**

```output
{"name":"✅"}
```

#### discord.button_row

```tripol
func discord.button_row() ->Buttons
```

EN · Create a row of up to five buttons.

ES · Crea una fila de hasta cinco botones.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

buttons=discord.button_row()
buttons.button("Aceptar","confirm",1)
layout=discord.components()
show layout.row(buttons)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.button_style

```tripol
func discord.button_style(name:string) ->int
```

EN · Look up a custom button style by name.

ES · Consulta un estilo de botón por nombre.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.button_style("primary")
```

**Expected output / Salida esperada:**

```output
1
```

#### discord.guild

```tripol
func discord.guild(id:string) ->Guild
```

EN · Build a typed server reference from its ID.

ES · Crea una referencia tipada a un servidor por su ID.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

server=discord.guild("123")
show server.id
```

**Expected output / Salida esperada:**

```output
123
```

#### discord.role_payload

```tripol
func discord.role_payload(name:string,permissions:string,color:string) ->string
```

EN · Build a role update with only the supplied fields.

ES · Genera una actualización de rol con los campos indicados.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.role_payload("Reviewer","0","#FFFFFF")
```

**Expected output / Salida esperada:**

```output
{"name":"Reviewer","permissions":"0","colors":{"primary_color":16777215}}
```

#### discord.post_message

```tripol
func discord.post_message(channel_id:string,content:string) ->string
```

EN · Post a text message with mentions disabled and return its ID.

ES · Envía un mensaje con las menciones desactivadas y devuelve su ID.

**Example environment / Entorno:** Native / Nativo.

EN · Run with an authorized Discord application on Linux or Windows.

ES · Ejecuta con una aplicación de Discord autorizada en Linux o Windows.

```tripol
import tripol.discord

show discord.post_message("123","Hola")
```

#### discord.channel_ref

```tripol
func discord.channel_ref(id:string) ->Channel
```

EN · Create a typed reference to a Discord channel by ID.

ES · Crea una referencia tipada a un canal de Discord por ID.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.id()
```

**Expected output / Salida esperada:**

```output
123
```

#### discord.webhook_ref

```tripol
func discord.webhook_ref(id:string,credential="") ->Webhook
```

EN · Create a typed webhook reference without contacting Discord.

ES · Crea una referencia tipada de webhook sin contactar con Discord.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

hook=discord.webhook_ref("901")
show hook.id()
```

**Expected output / Salida esperada:**

```output
901
```

#### discord.invite_path

```tripol
func discord.invite_path(code:string) ->string
```

EN · Build a Discord API path from a validated invitation code.

ES · Construye una ruta de Discord a partir de un código de invitación válido.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.invite_path("sample")
```

**Expected output / Salida esperada:**

```output
/api/v10/invites/sample
```

#### discord.invite_info

```tripol
func discord.invite_info(code:string,counts=false) ->string
```

EN · Read information and expiration for an invitation.

ES · Consulta los datos y la caducidad de una invitación.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

show discord.invite_info("sample",true)
```

#### discord.revoke_invite

```tripol
func discord.revoke_invite(code:string) ->bool
```

EN · Delete a Discord invitation code.

ES · Elimina un código de invitación de Discord.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

show discord.revoke_invite("sample")
```

#### discord.archive_minutes

```tripol
func discord.archive_minutes(duration:string) ->int
```

EN · Convert a named Discord thread archive period to minutes.

ES · Convierte en minutos un periodo de archivado con nombre.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

show discord.archive_minutes("day")
```

**Expected output / Salida esperada:**

```output
1440
```

#### discord.forum_tags

```tripol
func discord.forum_tags() ->ForumTags
```

EN · Construct the replacement set for available forum labels.

ES · Construye el conjunto de sustitución de las etiquetas disponibles.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

tags=discord.forum_tags()
tags.tag("Ideas","",false,"✅")
show tags.payload()
```

**Expected output / Salida esperada:**

```output
[{"name":"Ideas","moderated":false,"emoji_name":"✅"}]
```

#### discord.Message.matches

```tripol
func discord.Message.matches(content:string) ->bool
```

EN · Compare the decoded message content with exact UTF-8 text.

ES · Compara el contenido decodificado del mensaje con texto UTF-8 exacto.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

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

**Expected output / Salida esperada:**

```output
¡Hola, 456!
```

#### discord.Message.reply

```tripol
func discord.Message.reply(content:string) ->string
```

EN · Validate and return the message a handler wants to send.

ES · Valida y devuelve el mensaje que quiere enviar el manejador.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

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

**Expected output / Salida esperada:**

```output
¡Hola, 456!
```

#### discord.Bot.prefix

```tripol
func discord.Bot.prefix(value:string) ->bool
```

EN · Set the command prefix. The initial prefix is empty.

ES · Define el prefijo del comando. El prefijo inicial está vacío.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Up to 32 UTF-8 bytes.

ES · Hasta 32 bytes UTF-8.

```tripol
import tripol.discord

bot = discord.bot()
bot.command("hola", "¡Hola!")
bot.prefix("!")
show bot.preview("!hola")
```

**Expected output / Salida esperada:**

```output
¡Hola!
```

#### discord.Bot.status

```tripol
func discord.Bot.status(value:string) ->bool
```

EN · Set the initial presence to online, idle, dnd or invisible.

ES · Define la presencia inicial como online, idle, dnd o invisible.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

bot = discord.bot()
show bot.status("idle")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Bot.activity

```tripol
func discord.Bot.activity(value:string) ->bool
```

EN · Set the activity text shown in the initial presence.

ES · Define el texto de actividad de la presencia inicial.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Up to 128 UTF-8 bytes.

ES · Hasta 128 bytes UTF-8.

```tripol
import tripol.discord

bot = discord.bot()
show bot.activity("Programando en TRIPOL")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Bot.command

```tripol
func discord.Bot.command(name:string,response:string) ->bool
```

EN · Register an exact text command or replace its reply.

ES · Registra un comando de texto exacto o sustituye su respuesta.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Up to 16 names. Names and replies accept 1–96 and 1–512 UTF-8 bytes, respectively.

ES · Hasta 16 nombres. Los nombres y las respuestas aceptan 1–96 y 1–512 bytes UTF-8, respectivamente.

```tripol
import tripol.discord

bot = discord.bot()
bot.command("ping", "Pong!")
show bot.preview("ping")
```

**Expected output / Salida esperada:**

```output
Pong!
```

#### discord.Bot.preview

```tripol
func discord.Bot.preview(content:string) ->string
```

EN · Look up an exact reply locally, with the configured prefix.

ES · Busca la respuesta exacta localmente con el prefijo configurado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline on native TRIPOL and Web Engine R3.

ES · Funciona sin conexión en TRIPOL nativo y Web Engine R3.

```tripol
import tripol.discord

bot = discord.bot()
bot.command("ping", "Pong!")
show bot.preview("ping"), bot.preview("other") == ""
```

**Expected output / Salida esperada:**

```output
Pong! true
```

#### discord.Bot.on_message

```tripol
func discord.Bot.on_message(handler:func(Message)->string) ->bool
```

EN · Register a typed callback for messages that do not match fixed commands.

ES · Registra un callback tipado para mensajes que no coinciden con comandos fijos.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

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

**Expected output / Salida esperada:**

```output
¡Hola, 456!
```

#### discord.Bot.preview_event

```tripol
func discord.Bot.preview_event(event:string) ->string
```

EN · Dispatch an example Gateway event offline.

ES · Procesa sin conexión un evento de ejemplo del Gateway.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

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

**Expected output / Salida esperada:**

```output
¡Hola, 456!
```

#### discord.Bot.start

```tripol
func discord.Bot.start() ->int
```

EN · Start a blocking Gateway session. Set Message Content Intent when using text commands.

ES · Inicia una sesión Gateway bloqueante. Activa Message Content Intent al usar comandos de texto.

**Example environment / Entorno:** Native / Nativo.

EN · Run on Windows or Linux x86-64 with DISCORD_TOKEN configured.

ES · Ejecuta en Windows o Linux x86-64 con DISCORD_TOKEN configurado.

```tripol
import tripol.discord

bot = discord.bot()
bot.command("hola", "¡Hola!")
bot.start()
```

#### discord.Bot.start_with_events

```tripol
func discord.Bot.start_with_events(registry:GatewayEvents) ->int
```

EN · Start a native bot and its Gateway event registry.

ES · Inicia un bot nativo y su registro de eventos del Gateway.

**Example environment / Entorno:** Native / Nativo.

EN · Run with an authorized Discord application on Linux or Windows.

ES · Ejecuta con una aplicación de Discord autorizada en Linux o Windows.

```tripol
import tripol.discord

func ready(event:discord.GatewayEvent)->bool {return event.name=="READY"}
registry=discord.events()
registry.on("READY",&ready)
bot=discord.bot()
bot.start_with_events(registry)
```

#### discord.GatewayEvent.field

```tripol
func discord.GatewayEvent.field(name:string) ->string
```

EN · Read a property of the event body as raw JSON.

ES · Lee una propiedad del cuerpo del evento como JSON.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

event=discord.GatewayEvent("MESSAGE_DELETE",8,"321","123","","{\"id\":\"999\"}")
show event.field("id")
```

**Expected output / Salida esperada:**

```output
"999"
```

#### discord.GatewayEvents.intent

```tripol
func discord.GatewayEvents.intent(name:string) ->bool
```

EN · Enable a named Gateway intent in the registry.

ES · Activa un intent del Gateway por nombre.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

registry=discord.events()
show registry.intent("GUILD_MESSAGE_REACTIONS")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.GatewayEvents.intent_mask

```tripol
func discord.GatewayEvents.intent_mask() ->int
```

EN · Read the bit mask to identify with the registry intents.

ES · Lee la máscara de bits configurada en el registro.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

registry=discord.events()
registry.intent("GUILD_MEMBERS")
show registry.intent_mask()
```

**Expected output / Salida esperada:**

```output
3
```

#### discord.GatewayEvents.on

```tripol
func discord.GatewayEvents.on(name:string,handler:func(GatewayEvent)->bool) ->bool
```

EN · Register or replace the typed callback for a Gateway event.

ES · Registra o reemplaza el callback tipado de un evento del Gateway.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

func ready(event:discord.GatewayEvent)->bool {return event.name=="READY"}
registry=discord.events()
show registry.on("READY",&ready)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.GatewayEvents.on_http

```tripol
func discord.GatewayEvents.on_http(name:string,handler:func(GatewayEvent)->bool) ->bool
```

EN · Register a callback for a background HTTP response.

ES · Registra un callback para una respuesta HTTP en segundo plano.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an authorized private Discord server and the native launcher.

ES · Requiere un servidor privado autorizado y el lanzador nativo.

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

#### discord.GatewayEvents.on_http_delivery

```tripol
func discord.GatewayEvents.on_http_delivery(name:string,handler:func(GatewayEvent)->bool) ->bool
```

EN · Register a status callback for a queued edit.

ES · Registra un callback para el estado de una edición encolada.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Run offline.

ES · Funciona sin conexión.

```tripol
import tripol.discord

func delivered(event) {event.http_delivered()}
events=discord.events()
show events.on_http_delivery("status",delivered)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.GatewayEvents.preview

```tripol
func discord.GatewayEvents.preview(event:string) ->bool
```

EN · Dispatch a fixture through the registry without live credentials.

ES · Despacha un evento de prueba en el registro sin credenciales.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

func ready(event:discord.GatewayEvent)->bool {return event.name=="READY"}
registry=discord.events()
registry.on("READY",&ready)
show registry.preview("{\"op\":0,\"t\":\"READY\",\"s\":1,\"d\":{}}")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Embed.title

```tripol
func discord.Embed.title(value:string) ->bool
```

EN · Set an embed title of up to 256 UTF-8 bytes.

ES · Define un título de hasta 256 bytes UTF-8.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

embed = discord.embed()
show embed.title("Ayuda")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Embed.description

```tripol
func discord.Embed.description(value:string) ->bool
```

EN · Set an embed description of up to 512 UTF-8 bytes.

ES · Define una descripción de hasta 512 bytes UTF-8.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

embed = discord.embed()
show embed.description("Escribe !hola")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Embed.footer

```tripol
func discord.Embed.footer(value:string,icon_url="") ->bool
```

EN · Set a footer of up to 512 UTF-8 bytes.

ES · Define un pie de hasta 512 bytes UTF-8.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

embed = discord.embed()
show embed.footer("TRIPOL")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Embed.color

```tripol
func discord.Embed.color(value:string) ->bool
```

EN · Set the RGB accent as six hex digits preceded by #.

ES · Define el color RGB con seis dígitos hexadecimales precedidos por #.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

embed = discord.embed()
show embed.color("#00A0FF")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Embed.url

```tripol
func discord.Embed.url(value:string) ->bool
```

EN · Set the link associated with the title.

ES · Define el enlace del título.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

embed = discord.embed()
show embed.url("https://example.org/")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Embed.image

```tripol
func discord.Embed.image(value:string) ->bool
```

EN · Set the main image.

ES · Define la imagen principal.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

embed = discord.embed()
show embed.image("https://example.org/main.png")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Embed.thumbnail

```tripol
func discord.Embed.thumbnail(value:string) ->bool
```

EN · Set the thumbnail image.

ES · Define la miniatura.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

embed = discord.embed()
show embed.thumbnail("https://example.org/thumb.png")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Embed.field

```tripol
func discord.Embed.field(label:string,value:string,inline=false) ->bool
```

EN · Add one of up to 25 fields. Set inline to true for a compact field.

ES · Añade uno de hasta 25 campos. Usa inline en true para un campo compacto.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Labels accept 1–256 UTF-8 bytes. Values accept 1–512.

ES · Las etiquetas aceptan 1–256 bytes UTF-8. Los valores aceptan 1–512.

```tripol
import tripol.discord

embed = discord.embed()
show embed.field("Versión", "0.31.0", true)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Embed.text_size

```tripol
func discord.Embed.text_size() ->int
```

EN · Count characters subject to the combined embed limit.

ES · Cuenta los caracteres sujetos al límite combinado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

e=discord.embed()
e.title("Hola")
show e.text_size()
```

**Expected output / Salida esperada:**

```output
4
```

#### discord.Embed.entry

```tripol
func discord.Embed.entry() ->string
```

EN · Build a single embed object for a message.

ES · Genera la estructura de un embed para un mensaje.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

e=discord.embed()
e.title("Hola")
show len(e.entry())>0
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Embed.payload

```tripol
func discord.Embed.payload() ->string
```

EN · Generate Discord create-message JSON with mentions disabled.

ES · Genera el JSON de creación de mensajes de Discord con menciones desactivadas.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Requires text or media. A message can include up to 6,000 text characters across embeds.

ES · Requiere texto o medios. Un mensaje admite hasta 6.000 caracteres de texto entre todos sus embeds.

```tripol
import tripol.discord

embed = discord.embed()
embed.title("Hola")
show embed.payload()
```

**Expected output / Salida esperada:**

```output
{"embeds":[{"title":"Hola"}],"allowed_mentions":{"parse":[]}}
```

#### discord.Embed.send

```tripol
func discord.Embed.send(channel_id:string) ->bool
```

EN · Send the embed to a Discord channel over REST.

ES · Envía el embed a un canal de Discord por REST.

**Example environment / Entorno:** Native / Nativo.

EN · Replace 123 with a channel ID. Windows or Linux x86-64, DISCORD_TOKEN and Embed Links permission required.

ES · Sustituye 123 por el ID. Requiere Windows o Linux x86-64, DISCORD_TOKEN y permiso para insertar enlaces.

```tripol
import tripol.discord

embed = discord.embed()
embed.title("Hola")
embed.send("123")
```

#### discord.Embed.send_files

```tripol
func discord.Embed.send_files(channel_id:string,paths:string_list) ->string
```

EN · Publish an embed with its referenced files.

ES · Publica un embed con los archivos a los que hace referencia.

**Example environment / Entorno:** Native / Nativo.

EN · Multipart uploads use the native Windows or Linux launcher.

ES · Los envíos multipart usan el lanzador nativo de Windows o Linux.

```tripol
import tripol.discord

embed=discord.embed()
embed.image(discord.attachment_url("photo.png"))
show embed.send_files("123",list(["photo.png"]))
```

#### discord.Components.append_entry

```tripol
func discord.Components.append_entry(entry:string,weight:int) ->bool
```

EN · Append a pre-serialized entry with a component count.

ES · Añade un componente serializado y su recuento.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Low-level method. Prefer the typed builders for shape validation.

ES · Método de bajo nivel. Usa los constructores tipados para validar la estructura.

```tripol
import tripol.discord

layout = discord.components()
show layout.append_entry("{\"type\":10,\"content\":\"Hola\"}",1)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Components.entries_json

```tripol
func discord.Components.entries_json() ->string
```

EN · Encode the component array for a message or container.

ES · Serializa el arreglo de componentes para un mensaje o contenedor.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

layout = discord.components()
layout.text("Hola")
show layout.entries_json()
```

**Expected output / Salida esperada:**

```output
[{"type":10,"content":"Hola"}]
```

#### discord.Components.append_text

```tripol
func discord.Components.append_text(entry:string,weight:int,characters:int) ->bool
```

EN · Append a serialized entry and account for its Text Display characters.

ES · Inserta un componente serializado y contabiliza su texto.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

layout=discord.components()
show layout.append_text("{\"type\":10,\"content\":\"Hola\"}",1,4)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Components.text

```tripol
func discord.Components.text(content:string) ->bool
```

EN · Add a Text Display within the aggregate 4,000-character budget.

ES · Añade texto dentro del límite total de 4.000 caracteres.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

layout = discord.components()
show layout.text("Bienvenido")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Components.separator

```tripol
func discord.Components.separator(spacing=1,divider=true) ->bool
```

EN · Add a separator with small or large spacing.

ES · Añade un separador con espacio pequeño o grande.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

layout = discord.components()
show layout.separator(2,false)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Components.link

```tripol
func discord.Components.link(label:string,url:string,emoji="",disabled=false) ->bool
```

EN · Add a link button inside an action row.

ES · Añade un botón de enlace dentro de una fila.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

layout = discord.components()
show layout.link("Docs", "https://example.org/docs")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Components.premium

```tripol
func discord.Components.premium(sku_id:string,disabled=false) ->bool
```

EN · Add a purchase button for an application SKU.

ES · Añade un botón de compra para un SKU de la aplicación.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

panel=discord.container()
show panel.premium("123456")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Components.button

```tripol
func discord.Components.button(label:string,custom_id:string,style=1,emoji="",disabled=false) ->bool
func discord.Components.button(label:string,custom_id:string,style:string,emoji="",disabled=false) ->bool
```

EN · Add a button with a unique custom ID inside an action row.

ES · Añade un botón con un ID único dentro de una fila.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Register a callback for the same custom ID with bot.on_button.

ES · Registra un callback para el mismo ID con bot.on_button.

```tripol
import tripol.discord

layout = discord.components()
show layout.button("OK","accept",3)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Components.section

```tripol
func discord.Components.section(content:string,thumbnail_url:string,description="") ->bool
```

EN · Add a section with a text display and thumbnail accessory.

ES · Añade una sección con texto y una miniatura.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

layout = discord.components()
show layout.section("Bienvenido","https://example.org/image.png","Foto")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Components.gallery

```tripol
func discord.Components.gallery(urls:string_list) ->bool
```

EN · Add a Media Gallery with 1 to 10 public URLs.

ES · Añade una galería multimedia con 1 a 10 URLs públicas.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

layout = discord.components()
show layout.gallery(string_list(["https://example.org/image.png"]))
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Components.container

```tripol
func discord.Components.container(children:Components,accent=-1,spoiler=false) ->bool
```

EN · Wrap a component array in a container with an optional RGB accent.

ES · Agrupa componentes en un contenedor con color RGB opcional.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

layout = discord.components()
layout.text("Hola")
message=discord.components()
show message.container(layout,41215)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Components.payload

```tripol
func discord.Components.payload() ->string
```

EN · Build a message body with the Components V2 flag and mentions disabled.

ES · Genera el mensaje con la bandera Components V2 y menciones desactivadas.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Encoded text must fit in the TRIPOL string capacity of 65,535 bytes.

ES · El JSON debe caber en la capacidad de cadena de TRIPOL de 65.535 bytes.

```tripol
import tripol.discord

layout = discord.components()
layout.text("Hola")
show layout.payload()
```

**Expected output / Salida esperada:**

```output
{"flags":32768,"components":[{"type":10,"content":"Hola"}],"allowed_mentions":{"parse":[]}}
```

#### discord.Components.send

```tripol
func discord.Components.send(channel_id:string) ->bool
```

EN · Send a Components V2 message to a channel.

ES · Envía un mensaje Components V2 a un canal.

**Example environment / Entorno:** Native / Nativo.

EN · Run on Windows or Linux x86-64 with DISCORD_TOKEN configured.

ES · Ejecuta en Windows o Linux x86-64 con DISCORD_TOKEN configurado.

```tripol
import tripol.discord

layout = discord.components()
layout.text("Hola")
layout.send("123")
```

#### discord.Components.file

```tripol
func discord.Components.file(filename:string,spoiler=false) ->bool
```

EN · Display a file attached to the same V2 message.

ES · Muestra un archivo adjunto al mismo mensaje V2.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

panel=discord.container()
show panel.file("report.txt",true)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Components.send_files

```tripol
func discord.Components.send_files(channel_id:string,paths:string_list) ->string
```

EN · Publish a V2 layout with files and return the new message ID.

ES · Publica un panel V2 con archivos y devuelve el ID del mensaje.

**Example environment / Entorno:** Native / Nativo.

EN · Multipart uploads use the native Windows or Linux launcher.

ES · Los envíos multipart usan el lanzador nativo de Windows o Linux.

```tripol
import tripol.discord

panel=discord.container()
panel.file("report.txt")
show panel.send_files("123",list(["report.txt"]))
```

#### discord.Interaction.reply

```tripol
func discord.Interaction.reply(content:string,ephemeral=false) ->string
func discord.Interaction.reply(embed:Embed,ephemeral=false) ->string
func discord.Interaction.reply(batch:Embeds,ephemeral=false) ->string
func discord.Interaction.reply(layout:Components,ephemeral=false) ->string
```

EN · Build an initial text, embed, embed batch or Components V2 reply.

ES · Construye una respuesta inicial de texto, embed, lote de embeds o Components V2.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

func answer(ctx:discord.Interaction)->string {return ctx.reply("Hola, "+ctx.option_text("text"),true)}
b=discord.bot()
b.slash("hola","Saluda",&answer)
show b.preview_interaction("{\"op\":0,\"t\":\"INTERACTION_CREATE\",\"d\":{\"id\":\"123\",\"token\":\"fixture-token\",\"type\":2,\"data\":{\"type\":1,\"name\":\"hola\",\"options\":[{\"type\":3,\"name\":\"text\",\"value\":\"Ana\"}]}}}")
```

**Expected output / Salida esperada:**

```output
{"type":4,"data":{"content":"Hola, Ana","flags":64,"allowed_mentions":{"parse":[]}}}
```

#### discord.Interaction.reply_files

```tripol
func discord.Interaction.reply_files(content:string,paths:string_list,ephemeral=false) ->bool
func discord.Interaction.reply_files(embed:Embed,paths:string_list,ephemeral=false) ->bool
func discord.Interaction.reply_files(batch:Embeds,paths:string_list,ephemeral=false) ->bool
func discord.Interaction.reply_files(layout:Components,paths:string_list,ephemeral=false) ->bool
```

EN · Send the initial interaction response immediately with local files.

ES · Envía de inmediato la respuesta inicial a la interacción con archivos locales.

**Example environment / Entorno:** Native / Nativo.

EN · Run through the Windows or Linux launcher with an authorized Discord application.

ES · Ejecuta mediante el lanzador de Windows o Linux con una aplicación de Discord autorizada.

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

#### discord.Interaction.defer_http

```tripol
func discord.Interaction.defer_http(request:web.Request,event:string,ephemeral=true) ->bool
```

EN · Defer an interaction and start a background HTTP request.

ES · Difiere una interacción e inicia una petición HTTP en segundo plano.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an authorized private Discord server and the native launcher.

ES · Requiere un servidor privado autorizado y el lanzador nativo.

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

#### discord.Interaction.defer_http_task

```tripol
func discord.Interaction.defer_http_task(request:web.Request,event:string,ephemeral=true) ->int
```

EN · Start a cancelable request after deferring a reply.

ES · Inicia una petición cancelable tras diferir la respuesta.

**Example environment / Entorno:** Native / Nativo.

EN · Requires the Windows or Linux launcher. Follow the authorized Discord validation guide or use the local HTTP fixture.

ES · Requiere el lanzador de Windows o Linux. Usa la guía de validación autorizada de Discord o el servidor HTTP local.

```tripol
import tripol.discord

import tripol.web
func load(ctx:discord.Interaction)->int {
 r=web.request("GET","https://example.com/")
 return ctx.defer_http_task(r,"status")
}
```

#### discord.Interaction.defer_http_update

```tripol
func discord.Interaction.defer_http_update(request:web.Request,event:string) ->int
```

EN · Start a cancelable request to update the original component message.

ES · Inicia una petición cancelable para editar el mensaje original del componente.

**Example environment / Entorno:** Native / Nativo.

EN · Requires the Windows or Linux launcher. Follow the authorized Discord validation guide or use the local HTTP fixture.

ES · Requiere el lanzador de Windows o Linux. Usa la guía de validación autorizada de Discord o el servidor HTTP local.

```tripol
import tripol.discord

import tripol.web
func load(ctx:discord.Interaction)->int {
 r=web.request("GET","https://example.com/")
 return ctx.defer_http_update(r,"status")
}
```

#### discord.GatewayEvent.http_response

```tripol
func discord.GatewayEvent.http_response() ->web.Response
```

EN · Read a completed HTTP response through a typed result.

ES · Lee una respuesta HTTP terminada mediante un resultado tipado.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an authorized private Discord server and the native launcher.

ES · Requiere un servidor privado autorizado y el lanzador nativo.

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

#### discord.GatewayEvent.http_receipt

```tripol
func discord.GatewayEvent.http_receipt() ->int
```

EN · Read the receipt for an HTTP result or delivery status.

ES · Lee el recibo del resultado HTTP o de su entrega.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Run offline.

ES · Funciona sin conexión.

```tripol
import tripol.discord

ev=discord.GatewayEvent("TRIPOL_HTTP:status",0,"","","","{\"receipt\":7}")
show ev.http_receipt()
```

**Expected output / Salida esperada:**

```output
7
```

#### discord.GatewayEvent.complete_http

```tripol
func discord.GatewayEvent.complete_http(message:string) ->bool
func discord.GatewayEvent.complete_http(embed:Embed) ->bool
func discord.GatewayEvent.complete_http(batch:Embeds) ->bool
func discord.GatewayEvent.complete_http(layout:Components) ->bool
```

EN · Wait for the one allowed edit of the deferred reply. Supports text, embeds and Components V2.

ES · Espera la edición de la respuesta diferida. Admite texto, embeds y Components V2.

**Example environment / Entorno:** Native / Nativo.

EN · Requires the Windows or Linux launcher. Follow the authorized Discord validation guide or use the local HTTP fixture.

ES · Requiere el lanzador de Windows o Linux. Usa la guía de validación autorizada de Discord o el servidor HTTP local.

```tripol
import tripol.discord

func result(event:discord.GatewayEvent)->bool {
 panel=discord.components()
 panel.text("# Status")
 return event.complete_http(panel)
}
```

#### discord.GatewayEvent.queue_http

```tripol
func discord.GatewayEvent.queue_http(message:string) ->bool
func discord.GatewayEvent.queue_http(embed:Embed) ->bool
func discord.GatewayEvent.queue_http(layout:Components) ->bool
```

EN · Queue a single edit with text, an embed or Components V2.

ES · Encola una sola edición con texto, un embed o Components V2.

**Example environment / Entorno:** Native / Nativo.

EN · Requires the Windows or Linux launcher. Follow the authorized Discord validation guide or use the local HTTP fixture.

ES · Requiere el lanzador de Windows o Linux. Usa la guía de validación autorizada de Discord o el servidor HTTP local.

```tripol
import tripol.discord

func result(event:discord.GatewayEvent)->bool {
 panel=discord.components()
 panel.text("# Status")
 return event.queue_http(panel)
}
```

#### discord.GatewayEvent.http_delivered

```tripol
func discord.GatewayEvent.http_delivered() ->bool
```

EN · Check whether a queued Discord edit succeeded.

ES · Comprueba si se completó una edición de Discord.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Run offline.

ES · Funciona sin conexión.

```tripol
import tripol.discord

ev=discord.GatewayEvent("TRIPOL_HTTP_DELIVERY:status",0,"","","","{\"receipt\":7,\"ok\":true}")
show ev.http_delivered()
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Interaction.defer

```tripol
func discord.Interaction.defer(ephemeral=false) ->string
```

EN · Acknowledge an interaction for a later response.

ES · Confirma una interacción para responder más tarde.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.Interaction(3,"hola","123","456","789","123","567","{\"values\":[\"42\",\"43\"]}",true)
show ctx.defer(true)
```

**Expected output / Salida esperada:**

```output
{"type":5,"data":{"flags":64}}
```

#### discord.Interaction.ack

```tripol
func discord.Interaction.ack() ->string
```

EN · Acknowledge a component interaction on its existing message.

ES · Confirma la interacción de un componente sobre su mensaje.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.Interaction(3,"hola","123","456","789","123","567","{\"values\":[\"42\",\"43\"]}",true)
show ctx.ack()
```

**Expected output / Salida esperada:**

```output
{"type":6}
```

#### discord.Interaction.reply_components

```tripol
func discord.Interaction.reply_components(layout:Components,ephemeral=false) ->string
```

EN · Build an initial reply containing a V2 layout.

ES · Construye una respuesta inicial con componentes V2.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.Interaction(3,"hola","123","456","789","123","567","{\"values\":[\"42\",\"43\"]}",true)
layout=discord.components()
layout.text("Hola")
show len(ctx.reply_components(layout,true))>0
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Interaction.update_components

```tripol
func discord.Interaction.update_components(layout:Components) ->string
```

EN · Update the source message with a V2 layout.

ES · Actualiza el mensaje de origen con componentes V2.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.Interaction(3,"hola","123","456","789","123","567","{\"values\":[\"42\",\"43\"]}",true)
layout=discord.components()
layout.text("Hola")
show len(ctx.update_components(layout))>0
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Interaction.option

```tripol
func discord.Interaction.option(name:string) ->string
```

EN · Read a raw JSON command option, including inside a selected subcommand.

ES · Lee una opción como JSON, incluso dentro del subcomando seleccionado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.Interaction(2,"hola","123","456","789","123","567","{\"options\":[{\"name\":\"text\",\"value\":\"Ana\"}]}",false)
show ctx.option("text")
```

**Expected output / Salida esperada:**

```output
"Ana"
```

#### discord.Interaction.command_group

```tripol
func discord.Interaction.command_group() ->string
```

EN · Read the selected slash subcommand group name.

ES · Lee el nombre del grupo de subcomandos seleccionado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":4,\"data\":{\"type\":1,\"name\":\"order\",\"options\":[{\"type\":2,\"name\":\"drinks\",\"options\":[{\"type\":1,\"name\":\"find\",\"options\":[{\"name\":\"query\",\"type\":3,\"value\":\"ca\",\"focused\":true}]}]}]}}","aorder")
show ctx.command_group()
```

**Expected output / Salida esperada:**

```output
drinks
```

#### discord.Interaction.subcommand

```tripol
func discord.Interaction.subcommand() ->string
```

EN · Read a selected slash subcommand, including a grouped subcommand.

ES · Lee el subcomando slash seleccionado, incluso dentro de un grupo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":4,\"data\":{\"type\":1,\"name\":\"order\",\"options\":[{\"type\":2,\"name\":\"drinks\",\"options\":[{\"type\":1,\"name\":\"find\",\"options\":[{\"name\":\"query\",\"type\":3,\"value\":\"ca\",\"focused\":true}]}]}]}}","aorder")
show ctx.subcommand()
```

**Expected output / Salida esperada:**

```output
find
```

#### discord.Interaction.focused

```tripol
func discord.Interaction.focused() ->string
```

EN · Read the option name currently being filled during autocomplete.

ES · Lee el nombre de la opción que se está rellenando.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":4,\"data\":{\"type\":1,\"name\":\"order\",\"options\":[{\"type\":2,\"name\":\"drinks\",\"options\":[{\"type\":1,\"name\":\"find\",\"options\":[{\"name\":\"query\",\"type\":3,\"value\":\"ca\",\"focused\":true}]}]}]}}","aorder")
show ctx.focused()
```

**Expected output / Salida esperada:**

```output
query
```

#### discord.Bot.bind_interaction

```tripol
func discord.Bot.bind_interaction(key:string,handler:func(Interaction)->string,definition="",guild_id="") ->bool
```

EN · Bind a callback to a protocol-prefixed route key.

ES · Asocia un callback a una clave con prefijo de protocolo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

func answer(ctx:discord.Interaction)->string {return ctx.reply("Hola, "+ctx.option_text("text"),true)}
b=discord.bot()
show b.bind_interaction("shola",&answer)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Interaction.can

```tripol
func discord.Interaction.can(permission:string) ->bool
```

EN · Check the effective member permissions supplied by Discord.

ES · Comprueba los permisos efectivos del miembro informados por Discord.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":2,\"guild_id\":\"123\",\"member\":{\"permissions\":\"8192\"},\"data\":{\"type\":2,\"target_id\":\"42\",\"resolved\":{\"users\":{\"42\":{\"id\":\"42\",\"username\":\"Ada\"}}}}}","uProfile")
show ctx.can("manage_messages"),ctx.can("kick_members")
```

**Expected output / Salida esperada:**

```output
true false
```

#### discord.Interaction.bot_can

```tripol
func discord.Interaction.bot_can(permission:string) ->bool
```

EN · Check the bot’s effective permission in the interaction’s channel.

ES · Comprueba el permiso efectivo del bot en el canal de la interacción.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":2,\"guild_id\":\"321\",\"app_permissions\":\"8192\"}","swork/")
show ctx.bot_can("MANAGE_MESSAGES")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Bot.permission

```tripol
func discord.Bot.permission(name:string,permission:string,target_option="",guild_id="") ->bool
```

EN · Require effective permissions and check a moderation target when applicable.

ES · Exige permisos efectivos y comprueba el objetivo cuando corresponde.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

bot=discord.bot()
bot.slash("work","Earn points",func(ctx) {ctx.reply("Done",true)})
show bot.permission("work","MANAGE_MESSAGES")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Bot.cooldown

```tripol
func discord.Bot.cooldown(name:string,seconds:int,scope="user",message="",guild_id="") ->bool
```

EN · Require a minimum interval between executions of a registered slash command.

ES · Exige un intervalo mínimo entre ejecuciones de un comando slash registrado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

bot=discord.bot()
bot.slash("work","Earn points",func(ctx) {ctx.reply("Done",true)})
show bot.cooldown("work",60,"user","Try again in")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Bot.restrict

```tripol
func discord.Bot.restrict(name:string,scope:string,id:string,guild_id="") ->bool
```

EN · Allow specific users, roles, channels or guilds to invoke a registered slash command.

ES · Permite que ciertos usuarios, roles, canales o servidores invoquen un comando slash registrado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

bot=discord.bot()
bot.slash("work","Earn points",func(ctx) {ctx.reply("Done")})
show bot.restrict("work","channel","456")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Interaction.has_role

```tripol
func discord.Interaction.has_role(id:string) ->bool
```

EN · Check whether the invoking member has a specified role.

ES · Comprueba si el miembro que invoca tiene un rol determinado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":2,\"guild_id\":\"321\",\"member\":{\"roles\":[\"456\"]}}","swork/")
show ctx.has_role("456")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Bot.persist_cooldowns

```tripol
func discord.Bot.persist_cooldowns(path:string) ->bool
```

EN · Save active cooldown reservations across restarts.

ES · Guarda las reservas de cooldown activas al reiniciar.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

bot=discord.bot()
bot.slash("work","Earn points",func(ctx) {ctx.reply("Done",true)})
show bot.persist_cooldowns("cooldowns.json")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Interaction.can_moderate

```tripol
func discord.Interaction.can_moderate(target:string,permission:string) ->bool
```

EN · Check effective permissions, the owner and member role hierarchy against a target.

ES · Comprueba permisos efectivos, propietario y jerarquía frente a un objetivo.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

bot=discord.bot()
bot.slash("check","Verify role order",func(ctx) {ctx.reply(text_status(ctx.can_moderate("456","BAN_MEMBERS")),true)})
func text_status(allowed:bool)->string {if allowed {return "Allowed"};return "Denied"}
bot.start()
```

#### discord.CooldownBucket.remaining

```tripol
func discord.CooldownBucket.remaining() ->int
```

EN · Query the seconds remaining for a specific cooldown bucket.

ES · Consulta los segundos restantes para un cooldown específico.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

bucket=discord.cooldown_bucket("work","user","456")
show bucket.remaining()
```

#### discord.CooldownBucket.reset

```tripol
func discord.CooldownBucket.reset() ->bool
```

EN · Reset a cooldown for a specific scope and subject.

ES · Restablece un cooldown para un ámbito y sujeto específicos.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

bucket=discord.cooldown_bucket("work","user","456")
show bucket.reset()
```

#### discord.Interaction.cooldown_remaining

```tripol
func discord.Interaction.cooldown_remaining() ->int
```

EN · Return the remaining time for the reserved bucket in seconds.

ES · Devuelve los segundos restantes de la reserva actual.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

bot=discord.bot()
bot.slash("work","Earn points",func(ctx) {ctx.reply(text(ctx.cooldown_remaining()))})
bot.cooldown("work",60)
bot.start()
```

#### discord.Interaction.reset_cooldown

```tripol
func discord.Interaction.reset_cooldown() ->bool
```

EN · Reset the current interaction’s cooldown bucket.

ES · Restablece el cooldown de la interacción actual.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

bot=discord.bot()
bot.slash("work","Earn points",func(ctx) {show ctx.reset_cooldown();ctx.reply("Done")})
bot.cooldown("work",60)
bot.start()
```

#### discord.Bot.slash

```tripol
func discord.Bot.slash(name:string,description:string,handler:func(Interaction)->string,guild_id="",default_permissions="") ->bool
```

EN · Register a typed slash command in a global or guild scope.

ES · Registra un comando slash tipado global o por servidor.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

func answer(ctx:discord.Interaction)->string {return ctx.reply("Hola, "+ctx.option_text("text"),true)}
b=discord.bot()
b.slash("hola","Saluda",&answer)
show b.preview_interaction("{\"op\":0,\"t\":\"INTERACTION_CREATE\",\"d\":{\"id\":\"123\",\"token\":\"fixture-token\",\"type\":2,\"data\":{\"type\":1,\"name\":\"hola\",\"options\":[{\"type\":3,\"name\":\"text\",\"value\":\"Ana\"}]}}}")
```

**Expected output / Salida esperada:**

```output
{"type":4,"data":{"content":"Hola, Ana","flags":64,"allowed_mentions":{"parse":[]}}}
```

#### discord.Bot.slash_with_options

```tripol
func discord.Bot.slash_with_options(name:string,description:string,handler:func(Interaction)->string,options:SlashOptions,guild_id="",default_permissions="") ->bool
```

EN · Register a slash command with a typed option schema.

ES · Registra un comando slash con opciones tipadas.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

func answer(ctx:discord.Interaction)->string {return ctx.reply("Hola, "+ctx.option_text("text"),true)}
b=discord.bot()
opts=discord.slash_options()
opts.add("text","Nombre","string",true)
b.slash_with_options("hola","Saluda",&answer,opts,"123")
show b.preview_interaction("{\"op\":0,\"t\":\"INTERACTION_CREATE\",\"d\":{\"id\":\"123\",\"token\":\"fixture-token\",\"type\":2,\"data\":{\"type\":1,\"name\":\"hola\",\"guild_id\":\"123\",\"options\":[{\"type\":3,\"name\":\"text\",\"value\":\"Ana\"}]}}}")
```

**Expected output / Salida esperada:**

```output
{"type":4,"data":{"content":"Hola, Ana","flags":64,"allowed_mentions":{"parse":[]}}}
```

#### discord.Bot.user_menu

```tripol
func discord.Bot.user_menu(name:string,handler:func(Interaction)->string,guild_id="",default_permissions="") ->bool
```

EN · Register a typed user context menu.

ES · Registra un menú contextual de usuario tipado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

func selected(ctx) { ctx.reply("ID: "+ctx.target_id(),true) }
bot=discord.bot()
show bot.user_menu("Ver perfil",selected,"123","8192")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Bot.message_menu

```tripol
func discord.Bot.message_menu(name:string,handler:func(Interaction)->string,guild_id="",default_permissions="") ->bool
```

EN · Register a typed message context menu.

ES · Registra un menú contextual de mensaje tipado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

func selected(ctx) { ctx.reply("ID: "+ctx.target_id(),true) }
bot=discord.bot()
show bot.message_menu("Ver mensaje",selected)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Interaction.target_id

```tripol
func discord.Interaction.target_id() ->string
```

EN · Return the selected Discord user or message ID.

ES · Devuelve el ID del usuario o mensaje seleccionado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":2,\"data\":{\"type\":2,\"target_id\":\"42\",\"resolved\":{\"users\":{\"42\":{\"id\":\"42\",\"username\":\"Ada\"}}}}}","uPerfil/")
show ctx.target_id()
```

**Expected output / Salida esperada:**

```output
42
```

#### discord.Interaction.target

```tripol
func discord.Interaction.target() ->string
```

EN · Read the selected user or message from the resolved interaction data.

ES · Lee el usuario o mensaje seleccionado de los datos resueltos.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":2,\"data\":{\"type\":2,\"target_id\":\"42\",\"resolved\":{\"users\":{\"42\":{\"id\":\"42\",\"username\":\"Ada\"}}}}}","uPerfil/")
show ctx.target()
```

**Expected output / Salida esperada:**

```output
{"id":"42","username":"Ada"}
```

#### discord.Interaction.target_username

```tripol
func discord.Interaction.target_username() ->string
```

EN · Read the username selected by a user context menu.

ES · Lee el nombre de usuario seleccionado en un menú de usuario.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":2,\"guild_id\":\"123\",\"member\":{\"permissions\":\"8192\"},\"data\":{\"type\":2,\"target_id\":\"42\",\"resolved\":{\"users\":{\"42\":{\"id\":\"42\",\"username\":\"Ada\"}}}}}","uProfile")
show ctx.target_username()
```

**Expected output / Salida esperada:**

```output
Ada
```

#### discord.Interaction.target_content

```tripol
func discord.Interaction.target_content() ->string
```

EN · Read the text selected by a message context menu.

ES · Lee el texto seleccionado en un menú de mensaje.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":2,\"data\":{\"type\":3,\"target_id\":\"42\",\"resolved\":{\"messages\":{\"42\":{\"id\":\"42\",\"content\":\"Hola\"}}}}}","pQuote")
show ctx.target_content()
```

**Expected output / Salida esperada:**

```output
Hola
```

#### discord.Bot.on_button

```tripol
func discord.Bot.on_button(id:string,handler:func(Interaction)->string) ->bool
```

EN · Register a handler for a custom button ID.

ES · Registra un manejador para el ID de un botón.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

func answer(ctx:discord.Interaction)->string {return ctx.reply("Hola, "+ctx.option_text("text"),true)}
b=discord.bot()
show b.on_button("confirm",&answer)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Bot.on_select

```tripol
func discord.Bot.on_select(id:string,handler:func(Interaction)->string) ->bool
```

EN · Register a handler for a custom select ID.

ES · Registra un manejador para el ID de un selector.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

func answer(ctx:discord.Interaction)->string {return ctx.reply("Hola, "+ctx.option_text("text"),true)}
b=discord.bot()
show b.on_select("choice",&answer)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Bot.on_modal

```tripol
func discord.Bot.on_modal(id:string,handler:func(Interaction)->string) ->bool
```

EN · Register a handler for a submitted modal ID.

ES · Registra un manejador para el ID de un formulario enviado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

func answer(ctx:discord.Interaction)->string {return ctx.reply("Hola, "+ctx.option_text("text"),true)}
b=discord.bot()
show b.on_modal("sample",&answer)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Bot.on_autocomplete

```tripol
func discord.Bot.on_autocomplete(name:string,handler:func(Interaction)->string,guild_id="") ->bool
```

EN · Register an autocomplete handler for a global or server command.

ES · Registra un callback de autocompletado global o por servidor.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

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

**Expected output / Salida esperada:**

```output
{"type":8,"data":{"choices":[{"name":"Café","value":"cafe"}]}}
```

#### discord.Bot.preview_interaction

```tripol
func discord.Bot.preview_interaction(event:string) ->string
```

EN · Execute a typed interaction callback without connecting.

ES · Ejecuta un callback tipado de interacción sin conexión.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

func answer(ctx:discord.Interaction)->string {return ctx.reply("Hola, "+ctx.option_text("text"),true)}
b=discord.bot()
b.slash("hola","Saluda",&answer)
show b.preview_interaction("{\"op\":0,\"t\":\"INTERACTION_CREATE\",\"d\":{\"id\":\"123\",\"token\":\"fixture-token\",\"type\":2,\"data\":{\"type\":1,\"name\":\"hola\",\"options\":[{\"type\":3,\"name\":\"text\",\"value\":\"Ana\"}]}}}")
```

**Expected output / Salida esperada:**

```output
{"type":4,"data":{"content":"Hola, Ana","flags":64,"allowed_mentions":{"parse":[]}}}
```

#### discord.Interaction.option_text

```tripol
func discord.Interaction.option_text(name:string) ->string
```

EN · Decode a string option from the interaction.

ES · Decodifica una opción de texto de la interacción.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.Interaction(2,"hola","123","456","789","123","567","{\"options\":[{\"name\":\"text\",\"value\":\"Ana\"}]}",false)
show ctx.option_text("text")
```

**Expected output / Salida esperada:**

```output
Ana
```

#### discord.Interaction.values

```tripol
func discord.Interaction.values() ->string_list
```

EN · Return submitted select values or entity IDs.

ES · Devuelve los valores o IDs seleccionados.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.Interaction(3,"hola","123","456","789","123","567","{\"values\":[\"42\",\"43\"]}",true)
values=ctx.values()
show values[0],values[1]
```

**Expected output / Salida esperada:**

```output
42 43
```

#### discord.Interaction.field

```tripol
func discord.Interaction.field(id:string) ->string
```

EN · Read the decoded text of a submitted input.

ES · Lee el texto decodificado de un campo enviado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.Interaction(5,"hola","123","456","789","123","567","{\"components\":[{\"type\":18,\"component\":{\"custom_id\":\"topic\",\"value\":\"Hola\"}},{\"type\":18,\"component\":{\"custom_id\":\"file\",\"values\":[\"42\"]}}]}",false)
show ctx.field("topic")
```

**Expected output / Salida esperada:**

```output
Hola
```

#### discord.Modal.add_label

```tripol
func discord.Modal.add_label(id:string,label:string,component:string,description="") ->bool
```

EN · Wrap a serialized form field in a Label component.

ES · Envuelve un campo serializado en un componente Label.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

form=discord.modal("sample","Cuéntanos")
show form.add_label("topic","Tema","{\"type\":4,\"custom_id\":\"topic\",\"style\":1}")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Modal.text

```tripol
func discord.Modal.text(id:string,label:string,style=1,required=true,min_length=0,max_length=4000,placeholder="",value="",description="") ->bool
```

EN · Add a single-line or paragraph text input.

ES · Añade un campo de texto de una línea o de párrafo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

form=discord.modal("sample","Cuéntanos")
show form.text("topic","Tema",2,true,2,4000)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Modal.payload

```tripol
func discord.Modal.payload() ->string
```

EN · Build the modal JSON payload.

ES · Genera el JSON del formulario.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

form=discord.modal("sample","Cuéntanos")
form.text("topic","Tema")
show len(form.payload())>0
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Interaction.open_modal

```tripol
func discord.Interaction.open_modal(form:Modal) ->string
```

EN · Build the response that displays a modal.

ES · Construye la respuesta que abre un formulario.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.Interaction(3,"hola","123","456","789","123","567","{\"values\":[\"42\",\"43\"]}",true)
form=discord.modal("sample","Cuéntanos")
form.text("topic","Tema")
show len(ctx.open_modal(form))>0
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Select.placeholder

```tripol
func discord.Select.placeholder(value:string) ->bool
```

EN · Set the empty-state text of a select menu.

ES · Define el texto inicial de un selector.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

menu=discord.select("choice","string",0,1)
show menu.placeholder("Elige un color")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Select.option

```tripol
func discord.Select.option(label:string,value:string,description="",selected=false,emoji="") ->bool
```

EN · Add a label and value to a String Select.

ES · Añade una etiqueta y un valor a un selector de texto.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

menu=discord.select("choice","string",0,1)
show menu.option("Azul","b","Un color")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Select.disable

```tripol
func discord.Select.disable(disabled=true) ->bool
```

EN · Disable or enable a select menu in a message.

ES · Deshabilita o habilita un selector en un mensaje.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

menu=discord.select("status")
menu.option("Ready","ready","",false,"✅")
show menu.disable()
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Select.default_id

```tripol
func discord.Select.default_id(id:string,kind:string) ->bool
```

EN · Add a default entity to an auto-populated select.

ES · Añade una entidad predeterminada a un selector automático.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

menu=discord.select("people","user")
show menu.default_id("123","user")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Select.channels

```tripol
func discord.Select.channels(kinds:ints) ->bool
```

EN · Limit the channel types shown in a Channel Select.

ES · Limita los tipos de canal de un selector de canales.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

menu=discord.select("room","channel")
allowed=ints(1)
allowed[0]=2
show menu.channels(allowed)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Select.payload

```tripol
func discord.Select.payload() ->string
```

EN · Build the complete JSON for a select component.

ES · Genera el JSON completo de un selector.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

menu=discord.select("choice","string",0,1)
menu.option("Azul","b")
show len(menu.payload())>0
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Components.select

```tripol
func discord.Components.select(menu:Select) ->bool
```

EN · Add a select menu as one action row.

ES · Añade un selector en una fila.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

menu=discord.select("choice","string",0,1)
menu.option("Azul","b")
layout=discord.components()
show layout.select(menu)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Modal.select

```tripol
func discord.Modal.select(label:string,menu:Select,required=true,description="") ->bool
```

EN · Add a select menu to a form label.

ES · Añade un selector a una etiqueta de formulario.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

menu=discord.select("choice","string",0,1)
menu.option("Azul","b")
form=discord.modal("sample","Cuéntanos")
show form.select("Color",menu,false)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Modal.help_text

```tripol
func discord.Modal.help_text(content:string) ->bool
```

EN · Add explanatory Text Display content to a form.

ES · Añade texto de ayuda a un formulario.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

form=discord.modal("sample","Cuéntanos")
show form.help_text("Cuéntanos más")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Embed.author

```tripol
func discord.Embed.author(name:string,url="",icon_url="") ->bool
```

EN · Set an author name, link and icon.

ES · Define el nombre, el enlace y el icono del autor.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

e=discord.embed()
e.title("Hola")
show e.author("Ada","https://example.org","https://example.org/icon.png")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Embed.timestamp

```tripol
func discord.Embed.timestamp(value:string) ->bool
```

EN · Set an RFC 3339 embed timestamp.

ES · Define la fecha del embed mediante RFC 3339.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

e=discord.embed()
e.title("Hola")
show e.timestamp("2028-02-29T10:15:30Z")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Embeds.add

```tripol
func discord.Embeds.add(embed:Embed) ->bool
```

EN · Append an embed and enforce the combined text budget.

ES · Añade un embed y valida el límite de texto combinado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

e=discord.embed()
e.title("Hola")
batch=discord.embeds()
show batch.add(e)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Embeds.payload

```tripol
func discord.Embeds.payload() ->string
```

EN · Build the message payload for multiple traditional embeds.

ES · Genera el JSON de un mensaje con varios embeds.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

e=discord.embed()
e.title("Hola")
batch=discord.embeds()
batch.add(e)
show len(batch.payload())>0
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Embeds.send

```tripol
func discord.Embeds.send(channel_id:string) ->bool
```

EN · Send a batch of embeds to a channel.

ES · Envía un lote de embeds a un canal.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an authorized Discord bot and a native run on Linux or Windows.

ES · Requiere un bot autorizado de Discord y ejecución nativa en Linux o Windows.

```tripol
import tripol.discord

e=discord.embed()
e.title("Hola")
batch=discord.embeds()
batch.add(e)
batch.send("123")
```

#### discord.Embeds.send_files

```tripol
func discord.Embeds.send_files(channel_id:string,paths:string_list) ->string
```

EN · Publish an embed batch and attached files.

ES · Publica un lote de embeds y sus archivos adjuntos.

**Example environment / Entorno:** Native / Nativo.

EN · Multipart uploads use the native Windows or Linux launcher.

ES · Los envíos multipart usan el lanzador nativo de Windows o Linux.

```tripol
import tripol.discord

embed=discord.embed()
embed.image(discord.attachment_url("photo.png"))
batch=discord.embeds()
batch.add(embed)
show batch.send_files("123",list(["photo.png"]))
```

#### discord.Interaction.reply_embeds

```tripol
func discord.Interaction.reply_embeds(batch:Embeds,ephemeral=false) ->string
```

EN · Build an initial reply containing a traditional embed batch.

ES · Construye una respuesta inicial con un lote de embeds tradicionales.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.Interaction(3,"hola","123","456","789","123","567","{\"values\":[\"42\",\"43\"]}",true)
e=discord.embed()
e.title("Hola")
batch=discord.embeds()
batch.add(e)
show len(ctx.reply_embeds(batch,true))>0
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.SlashOptions.add

```tripol
func discord.SlashOptions.add(name:string,description:string,kind="string",required=false,autocomplete=false) ->bool
```

EN · Add a typed flat slash option with optional requiredness.

ES · Añade una opción slash tipada y permite marcarla requerida.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

opts=discord.slash_options()
show opts.add("text","Nombre","string",true)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.SlashOptions.subcommand

```tripol
func discord.SlashOptions.subcommand(name:string,description:string,options:SlashOptions) ->bool
```

EN · Add a subcommand with its argument schema.

ES · Añade un subcomando con su esquema de argumentos.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

arguments=discord.slash_options()
arguments.add("query","Qué buscar","string",true,true)
commands=discord.slash_options()
show commands.subcommand("find","Busca",arguments)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.SlashOptions.group

```tripol
func discord.SlashOptions.group(name:string,description:string,subcommands:SlashOptions) ->bool
```

EN · Add a group containing one or more subcommands.

ES · Añade un grupo con uno o más subcomandos.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

arguments=discord.slash_options()
arguments.add("query","Qué buscar","string",true,true)
commands=discord.slash_options()
commands.subcommand("find","Busca",arguments)
root=discord.slash_options()
show root.group("drinks","Bebidas",commands)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.SlashOptions.choose

```tripol
func discord.SlashOptions.choose(name:string,description:string,choices:CommandChoices,required=false) ->bool
```

EN · Add a fixed text or integer choice option.

ES · Añade una opción con elecciones fijas de texto o de entero.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

choices=discord.command_choices()
choices.integer("Diez",10)
arguments=discord.slash_options()
show arguments.choose("limit","Límite",choices)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.SlashOptions.payload

```tripol
func discord.SlashOptions.payload() ->string
```

EN · Serialize the declared command options.

ES · Serializa las opciones declaradas del comando.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

opts=discord.slash_options()
opts.add("text","Nombre","string",true)
show len(opts.payload())>2
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.CommandChoices.add

```tripol
func discord.CommandChoices.add(label:string,value:string) ->bool
```

EN · Add a text value and its displayed label.

ES · Añade un valor de texto con su etiqueta visible.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

choices=discord.command_choices()
show choices.add("Café","cafe")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.CommandChoices.integer

```tripol
func discord.CommandChoices.integer(label:string,value:int) ->bool
```

EN · Add an integer value and its displayed label.

ES · Añade un valor entero con su etiqueta visible.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

choices=discord.command_choices()
show choices.integer("Diez",10)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.CommandChoices.number

```tripol
func discord.CommandChoices.number(label:string,value:string) ->bool
```

EN · Add a fractional choice from decimal text.

ES · Añade una elección fraccionaria a partir de texto decimal.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

choices=discord.command_choices()
choices.number("Half","0.5")
show choices.payload()
```

**Expected output / Salida esperada:**

```output
[{"name":"Half","value":0.5}]
```

#### discord.CommandChoices.payload

```tripol
func discord.CommandChoices.payload() ->string
```

EN · Serialize a list of choices as Discord JSON.

ES · Serializa una lista de elecciones en el JSON de Discord.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

choices=discord.command_choices()
choices.integer("Diez",10)
show choices.payload()
```

**Expected output / Salida esperada:**

```output
[{"name":"Diez","value":10}]
```

#### discord.Interaction.autocomplete

```tripol
func discord.Interaction.autocomplete(choices:CommandChoices) ->string
```

EN · Build the type-8 callback response from matching choices.

ES · Genera una respuesta de autocompletado tipo 8 con elecciones compatibles.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":4,\"data\":{\"type\":1,\"name\":\"order\",\"options\":[{\"type\":2,\"name\":\"drinks\",\"options\":[{\"type\":1,\"name\":\"find\",\"options\":[{\"name\":\"query\",\"type\":3,\"value\":\"ca\",\"focused\":true}]}]}]}}","aorder")
choices=discord.command_choices()
choices.add("Café","cafe")
show ctx.autocomplete(choices)
```

**Expected output / Salida esperada:**

```output
{"type":8,"data":{"choices":[{"name":"Café","value":"cafe"}]}}
```

#### discord.Interaction.field_data

```tripol
func discord.Interaction.field_data(id:string) ->string
```

EN · Read the submitted value array of a select or file upload.

ES · Lee el arreglo enviado por un selector o un campo de archivos.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.Interaction(5,"hola","123","456","789","123","567","{\"components\":[{\"type\":18,\"component\":{\"custom_id\":\"topic\",\"value\":\"Hola\"}},{\"type\":18,\"component\":{\"custom_id\":\"file\",\"values\":[\"42\"]}}]}",false)
show ctx.field_data("file")
```

**Expected output / Salida esperada:**

```output
["42"]
```

#### discord.Interaction.has_field

```tripol
func discord.Interaction.has_field(id:string) ->bool
```

EN · Check whether a field was submitted, including when empty.

ES · Comprueba si se envió un campo, incluso vacío.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":5,\"data\":{\"components\":[{\"type\":18,\"component\":{\"type\":4,\"custom_id\":\"name\",\"value\":\"\"}},{\"type\":18,\"component\":{\"type\":6,\"custom_id\":\"roles\",\"values\":[\"100\",\"200\"]}},{\"type\":18,\"component\":{\"type\":19,\"custom_id\":\"file\",\"values\":[\"42\"]}}],\"resolved\":{\"attachments\":{\"42\":{\"id\":\"42\",\"filename\":\"report.pdf\",\"url\":\"https://example.com/report.pdf\",\"size\":42,\"content_type\":\"application/pdf\"}}}}}","mFeedback")
show ctx.has_field("name"),ctx.has_field("missing")
```

**Expected output / Salida esperada:**

```output
true false
```

#### discord.Interaction.field_values

```tripol
func discord.Interaction.field_values(id:string) ->string_list
```

EN · Read the selected values as a string list.

ES · Lee los valores seleccionados como una lista de cadenas.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":5,\"data\":{\"components\":[{\"type\":18,\"component\":{\"type\":4,\"custom_id\":\"name\",\"value\":\"\"}},{\"type\":18,\"component\":{\"type\":6,\"custom_id\":\"roles\",\"values\":[\"100\",\"200\"]}},{\"type\":18,\"component\":{\"type\":19,\"custom_id\":\"file\",\"values\":[\"42\"]}}],\"resolved\":{\"attachments\":{\"42\":{\"id\":\"42\",\"filename\":\"report.pdf\",\"url\":\"https://example.com/report.pdf\",\"size\":42,\"content_type\":\"application/pdf\"}}}}}","mFeedback")
roles=ctx.field_values("roles")
show roles[0],roles[1]
```

**Expected output / Salida esperada:**

```output
100 200
```

#### discord.Interaction.field_attachment

```tripol
func discord.Interaction.field_attachment(id:string,index=0) ->UploadedFile
```

EN · Read the metadata of an uploaded file by field and index.

ES · Lee los metadatos de un archivo subido por campo e índice.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.interaction_context("{\"type\":5,\"data\":{\"components\":[{\"type\":18,\"component\":{\"type\":4,\"custom_id\":\"name\",\"value\":\"\"}},{\"type\":18,\"component\":{\"type\":6,\"custom_id\":\"roles\",\"values\":[\"100\",\"200\"]}},{\"type\":18,\"component\":{\"type\":19,\"custom_id\":\"file\",\"values\":[\"42\"]}}],\"resolved\":{\"attachments\":{\"42\":{\"id\":\"42\",\"filename\":\"report.pdf\",\"url\":\"https://example.com/report.pdf\",\"size\":42,\"content_type\":\"application/pdf\"}}}}}","mFeedback")
file=ctx.field_attachment("file")
show file.filename,file.size
```

**Expected output / Salida esperada:**

```output
report.pdf 42
```

#### discord.Modal.file

```tripol
func discord.Modal.file(id:string,label:string,minimum=1,maximum=1,required=true,description="") ->bool
func discord.Modal.file(id:string,label:string,types:string_list,minimum=1,maximum=1,required=true,description="") ->bool
```

EN · Add an input for files submitted by the user.

ES · Añade un campo para archivos enviados por el usuario.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

form=discord.modal("sample","Cuéntanos")
show form.file("file","Adjunto",0,2,false)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Buttons.button

```tripol
func discord.Buttons.button(label:string,id:string,style=1,disabled=false,emoji="") ->bool
func discord.Buttons.button(label:string,id:string,style:string,disabled=false,emoji="") ->bool
```

EN · Add a custom button to a multi-button row.

ES · Añade un botón personalizado a una fila.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

buttons=discord.button_row()
show buttons.button("Aceptar","confirm",3)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Buttons.link

```tripol
func discord.Buttons.link(label:string,url:string,disabled=false,emoji="") ->bool
```

EN · Add a link button to a multi-button row.

ES · Añade un botón de enlace a una fila.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

buttons=discord.button_row()
show buttons.link("Docs","https://example.org/docs")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Buttons.premium

```tripol
func discord.Buttons.premium(sku_id:string,disabled=false) ->bool
```

EN · Add an SKU button to a row without a custom ID.

ES · Añade a una fila un botón de SKU sin ID personalizado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

row=discord.button_row()
show row.premium("123456")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Buttons.disable

```tripol
func discord.Buttons.disable(id:string,disabled=true) ->bool
```

EN · Disable or enable a button in a row by its custom ID.

ES · Deshabilita o habilita un botón de la fila por su ID.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

row=discord.button_row()
row.button("Done","done","success",false,"✅")
show row.disable("done")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Components.row

```tripol
func discord.Components.row(buttons:Buttons) ->bool
```

EN · Add a group of buttons and validate its custom IDs.

ES · Añade un grupo de botones y valida sus IDs.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

buttons=discord.button_row()
buttons.button("Aceptar","confirm",1)
layout=discord.components()
show layout.row(buttons)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Modal.choice_group

```tripol
func discord.Modal.choice_group(label:string,menu:Select,radio:bool,required:bool,description="") ->bool
```

EN · Build a radio or checkbox group from manually specified options.

ES · Construye un grupo de opción única o de casillas con opciones definidas.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

form=discord.modal("colors","Colores")
menu=discord.select("color")
menu.option("Azul","blue")
menu.option("Rojo","red")
show form.choice_group("Color",menu,true,true)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Modal.radio

```tripol
func discord.Modal.radio(label:string,menu:Select,required=true,description="") ->bool
```

EN · Add a Radio Group with one selected option.

ES · Añade un grupo de opción única.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

form=discord.modal("colors","Colores")
menu=discord.select("color")
menu.option("Azul","blue")
menu.option("Rojo","red")
show form.radio("Color",menu)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Modal.checkbox_group

```tripol
func discord.Modal.checkbox_group(label:string,menu:Select,required=true,description="") ->bool
```

EN · Add a Checkbox Group with multiple options.

ES · Añade un grupo de casillas con varias opciones.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

form=discord.modal("colors","Colores")
menu=discord.select("color")
menu.option("Azul","blue")
menu.option("Rojo","red")
show form.checkbox_group("Colores",menu)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Modal.checkbox

```tripol
func discord.Modal.checkbox(id:string,label:string,checked=false,description="") ->bool
```

EN · Add a single checkbox with an optional default.

ES · Añade una casilla individual con un valor predeterminado opcional.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

form=discord.modal("colors","Colores")
show form.checkbox("agree","Acepto",true)
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Interaction.checked

```tripol
func discord.Interaction.checked(id:string) ->bool
```

EN · Read the submitted value of a checkbox.

ES · Lee el valor enviado de una casilla.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

ctx=discord.Interaction(5,"form","","","","","","{\"components\":[{\"type\":18,\"component\":{\"type\":23,\"custom_id\":\"agree\",\"value\":true}}]}",false)
show ctx.checked("agree")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.Interaction.respond

```tripol
func discord.Interaction.respond(body:string) ->bool
```

EN · Send the initial response once before continuing in a connected handler.

ES · Envía la respuesta inicial una sola vez antes de continuar en un callback conectado.

**Example environment / Entorno:** Native / Nativo.

EN · Run with an authorized Discord application on Linux or Windows.

ES · Ejecuta con una aplicación de Discord autorizada en Linux o Windows.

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

#### discord.Interaction.edit_response

```tripol
func discord.Interaction.edit_response(body:string) ->bool
```

EN · Edit the original interaction reply with a Discord message payload.

ES · Edita la respuesta original de la interacción con un payload de mensaje de Discord.

**Example environment / Entorno:** Native / Nativo.

EN · Run with an authorized Discord application on Linux or Windows.

ES · Ejecuta con una aplicación de Discord autorizada en Linux o Windows.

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

#### discord.Interaction.edit_reply

```tripol
func discord.Interaction.edit_reply(content:string) ->bool
```

EN · Fill a deferred response or update the text of the original reply.

ES · Completa una respuesta diferida o actualiza el texto de la respuesta original.

**Example environment / Entorno:** Native / Nativo.

EN · Run with an authorized Discord application on Linux or Windows.

ES · Ejecuta con una aplicación de Discord autorizada en Linux o Windows.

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

#### discord.Interaction.followup

```tripol
func discord.Interaction.followup(content:string,ephemeral=false) ->string
```

EN · Send a text follow-up and return its message ID, or empty text on failure.

ES · Envía un seguimiento de texto y devuelve el ID del mensaje, o una cadena vacía si falla.

**Example environment / Entorno:** Native / Nativo.

EN · Run with an authorized Discord application on Linux or Windows.

ES · Ejecuta con una aplicación de Discord autorizada en Linux o Windows.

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

#### discord.Interaction.edit_followup_payload

```tripol
func discord.Interaction.edit_followup_payload(message_id:string,body:string) ->bool
```

EN · Edit a follow-up with a message payload.

ES · Edita un seguimiento con un payload de mensaje.

**Example environment / Entorno:** Native / Nativo.

EN · Run in a native callback with an authorized Discord app.

ES · Ejecuta en un callback nativo con una aplicación Discord autorizada.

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

#### discord.Interaction.edit_followup

```tripol
func discord.Interaction.edit_followup(message_id:string,content:string) ->bool
```

EN · Edit the text of an interaction follow-up.

ES · Edita el texto de un seguimiento de interacción.

**Example environment / Entorno:** Native / Nativo.

EN · Run in a native callback with an authorized Discord app.

ES · Ejecuta en un callback nativo con una aplicación Discord autorizada.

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

#### discord.Interaction.delete_followup

```tripol
func discord.Interaction.delete_followup(message_id:string) ->bool
```

EN · Delete a follow-up by its message ID.

ES · Borra un seguimiento por ID de mensaje.

**Example environment / Entorno:** Native / Nativo.

EN · Run in a native callback with an authorized Discord app.

ES · Ejecuta en un callback nativo con una aplicación Discord autorizada.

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

#### discord.Guild.member

```tripol
func discord.Guild.member(id:string) ->Member
```

EN · Build a typed member reference from a user ID within the server.

ES · Crea una referencia tipada a un miembro a partir de su ID de usuario.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

server=discord.guild("123")
member=server.member("456")
show member.id()
```

**Expected output / Salida esperada:**

```output
456
```

#### discord.Guild.channels

```tripol
func discord.Guild.channels() ->string
```

EN · Fetch the guild’s channel list as JSON.

ES · Consulta la lista de canales del servidor como JSON.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an authorized Discord application and native runtime.

ES · Requiere una aplicación de Discord autorizada y ejecución nativa.

```tripol
import tripol.discord

server=discord.guild("321")
show server.channels()
```

#### discord.Guild.create_channel

```tripol
func discord.Guild.create_channel(name:string,kind="text",parent_id="",topic="") ->string
```

EN · Create a text, voice, category or announcement channel.

ES · Crea un canal de texto, voz, categoría o anuncios.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an authorized Discord application and native runtime.

ES · Requiere una aplicación de Discord autorizada y ejecución nativa.

```tripol
import tripol.discord

server=discord.guild("321")
show server.create_channel("help","text","456","Support")
```

#### discord.Guild.audit

```tripol
func discord.Guild.audit(limit=25,before="",action=0) ->string
```

EN · Fetch a page of audit logs with optional filters.

ES · Consulta una página del registro de auditoría con filtros opcionales.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an authorized Discord application and native runtime.

ES · Requiere una aplicación de Discord autorizada y ejecución nativa.

```tripol
import tripol.discord

server=discord.guild("321")
show server.audit(25,"",10)
```

#### discord.Guild.roles

```tripol
func discord.Guild.roles() ->string
```

EN · Fetch the server’s roles as JSON.

ES · Consulta los roles del servidor como JSON.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an authorized Discord application and native runtime.

ES · Requiere una aplicación de Discord autorizada y ejecución nativa.

```tripol
import tripol.discord

server=discord.guild("321")
show server.roles()
```

#### discord.Guild.move_role

```tripol
func discord.Guild.move_role(role_id:string,position:int) ->bool
```

EN · Move a role to a position above @everyone.

ES · Mueve un rol a una posición por encima de @everyone.

**Example environment / Entorno:** Native / Nativo.

EN · Run through the Windows or Linux launcher with an authorized Discord application.

ES · Ejecuta mediante el lanzador de Windows o Linux con una aplicación de Discord autorizada.

```tripol
import tripol.discord

server=discord.guild("123")
show server.move_role("456",2)
```

#### discord.Guild.role_ref

```tripol
func discord.Guild.role_ref(id:string) ->Role
```

EN · Create a typed role reference within a server.

ES · Crea una referencia tipada a un rol de un servidor.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

server=discord.guild("321")
role=server.role_ref("42")
show role.id()
```

**Expected output / Salida esperada:**

```output
42
```

#### discord.Guild.create_role

```tripol
func discord.Guild.create_role(name:string,permissions="0",color="") ->string
```

EN · Create a role with decimal permissions and an optional hex color.

ES · Crea un rol con permisos decimales y un color HEX opcional.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an authorized Discord application and native runtime.

ES · Requiere una aplicación de Discord autorizada y ejecución nativa.

```tripol
import tripol.discord

server=discord.guild("321")
show server.create_role("Reviewer","0","#FFFFFF")
```

#### discord.Role.id

```tripol
func discord.Role.id() ->string
```

EN · Return the role ID as text.

ES · Devuelve el ID del rol como texto.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

server=discord.guild("321")
role=server.role_ref("42")
show role.id()
```

**Expected output / Salida esperada:**

```output
42
```

#### discord.Role.read

```tripol
func discord.Role.read() ->string
```

EN · Fetch the Discord JSON for the role.

ES · Consulta los datos JSON del rol en Discord.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an authorized Discord application and native runtime.

ES · Requiere una aplicación de Discord autorizada y ejecución nativa.

```tripol
import tripol.discord

server=discord.guild("321")
role=server.role_ref("42")
show role.read()
```

#### discord.Role.permissions

```tripol
func discord.Role.permissions() ->string
```

EN · Fetch the role and @everyone combined guild permissions.

ES · Consulta los permisos combinados del rol y @everyone en el servidor.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an authorized Discord application and native runtime.

ES · Requiere una aplicación de Discord autorizada y ejecución nativa.

```tripol
import tripol.discord

server=discord.guild("321")
role=server.role_ref("42")
show role.permissions()
```

#### discord.Role.edit

```tripol
func discord.Role.edit(name="",permissions="",color="") ->bool
```

EN · Update the supplied role name, permissions or primary color.

ES · Actualiza el nombre, los permisos o el color principal indicados.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an authorized Discord application and native runtime.

ES · Requiere una aplicación de Discord autorizada y ejecución nativa.

```tripol
import tripol.discord

server=discord.guild("321")
role=server.role_ref("42")
show role.edit("Review","8192")
```

#### discord.Role.delete

```tripol
func discord.Role.delete() ->bool
```

EN · Delete the selected role.

ES · Elimina el rol seleccionado.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an authorized Discord application and native runtime.

ES · Requiere una aplicación de Discord autorizada y ejecución nativa.

```tripol
import tripol.discord

server=discord.guild("321")
role=server.role_ref("42")
show role.delete()
```

#### discord.Member.id

```tripol
func discord.Member.id() ->string
```

EN · Return a member’s user ID as text.

ES · Devuelve como texto el ID de usuario del miembro.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

server=discord.guild("123")
member=server.member("456")
show member.id()
```

**Expected output / Salida esperada:**

```output
456
```

#### discord.Member.read

```tripol
func discord.Member.read() ->string
```

EN · Fetch the member’s Discord JSON data.

ES · Consulta los datos JSON del miembro en Discord.

**Example environment / Entorno:** Native / Nativo.

EN · Run with an authorized Discord application on Linux or Windows.

ES · Ejecuta con una aplicación de Discord autorizada en Linux o Windows.

```tripol
import tripol.discord

server=discord.guild("123")
member=server.member("456")
show member.read()
```

#### discord.Member.kick

```tripol
func discord.Member.kick() ->bool
```

EN · Remove the member from the guild.

ES · Expulsa al miembro del servidor.

**Example environment / Entorno:** Native / Nativo.

EN · Run with an authorized Discord application on Linux or Windows.

ES · Ejecuta con una aplicación de Discord autorizada en Linux o Windows.

```tripol
import tripol.discord

server=discord.guild("123")
member=server.member("456")
show member.kick()
```

#### discord.Member.ban

```tripol
func discord.Member.ban(delete_message_seconds=0) ->bool
```

EN · Ban the member with optional deletion of recent messages.

ES · Banea al miembro con borrado opcional de mensajes recientes.

**Example environment / Entorno:** Native / Nativo.

EN · Run with an authorized Discord application on Linux or Windows.

ES · Ejecuta con una aplicación de Discord autorizada en Linux o Windows.

```tripol
import tripol.discord

server=discord.guild("123")
member=server.member("456")
show member.ban(3600)
```

#### discord.Member.unban

```tripol
func discord.Member.unban() ->bool
```

EN · Revoke a ban for the stored user ID.

ES · Revoca un baneo para el ID de usuario asociado.

**Example environment / Entorno:** Native / Nativo.

EN · Run with an authorized Discord application on Linux or Windows.

ES · Ejecuta con una aplicación de Discord autorizada en Linux o Windows.

```tripol
import tripol.discord

server=discord.guild("123")
member=server.member("456")
show member.unban()
```

#### discord.Member.nickname

```tripol
func discord.Member.nickname(value:string) ->bool
```

EN · Set or clear the member’s nickname.

ES · Cambia o limpia el apodo del miembro.

**Example environment / Entorno:** Native / Nativo.

EN · Run with an authorized Discord application on Linux or Windows.

ES · Ejecuta con una aplicación de Discord autorizada en Linux o Windows.

```tripol
import tripol.discord

server=discord.guild("123")
member=server.member("456")
show member.nickname("Ada")
```

#### discord.Member.timeout

```tripol
func discord.Member.timeout(until="") ->bool
```

EN · Set an ISO 8601 timeout deadline or clear the existing timeout.

ES · Establece una fecha ISO 8601 para el aislamiento o retíralo.

**Example environment / Entorno:** Native / Nativo.

EN · Run with an authorized Discord application on Linux or Windows.

ES · Ejecuta con una aplicación de Discord autorizada en Linux o Windows.

```tripol
import tripol.discord

server=discord.guild("123")
member=server.member("456")
show member.timeout()
```

#### discord.Member.role

```tripol
func discord.Member.role(role_id:string,enabled=true) ->bool
```

EN · Add or remove an existing server role for the member.

ES · Añade o retira al miembro un rol existente en el servidor.

**Example environment / Entorno:** Native / Nativo.

EN · Run with an authorized Discord application on Linux or Windows.

ES · Ejecuta con una aplicación de Discord autorizada en Linux o Windows.

```tripol
import tripol.discord

server=discord.guild("123")
member=server.member("456")
show member.role("789",false)
```

#### discord.Member.dm

```tripol
func discord.Member.dm(content:string) ->string
```

EN · Send a direct message and return its message ID.

ES · Envía un mensaje directo y devuelve su ID.

**Example environment / Entorno:** Native / Nativo.

EN · Run with an authorized Discord application on Linux or Windows.

ES · Ejecuta con una aplicación de Discord autorizada en Linux o Windows.

```tripol
import tripol.discord

server=discord.guild("123")
member=server.member("456")
show member.dm("Hola")
```

#### discord.Channel.id

```tripol
func discord.Channel.id() ->string
```

EN · Return the channel ID as text.

ES · Devuelve el ID del canal como texto.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.id()
```

**Expected output / Salida esperada:**

```output
123
```

#### discord.Channel.read

```tripol
func discord.Channel.read() ->string
```

EN · Fetch the channel JSON from Discord.

ES · Consulta el JSON del canal en Discord.

**Example environment / Entorno:** Native / Nativo.

EN · Requires a native run and an authorized bot in the target channel.

ES · Requiere ejecución nativa y un bot autorizado en el canal.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.read()
```

#### discord.Channel.rename

```tripol
func discord.Channel.rename(name:string) ->bool
```

EN · Rename a Discord channel.

ES · Cambia el nombre de un canal de Discord.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an authorized Discord application and native runtime.

ES · Requiere una aplicación de Discord autorizada y ejecución nativa.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.rename("support")
```

#### discord.Channel.topic

```tripol
func discord.Channel.topic(topic:string) ->bool
```

EN · Change the topic of a channel that supports it.

ES · Cambia el tema de un canal compatible.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an authorized Discord application and native runtime.

ES · Requiere una aplicación de Discord autorizada y ejecución nativa.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.topic("Updates")
```

#### discord.Channel.move

```tripol
func discord.Channel.move(parent_id="") ->bool
```

EN · Move a channel to a category or unset its parent.

ES · Mueve un canal a una categoría o retira la categoría actual.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an authorized Discord application and native runtime.

ES · Requiere una aplicación de Discord autorizada y ejecución nativa.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.move("456")
```

#### discord.Channel.delete

```tripol
func discord.Channel.delete() ->bool
```

EN · Delete the selected Discord channel.

ES · Elimina el canal de Discord seleccionado.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an authorized Discord application and native runtime.

ES · Requiere una aplicación de Discord autorizada y ejecución nativa.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.delete()
```

#### discord.Channel.lock

```tripol
func discord.Channel.lock() ->bool
```

EN · Save the @everyone overwrite and deny Send Messages.

ES · Guarda el permiso de @everyone y deniega Enviar mensajes.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.lock()
show room.unlock()
```

#### discord.Channel.unlock

```tripol
func discord.Channel.unlock() ->bool
```

EN · Restore the saved overwrite in the same launcher.

ES · Restaura el permiso guardado en el mismo lanzador.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.lock()
show room.unlock()
```

#### discord.Channel.overwrite

```tripol
func discord.Channel.overwrite(id:string,allow="0",deny="0",kind="role") ->bool
```

EN · Set allow and deny permission masks for a user or role.

ES · Establece las máscaras de permisos permitidos y denegados para un usuario o rol.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.overwrite("456","1024","0","user")
```

#### discord.Channel.clear_overwrite

```tripol
func discord.Channel.clear_overwrite(id:string) ->bool
```

EN · Remove a user or role permission overwrite.

ES · Elimina el permiso explícito de un usuario o rol.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.clear_overwrite("456")
```

#### discord.Guild.move_channel

```tripol
func discord.Guild.move_channel(channel_id:string,position:int) ->bool
```

EN · Move a channel to a numeric position in the server.

ES · Mueve un canal a una posición numérica del servidor.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

server=discord.guild("321")
show server.move_channel("123",2)
```

#### discord.Guild.private_channel

```tripol
func discord.Guild.private_channel(name:string,user_id:string,parent_id="") ->string
```

EN · Create a text channel for a member with @everyone denied view access.

ES · Crea un canal de texto para un miembro y deniega la vista a @everyone.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

server=discord.guild("321")
show server.private_channel("support","456")
```

#### discord.Webhook.id

```tripol
func discord.Webhook.id() ->string
```

EN · Return the webhook identifier without exposing its credentials.

ES · Devuelve el ID del webhook sin exponer sus credenciales.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

hook=discord.webhook_ref("901")
show hook.id()
```

**Expected output / Salida esperada:**

```output
901
```

#### discord.Channel.create_webhook

```tripol
func discord.Channel.create_webhook(name:string) ->Webhook
```

EN · Create a typed incoming webhook in a channel.

ES · Crea un acceso webhook entrante tipado en un canal.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

room=discord.channel_ref("123")
hook=room.create_webhook("Updates")
show hook.id()
```

#### discord.Webhook.read

```tripol
func discord.Webhook.read() ->WebhookInfo
```

EN · Fetch webhook metadata while omitting the credential.

ES · Consulta los metadatos del webhook y omite sus credenciales.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

hook=discord.webhook_ref("901")
info=hook.read()
show info.name
```

#### discord.Webhook.edit

```tripol
func discord.Webhook.edit(name:string,channel_id="") ->bool
```

EN · Update the name of a webhook and optionally its channel.

ES · Actualiza el nombre de un webhook y, opcionalmente, su canal.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

hook=discord.webhook_ref("901")
show hook.edit("News")
```

#### discord.Webhook.delete

```tripol
func discord.Webhook.delete() ->bool
```

EN · Delete an incoming webhook with bot authorization.

ES · Elimina un webhook entrante con autorización del bot.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

hook=discord.webhook_ref("901")
show hook.delete()
```

#### discord.Webhook.send

```tripol
func discord.Webhook.send(content:string) ->string
func discord.Webhook.send(embed:Embed) ->string
func discord.Webhook.send(batch:Embeds) ->string
func discord.Webhook.send(layout:Components) ->string
```

EN · Send text, an embed, an embed batch or a supported Components V2 layout.

ES · Envía texto, un embed, un lote de embeds o un diseño compatible de Components V2.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

hook=discord.channel_ref("123").create_webhook("Updates")
show hook.send("Release notes")
```

#### discord.Webhook.send_files

```tripol
func discord.Webhook.send_files(layout:Components,paths:string_list) ->string
func discord.Webhook.send_files(embed:Embed,paths:string_list) ->string
func discord.Webhook.send_files(content:string,paths:string_list) ->string
```

EN · Send a message with local attachments through the native launcher.

ES · Envía un mensaje con archivos locales mediante el lanzador nativo.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

hook=discord.channel_ref("123").create_webhook("Updates")
show hook.send_files("Report",list(["report.txt"]))
```

#### discord.Channel.invite

```tripol
func discord.Channel.invite(max_age=86400,max_uses=0,temporary=false,unique=true) ->string
```

EN · Create an invitation with an expiration and optional use limit.

ES · Crea una invitación con caducidad y límite de usos opcional.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.invite(600,1)
```

#### discord.Channel.invites

```tripol
func discord.Channel.invites() ->string
```

EN · List the invitations in a channel.

ES · Enumera las invitaciones de un canal.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.invites()
```

#### discord.Guild.invites

```tripol
func discord.Guild.invites() ->string
```

EN · List the invitations in a server.

ES · Enumera las invitaciones de un servidor.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

server=discord.guild("321")
show server.invites()
```

#### discord.Channel.thread

```tripol
func discord.Channel.thread(name:string,archive="day",private=false) ->string
```

EN · Start a public or private thread with a named archive period.

ES · Inicia un hilo público o privado con un periodo de archivado por nombre.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.thread("Planning","hour",true)
```

#### discord.Channel.thread_from

```tripol
func discord.Channel.thread_from(message_id:string,name:string,archive="day") ->string
```

EN · Start a thread under an existing message.

ES · Inicia un hilo a partir de un mensaje existente.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.thread_from("456","Planning")
```

#### discord.Channel.archive

```tripol
func discord.Channel.archive(enabled=true) ->bool
```

EN · Archive or unarchive a thread or forum publication.

ES · Archiva o desarchiva un hilo o publicación de foro.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.archive()
```

#### discord.Channel.lock_thread

```tripol
func discord.Channel.lock_thread(enabled=true) ->bool
```

EN · Change the locked state of a thread or forum publication.

ES · Cambia el estado de bloqueo de un hilo o publicación de foro.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.lock_thread()
```

#### discord.Channel.thread_member

```tripol
func discord.Channel.thread_member(user_id="@me",enabled=true) ->bool
```

EN · Add or remove a member, or join or leave as the bot.

ES · Añade o retira un miembro o entra y sal como bot.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.thread_member()
```

#### discord.Channel.post

```tripol
func discord.Channel.post(title:string,content:string,archive="day") ->string
func discord.Channel.post(title:string,content:string,tags:string_list,archive="day") ->string
```

EN · Create a forum post with optional tag IDs and archive period.

ES · Crea una publicación de foro con IDs de etiquetas y archivado opcionales.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.post("Planning","First post",list(["456"]))
```

#### discord.Channel.apply_tags

```tripol
func discord.Channel.apply_tags(tags:string_list) ->bool
```

EN · Set up to five tag IDs on a forum publication.

ES · Aplica hasta cinco IDs de etiquetas a una publicación de foro.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.apply_tags(list(["456"]))
```

#### discord.ForumTags.tag

```tripol
func discord.ForumTags.tag(name:string,id="",moderated=false,emoji="") ->bool
```

EN · Add a new or existing label and optional emoji to the set.

ES · Añade una etiqueta nueva o existente y un emoji opcional al conjunto.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

tags=discord.forum_tags()
show tags.tag("Ideas","",false,"✅")
```

**Expected output / Salida esperada:**

```output
true
```

#### discord.ForumTags.payload

```tripol
func discord.ForumTags.payload() ->string
```

EN · Serialize the configured set of forum tags.

ES · Serializa el conjunto configurado de etiquetas del foro.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.discord

tags=discord.forum_tags()
tags.tag("Ideas","",false,"✅")
show tags.payload()
```

**Expected output / Salida esperada:**

```output
[{"name":"Ideas","moderated":false,"emoji_name":"✅"}]
```

#### discord.Channel.set_forum_tags

```tripol
func discord.Channel.set_forum_tags(tags:ForumTags) ->bool
```

EN · Replace the full set of available forum labels.

ES · Sustituye el conjunto completo de etiquetas disponibles en el foro.

**Example environment / Entorno:** Native / Nativo.

EN · Use the Windows or Linux launcher and an authorized Discord app for network operations.

ES · Usa el lanzador de Windows o Linux y una aplicación de Discord autorizada para las operaciones de red.

```tripol
import tripol.discord

room=discord.channel_ref("123")
tags=discord.forum_tags()
tags.tag("Ideas","",false,"✅")
show room.set_forum_tags(tags)
```

#### discord.Channel.slowmode

```tripol
func discord.Channel.slowmode(seconds:int) ->bool
```

EN · Set the channel delay in seconds.

ES · Fija la espera entre mensajes en segundos.

**Example environment / Entorno:** Native / Nativo.

EN · Requires a native run and an authorized bot in the target channel.

ES · Requiere ejecución nativa y un bot autorizado en el canal.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.slowmode(15)
```

#### discord.Channel.delete_message

```tripol
func discord.Channel.delete_message(message_id:string) ->bool
```

EN · Delete a single message by ID.

ES · Borra un mensaje por ID.

**Example environment / Entorno:** Native / Nativo.

EN · Requires a native run and an authorized bot in the target channel.

ES · Requiere ejecución nativa y un bot autorizado en el canal.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.delete_message("456")
```

#### discord.Channel.edit_message

```tripol
func discord.Channel.edit_message(message_id:string,content:string) ->bool
```

EN · Edit the text of a message owned by the bot.

ES · Edita el texto de un mensaje del propio bot.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an authorized Discord application and native runtime.

ES · Requiere una aplicación de Discord autorizada y ejecución nativa.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.edit_message("456","Listo")
```

#### discord.Channel.edit_components

```tripol
func discord.Channel.edit_components(message_id:string,layout:Components) ->bool
```

EN · Replace the layout of a Components V2 message owned by the bot.

ES · Sustituye el panel de un mensaje Components V2 del propio bot.

**Example environment / Entorno:** Native / Nativo.

EN · Requires an authorized Discord application and native runtime.

ES · Requiere una aplicación de Discord autorizada y ejecución nativa.

```tripol
import tripol.discord

room=discord.channel_ref("123")
panel=discord.container()
panel.button("Done","done","success","✅",true)
show room.edit_components("456",panel)
```

#### discord.Channel.purge

```tripol
func discord.Channel.purge(message_ids:string_list) ->bool
```

EN · Bulk-delete 2–100 distinct message IDs.

ES · Borra en bloque entre 2 y 100 IDs distintos.

**Example environment / Entorno:** Native / Nativo.

EN · Requires a native run and an authorized bot in the target channel.

ES · Requiere ejecución nativa y un bot autorizado en el canal.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.purge(list(["456","789"]))
```

#### discord.Channel.pin

```tripol
func discord.Channel.pin(message_id:string,pinned=true) ->bool
```

EN · Pin or unpin a message in the channel.

ES · Fija o desfija un mensaje del canal.

**Example environment / Entorno:** Native / Nativo.

EN · Requires a native run and an authorized bot in the target channel.

ES · Requiere ejecución nativa y un bot autorizado en el canal.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.pin("456",true)
```

#### discord.Channel.react

```tripol
func discord.Channel.react(message_id:string,emoji:string,enabled=true) ->bool
```

EN · Add or remove the bot’s own reaction on a message.

ES · Añade o retira la reacción del bot a un mensaje.

**Example environment / Entorno:** Native / Nativo.

EN · Requires a native run and an authorized bot in the target channel.

ES · Requiere ejecución nativa y un bot autorizado en el canal.

```tripol
import tripol.discord

room=discord.channel_ref("123")
show room.react("456","🔥")
```

### tripol.encoding — 4 functions, 0 methods

#### encoding.hex_digit

```tripol
func encoding.hex_digit(n:int) -> string
```

EN · Convert 0–15 to one hexadecimal digit.

ES · Convierte un entero entre 0 y 15 en un dígito hexadecimal.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.encoding

show encoding.hex_digit(15)
```

**Expected output / Salida esperada:**

```output
f
```

#### encoding.hex_byte

```tripol
func encoding.hex_byte(n:int) -> string
```

EN · Convert a byte to two hexadecimal digits.

ES · Convierte un byte en dos dígitos hexadecimales.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.encoding

show encoding.hex_byte(255)
```

**Expected output / Salida esperada:**

```output
ff
```

#### encoding.hex_int

```tripol
func encoding.hex_int(n:int) -> string
```

EN · Convert a nonnegative integer into hexadecimal text.

ES · Convierte un entero no negativo en texto hexadecimal.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.encoding

show encoding.hex_int(256)
```

**Expected output / Salida esperada:**

```output
100
```

#### encoding.hex_text

```tripol
func encoding.hex_text(s:string) -> string
```

EN · Encode UTF-8 bytes as hexadecimal text.

ES · Codifica los bytes UTF-8 en texto hexadecimal.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Maximum 1024 input bytes.

ES · Máximo 1024 bytes de entrada.

```tripol
import tripol.encoding

show encoding.hex_text("Hi")
```

**Expected output / Salida esperada:**

```output
4869
```

### tripol.env — 1 functions, 0 methods

#### env.get

```tripol
func env.get(name:string) ->string
```

EN · Read a local process environment variable.

ES · Lee una variable del entorno del proceso local.

**Example environment / Entorno:** Native / Nativo.

EN · Native Windows or Linux x86-64. Set TRIPOL_DEMO locally. Missing or oversized values return empty text.

ES · Windows o Linux x86-64 nativos. Configura TRIPOL_DEMO localmente. Si falta o supera el límite, devuelve texto vacío.

```tripol
import tripol.env

show len(env.get("TRIPOL_DEMO")) > 0
```

### tripol.errors — 7 functions, 0 methods

#### errors.is_int

```tripol
func errors.is_int(s:string) ->bool
```

EN · Check whether text represents a valid signed 64-bit integer.

ES · Comprueba si el texto representa un entero válido de 64 bits con signo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.errors

show errors.is_int("-42")
show errors.is_int("abc")
```

**Expected output / Salida esperada:**

```output
true
false
```

#### errors.int_or

```tripol
func errors.int_or(s:string,fallback:int) ->int
```

EN · Convert text to an integer or return a fallback.

ES · Convierte texto a entero o devuelve un valor alternativo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.errors

show errors.int_or("abc", 7)
```

**Expected output / Salida esperada:**

```output
7
```

#### errors.can_divide

```tripol
func errors.can_divide(a:int,b:int) ->bool
```

EN · Check whether integer division avoids zero and overflow.

ES · Comprueba si una división entera evita el cero y el desbordamiento.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.errors

show errors.can_divide(10, 0)
```

**Expected output / Salida esperada:**

```output
false
```

#### errors.div_or

```tripol
func errors.div_or(a:int,b:int,fallback:int) ->int
```

EN · Divide safely or return a fallback.

ES · Divide de forma segura o devuelve un valor alternativo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.errors

show errors.div_or(10, 0, -1)
```

**Expected output / Salida esperada:**

```output
-1
```

#### errors.get_or

```tripol
func errors.get_or(a:ints,index:int,fallback:int) ->int
```

EN · Read an array element or return a fallback for an invalid index.

ES · Lee un elemento o devuelve un valor alternativo si el índice no es válido.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.errors

a = [10, 20]
show errors.get_or(a, 5, -1)
```

**Expected output / Salida esperada:**

```output
-1
```

#### errors.message

```tripol
func errors.message(code:int) ->string
```

EN · Get the English description of an exception code.

ES · Obtiene la descripción en inglés de un código de excepción.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.errors

show errors.message(11)
```

**Expected output / Salida esperada:**

```output
Index out of bounds
```

#### errors.message_es

```tripol
func errors.message_es(code:int) ->string
```

EN · Get the Spanish description of an exception code.

ES · Obtiene la descripción en español de un código de excepción.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.errors

show errors.message_es(11)
```

**Expected output / Salida esperada:**

```output
Indice fuera de rango
```

### tripol.events — 14 functions, 0 methods

#### events.pressed

```tripol
func events.pressed(key:int) ->bool
```

EN · Check whether a key is held in the focused game window.

ES · Comprueba si se mantiene pulsada una tecla en la ventana del juego.

**Example environment / Entorno:** Native / Nativo.

EN · Native Windows; the result depends on keyboard state.

ES · Windows nativo; el resultado depende del teclado.

```tripol
import tripol.events



show events.pressed(events.space())
```

#### events.left

```tripol
func events.left() ->int
```

EN · Return the key code for left arrow.

ES · Devuelve el código de la tecla flecha izquierda.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.events

show events.left()
```

**Expected output / Salida esperada:**

```output
37
```

#### events.right

```tripol
func events.right() ->int
```

EN · Return the key code for right arrow.

ES · Devuelve el código de la tecla flecha derecha.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.events

show events.right()
```

**Expected output / Salida esperada:**

```output
39
```

#### events.up

```tripol
func events.up() ->int
```

EN · Return the key code for up arrow.

ES · Devuelve el código de la tecla flecha arriba.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.events

show events.up()
```

**Expected output / Salida esperada:**

```output
38
```

#### events.down

```tripol
func events.down() ->int
```

EN · Return the key code for down arrow.

ES · Devuelve el código de la tecla flecha abajo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.events

show events.down()
```

**Expected output / Salida esperada:**

```output
40
```

#### events.escape

```tripol
func events.escape() ->int
```

EN · Return the key code for Escape.

ES · Devuelve el código de la tecla Escape.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.events

show events.escape()
```

**Expected output / Salida esperada:**

```output
27
```

#### events.space

```tripol
func events.space() ->int
```

EN · Return the key code for space bar.

ES · Devuelve el código de la tecla barra espaciadora.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.events

show events.space()
```

**Expected output / Salida esperada:**

```output
32
```

#### events.pad_connected

```tripol
func events.pad_connected(controller=0) ->bool
```

EN · Check whether a controller is connected.

ES · Comprueba si un mando está conectado.

**Example environment / Entorno:** Native / Nativo.

EN · Native Windows XInput; controller index 0–3.

ES · XInput de Windows nativo; índice de mando de 0 a 3.

```tripol
import tripol.events

show events.pad_connected(0)
```

#### events.pad_buttons

```tripol
func events.pad_buttons(controller=0) ->int
```

EN · Read the controller button bitmask.

ES · Lee la máscara de botones del mando.

**Example environment / Entorno:** Native / Nativo.

EN · Native Windows XInput; value depends on the controller.

ES · XInput de Windows nativo; depende del mando.

```tripol
import tripol.events

show events.pad_buttons(0)
```

#### events.pad_axis

```tripol
func events.pad_axis(axis:int,controller=0) ->int
```

EN · Read one of four stick axes.

ES · Lee uno de los cuatro ejes de los sticks.

**Example environment / Entorno:** Native / Nativo.

EN · Native Windows XInput; axis and controller indexes 0–3.

ES · XInput de Windows nativo; índices de eje y mando de 0 a 3.

```tripol
import tripol.events

show events.pad_axis(0, 0)
```

#### events.pad_trigger

```tripol
func events.pad_trigger(trigger:int,controller=0) ->int
```

EN · Read one of two controller triggers.

ES · Lee uno de los dos gatillos del mando.

**Example environment / Entorno:** Native / Nativo.

EN · Native Windows XInput; trigger 0–1, controller 0–3.

ES · XInput de Windows nativo; gatillo 0–1, mando 0–3.

```tripol
import tripol.events

show events.pad_trigger(0, 0)
```

#### events.mouse_x

```tripol
func events.mouse_x(width:int) ->int
```

EN · Read the horizontal mouse coordinate scaled to the logical width.

ES · Lee la coordenada horizontal del ratón adaptada al ancho lógico.

**Example environment / Entorno:** Native / Nativo.

EN · Native Windows focused window; position varies.

ES · Ventana enfocada de Windows nativo; posición variable.

```tripol
import tripol.events



show events.mouse_x(320)
```

#### events.mouse_y

```tripol
func events.mouse_y(height:int) ->int
```

EN · Read the vertical mouse coordinate scaled to the logical height.

ES · Lee la coordenada vertical del ratón adaptada al alto lógico.

**Example environment / Entorno:** Native / Nativo.

EN · Native Windows focused window; position varies.

ES · Ventana enfocada de Windows nativo; posición variable.

```tripol
import tripol.events



show events.mouse_y(240)
```

#### events.mouse_left

```tripol
func events.mouse_left() ->bool
```

EN · Check whether the left mouse button is held.

ES · Comprueba si el botón izquierdo del ratón está pulsado.

**Example environment / Entorno:** Native / Nativo.

EN · Native Windows focused window.

ES · Ventana enfocada de Windows nativo.

```tripol
import tripol.events



show events.mouse_left()
```

### tripol.files — 5 functions, 0 methods

#### files.read

```tripol
func files.read(path:string) -> string
```

EN · Read text from a file.

ES · Lee texto de un archivo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.files

files.write("demo.txt", "Hola")
show files.read("demo.txt")
```

**Expected output / Salida esperada:**

```output
Hola
```

#### files.write

```tripol
func files.write(path:string, content:string) -> int
```

EN · Write text, replacing previous content.

ES · Escribe texto, reemplazando el contenido anterior.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.files

files.write("demo.txt", "Hola")
show files.read("demo.txt")
```

**Expected output / Salida esperada:**

```output
Hola
```

#### files.append

```tripol
func files.append(path:string, content:string) -> int
```

EN · Add text at the end of a file.

ES · Añade texto al final de un archivo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.files

files.write("demo.txt", "Hola")
files.append("demo.txt", " TRIPOL")
show files.read("demo.txt")
```

**Expected output / Salida esperada:**

```output
Hola TRIPOL
```

#### files.write_line

```tripol
func files.write_line(path:string, content:string) -> int
```

EN · Replace file contents with a line ending in a newline.

ES · Reemplaza el contenido con una línea terminada en salto de línea.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.files

files.write_line("demo.txt", "Hola")
show len(files.read("demo.txt"))
```

**Expected output / Salida esperada:**

```output
5
```

#### files.append_line

```tripol
func files.append_line(path:string, content:string) -> int
```

EN · Append a line ending in a newline.

ES · Añade una línea terminada en salto de línea.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.files

files.write_line("demo.txt", "Uno")
files.append_line("demo.txt", "Dos")
show len(files.read("demo.txt"))
```

**Expected output / Salida esperada:**

```output
8
```

### tripol.geometry — 6 functions, 0 methods

#### geometry.rectangle

```tripol
func geometry.rectangle(w:float,h:float) ->float
```

EN · Calculate a rectangle's area.

ES · Calcula el área de un rectángulo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.geometry

show geometry.rectangle(4.0, 3.0)
```

**Expected output / Salida esperada:**

```output
12.000000
```

#### geometry.circle

```tripol
func geometry.circle(r:float) ->float
```

EN · Calculate the area of a circle.

ES · Calcula el área de un círculo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.geometry

show geometry.circle(1.0)
```

**Expected output / Salida esperada:**

```output
3.141593
```

#### geometry.circumference

```tripol
func geometry.circumference(r:float) ->float
```

EN · Calculate the perimeter of a circle.

ES · Calcula el perímetro de un círculo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.geometry

show geometry.circumference(1.0)
```

**Expected output / Salida esperada:**

```output
6.283185
```

#### geometry.triangle

```tripol
func geometry.triangle(b:float,h:float) ->float
```

EN · Calculate triangle area from base and height.

ES · Calcula el área de un triángulo a partir de base y altura.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.geometry

show geometry.triangle(6.0, 4.0)
```

**Expected output / Salida esperada:**

```output
12.000000
```

#### geometry.distance

```tripol
func geometry.distance(x:float,y:float,u:float,v:float) ->float
```

EN · Calculate Euclidean distance between two 2D points.

ES · Calcula la distancia euclidiana entre dos puntos 2D.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.geometry

show geometry.distance(0.0, 0.0, 3.0, 4.0)
```

**Expected output / Salida esperada:**

```output
5.000000
```

#### geometry.lerp

```tripol
func geometry.lerp(a:float,b:float,t:float) ->float
```

EN · Interpolate or extrapolate between two values.

ES · Interpola o extrapola entre dos valores.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Unlike animation.linear, t is not clamped.

ES · A diferencia de animation.linear, t no se limita.

```tripol
import tripol.geometry

show geometry.lerp(10.0, 20.0, 0.5)
```

**Expected output / Salida esperada:**

```output
15.000000
```

### tripol.heap — 6 functions, 0 methods

#### heap.create

```tripol
func heap.create(limit=32) ->ints
```

EN · Allocate a min-heap with space for the specified number of integers.

ES · Crea un montículo mínimo con espacio para la cantidad indicada de enteros.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.heap

h=heap.create(3)
show heap.size(h)
```

**Expected output / Salida esperada:**

```output
0
```

#### heap.capacity

```tripol
func heap.capacity(h:ints) ->int
```

EN · Read the maximum number of values accepted by the heap.

ES · Lee la cantidad máxima de valores admitidos por el montículo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.heap

h=heap.create(3)
show heap.capacity(h)
```

**Expected output / Salida esperada:**

```output
3
```

#### heap.size

```tripol
func heap.size(h:ints) ->int
```

EN · Count the currently stored values in the heap.

ES · Cuenta los valores almacenados actualmente en el montículo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.heap

h=heap.create(3)
heap.push(h,7)
show heap.size(h)
```

**Expected output / Salida esperada:**

```output
1
```

#### heap.push

```tripol
func heap.push(h:ints,value:int) ->bool
```

EN · Insert an integer and return false if the heap is full.

ES · Inserta un entero y devuelve false si el montículo está lleno.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.heap

h=heap.create(1)
show heap.push(h,7),heap.push(h,4)
```

**Expected output / Salida esperada:**

```output
true false
```

#### heap.peek

```tripol
func heap.peek(h:ints) ->int
```

EN · Read the smallest value of a nonempty heap.

ES · Lee el menor valor de un montículo que contiene elementos.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.heap

h=heap.create(3)
heap.push(h,7)
heap.push(h,4)
show heap.peek(h)
```

**Expected output / Salida esperada:**

```output
4
```

#### heap.pop

```tripol
func heap.pop(h:ints) ->int
```

EN · Remove and return the smallest value of a nonempty heap.

ES · Retira y devuelve el menor valor de un montículo que contiene elementos.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.heap

h=heap.create(2)
heap.push(h,7)
heap.push(h,4)
show heap.pop(h),heap.pop(h)
```

**Expected output / Salida esperada:**

```output
4 7
```

### tripol.image — 6 functions, 0 methods

#### image.flip_x

```tripol
func image.flip_x(pixels:ints,w:int,h:int) ->ints
```

EN · Return a horizontally mirrored image.

ES · Devuelve una imagen reflejada horizontalmente.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.image

p = [1, 2, 3, 4]
show image.flip_x(p, 2, 2)
```

**Expected output / Salida esperada:**

```output
[2, 1, 4, 3]
```

#### image.flip_y

```tripol
func image.flip_y(pixels:ints,w:int,h:int) ->ints
```

EN · Return a vertically mirrored image.

ES · Devuelve una imagen reflejada verticalmente.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.image

p = [1, 2, 3, 4]
show image.flip_y(p, 2, 2)
```

**Expected output / Salida esperada:**

```output
[3, 4, 1, 2]
```

#### image.crop

```tripol
func image.crop(pixels:ints,w:int,h:int,x:int,y:int,cw:int,ch:int) ->ints
```

EN · Copy a rectangular area into an independent image.

ES · Copia un área rectangular a una imagen independiente.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.image

p = [1, 2, 3, 4]
show image.crop(p, 2, 2, 1, 0, 1, 2)
```

**Expected output / Salida esperada:**

```output
[2, 4]
```

#### image.grayscale

```tripol
func image.grayscale(pixels:ints) ->ints
```

EN · Convert RGB pixels to grayscale using weighted channels.

ES · Convierte píxeles RGB a escala de grises ponderando los canales.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.image

p = [0, 16777215]
show image.grayscale(p)
```

**Expected output / Salida esperada:**

```output
[0, 16777215]
```

#### image.ppm

```tripol
func image.ppm(pixels:ints,w:int,h:int) ->string
```

EN · Encode a small RGB image in ASCII PPM (P3) format.

ES · Codifica una imagen RGB pequeña en formato PPM ASCII (P3).

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · At most 256 pixels; not PNG or JPEG.

ES · Máximo 256 píxeles; no es PNG ni JPEG.

```tripol
import tripol.image

p = [16711680]
show image.ppm(p, 1, 1)
```

#### image.save_ppm

```tripol
func image.save_ppm(path:string,pixels:ints,w:int,h:int) ->int
```

EN · Save a small image as an ASCII PPM file.

ES · Guarda una imagen pequeña como archivo PPM ASCII.

**Example environment / Entorno:** Native / Nativo.

EN · Requires file output support. At most 256 pixels.

ES · Requiere soporte de archivos. Máximo 256 píxeles.

```tripol
import tripol.image

p = [16711680]
show image.save_ppm("demo.ppm", p, 1, 1) > 0
```

**Expected output / Salida esperada:**

```output
true
```

### tripol.io — 2 functions, 0 methods

#### io.read

```tripol
func io.read(path:string,limit=65536) ->ints
```

EN · Read raw bytes from a path up to the specified limit.

ES · Lee los bytes de una ruta hasta el límite indicado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.io

data=ints(2)
data[0]=255
io.write("data.bin",data)
show io.read("data.bin",2)
```

**Expected output / Salida esperada:**

```output
[255, 0]
```

#### io.write

```tripol
func io.write(path:string,data:ints) ->int
```

EN · Write raw byte values to the specified path and return the byte count.

ES · Escribe los bytes en la ruta indicada y devuelve la cantidad escrita.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.io

data=ints(2)
data[0]=255
show io.write("data.bin",data)
```

**Expected output / Salida esperada:**

```output
2
```

### tripol.json — 19 functions, 4 methods

#### json.quote

```tripol
func json.quote(s:string) -> string
```

EN · Escape text and surround it with JSON quotes.

ES · Escapa un texto y lo rodea de comillas JSON.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · The native encoder allocates one output string. The encoded result respects the TRIPOL string capacity.

ES · El codificador nativo reserva una cadena de salida. El resultado respeta la capacidad de cadena de TRIPOL.

```tripol
import tripol.json

show json.quote("Hola \"TRIPOL\"")
```

**Expected output / Salida esperada:**

```output
"Hola \"TRIPOL\""
```

#### json.integer

```tripol
func json.integer(n:int) -> string
```

EN · Convert an integer to JSON numeric text.

ES · Convierte un entero en texto numérico JSON.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.json

show json.integer(-42)
```

**Expected output / Salida esperada:**

```output
-42
```

#### json.boolean

```tripol
func json.boolean(b:bool) -> string
```

EN · Convert a boolean into JSON text.

ES · Convierte un booleano en texto JSON.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.json

show json.boolean(true)
show json.boolean(false)
```

**Expected output / Salida esperada:**

```output
true
false
```

#### json.pair

```tripol
func json.pair(key:string,value:string) -> string
```

EN · Create a JSON object containing one string property.

ES · Crea un objeto JSON con una propiedad de texto.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Both key and value are strings, not raw JSON values.

ES · La clave y el valor son textos, no valores JSON sin procesar.

```tripol
import tripol.json

show json.pair("name", "TRIPOL")
```

**Expected output / Salida esperada:**

```output
{"name":"TRIPOL"}
```

#### json.integers

```tripol
func json.integers(a:ints) -> string
```

EN · Convert an integer array into JSON array text.

ES · Convierte un arreglo de enteros en texto de arreglo JSON.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Maximum 128 integers.

ES · Máximo 128 enteros.

```tripol
import tripol.json

numbers = [1, 2, 3]
show json.integers(numbers)
```

**Expected output / Salida esperada:**

```output
[1,2,3]
```

#### json.ws

```tripol
func json.ws(s:string,i:int,n:int) ->int
```

EN · Skip JSON whitespace from a byte offset.

ES · Salta los espacios en blanco JSON desde un índice de bytes.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Advanced scanner helper; offsets start at zero and n is the exclusive end.

ES · Función avanzada del analizador; los índices empiezan en cero y n es el límite exclusivo.

```tripol
import tripol.json

s = "  42"
show json.ws(s, 0, len(s))
```

**Expected output / Salida esperada:**

```output
2
```

#### json.hex

```tripol
func json.hex(b:int) ->bool
```

EN · Check whether a byte is an ASCII hexadecimal digit.

ES · Comprueba si un byte es un dígito hexadecimal ASCII.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · 65 is A, 71 is G.

ES · 65 representa A y 71 representa G.

```tripol
import tripol.json

show json.hex(65)
show json.hex(71)
```

**Expected output / Salida esperada:**

```output
true
false
```

#### json.digit

```tripol
func json.digit(b:int) ->bool
```

EN · Check whether a byte is an ASCII decimal digit.

ES · Comprueba si un byte es un dígito decimal ASCII.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · 57 is 9, 65 is A.

ES · 57 representa 9 y 65 representa A.

```tripol
import tripol.json

show json.digit(57)
show json.digit(65)
```

**Expected output / Salida esperada:**

```output
true
false
```

#### json.quoted

```tripol
func json.quoted(s:string,i:int,n:int) ->int
```

EN · Scan a JSON quoted string and return the byte offset immediately after it.

ES · Analiza una cadena JSON entre comillas y devuelve el índice de bytes justo después de ella.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Returns -1 if the string is invalid. Use quote() for creating strings.

ES · Devuelve -1 si la cadena no es válida. Usa quote() para crear cadenas.

```tripol
import tripol.json

s = "\"hola\""
show json.quoted(s, 0, len(s))
```

**Expected output / Salida esperada:**

```output
6
```

#### json.string_equals

```tripol
func json.string_equals(raw:string,value:string) ->bool
```

EN · Compare a quoted JSON string to UTF-8 text after interpreting JSON escapes.

ES · Compara una cadena JSON entre comillas con texto UTF-8 después de interpretar sus escapes.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · The comparison accepts up to 512 decoded UTF-8 bytes and returns false for invalid escape sequences or unpaired surrogates.

ES · La comparación acepta hasta 512 bytes UTF-8 decodificados y devuelve false para escapes inválidos o pares sustitutos incompletos.

```tripol
import tripol.json

raw = "\"caf\\u00e9\\/\\ud83d\\ude00\""
show json.string_equals(raw, "café/😀")
show json.string_equals(raw, "cafe/😀")
```

**Expected output / Salida esperada:**

```output
true
false
```

#### json.unquote

```tripol
func json.unquote(raw:string) ->string
```

EN · Decode JSON escapes and Unicode surrogate pairs.

ES · Decodifica escapes JSON y pares de sustitutos Unicode.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.json

show json.unquote("\"caf\\u00e9 \\ud83d\\ude00\"")
```

**Expected output / Salida esperada:**

```output
café 😀
```

#### json.literal

```tripol
func json.literal(s:string,i:int,n:int,w:string) ->int
```

EN · Match a literal token at the current byte offset.

ES · Comprueba si un literal coincide desde el índice de bytes indicado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Returns the offset after the match or -1. It does not validate a complete JSON document.

ES · Devuelve el índice posterior a la coincidencia o -1. No valida un documento JSON completo.

```tripol
import tripol.json

s = "true"
show json.literal(s, 0, len(s), "true")
show json.literal(s, 0, len(s), "null")
```

**Expected output / Salida esperada:**

```output
4
-1
```

#### json.number

```tripol
func json.number(s:string,i:int,n:int) ->int
```

EN · Scan a JSON number and return where it ends, without converting it to a number.

ES · Analiza un número JSON y devuelve dónde termina, sin convertirlo a un número.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Returns -1 for invalid number syntax; use valid() to validate the complete input.

ES · Devuelve -1 para sintaxis numérica inválida; usa valid() para validar toda la entrada.

```tripol
import tripol.json

s = "-12.5"
show json.number(s, 0, len(s))
```

**Expected output / Salida esperada:**

```output
5
```

#### json.value

```tripol
func json.value(s:string,i:int,n:int,depth:int) ->int
```

EN · Scan one JSON value (object, array, number, string, boolean or null).

ES · Analiza un valor JSON (objeto, arreglo, número, texto, booleano o null).

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Advanced scanner; returns the next byte offset or -1. Nesting is limited to depth 32.

ES · Analizador avanzado; devuelve el siguiente índice de bytes o -1. Profundidad máxima 32.

```tripol
import tripol.json

s = "[1,2]"
show json.value(s, 0, len(s), 0)
```

**Expected output / Salida esperada:**

```output
5
```

#### json.valid

```tripol
func json.valid(s:string) ->bool
```

EN · Check whether the entire string contains valid JSON.

ES · Comprueba si toda la cadena contiene JSON válido.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Maximum input 4096 bytes; nesting depth limited to 32.

ES · Máximo 4096 bytes de entrada y profundidad 32.

```tripol
import tripol.json

show json.valid("{\"score\":100}")
show json.valid("{score:100}")
```

**Expected output / Salida esperada:**

```output
true
false
```

#### json.get_raw

```tripol
func json.get_raw(s:string,key:string) ->string
```

EN · Read the original JSON text of a top-level property.

ES · Lee el texto JSON original de una propiedad del objeto principal.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Maximum 4096 bytes. String values retain their quotes. Missing or invalid properties return empty text; this is not a general object decoder.

ES · Máximo 4096 bytes. Los valores de texto conservan sus comillas. Las propiedades ausentes o inválidas devuelven texto vacío; no es un decodificador general.

```tripol
import tripol.json

profile = "{\"name\":\"TRIPOL\",\"score\":100}"
show json.get_raw(profile, "name")
show json.get_raw(profile, "score")
```

**Expected output / Salida esperada:**

```output
"TRIPOL"
100
```

#### json.get_raw_large

```tripol
func json.get_raw_large(s:string,key:string) ->string
```

EN · Read a top-level property from a larger JSON document.

ES · Lee una propiedad del objeto principal de un documento JSON más grande.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Maximum 65535 input bytes and 512 key bytes. Returns raw JSON, not a decoded object.

ES · Máximo 65535 bytes de entrada y 512 bytes de clave. Devuelve JSON sin procesar, no un objeto decodificado.

```tripol
import tripol.json

event = "{\"data\":{\"score\":100}}"
show json.get_raw_large(event, "data")
```

**Expected output / Salida esperada:**

```output
{"score":100}
```

#### json.fields

```tripol
func json.fields(s:string,keys:string_list) ->Fields
```

EN · Validate an object once and retain ranges for the requested keys.

ES · Valida el objeto una vez y conserva los rangos de las claves solicitadas.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.json

projected = json.fields("{\"id\":42,\"name\":\"TRIPOL\"}", list(["id", "name"]))
show projected.raw(0)
```

**Expected output / Salida esperada:**

```output
42
```

#### json.object

```tripol
func json.object() ->Object
```

EN · Create an empty typed JSON object.

ES · Crea un objeto JSON tipado vacío.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.json

obj=json.object()
show obj.encode()
```

**Expected output / Salida esperada:**

```output
{}
```

#### json.Fields.raw

```tripol
func json.Fields.raw(index:int) ->string
```

EN · Read the raw JSON value at a zero-based selector index.

ES · Lee el valor JSON crudo en el índice de un selector, empezando desde cero.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.json

projected = json.fields("{\"id\":42,\"name\":\"TRIPOL\"}", list(["id", "name"]))
show projected.raw(0)
```

**Expected output / Salida esperada:**

```output
42
```

#### json.Object.set

```tripol
func json.Object.set(key:string,value:string) ->bool
func json.Object.set(key:string,value:int) ->bool
func json.Object.set(key:string,value:bool) ->bool
func json.Object.set(key:string,value:Object) ->bool
```

EN · Store a string, integer, boolean or nested object by key.

ES · Guarda texto, entero, booleano u objeto anidado por clave.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.json

obj=json.object()
show obj.set("n",42)
```

**Expected output / Salida esperada:**

```output
true
```

#### json.Object.encode

```tripol
func json.Object.encode() ->string
```

EN · Serialize the current object as JSON text.

ES · Serializa el objeto como texto JSON.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.json

obj=json.object()
obj.set("n",42)
show obj.encode()
```

**Expected output / Salida esperada:**

```output
{"n":42}
```

#### json.Object.with

```tripol
func json.Object.with(key:string,value:string) ->Object
func json.Object.with(key:string,value:int) ->Object
func json.Object.with(key:string,value:bool) ->Object
func json.Object.with(key:string,value:Object) ->Object
```

EN · Set a field and return the object for chaining.

ES · Asigna un campo y devuelve el objeto para encadenar.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.json

obj=json.object().with("status",true)
show obj.encode()
```

**Expected output / Salida esperada:**

```output
{"status":true}
```

### tripol.math — 70 functions, 0 methods

#### math.square

```tripol
func math.square(n:int) -> int
```

EN · Multiply a number by itself.

ES · Multiplica un número por sí mismo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.square(5)
```

**Expected output / Salida esperada:**

```output
25
```

#### math.cube

```tripol
func math.cube(n:int) -> int
```

EN · Multiply a number by itself three times.

ES · Multiplica un número por sí mismo tres veces.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.cube(3)
```

**Expected output / Salida esperada:**

```output
27
```

#### math.clamp

```tripol
func math.clamp(n:int, low:int, high:int) -> int
func math.clamp(n:float,low:float,high:float) ->float
```

EN · Keep a number within two limits. Integer and float overloads.

ES · Mantiene un número entre dos límites. Sobrecargas de enteros y decimales.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Use a lower limit no greater than the upper limit.

ES · El límite inferior no debe superar el superior.

```tripol
import tripol.math

show math.clamp(120, 0, 100)
```

**Expected output / Salida esperada:**

```output
100
```

#### math.power

```tripol
func math.power(base:int, exponent:int) -> int
```

EN · Raise an integer to a nonnegative exponent.

ES · Eleva un entero a un exponente no negativo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.power(2, 4)
```

**Expected output / Salida esperada:**

```output
16
```

#### math.gcd

```tripol
func math.gcd(a:int, b:int) -> int
```

EN · Find the greatest common divisor of two integers.

ES · Calcula el máximo común divisor de dos enteros.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.gcd(12, 18)
```

**Expected output / Salida esperada:**

```output
6
```

#### math.root

```tripol
func math.root(x:float) -> float
```

EN · Calculate the square root of a nonnegative decimal.

ES · Calcula la raíz cuadrada de un decimal no negativo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.root(81.0)
```

**Expected output / Salida esperada:**

```output
9.000000
```

#### math.pi

```tripol
func math.pi() -> float
```

EN · Return the mathematical constant pi.

ES · Devuelve la constante matemática pi.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.pi()
```

**Expected output / Salida esperada:**

```output
3.141593
```

#### math.percent

```tripol
func math.percent(value:float, rate:float) -> float
```

EN · Calculate a percentage of a number.

ES · Calcula un porcentaje de un número.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.percent(200.0, 10.0)
```

**Expected output / Salida esperada:**

```output
20.000000
```

#### math.sqrt_value

```tripol
func math.sqrt_value(x:float) -> float
```

EN · Calculate a square root, just like math.root.

ES · Calcula una raíz cuadrada, igual que math.root.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.sqrt_value(25.0)
```

**Expected output / Salida esperada:**

```output
5.000000
```

#### math.absolute

```tripol
func math.absolute(n:int) -> int
func math.absolute(n:float) ->float
```

EN · Return the distance of an integer from zero. Integer and float overloads.

ES · Devuelve la distancia de un entero respecto a cero. Sobrecargas de enteros y decimales.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.absolute(-8)
```

**Expected output / Salida esperada:**

```output
8
```

#### math.minimum

```tripol
func math.minimum(a:int,b:int) -> int
func math.minimum(a:float,b:float) ->float
```

EN · Return the smaller integer. Integer and float overloads.

ES · Devuelve el menor de dos enteros. Sobrecargas de enteros y decimales.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.minimum(3, 8)
```

**Expected output / Salida esperada:**

```output
3
```

#### math.maximum

```tripol
func math.maximum(a:int,b:int) -> int
func math.maximum(a:float,b:float) ->float
```

EN · Return the larger integer. Integer and float overloads.

ES · Devuelve el mayor de dos enteros. Sobrecargas de enteros y decimales.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.maximum(3, 8)
```

**Expected output / Salida esperada:**

```output
8
```

#### math.e

```tripol
func math.e() ->float
```

EN · Euler's number

ES · Número de Euler

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.e(),2.718281828459045)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.tau

```tripol
func math.tau() ->float
```

EN · Two times pi

ES · Dos veces pi

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.tau(),2.0*math.pi())
```

**Expected output / Salida esperada:**

```output
true
```

#### math.phi

```tripol
func math.phi() ->float
```

EN · Golden ratio

ES · Proporción áurea

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.phi(),1.618033988749895)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.epsilon

```tripol
func math.epsilon() ->float
```

EN · Binary64 machine epsilon

ES · Épsilon de precisión binary64

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.epsilon()==0.0000000000000002220446049250313
```

**Expected output / Salida esperada:**

```output
true
```

#### math.infinity

```tripol
func math.infinity() ->float
```

EN · Positive infinity for classification

ES · Infinito positivo para clasificación

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show not math.is_finite(math.infinity())
```

**Expected output / Salida esperada:**

```output
true
```

#### math.nan

```tripol
func math.nan() ->float
```

EN · Quiet NaN for classification

ES · NaN silencioso para clasificación

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.is_nan(math.nan())
```

**Expected output / Salida esperada:**

```output
true
```

#### math.is_nan

```tripol
func math.is_nan(x:float) ->bool
```

EN · Detect NaN from binary64 bits

ES · Detecta NaN mediante sus bits

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.is_nan(math.nan())
```

**Expected output / Salida esperada:**

```output
true
```

#### math.is_finite

```tripol
func math.is_finite(x:float) ->bool
```

EN · Detect finite values

ES · Detecta valores finitos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.is_finite(1.0)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.approximately

```tripol
func math.approximately(a:float,b:float,tolerance=0.000000001) ->bool
```

EN · Compare with absolute tolerance

ES · Compara con tolerancia absoluta

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(0.1+0.2,0.3)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.trunc

```tripol
func math.trunc(x:float) ->float
```

EN · Truncate toward zero

ES · Trunca hacia cero

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.trunc(-2.9)==-2.0
```

**Expected output / Salida esperada:**

```output
true
```

#### math.floor

```tripol
func math.floor(x:float) ->float
```

EN · Round down

ES · Redondea hacia abajo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.floor(-2.1)==-3.0
```

**Expected output / Salida esperada:**

```output
true
```

#### math.ceil

```tripol
func math.ceil(x:float) ->float
```

EN · Round up

ES · Redondea hacia arriba

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.ceil(-2.1)==-2.0
```

**Expected output / Salida esperada:**

```output
true
```

#### math.round

```tripol
func math.round(x:float) ->float
```

EN · Round nearest, ties away from zero

ES · Redondea al más cercano, mitades lejos de cero

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.round(-2.5)==-3.0
```

**Expected output / Salida esperada:**

```output
true
```

#### math.sign

```tripol
func math.sign(x:float) ->int
func math.sign(x:int) ->int
```

EN · Return -1, 0 or 1

ES · Devuelve -1, 0 o 1

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.sign(-2.5)==-1
```

**Expected output / Salida esperada:**

```output
true
```

#### math.mod

```tripol
func math.mod(n:int,divisor:int) ->int
```

EN · Nonnegative integer remainder

ES · Resto entero no negativo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.mod(-7,3)==2
```

**Expected output / Salida esperada:**

```output
true
```

#### math.fraction

```tripol
func math.fraction(x:float) ->float
```

EN · Signed fractional part

ES · Parte fraccionaria con signo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.fraction(-2.5)==-0.5
```

**Expected output / Salida esperada:**

```output
true
```

#### math.reciprocal

```tripol
func math.reciprocal(x:float) ->float
```

EN · Multiplicative inverse

ES · Inverso multiplicativo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.reciprocal(4.0)==0.25
```

**Expected output / Salida esperada:**

```output
true
```

#### math.radians

```tripol
func math.radians(x:float) ->float
```

EN · Degrees to radians

ES · Convierte grados a radianes

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.radians(180.0),math.pi())
```

**Expected output / Salida esperada:**

```output
true
```

#### math.degrees

```tripol
func math.degrees(x:float) ->float
```

EN · Radians to degrees

ES · Convierte radianes a grados

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.degrees(math.pi()),180.0)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.sin

```tripol
func math.sin(x:float) ->float
```

EN · Sine in radians

ES · Seno en radianes

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.sin(math.pi()/6.0),0.5)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.cos

```tripol
func math.cos(x:float) ->float
```

EN · Cosine in radians

ES · Coseno en radianes

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.cos(math.pi()/3.0),0.5)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.tan

```tripol
func math.tan(x:float) ->float
```

EN · Tangent in radians

ES · Tangente en radianes

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.tan(math.pi()/4.0),1.0)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.atan

```tripol
func math.atan(x:float) ->float
```

EN · Arctangent in radians

ES · Arcotangente en radianes

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.atan(1.0),math.pi()/4.0)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.atan2

```tripol
func math.atan2(y:float,x:float) ->float
```

EN · Quadrant-aware angle from y,x

ES · Ángulo según cuadrante desde y,x

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.atan2(1.0,-1.0),3.0*math.pi()/4.0)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.asin

```tripol
func math.asin(x:float) ->float
```

EN · Arcsine in radians

ES · Arcoseno en radianes

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.asin(0.5),math.pi()/6.0)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.acos

```tripol
func math.acos(x:float) ->float
```

EN · Arccosine in radians

ES · Arcocoseno en radianes

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.acos(0.5),math.pi()/3.0)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.ln

```tripol
func math.ln(x:float) ->float
```

EN · Natural logarithm

ES · Logaritmo natural

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.ln(math.e()),1.0)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.log2

```tripol
func math.log2(x:float) ->float
```

EN · Base-two logarithm

ES · Logaritmo en base dos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.log2(1024.0),10.0)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.log10

```tripol
func math.log10(x:float) ->float
```

EN · Base-ten logarithm

ES · Logaritmo en base diez

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.log10(1000.0),3.0)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.log

```tripol
func math.log(x:float,base:float) ->float
```

EN · Logarithm in a given base

ES · Logaritmo en una base indicada

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.log(81.0,3.0),4.0)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.exp

```tripol
func math.exp(x:float) ->float
```

EN · Natural exponential

ES · Exponencial natural

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.exp(1.0),math.e())
```

**Expected output / Salida esperada:**

```output
true
```

#### math.pow

```tripol
func math.pow(base:float,exponent:float) ->float
func math.pow(base:int,exponent:int) ->int
func math.pow(base:float,exponent:int) ->float
func math.pow(base:int,exponent:float) ->float
```

EN · Integer or floating-point power

ES · Potencia entera o decimal

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.pow(2,10)==1024 and math.approximately(math.pow(2.0,0.5),sqrt(2.0))
```

**Expected output / Salida esperada:**

```output
true
```

#### math.nth_root

```tripol
func math.nth_root(x:float,n:int) ->float
```

EN · Positive-degree real root

ES · Raíz real de grado positivo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.nth_root(81.0,4),3.0)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.cbrt

```tripol
func math.cbrt(x:float) ->float
```

EN · Real cube root

ES · Raíz cúbica real

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.cbrt(-27.0),-3.0)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.sinh

```tripol
func math.sinh(x:float) ->float
```

EN · Hyperbolic sine

ES · Seno hiperbólico

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.sinh(1.0),1.1752011936438014)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.cosh

```tripol
func math.cosh(x:float) ->float
```

EN · Hyperbolic cosine

ES · Coseno hiperbólico

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.cosh(1.0),1.5430806348152437)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.tanh

```tripol
func math.tanh(x:float) ->float
```

EN · Hyperbolic tangent

ES · Tangente hiperbólica

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.tanh(1.0),0.7615941559557649)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.hypot

```tripol
func math.hypot(x:float,y:float) ->float
```

EN · Scaled Euclidean norm

ES · Norma euclidiana escalada

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.hypot(3.0,4.0)==5.0
```

**Expected output / Salida esperada:**

```output
true
```

#### math.factorial

```tripol
func math.factorial(n:int) ->int
```

EN · Checked factorial, 0..20

ES · Factorial verificado, 0..20

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.factorial(5)==120
```

**Expected output / Salida esperada:**

```output
true
```

#### math.fibonacci

```tripol
func math.fibonacci(n:int) ->int
```

EN · Fibonacci number, 0..92

ES · Número de Fibonacci, 0..92

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.fibonacci(20)==6765
```

**Expected output / Salida esperada:**

```output
true
```

#### math.lcm

```tripol
func math.lcm(a:int,b:int) ->int
```

EN · Least common multiple

ES · Mínimo común múltiplo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.lcm(12,18)==36
```

**Expected output / Salida esperada:**

```output
true
```

#### math.is_even

```tripol
func math.is_even(n:int) ->bool
```

EN · Test even integer

ES · Comprueba entero par

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.is_even(42)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.is_odd

```tripol
func math.is_odd(n:int) ->bool
```

EN · Test odd integer

ES · Comprueba entero impar

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.is_odd(-7)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.is_prime

```tripol
func math.is_prime(n:int) ->bool
```

EN · Test primality by trial division

ES · Comprueba primalidad por división de prueba

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.is_prime(97)
```

**Expected output / Salida esperada:**

```output
true
```

#### math.next_prime

```tripol
func math.next_prime(n:int) ->int
```

EN · Strictly next prime

ES · Siguiente primo estrictamente mayor

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.next_prime(97)==101
```

**Expected output / Salida esperada:**

```output
true
```

#### math.divisors

```tripol
func math.divisors(n:int) ->list
```

EN · Sorted positive divisors

ES · Divisores positivos ordenados

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

d=math.divisors(12)
show len(d),d[0],d[5]
```

**Expected output / Salida esperada:**

```output
6 1 12
```

#### math.combinations

```tripol
func math.combinations(n:int,k:int) ->int
```

EN · Checked binomial coefficient

ES · Coeficiente binomial verificado

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.combinations(5,2)==10
```

**Expected output / Salida esperada:**

```output
true
```

#### math.permutations

```tripol
func math.permutations(n:int,k:int) ->int
```

EN · Checked ordered selections

ES · Selecciones ordenadas verificadas

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.permutations(5,3)==60
```

**Expected output / Salida esperada:**

```output
true
```

#### math.lerp

```tripol
func math.lerp(a:float,b:float,t:float) ->float
```

EN · Linear interpolation

ES · Interpolación lineal

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.lerp(0.0,100.0,0.5)==50.0
```

**Expected output / Salida esperada:**

```output
true
```

#### math.inverse_lerp

```tripol
func math.inverse_lerp(a:float,b:float,value:float) ->float
```

EN · Position within an interval

ES · Posición relativa en un intervalo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.inverse_lerp(0.0,100.0,25.0)==0.25
```

**Expected output / Salida esperada:**

```output
true
```

#### math.smoothstep

```tripol
func math.smoothstep(t:float) ->float
```

EN · Clamped cubic easing

ES · Suavizado cúbico acotado

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.smoothstep(0.5)==0.5
```

**Expected output / Salida esperada:**

```output
true
```

#### math.smootherstep

```tripol
func math.smootherstep(t:float) ->float
```

EN · Clamped quintic easing

ES · Suavizado quíntico acotado

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.smootherstep(0.5)==0.5
```

**Expected output / Salida esperada:**

```output
true
```

#### math.remap

```tripol
func math.remap(value:float,old_min:float,old_max:float,new_min:float,new_max:float) ->float
```

EN · Map a value between ranges

ES · Transforma un valor entre rangos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.remap(5.0,0.0,10.0,0.0,100.0)==50.0
```

**Expected output / Salida esperada:**

```output
true
```

#### math.distance

```tripol
func math.distance(x:float,y:float,u:float,v:float) ->float
```

EN · Euclidean distance in 2D

ES · Distancia euclidiana 2D

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.distance(0.0,0.0,3.0,4.0)==5.0
```

**Expected output / Salida esperada:**

```output
true
```

#### math.distance3d

```tripol
func math.distance3d(x:float,y:float,z:float,u:float,v:float,w:float) ->float
```

EN · Euclidean distance in 3D

ES · Distancia euclidiana 3D

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.distance3d(0.0,0.0,0.0,0.0,3.0,4.0)==5.0
```

**Expected output / Salida esperada:**

```output
true
```

#### math.wrap

```tripol
func math.wrap(value:float,low:float,high:float) ->float
```

EN · Wrap into a half-open interval

ES · Envuelve en un intervalo semiabierto

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.wrap(-1.0,0.0,10.0)==9.0
```

**Expected output / Salida esperada:**

```output
true
```

#### math.move_toward

```tripol
func math.move_toward(value:float,target:float,step:float) ->float
```

EN · Move toward target without overshoot

ES · Avanza al objetivo sin sobrepasarlo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.move_toward(0.0,10.0,3.0)==3.0
```

**Expected output / Salida esperada:**

```output
true
```

#### math.angle

```tripol
func math.angle(x:float,y:float,u:float,v:float) ->float
```

EN · Direction between points in radians

ES · Dirección entre puntos en radianes

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.math

show math.approximately(math.angle(0.0,0.0,1.0,1.0),math.pi()/4.0)
```

**Expected output / Salida esperada:**

```output
true
```

### tripol.matrix — 6 functions, 0 methods

#### matrix.size

```tripol
func matrix.size(rows:int,cols:int) ->int
```

EN · Calculate the number of elements in a valid matrix shape.

ES · Calcula cuántos elementos tiene una matriz de dimensiones válidas.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.matrix

show matrix.size(2, 3)
```

**Expected output / Salida esperada:**

```output
6
```

#### matrix.zeros

```tripol
func matrix.zeros(rows:int,cols:int) ->ints
```

EN · Create a flat zero-filled integer matrix.

ES · Crea una matriz plana de enteros llena de ceros.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.matrix

show matrix.zeros(2, 2)
```

**Expected output / Salida esperada:**

```output
[0, 0, 0, 0]
```

#### matrix.identity

```tripol
func matrix.identity(n:int) ->ints
```

EN · Create a square identity matrix in row-major order.

ES · Crea una matriz identidad cuadrada ordenada por filas.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.matrix

show matrix.identity(2)
```

**Expected output / Salida esperada:**

```output
[1, 0, 0, 1]
```

#### matrix.transpose

```tripol
func matrix.transpose(a:ints,rows:int,cols:int) ->ints
```

EN · Swap rows and columns of a flat matrix.

ES · Intercambia filas y columnas de una matriz plana.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.matrix

a = [1, 2, 3, 4, 5, 6]
show matrix.transpose(a, 2, 3)
```

**Expected output / Salida esperada:**

```output
[1, 4, 2, 5, 3, 6]
```

#### matrix.add

```tripol
func matrix.add(a:ints,b:ints) ->ints
```

EN · Add matching elements of two equally sized matrices.

ES · Suma elementos correspondientes de dos matrices de igual tamaño.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.matrix

a = [1, 2]
b = [3, 4]
show matrix.add(a, b)
```

**Expected output / Salida esperada:**

```output
[4, 6]
```

#### matrix.dot

```tripol
func matrix.dot(a:ints,b:ints) ->int
```

EN · Calculate the dot product of two integer vectors.

ES · Calcula el producto escalar de dos vectores enteros.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.matrix

a = [1, 2]
b = [3, 4]
show matrix.dot(a, b)
```

**Expected output / Salida esperada:**

```output
11
```

### tripol.memory — 4 functions, 0 methods

#### memory.capacity

```tripol
func memory.capacity() ->int
```

EN · Report the target's arena capacity in bytes.

ES · Informa la capacidad de la arena de memoria del destino en bytes.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Native and browser limits differ; this is not total RAM.

ES · Los límites nativos y web difieren; no es la RAM total.

```tripol
import tripol.memory

show memory.capacity()
```

#### memory.used

```tripol
func memory.used() ->int
```

EN · Report the currently charged arena bytes.

ES · Informa los bytes de arena actualmente utilizados.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.memory

a = ints(10)
show memory.used()
```

#### memory.committed

```tripol
func memory.committed() ->int
```

EN · Report committed arena bytes, according to the target.

ES · Informa los bytes comprometidos de la arena según el destino.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Web reports logical charged bytes, not process memory.

ES · La web informa bytes lógicos, no memoria del proceso.

```tripol
import tripol.memory

show memory.committed()
```

#### memory.available

```tripol
func memory.available() ->int
```

EN · Report arena capacity minus usage.

ES · Informa la capacidad de arena menos su uso.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.memory

show memory.available()
```

### tripol.network — 6 functions, 5 methods

#### network.ipv4

```tripol
func network.ipv4(a:int,b:int,c:int,d:int) ->int
```

EN · Pack four IPv4 octets into an unsigned 32-bit integer.

ES · Empaqueta cuatro octetos IPv4 en un entero de 32 bits sin signo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.network

show network.ipv4(127, 0, 0, 1)
```

**Expected output / Salida esperada:**

```output
2130706433
```

#### network.exchange

```tripol
func network.exchange(address:int,port:int,request:string) ->string
```

EN · Send a TCP request and read text until the peer closes.

ES · Envía una petición TCP y lee texto hasta que el otro extremo cierra.

**Example environment / Entorno:** Native / Nativo.

EN · Requires a local TCP test server on port 8080 and native sockets; no raw TCP in browsers.

ES · Requiere un servidor TCP local de prueba en el puerto 8080 y sockets nativos; no hay TCP directo en navegadores.

```tripol
import tripol.network

response = network.exchange(network.loopback(), 8080, "hello")
show response
```

#### network.loopback

```tripol
func network.loopback() ->int
```

EN · Return the packed address 127.0.0.1.

ES · Devuelve la dirección empaquetada 127.0.0.1.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.network

show network.loopback()
```

**Expected output / Salida esperada:**

```output
2130706433
```

#### network.datagram

```tripol
func network.datagram(address:string,port:int,data:string,timeout=1000) ->SocketTask
```

EN · Send a UTF-8 datagram and await a reply from the same peer.

ES · Envía un datagrama UTF-8 y espera una respuesta del mismo destino.

**Example environment / Entorno:** Native / Nativo.

EN · Run with tripol-net-run and a loopback fixture on port 9000.

ES · Ejecuta con tripol-net-run y un servidor local en el puerto 9000.

```tripol
import tripol.network

job = network.datagram("127.0.0.1", 9000, "ping", 500)
show job.wait().data
```

#### network.datagram_hex

```tripol
func network.datagram_hex(address:string,port:int,data:string,timeout=1000) ->SocketTask
```

EN · Exchange binary datagrams represented as lowercase hexadecimal.

ES · Intercambia datagramas binarios en hexadecimal minúsculo.

**Example environment / Entorno:** Native / Nativo.

EN · Run with tripol-net-run and a loopback fixture on port 9000.

ES · Ejecuta con tripol-net-run y un servidor local en el puerto 9000.

```tripol
import tripol.network

job = network.datagram_hex("127.0.0.1", 9000, "0001ff", 500)
show job.wait().data
```

#### network.tcp

```tripol
func network.tcp(address:string,port:int,data:string,timeout=5000) ->SocketTask
```

EN · Write to a TCP socket, half-close and read a UTF-8 reply until EOF.

ES · Escribe en un socket TCP, cierra la escritura y lee texto UTF-8 hasta EOF.

**Example environment / Entorno:** Native / Nativo.

EN · Run with tripol-net-run and a loopback fixture on port 9000.

ES · Ejecuta con tripol-net-run y un servidor local en el puerto 9000.

```tripol
import tripol.network

job = network.tcp("127.0.0.1", 9000, "ping", 500)
show job.wait().data
```

#### network.SocketResult.ok

```tripol
func network.SocketResult.ok() ->bool
```

EN · Check whether the result succeeded.

ES · Comprueba si el resultado fue correcto.

**Example environment / Entorno:** Native / Nativo.

EN · Run with tripol-net-run and a loopback fixture on port 9000.

ES · Ejecuta con tripol-net-run y un servidor local en el puerto 9000.

```tripol
import tripol.network

job = network.datagram("127.0.0.1", 9000, "ping", 500)
reply = job.wait()
show reply.ok()
```

#### network.SocketTask.poll

```tripol
func network.SocketTask.poll() ->SocketResult
```

EN · Check the task once and consume its final result when available.

ES · Consulta una vez y recoge el resultado final cuando esté disponible.

**Example environment / Entorno:** Native / Nativo.

EN · Run with tripol-net-run and a loopback fixture on port 9000.

ES · Ejecuta con tripol-net-run y un servidor local en el puerto 9000.

```tripol
import tripol.network

job = network.datagram("127.0.0.1", 9000, "ping", 500)
show job.poll().error
```

#### network.SocketTask.wait

```tripol
func network.SocketTask.wait() ->SocketResult
```

EN · Collect the result while allowing the scheduler to run other tasks.

ES · Recoge el resultado y permite que el planificador ejecute otras tareas.

**Example environment / Entorno:** Native / Nativo.

EN · Run with tripol-net-run and a loopback fixture on port 9000.

ES · Ejecuta con tripol-net-run y un servidor local en el puerto 9000.

```tripol
import tripol.network

job = network.datagram("127.0.0.1", 9000, "ping", 500)
show job.wait().data
```

#### network.SocketTask.cancel

```tripol
func network.SocketTask.cancel() ->bool
```

EN · Request cancellation and keep the result available to collect.

ES · Solicita la cancelación y deja el resultado disponible para recogerlo.

**Example environment / Entorno:** Native / Nativo.

EN · Run with tripol-net-run and a loopback fixture on port 9000.

ES · Ejecuta con tripol-net-run y un servidor local en el puerto 9000.

```tripol
import tripol.network

job = network.datagram("127.0.0.1", 9000, "ping", 500)
show job.cancel()
```

#### network.SocketTask.close

```tripol
func network.SocketTask.close() ->bool
```

EN · Abandon the exchange and release its queue slot.

ES · Abandona el intercambio y libera su ranura.

**Example environment / Entorno:** Native / Nativo.

EN · Run with tripol-net-run and a loopback fixture on port 9000.

ES · Ejecuta con tripol-net-run y un servidor local en el puerto 9000.

```tripol
import tripol.network

job = network.datagram("127.0.0.1", 9000, "ping", 500)
show job.close()
```

### tripol.path — 6 functions, 0 methods

#### path.separator

```tripol
func path.separator(b:int) ->bool
```

EN · Check whether a byte is a slash or backslash.

ES · Comprueba si un byte representa una barra normal o invertida.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.path

show path.separator(47)
show path.separator(92)
```

**Expected output / Salida esperada:**

```output
true
true
```

#### path.last_separator

```tripol
func path.last_separator(s:string) ->int
```

EN · Find the final separator's byte index, or -1.

ES · Busca el índice por bytes del último separador, o -1.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.path

show path.last_separator("a/b.txt")
```

**Expected output / Salida esperada:**

```output
1
```

#### path.basename

```tripol
func path.basename(s:string) ->string
```

EN · Return the last path component.

ES · Devuelve el último componente de una ruta.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.path

show path.basename("docs/main.tri")
```

**Expected output / Salida esperada:**

```output
main.tri
```

#### path.dirname

```tripol
func path.dirname(s:string) ->string
```

EN · Return the path before the last separator.

ES · Devuelve la ruta anterior al último separador.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.path

show path.dirname("docs/main.tri")
```

**Expected output / Salida esperada:**

```output
docs
```

#### path.extension

```tripol
func path.extension(s:string) ->string
```

EN · Return the last filename extension, including its dot.

ES · Devuelve la última extensión del nombre, incluyendo el punto.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.path

show path.extension("main.tri")
```

**Expected output / Salida esperada:**

```output
.tri
```

#### path.join

```tripol
func path.join(a:string,b:string) ->string
```

EN · Join path text with a slash when needed.

ES · Une textos de ruta con una barra cuando hace falta.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Lexical only: does not resolve traversal or check the filesystem.

ES · Solo manipula texto: no resuelve rutas relativas ni comprueba el sistema de archivos.

```tripol
import tripol.path

show path.join("docs", "main.tri")
```

**Expected output / Salida esperada:**

```output
docs/main.tri
```

### tripol.process — 3 functions, 0 methods

#### process.id

```tripol
func process.id() ->int
```

EN · Read the operating system identifier of the current native process.

ES · Lee el identificador que el sistema operativo asignó al proceso nativo actual.

**Example environment / Entorno:** Native / Nativo.

EN · Requires a native executable.

ES · Requiere un ejecutable nativo.

```tripol
import tripol.process

show process.id()>0
```

#### process.platform

```tripol
func process.platform() ->string
```

EN · Return the current target name for the running program.

ES · Devuelve el nombre del destino en el que se ejecuta el programa.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.process

show process.platform()!="unknown"
```

**Expected output / Salida esperada:**

```output
true
```

#### process.exit

```tripol
func process.exit(code=0) ->int
```

EN · End the current native process with the given status code.

ES · Termina el proceso nativo actual con el código indicado.

**Example environment / Entorno:** Native / Nativo.

EN · Requires a native executable.

ES · Requiere un ejecutable nativo.

```tripol
import tripol.process

show "Done"
process.exit(0)
```

### tripol.profiler — 2 functions, 0 methods

#### profiler.start

```tripol
func profiler.start() ->int
```

EN · Start measuring monotonic elapsed time in nanoseconds.

ES · Inicia una medición de tiempo monotónico en nanosegundos.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Measures elapsed time, not CPU or heap samples.

ES · Mide tiempo transcurrido, no muestras de CPU ni de memoria.

```tripol
import tripol.profiler

start = profiler.start()
show profiler.elapsed(start) >= 0
```

**Expected output / Salida esperada:**

```output
true
```

#### profiler.elapsed

```tripol
func profiler.elapsed(started:int) ->int
```

EN · Return elapsed nanoseconds since a profiler timestamp.

ES · Devuelve los nanosegundos transcurridos desde una marca del perfilador.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · The sum is 4950; the time varies by execution.

ES · La suma es 4950; el tiempo varía según la ejecución.

```tripol
import tripol.profiler

start = profiler.start()
total = 0
for i in range(100) {total += i}
show total
show profiler.elapsed(start)
```

### tripol.queue — 7 functions, 0 methods

#### queue.create

```tripol
func queue.create(limit=32) ->ints
```

EN · Create an empty bounded FIFO queue.

ES · Crea una cola FIFO vacía de capacidad fija.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.queue

q = queue.create(3)
show queue.size(q)
```

**Expected output / Salida esperada:**

```output
0
```

#### queue.capacity

```tripol
func queue.capacity(q:ints) ->int
```

EN · Return the maximum number of stored integers.

ES · Devuelve la cantidad máxima de enteros almacenados.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.queue

q = queue.create(3)
show queue.capacity(q)
```

**Expected output / Salida esperada:**

```output
3
```

#### queue.size

```tripol
func queue.size(q:ints) ->int
```

EN · Return the number of stored integers.

ES · Devuelve la cantidad de enteros almacenados.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.queue

q = queue.create(3)
queue.push(q, 10)
show queue.size(q)
```

**Expected output / Salida esperada:**

```output
1
```

#### queue.push

```tripol
func queue.push(q:ints,value:int) ->bool
```

EN · Add an integer; return false when the container is full.

ES · Añade un entero; devuelve false cuando el contenedor está lleno.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.queue

q = queue.create(3)
show queue.push(q, 10)
```

**Expected output / Salida esperada:**

```output
true
```

#### queue.peek

```tripol
func queue.peek(q:ints) ->int
```

EN · Read the oldest value without removing it.

ES · Lee el valor más antiguo sin eliminarlo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Must not be empty.

ES · No debe estar vacío.

```tripol
import tripol.queue

q = queue.create(3)
queue.push(q, 10)
queue.push(q, 20)
show queue.peek(q)
```

**Expected output / Salida esperada:**

```output
10
```

#### queue.pop

```tripol
func queue.pop(q:ints) ->int
```

EN · Remove and return the oldest value.

ES · Elimina y devuelve el valor más antiguo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Must not be empty.

ES · No debe estar vacío.

```tripol
import tripol.queue

q = queue.create(3)
queue.push(q, 10)
queue.push(q, 20)
show queue.pop(q)
```

**Expected output / Salida esperada:**

```output
10
```

#### queue.clear

```tripol
func queue.clear(q:ints) ->int
```

EN · Remove all logical entries and return the previous count.

ES · Elimina todas las entradas lógicas y devuelve la cantidad anterior.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.queue

q = queue.create(3)
queue.push(q, 10)
queue.push(q, 20)
show queue.clear(q)
show queue.size(q)
```

**Expected output / Salida esperada:**

```output
2
0
```

### tripol.random — 41 functions, 6 methods

#### random.next

```tripol
func random.next(seed:int) -> int
```

EN · Advance the deterministic pseudorandom seed.

ES · Avanza la semilla pseudoaleatoria determinista.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Not cryptographically secure; seed must be 1–2147483646.

ES · No es criptográficamente seguro; semilla de 1 a 2147483646.

```tripol
import tripol.random

show random.next(1)
```

**Expected output / Salida esperada:**

```output
48271
```

#### random.unit

```tripol
func random.unit(seed:int) -> float
func random.unit() ->float
```

EN · Legacy seeded Park–Miller unit or global Xoshiro unit in [0,1).

ES · Unidad Park–Miller con semilla o unidad Xoshiro global en [0,1).

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

show random.unit(1) > 0.0
```

**Expected output / Salida esperada:**

```output
true
```

#### random.bounded

```tripol
func random.bounded(seed:int,limit:int) -> int
```

EN · Generate a deterministic integer from 0 to limit-1.

ES · Genera un entero determinista desde 0 hasta limit-1.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

show random.bounded(1, 10)
```

**Expected output / Salida esperada:**

```output
0
```

#### random.seed

```tripol
func random.seed(value:int) ->int
```

EN · Set the global seed

ES · Establece la semilla global

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

show random.seed(42)
```

**Expected output / Salida esperada:**

```output
42
```

#### random.reset

```tripol
func random.reset() ->int
```

EN · Replay the last global seed

ES · Reinicia la última semilla global

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

random.seed(42)
a=random.int(1,100)
random.reset()
show a==random.int(1,100)
```

**Expected output / Salida esperada:**

```output
true
```

#### random.int

```tripol
func random.int(low:int,high:int) ->int
```

EN · Unbiased inclusive integer interval

ES · Intervalo entero inclusivo sin sesgo de módulo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

random.seed(42)
show random.int(5,5)==5
```

**Expected output / Salida esperada:**

```output
true
```

#### random.float

```tripol
func random.float(low:float,high:float) ->float
```

EN · Uniform decimal interval

ES · Intervalo decimal uniforme

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

random.seed(42)
x=random.float(0.0,1.0)
show x>=0.0 and x<=1.0
```

**Expected output / Salida esperada:**

```output
true
```

#### random.bool

```tripol
func random.bool() ->bool
```

EN · Random boolean

ES · Booleano aleatorio

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

random.seed(42)
a=random.bool()
random.reset()
show a==random.bool()
```

**Expected output / Salida esperada:**

```output
true
```

#### random.range

```tripol
func random.range(low:int,high:int) ->int
func random.range(low:float,high:float) ->float
```

EN · Integer or decimal interval

ES · Intervalo entero o decimal

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

random.seed(42)
show random.range(4,4)==4,random.range(2.0,2.0)==2.0
```

**Expected output / Salida esperada:**

```output
true true
```

#### random.sign

```tripol
func random.sign() ->int
```

EN · Random -1 or 1

ES · Signo aleatorio -1 o 1

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

random.seed(42)
x=random.sign()
show x==-1 or x==1
```

**Expected output / Salida esperada:**

```output
true
```

#### random.digit

```tripol
func random.digit() ->int
```

EN · Random digit 0..9

ES · Dígito aleatorio 0..9

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

random.seed(42)
x=random.digit()
show x>=0 and x<=9
```

**Expected output / Salida esperada:**

```output
true
```

#### random.chance

```tripol
func random.chance(percent:float) ->bool
func random.chance(percent:int) ->bool
```

EN · Percent probability 0..100

ES · Probabilidad porcentual 0..100

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

show random.chance(0),random.chance(100)
```

**Expected output / Salida esperada:**

```output
false true
```

#### random.bernoulli

```tripol
func random.bernoulli(p:float) ->bool
```

EN · Bernoulli probability 0..1

ES · Probabilidad Bernoulli 0..1

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

show random.bernoulli(0.0),random.bernoulli(1.0)
```

**Expected output / Salida esperada:**

```output
false true
```

#### random.uniform

```tripol
func random.uniform(low:float,high:float) ->float
```

EN · Uniform decimal distribution

ES · Distribución decimal uniforme

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

show random.uniform(2.0,2.0)==2.0
```

**Expected output / Salida esperada:**

```output
true
```

#### random.normal

```tripol
func random.normal(mean=0.0,deviation=1.0) ->float
```

EN · Box–Muller normal distribution

ES · Distribución normal Box–Muller

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

random.seed(42)
show random.normal(10.0,0.0)==10.0
```

**Expected output / Salida esperada:**

```output
true
```

#### random.exponential

```tripol
func random.exponential(rate:float) ->float
```

EN · Exponential distribution with positive rate

ES · Distribución exponencial con tasa positiva

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

random.seed(42)
show random.exponential(2.0)>=0.0
```

**Expected output / Salida esperada:**

```output
true
```

#### random.binomial

```tripol
func random.binomial(trials:int,p:float) ->int
```

EN · Binomial count of successes

ES · Número binomial de éxitos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

show random.binomial(10,1.0)==10
```

**Expected output / Salida esperada:**

```output
true
```

#### random.poisson

```tripol
func random.poisson(lambda:float) ->int
```

EN · Poisson count (lambda 0..30)

ES · Conteo de Poisson (lambda 0..30)

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

show random.poisson(0.0)
```

**Expected output / Salida esperada:**

```output
0
```

#### random.triangular

```tripol
func random.triangular(low:float,high:float,mode:float) ->float
```

EN · Triangular distribution

ES · Distribución triangular

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

random.seed(42)
x=random.triangular(0.0,1.0,0.5)
show x>=0.0 and x<=1.0
```

**Expected output / Salida esperada:**

```output
true
```

#### random.permutation

```tripol
func random.permutation(n:int) ->list
```

EN · Fisher–Yates permutation of indices

ES · Permutación Fisher–Yates de índices

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

random.seed(42)
p=random.permutation(5)
p.sort()
show p
```

**Expected output / Salida esperada:**

```output
[0, 1, 2, 3, 4]
```

#### random.unique_ints

```tripol
func random.unique_ints(low:int,high:int,count:int) ->list
```

EN · Sample unique integers

ES · Muestra de enteros únicos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

random.seed(42)
p=random.unique_ints(5,7,3)
p.sort()
show p
```

**Expected output / Salida esperada:**

```output
[5, 6, 7]
```

#### random.weighted_choice

```tripol
func random.weighted_choice(weights:float_list) ->int
func random.weighted_choice(items:list,weights:float_list) ->int
func random.weighted_choice(items:string_list,weights:float_list) ->string
func random.weighted_choice(items:float_list,weights:float_list) ->float
func random.weighted_choice(items:bool_list,weights:float_list) ->bool
```

EN · Select by nonnegative weights; one argument returns an index

ES · Elige según pesos no negativos; un argumento devuelve índice

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

items=list(["a","b"])
weights=list([0.0,1.0])
show random.weighted_choice(items,weights)
```

**Expected output / Salida esperada:**

```output
b
```

#### random.choice

```tripol
func random.choice(items:list) ->int
func random.choice(items:string_list) ->string
func random.choice(items:float_list) ->float
func random.choice(items:bool_list) ->bool
```

EN · Choose one element of a typed list

ES · Elige un elemento de una lista tipada

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

show random.choice(list(["Ada"]))
```

**Expected output / Salida esperada:**

```output
Ada
```

#### random.choices

```tripol
func random.choices(items:list,count:int) ->list
func random.choices(items:string_list,count:int) ->string_list
func random.choices(items:float_list,count:int) ->float_list
func random.choices(items:bool_list,count:int) ->bool_list
```

EN · Sample with replacement

ES · Selecciona con reemplazo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

show random.choices(list([7]),3)
```

**Expected output / Salida esperada:**

```output
[7, 7, 7]
```

#### random.shuffle

```tripol
func random.shuffle(items:list) ->list
func random.shuffle(items:string_list) ->string_list
func random.shuffle(items:float_list) ->float_list
func random.shuffle(items:bool_list) ->bool_list
```

EN · Return a shuffled copy of a list

ES · Devuelve una copia mezclada de una lista

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

random.seed(42)
a=list([1,2,3])
b=random.shuffle(a)
b.sort()
show b,a
```

**Expected output / Salida esperada:**

```output
[1, 2, 3] [1, 2, 3]
```

#### random.sample

```tripol
func random.sample(items:list,count:int) ->list
func random.sample(items:string_list,count:int) ->string_list
func random.sample(items:float_list,count:int) ->float_list
func random.sample(items:bool_list,count:int) ->bool_list
```

EN · Sample positions without replacement

ES · Selecciona posiciones sin reemplazo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

random.seed(42)
a=random.sample(list([1,2,3]),3)
a.sort()
show a
```

**Expected output / Salida esperada:**

```output
[1, 2, 3]
```

#### random.letter

```tripol
func random.letter() ->string
```

EN · Random ASCII letter

ES · Letra ASCII aleatoria

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

show len(random.letter())
```

**Expected output / Salida esperada:**

```output
1
```

#### random.lowercase

```tripol
func random.lowercase() ->string
```

EN · Random lowercase ASCII letter

ES · Letra ASCII minúscula aleatoria

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

show len(random.lowercase())
```

**Expected output / Salida esperada:**

```output
1
```

#### random.uppercase

```tripol
func random.uppercase() ->string
```

EN · Random uppercase ASCII letter

ES · Letra ASCII mayúscula aleatoria

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

show len(random.uppercase())
```

**Expected output / Salida esperada:**

```output
1
```

#### random.string

```tripol
func random.string(length:int,alphabet="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ") ->string
```

EN · Random string from an ASCII alphabet

ES · Texto aleatorio de alfabeto ASCII

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

show random.string(4,"x")
```

**Expected output / Salida esperada:**

```output
xxxx
```

#### random.alphanumeric

```tripol
func random.alphanumeric(length:int) ->string
```

EN · Random ASCII alphanumeric text

ES · Texto alfanumérico ASCII aleatorio

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

show len(random.alphanumeric(8))
```

**Expected output / Salida esperada:**

```output
8
```

#### random.hex

```tripol
func random.hex(length:int) ->string
```

EN · Random lowercase hexadecimal text

ES · Texto hexadecimal en minúsculas aleatorio

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

show len(random.hex(8))
```

**Expected output / Salida esperada:**

```output
8
```

#### random.dice

```tripol
func random.dice(sides=6) ->int
```

EN · Roll an inclusive die

ES · Lanza un dado inclusivo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

show random.dice(1)
```

**Expected output / Salida esperada:**

```output
1
```

#### random.coin

```tripol
func random.coin() ->string
```

EN · Return heads or tails

ES · Devuelve heads o tails

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

random.seed(42)
x=random.coin()
show x=="heads" or x=="tails"
```

**Expected output / Salida esperada:**

```output
true
```

#### random.color

```tripol
func random.color() ->int
```

EN · Packed RGB24 color

ES · Color RGB24 empaquetado

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

random.seed(42)
x=random.color()
show x>=0 and x<=16777215
```

**Expected output / Salida esperada:**

```output
true
```

#### random.angle

```tripol
func random.angle() ->float
```

EN · Uniform angle in radians

ES · Ángulo uniforme en radianes

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

random.seed(42)
x=random.angle()
show x>=0.0 and x<6.283185307179586
```

**Expected output / Salida esperada:**

```output
true
```

#### random.point2d

```tripol
func random.point2d(low:float,high:float) ->float_list
```

EN · Uniform 2D point

ES · Punto uniforme 2D

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

p=random.point2d(1.0,1.0)
show len(p),p[0]==1.0,p[1]==1.0
```

**Expected output / Salida esperada:**

```output
2 true true
```

#### random.point3d

```tripol
func random.point3d(low:float,high:float) ->float_list
```

EN · Uniform 3D point

ES · Punto uniforme 3D

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

p=random.point3d(1.0,1.0)
show len(p),p[2]==1.0
```

**Expected output / Salida esperada:**

```output
3 true
```

#### random.direction2d

```tripol
func random.direction2d() ->float_list
```

EN · Uniform unit direction in 2D

ES · Dirección unitaria uniforme 2D

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

random.seed(42)
p=random.direction2d()
show len(p),p[0]*p[0]+p[1]*p[1]>0.999999
```

**Expected output / Salida esperada:**

```output
2 true
```

#### random.direction3d

```tripol
func random.direction3d() ->float_list
```

EN · Uniform unit direction on a sphere

ES · Dirección unitaria uniforme en una esfera

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

random.seed(42)
p=random.direction3d()
show len(p),p[0]*p[0]+p[1]*p[1]+p[2]*p[2]>0.999999
```

**Expected output / Salida esperada:**

```output
3 true
```

#### random.generator

```tripol
func random.generator(value:int) ->Generator
```

EN · Create an independent seeded generator

ES · Crea un generador independiente con semilla

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

g=random.generator(42)
h=random.generator(42)
show g.int(1,100)==h.int(1,100)
```

**Expected output / Salida esperada:**

```output
true
```

#### random.Generator.seed

```tripol
func random.Generator.seed(value:int) ->int
```

EN · Reseed independent generator

ES · Cambia la semilla independiente

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

g=random.generator(42)
show g.seed(7)
```

**Expected output / Salida esperada:**

```output
7
```

#### random.Generator.reset

```tripol
func random.Generator.reset() ->int
```

EN · Replay independent seed

ES · Reinicia la semilla independiente

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

g=random.generator(42)
a=g.int(1,100)
g.reset()
show a==g.int(1,100)
```

**Expected output / Salida esperada:**

```output
true
```

#### random.Generator.int

```tripol
func random.Generator.int(low:int,high:int) ->int
```

EN · Unbiased integer interval

ES · Intervalo entero sin sesgo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

g=random.generator(42)
show g.int(3,3)
```

**Expected output / Salida esperada:**

```output
3
```

#### random.Generator.unit

```tripol
func random.Generator.unit() ->float
```

EN · Independent decimal in [0,1)

ES · Decimal independiente en [0,1)

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

g=random.generator(42)
x=g.unit()
show x>=0.0 and x<1.0
```

**Expected output / Salida esperada:**

```output
true
```

#### random.Generator.float

```tripol
func random.Generator.float(low:float,high:float) ->float
```

EN · Independent uniform decimal interval

ES · Intervalo decimal uniforme independiente

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

g=random.generator(42)
show g.float(3.0,3.0)==3.0
```

**Expected output / Salida esperada:**

```output
true
```

#### random.Generator.bool

```tripol
func random.Generator.bool() ->bool
```

EN · Independent random boolean

ES · Booleano aleatorio independiente

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.random

g=random.generator(42)
a=g.bool()
g.reset()
show a==g.bool()
```

**Expected output / Salida esperada:**

```output
true
```

### tripol.regex — 2 functions, 0 methods

#### regex.valid

```tripol
func regex.valid(pattern:string) ->bool
```

EN · Check if a pattern uses the supported literal, dot and star syntax.

ES · Comprueba si el patrón usa la sintaxis admitida de literales, punto y asterisco.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.regex

show regex.valid("ab.*")
```

**Expected output / Salida esperada:**

```output
true
```

#### regex.matches

```tripol
func regex.matches(pattern:string,value:string) ->bool
```

EN · Match the complete string against a bounded byte-oriented pattern.

ES · Compara toda la cadena con un patrón acotado que opera sobre bytes.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.regex

show regex.matches("ab.*","abacus")
```

**Expected output / Salida esperada:**

```output
true
```

### tripol.search — 4 functions, 0 methods

#### search.linear

```tripol
func search.linear(a:ints, value:int) -> int
```

EN · Find the first occurrence of a value, or -1.

ES · Busca la primera aparición de un valor, o -1.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.search

a = [8, 3, 8]
show search.linear(a, 8)
```

**Expected output / Salida esperada:**

```output
0
```

#### search.lower_bound

```tripol
func search.lower_bound(a:ints, value:int) -> int
```

EN · Find the insertion index in an ascending sorted array.

ES · Busca el índice de inserción en un arreglo ordenado ascendentemente.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.search

a = [1, 3, 5]
show search.lower_bound(a, 4)
```

**Expected output / Salida esperada:**

```output
2
```

#### search.binary

```tripol
func search.binary(a:ints, value:int) -> int
```

EN · Find a value in an ascending sorted array, or -1.

ES · Busca un valor en un arreglo ordenado ascendentemente, o -1.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.search

a = [1, 3, 5]
show search.binary(a, 5)
```

**Expected output / Salida esperada:**

```output
2
```

#### search.last

```tripol
func search.last(a:ints,value:int) -> int
```

EN · Find the last occurrence of a value, or -1.

ES · Busca la última aparición de un valor, o -1.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.search

a = [8, 3, 8]
show search.last(a, 8)
```

**Expected output / Salida esperada:**

```output
2
```

### tripol.sequences — 4 functions, 0 methods

#### sequences.arithmetic

```tripol
func sequences.arithmetic(n:int,start:int,step:int) ->ints
```

EN · Create a sequence by adding a constant step.

ES · Crea una secuencia sumando un paso constante.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.sequences

show sequences.arithmetic(4, 2, 3)
```

**Expected output / Salida esperada:**

```output
[2, 5, 8, 11]
```

#### sequences.fibonacci

```tripol
func sequences.fibonacci(n:int) ->ints
```

EN · Create the first n Fibonacci numbers, beginning at zero.

ES · Crea los primeros n números de Fibonacci empezando por cero.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.sequences

show sequences.fibonacci(7)
```

**Expected output / Salida esperada:**

```output
[0, 1, 1, 2, 3, 5, 8]
```

#### sequences.factorial

```tripol
func sequences.factorial(n:int) ->int
```

EN · Calculate n factorial for integers from 0 to 20.

ES · Calcula el factorial de un entero de 0 a 20.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.sequences

show sequences.factorial(5)
```

**Expected output / Salida esperada:**

```output
120
```

#### sequences.triangular

```tripol
func sequences.triangular(n:int) ->int
```

EN · Calculate the sum of integers from 1 to n.

ES · Calcula la suma de enteros desde 1 hasta n.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.sequences

show sequences.triangular(5)
```

**Expected output / Salida esperada:**

```output
15
```

### tripol.simd — 1 functions, 0 methods

#### simd.equal

```tripol
func simd.equal(a:ints,b:ints) ->bool
```

EN · Compare lengths and contents of two integer arrays.

ES · Compara la longitud y el contenido de dos arreglos de enteros.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.simd

a = [1, 2]
b = [1, 2]
show simd.equal(a, b)
```

**Expected output / Salida esperada:**

```output
true
```

### tripol.sort — 4 functions, 0 methods

#### sort.sift

```tripol
func sort.sift(a:ints, root:int, size:int) -> int
```

EN · Restore the max-heap property below a selected root in a dynamic array.

ES · Restaura la propiedad de montículo máximo bajo una raíz en un arreglo dinámico.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Advanced helper; use ascending() for ordinary sorting.

ES · Función avanzada; usa ascending() para ordenar normalmente.

```tripol
import tripol.sort

a = ints(3)
a[0] = 1
a[1] = 3
a[2] = 2
sort.sift(a, 0, 3)
show a
```

**Expected output / Salida esperada:**

```output
[3, 1, 2]
```

#### sort.ascending

```tripol
func sort.ascending(a:ints) -> ints
```

EN · Return a sorted copy from smallest to largest.

ES · Devuelve una copia ordenada de menor a mayor.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.sort

a = [3, 1, 2]
show sort.ascending(a)
```

**Expected output / Salida esperada:**

```output
[1, 2, 3]
```

#### sort.descending

```tripol
func sort.descending(a:ints) -> ints
```

EN · Return a sorted copy from largest to smallest.

ES · Devuelve una copia ordenada de mayor a menor.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.sort

a = [3, 1, 2]
show sort.descending(a)
```

**Expected output / Salida esperada:**

```output
[3, 2, 1]
```

#### sort.sorted

```tripol
func sort.sorted(a:ints) -> bool
```

EN · Check whether an array is sorted in ascending order.

ES · Comprueba si un arreglo está ordenado ascendentemente.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.sort

a = [1, 2, 3]
show sort.sorted(a)
```

**Expected output / Salida esperada:**

```output
true
```

### tripol.stack — 7 functions, 0 methods

#### stack.create

```tripol
func stack.create(limit=32) ->ints
```

EN · Create an empty bounded LIFO stack.

ES · Crea una pila LIFO vacía de capacidad fija.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stack

s = stack.create(3)
show stack.size(s)
```

**Expected output / Salida esperada:**

```output
0
```

#### stack.capacity

```tripol
func stack.capacity(s:ints) ->int
```

EN · Return the maximum number of stored integers.

ES · Devuelve la cantidad máxima de enteros almacenados.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stack

s = stack.create(3)
show stack.capacity(s)
```

**Expected output / Salida esperada:**

```output
3
```

#### stack.size

```tripol
func stack.size(s:ints) ->int
```

EN · Return the number of stored integers.

ES · Devuelve la cantidad de enteros almacenados.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stack

s = stack.create(3)
stack.push(s, 10)
show stack.size(s)
```

**Expected output / Salida esperada:**

```output
1
```

#### stack.push

```tripol
func stack.push(s:ints,value:int) ->bool
```

EN · Add an integer; return false when the container is full.

ES · Añade un entero; devuelve false cuando el contenedor está lleno.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stack

s = stack.create(3)
show stack.push(s, 10)
```

**Expected output / Salida esperada:**

```output
true
```

#### stack.peek

```tripol
func stack.peek(s:ints) ->int
```

EN · Read the last inserted value without removing it.

ES · Lee el último valor insertado sin eliminarlo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Must not be empty.

ES · No debe estar vacío.

```tripol
import tripol.stack

s = stack.create(3)
stack.push(s, 10)
stack.push(s, 20)
show stack.peek(s)
```

**Expected output / Salida esperada:**

```output
20
```

#### stack.pop

```tripol
func stack.pop(s:ints) ->int
```

EN · Remove and return the last inserted value.

ES · Elimina y devuelve el último valor insertado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Must not be empty.

ES · No debe estar vacío.

```tripol
import tripol.stack

s = stack.create(3)
stack.push(s, 10)
stack.push(s, 20)
show stack.pop(s)
```

**Expected output / Salida esperada:**

```output
20
```

#### stack.clear

```tripol
func stack.clear(s:ints) ->int
```

EN · Remove all logical entries and return the previous count.

ES · Elimina todas las entradas lógicas y devuelve la cantidad anterior.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stack

s = stack.create(3)
stack.push(s, 10)
stack.push(s, 20)
show stack.clear(s)
show stack.size(s)
```

**Expected output / Salida esperada:**

```output
2
0
```

### tripol.stats — 61 functions, 11 methods

#### stats.mean

```tripol
func stats.mean(a:ints) ->float
func stats.mean(a:float_list) ->float
```

EN · Calculate the arithmetic average of a nonempty array.

ES · Calcula el promedio aritmético de un arreglo no vacío.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a = [2, 4, 6]
show stats.mean(a)
```

**Expected output / Salida esperada:**

```output
4.000000
```

#### stats.accumulator

```tripol
func stats.accumulator() ->StatsAccumulator
```

EN · Create a constant-space streaming statistics accumulator

ES · Crea un acumulador estadístico de memoria constante

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

s=stats.accumulator()
s.add(10)
s.add(20)
show s.mean()
```

**Expected output / Salida esperada:**

```output
15.000000
```

#### stats.total

```tripol
func stats.total(a:ints) -> int
func stats.total(a:float_list) ->float
```

EN · Sum all array elements.

ES · Suma todos los elementos del arreglo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a = [2, 4, 6]
show stats.total(a)
```

**Expected output / Salida esperada:**

```output
12
```

#### stats.minimum

```tripol
func stats.minimum(a:ints) -> int
func stats.minimum(a:float_list) ->float
```

EN · Find the smallest element of a nonempty array.

ES · Busca el menor elemento de un arreglo no vacío.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a = [2, 4, 6]
show stats.minimum(a)
```

**Expected output / Salida esperada:**

```output
2
```

#### stats.maximum

```tripol
func stats.maximum(a:ints) -> int
func stats.maximum(a:float_list) ->float
```

EN · Find the largest element of a nonempty array.

ES · Busca el mayor elemento de un arreglo no vacío.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a = [2, 4, 6]
show stats.maximum(a)
```

**Expected output / Salida esperada:**

```output
6
```

#### stats.predict

```tripol
func stats.predict(model:LinearModel,x:float) ->float
func stats.predict(model:LinearModel,x:int) ->float
```

EN · Predict from a fitted linear model

ES · Predice usando un modelo lineal ajustado

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
m=stats.linear_regression(a,b)
show stats.predict(m,6)
```

**Expected output / Salida esperada:**

```output
12.000000
```

#### stats.variance

```tripol
func stats.variance(a:ints) ->float
func stats.variance(a:float_list) ->float
```

EN · Calculate population variance (divide by n).

ES · Calcula la varianza poblacional (divide entre n).

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a = [2, 4]
show stats.variance(a)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### stats.deviation

```tripol
func stats.deviation(a:ints) ->float
func stats.deviation(a:float_list) ->float
```

EN · Calculate population standard deviation.

ES · Calcula la desviación estándar poblacional.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a = [2, 4]
show stats.deviation(a)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### stats.sample_variance

```tripol
func stats.sample_variance(a:ints) ->float
func stats.sample_variance(a:float_list) ->float
```

EN · Sample variance with n-1 denominator

ES · Varianza muestral con denominador n-1

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.sample_variance(a)
```

**Expected output / Salida esperada:**

```output
2.500000
```

#### stats.sample_deviation

```tripol
func stats.sample_deviation(a:ints) ->float
func stats.sample_deviation(a:float_list) ->float
```

EN · Sample standard deviation

ES · Desviación estándar muestral

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

b=[1,3]
show stats.sample_deviation(b)
```

**Expected output / Salida esperada:**

```output
1.414214
```

#### stats.quantile

```tripol
func stats.quantile(a:ints,q:float) ->float
func stats.quantile(a:float_list,q:float) ->float
```

EN · Interpolated quantile 0..1

ES · Cuantil interpolado 0..1

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.quantile(a,0.25)
```

**Expected output / Salida esperada:**

```output
2.000000
```

#### stats.percentile

```tripol
func stats.percentile(a:ints,p:float) ->float
func stats.percentile(a:float_list,p:float) ->float
```

EN · Interpolated percentile 0..100

ES · Percentil interpolado 0..100

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.percentile(a,75.0)
```

**Expected output / Salida esperada:**

```output
4.000000
```

#### stats.median

```tripol
func stats.median(a:ints) ->float
func stats.median(a:float_list) ->float
```

EN · Type-7 interpolated median

ES · Mediana interpolada tipo 7

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.median(a)
```

**Expected output / Salida esperada:**

```output
3.000000
```

#### stats.mode

```tripol
func stats.mode(a:ints) ->int
func stats.mode(a:float_list) ->float
```

EN · Most frequent value; ties choose smallest

ES · Moda; en empate elige el menor

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.mode(a)
```

**Expected output / Salida esperada:**

```output
1
```

#### stats.range

```tripol
func stats.range(a:ints) ->float
func stats.range(a:float_list) ->float
```

EN · Maximum minus minimum as float

ES · Máximo menos mínimo como decimal

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.range(a)
```

**Expected output / Salida esperada:**

```output
4.000000
```

#### stats.midrange

```tripol
func stats.midrange(a:ints) ->float
func stats.midrange(a:float_list) ->float
```

EN · Midpoint of extrema

ES · Punto medio de los extremos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.midrange(a)
```

**Expected output / Salida esperada:**

```output
3.000000
```

#### stats.geometric_mean

```tripol
func stats.geometric_mean(a:ints) ->float
func stats.geometric_mean(a:float_list) ->float
```

EN · Geometric mean of nonnegative values

ES · Media geométrica de valores no negativos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

b=[4,4,4]
show stats.geometric_mean(b)
```

**Expected output / Salida esperada:**

```output
4.000000
```

#### stats.harmonic_mean

```tripol
func stats.harmonic_mean(a:ints) ->float
func stats.harmonic_mean(a:float_list) ->float
```

EN · Harmonic mean of positive values

ES · Media armónica de valores positivos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

b=[4,4,4]
show stats.harmonic_mean(b)
```

**Expected output / Salida esperada:**

```output
4.000000
```

#### stats.weighted_mean

```tripol
func stats.weighted_mean(a:ints,weights:float_list) ->float
func stats.weighted_mean(a:float_list,weights:float_list) ->float
```

EN · Mean with nonnegative float weights

ES · Media con pesos decimales no negativos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
w=list([1.0,1.0,1.0,1.0,1.0])
show stats.weighted_mean(a,w)
```

**Expected output / Salida esperada:**

```output
3.000000
```

#### stats.trimmed_mean

```tripol
func stats.trimmed_mean(a:ints,fraction:float) ->float
func stats.trimmed_mean(a:float_list,fraction:float) ->float
```

EN · Mean after removing floor(n*fraction) values at each end

ES · Media tras descartar floor(n*fracción) valores en cada extremo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.trimmed_mean(a,0.2)
```

**Expected output / Salida esperada:**

```output
3.000000
```

#### stats.rms

```tripol
func stats.rms(a:ints) ->float
func stats.rms(a:float_list) ->float
```

EN · Scaled root mean square

ES · Media cuadrática escalada

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

b=[3,3,3]
show stats.rms(b)
```

**Expected output / Salida esperada:**

```output
3.000000
```

#### stats.summary

```tripol
func stats.summary(a:ints) ->Summary
func stats.summary(a:float_list) ->Summary
```

EN · Return summary record with count, total, mean, median, extrema, variance and deviation

ES · Devuelve resumen con conteo, suma, media, mediana, extremos, varianza y desviación

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
s=stats.summary(a)
show s.count,s.mean,s.variance
```

**Expected output / Salida esperada:**

```output
5 3.000000 2.000000
```

#### stats.mean_absolute_deviation

```tripol
func stats.mean_absolute_deviation(a:ints) ->float
func stats.mean_absolute_deviation(a:float_list) ->float
```

EN · Mean absolute deviation from mean

ES · Desviación absoluta media respecto de la media

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.mean_absolute_deviation(a)
```

**Expected output / Salida esperada:**

```output
1.200000
```

#### stats.median_absolute_deviation

```tripol
func stats.median_absolute_deviation(a:ints) ->float
func stats.median_absolute_deviation(a:float_list) ->float
```

EN · Median absolute deviation from median

ES · Desviación absoluta mediana respecto de la mediana

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.median_absolute_deviation(a)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### stats.standard_error

```tripol
func stats.standard_error(a:ints) ->float
func stats.standard_error(a:float_list) ->float
```

EN · Sample deviation divided by square root of n

ES · Desviación muestral dividida por raíz de n

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.standard_error(a)
```

**Expected output / Salida esperada:**

```output
0.707107
```

#### stats.coefficient_variation

```tripol
func stats.coefficient_variation(a:ints) ->float
func stats.coefficient_variation(a:float_list) ->float
```

EN · Population deviation / absolute mean

ES · Desviación poblacional / valor absoluto de media

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.coefficient_variation(a)
```

**Expected output / Salida esperada:**

```output
0.471405
```

#### stats.skewness

```tripol
func stats.skewness(a:ints) ->float
func stats.skewness(a:float_list) ->float
```

EN · Population standardized third moment

ES · Tercer momento poblacional estandarizado

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.skewness(a)
```

**Expected output / Salida esperada:**

```output
0.000000
```

#### stats.kurtosis

```tripol
func stats.kurtosis(a:ints) ->float
func stats.kurtosis(a:float_list) ->float
```

EN · Population excess kurtosis

ES · Exceso de curtosis poblacional

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.kurtosis(a)
```

**Expected output / Salida esperada:**

```output
-1.300000
```

#### stats.z_score

```tripol
func stats.z_score(a:ints,value:float) ->float
func stats.z_score(a:ints,value:int) ->float
func stats.z_score(a:float_list,value:float) ->float
func stats.z_score(a:float_list,value:int) ->float
```

EN · Standard score of an observation

ES · Puntuación estándar de una observación

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.z_score(a,3)
```

**Expected output / Salida esperada:**

```output
0.000000
```

#### stats.z_scores

```tripol
func stats.z_scores(a:ints) ->float_list
func stats.z_scores(a:float_list) ->float_list
```

EN · Standardize observations in original order

ES · Estandariza observaciones en orden original

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=stats.z_scores(a)
show b[2]
```

**Expected output / Salida esperada:**

```output
0.000000
```

#### stats.standardize

```tripol
func stats.standardize(a:ints) ->float_list
func stats.standardize(a:float_list) ->float_list
```

EN · Population z-score normalization

ES · Normalización poblacional z-score

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
v=stats.standardize(a)
show v[2]
```

**Expected output / Salida esperada:**

```output
0.000000
```

#### stats.quartiles

```tripol
func stats.quartiles(a:ints) ->float_list
func stats.quartiles(a:float_list) ->float_list
```

EN · Q1, median and Q3

ES · Q1, mediana y Q3

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.quartiles(a)
```

**Expected output / Salida esperada:**

```output
[2.000000, 3.000000, 4.000000]
```

#### stats.iqr

```tripol
func stats.iqr(a:ints) ->float
func stats.iqr(a:float_list) ->float
```

EN · Interquartile range

ES · Rango intercuartílico

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.iqr(a)
```

**Expected output / Salida esperada:**

```output
2.000000
```

#### stats.frequency

```tripol
func stats.frequency(a:ints,value:int) ->int
func stats.frequency(a:float_list,value:float) ->int
```

EN · Count exact matches

ES · Cuenta coincidencias exactas

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.frequency(a,2)
```

**Expected output / Salida esperada:**

```output
1
```

#### stats.relative_frequency

```tripol
func stats.relative_frequency(a:ints,value:int) ->float
func stats.relative_frequency(a:float_list,value:float) ->float
```

EN · Frequency divided by observation count

ES · Frecuencia dividida por número de observaciones

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.relative_frequency(a,2)
```

**Expected output / Salida esperada:**

```output
0.200000
```

#### stats.histogram

```tripol
func stats.histogram(a:ints,bins:int) ->ints
func stats.histogram(a:float_list,bins:int) ->ints
```

EN · Equal-width histogram counts, maximum included

ES · Conteos de histograma de ancho igual, máximo incluido

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.histogram(a,2)
```

**Expected output / Salida esperada:**

```output
[2, 3]
```

#### stats.outliers

```tripol
func stats.outliers(a:ints,factor=1.5) ->list
func stats.outliers(a:float_list,factor=1.5) ->float_list
```

EN · Tukey-fence outliers, original order

ES · Valores atípicos según cercas de Tukey, orden original

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

b=[1,1,2,3,100]
show stats.outliers(b)
```

**Expected output / Salida esperada:**

```output
[100]
```

#### stats.covariance

```tripol
func stats.covariance(a:ints,b:ints) ->float
func stats.covariance(a:float_list,b:float_list) ->float
```

EN · Population covariance of paired observations

ES · Covarianza poblacional de observaciones emparejadas

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.covariance(a,b)
```

**Expected output / Salida esperada:**

```output
4.000000
```

#### stats.sample_covariance

```tripol
func stats.sample_covariance(a:ints,b:ints) ->float
func stats.sample_covariance(a:float_list,b:float_list) ->float
```

EN · Sample covariance of paired observations

ES · Covarianza muestral de observaciones emparejadas

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.sample_covariance(a,b)
```

**Expected output / Salida esperada:**

```output
5.000000
```

#### stats.correlation

```tripol
func stats.correlation(a:ints,b:ints) ->float
func stats.correlation(a:float_list,b:float_list) ->float
```

EN · Pearson correlation

ES · Correlación de Pearson

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.correlation(a,b)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### stats.spearman

```tripol
func stats.spearman(a:ints,b:ints) ->float
func stats.spearman(a:float_list,b:float_list) ->float
```

EN · Spearman correlation with average tied ranks

ES · Correlación de Spearman con rangos promedio para empates

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.spearman(a,b)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### stats.linear_regression

```tripol
func stats.linear_regression(a:ints,b:ints) ->LinearModel
func stats.linear_regression(a:float_list,b:float_list) ->LinearModel
```

EN · Ordinary least squares with intercept

ES · Mínimos cuadrados ordinarios con intercepto

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
m=stats.linear_regression(a,b)
show m.predict(6)
```

**Expected output / Salida esperada:**

```output
12.000000
```

#### stats.slope

```tripol
func stats.slope(a:ints,b:ints) ->float
func stats.slope(a:float_list,b:float_list) ->float
```

EN · Least squares slope

ES · Pendiente de mínimos cuadrados

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.slope(a,b)
```

**Expected output / Salida esperada:**

```output
2.000000
```

#### stats.intercept

```tripol
func stats.intercept(a:ints,b:ints) ->float
func stats.intercept(a:float_list,b:float_list) ->float
```

EN · Least squares intercept

ES · Intercepto de mínimos cuadrados

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.intercept(a,b)
```

**Expected output / Salida esperada:**

```output
0.000000
```

#### stats.r_squared

```tripol
func stats.r_squared(a:ints,b:ints) ->float
func stats.r_squared(a:float_list,b:float_list) ->float
```

EN · Coefficient of determination

ES · Coeficiente de determinación

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.r_squared(a,b)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### stats.residuals

```tripol
func stats.residuals(a:ints,b:ints) ->float_list
func stats.residuals(a:float_list,b:float_list) ->float_list
```

EN · Observed minus fitted values

ES · Observaciones menos valores ajustados

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.residuals(a,b)
```

**Expected output / Salida esperada:**

```output
[0.000000, 0.000000, 0.000000, 0.000000, 0.000000]
```

#### stats.moving_average

```tripol
func stats.moving_average(a:ints,window:int) ->float_list
func stats.moving_average(a:float_list,window:int) ->float_list
```

EN · Full-window simple moving average

ES · Media móvil simple de ventanas completas

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.moving_average(a,3)
```

**Expected output / Salida esperada:**

```output
[2.000000, 3.000000, 4.000000]
```

#### stats.weighted_moving_average

```tripol
func stats.weighted_moving_average(a:ints,window:int) ->float_list
func stats.weighted_moving_average(a:float_list,window:int) ->float_list
```

EN · Full-window linearly weighted moving average

ES · Media móvil linealmente ponderada de ventanas completas

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.weighted_moving_average(a,2)
```

**Expected output / Salida esperada:**

```output
[1.666667, 2.666667, 3.666667, 4.666667]
```

#### stats.exponential_average

```tripol
func stats.exponential_average(a:ints,alpha:float) ->float_list
func stats.exponential_average(a:float_list,alpha:float) ->float_list
```

EN · Exponential moving average, initialized from first value

ES · Media móvil exponencial inicializada con primer valor

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.exponential_average(a,0.5)
```

**Expected output / Salida esperada:**

```output
[1.000000, 1.500000, 2.250000, 3.125000, 4.062500]
```

#### stats.growth_rate

```tripol
func stats.growth_rate(a:ints) ->float_list
func stats.growth_rate(a:float_list) ->float_list
```

EN · Consecutive percentage growth

ES · Crecimiento porcentual consecutivo

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.growth_rate(a)
```

**Expected output / Salida esperada:**

```output
[100.000000, 50.000000, 33.333333, 25.000000]
```

#### stats.difference

```tripol
func stats.difference(a:ints) ->float_list
func stats.difference(a:float_list) ->float_list
```

EN · Consecutive differences

ES · Diferencias consecutivas

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.difference(a)
```

**Expected output / Salida esperada:**

```output
[1.000000, 1.000000, 1.000000, 1.000000]
```

#### stats.cumulative_mean

```tripol
func stats.cumulative_mean(a:ints) ->float_list
func stats.cumulative_mean(a:float_list) ->float_list
```

EN · Running arithmetic mean

ES · Media aritmética acumulativa

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.cumulative_mean(a)
```

**Expected output / Salida esperada:**

```output
[1.000000, 1.500000, 2.000000, 2.500000, 3.000000]
```

#### stats.normalize

```tripol
func stats.normalize(a:ints) ->float_list
func stats.normalize(a:float_list) ->float_list
```

EN · Min-max normalization; constant input yields zeros

ES · Normalización min-max; entrada constante da ceros

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
show stats.normalize(a)
```

**Expected output / Salida esperada:**

```output
[0.000000, 0.250000, 0.500000, 0.750000, 1.000000]
```

#### stats.mae

```tripol
func stats.mae(a:ints,b:ints) ->float
func stats.mae(a:float_list,b:float_list) ->float
```

EN · Mean absolute prediction error

ES · Error absoluto medio de predicción

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.mae(a,b)
```

**Expected output / Salida esperada:**

```output
3.000000
```

#### stats.mse

```tripol
func stats.mse(a:ints,b:ints) ->float
func stats.mse(a:float_list,b:float_list) ->float
```

EN · Mean squared prediction error

ES · Error cuadrático medio de predicción

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.mse(a,b)
```

**Expected output / Salida esperada:**

```output
11.000000
```

#### stats.rmse

```tripol
func stats.rmse(a:ints,b:ints) ->float
func stats.rmse(a:float_list,b:float_list) ->float
```

EN · Root mean squared prediction error

ES · Raíz del error cuadrático medio

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.rmse(a,b)
```

**Expected output / Salida esperada:**

```output
3.316625
```

#### stats.mape

```tripol
func stats.mape(a:ints,b:ints) ->float
func stats.mape(a:float_list,b:float_list) ->float
```

EN · Mean absolute percentage error, nonzero actuals

ES · Error porcentual absoluto medio, valores reales no nulos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3,4,5]
b=[2,4,6,8,10]
show stats.mape(a,b)
```

**Expected output / Salida esperada:**

```output
100.000000
```

#### stats.accuracy

```tripol
func stats.accuracy(a:ints,b:ints) ->float
func stats.accuracy(a:bool_list,b:bool_list) ->float
```

EN · Binary classification accuracy

ES · Exactitud de clasificación binaria

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

actual=[1,1,0,0]
pred=[1,0,1,0]
show stats.accuracy(actual,pred)
```

**Expected output / Salida esperada:**

```output
0.500000
```

#### stats.precision

```tripol
func stats.precision(a:ints,b:ints) ->float
func stats.precision(a:bool_list,b:bool_list) ->float
```

EN · Binary positive predictive value

ES · Precisión de clasificación binaria

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

actual=[1,1,0,0]
pred=[1,0,1,0]
show stats.precision(actual,pred)
```

**Expected output / Salida esperada:**

```output
0.500000
```

#### stats.recall

```tripol
func stats.recall(a:ints,b:ints) ->float
func stats.recall(a:bool_list,b:bool_list) ->float
```

EN · Binary sensitivity

ES · Sensibilidad de clasificación binaria

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

actual=[1,1,0,0]
pred=[1,0,1,0]
show stats.recall(actual,pred)
```

**Expected output / Salida esperada:**

```output
0.500000
```

#### stats.f1_score

```tripol
func stats.f1_score(a:ints,b:ints) ->float
func stats.f1_score(a:bool_list,b:bool_list) ->float
```

EN · Binary F1 score

ES · Puntuación F1 binaria

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

actual=[1,1,0,0]
pred=[1,0,1,0]
show stats.f1_score(actual,pred)
```

**Expected output / Salida esperada:**

```output
0.500000
```

#### stats.LinearModel.predict

```tripol
func stats.LinearModel.predict(x:float) ->float
func stats.LinearModel.predict(x:int) ->float
```

EN · Predict from fitted model

ES · Predice con un modelo ajustado

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

a=[1,2,3]
b=[2,4,6]
m=stats.linear_regression(a,b)
show m.predict(4)
```

**Expected output / Salida esperada:**

```output
8.000000
```

#### stats.StatsAccumulator.add

```tripol
func stats.StatsAccumulator.add(value:float) ->int
func stats.StatsAccumulator.add(value:int) ->int
```

EN · Add an observation online

ES · Añade una observación en línea

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

s=stats.accumulator()
show s.add(5),s.add(6.0)
```

**Expected output / Salida esperada:**

```output
1 2
```

#### stats.StatsAccumulator.count

```tripol
func stats.StatsAccumulator.count() ->int
```

EN · Read observation count

ES · Lee el número de observaciones

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

s=stats.accumulator()
s.add(10)
show s.count()
```

**Expected output / Salida esperada:**

```output
1
```

#### stats.StatsAccumulator.mean

```tripol
func stats.StatsAccumulator.mean() ->float
```

EN · Read running mean

ES · Lee la media acumulada

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

s=stats.accumulator()
s.add(10)
s.add(20)
show s.mean()
```

**Expected output / Salida esperada:**

```output
15.000000
```

#### stats.StatsAccumulator.total

```tripol
func stats.StatsAccumulator.total() ->float
```

EN · Read compensated total

ES · Lee la suma compensada

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

s=stats.accumulator()
s.add(10)
s.add(20)
show s.total()
```

**Expected output / Salida esperada:**

```output
30.000000
```

#### stats.StatsAccumulator.variance

```tripol
func stats.StatsAccumulator.variance() ->float
```

EN · Read population variance

ES · Lee la varianza poblacional

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

s=stats.accumulator()
s.add(1)
s.add(3)
show s.variance()
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### stats.StatsAccumulator.sample_variance

```tripol
func stats.StatsAccumulator.sample_variance() ->float
```

EN · Read sample variance

ES · Lee la varianza muestral

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

s=stats.accumulator()
s.add(1)
s.add(3)
show s.sample_variance()
```

**Expected output / Salida esperada:**

```output
2.000000
```

#### stats.StatsAccumulator.deviation

```tripol
func stats.StatsAccumulator.deviation() ->float
```

EN · Read population standard deviation

ES · Lee la desviación estándar poblacional

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

s=stats.accumulator()
s.add(1)
s.add(3)
show s.deviation()
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### stats.StatsAccumulator.minimum

```tripol
func stats.StatsAccumulator.minimum() ->float
```

EN · Read running minimum

ES · Lee el mínimo acumulado

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

s=stats.accumulator()
s.add(3)
s.add(1)
show s.minimum()
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### stats.StatsAccumulator.maximum

```tripol
func stats.StatsAccumulator.maximum() ->float
```

EN · Read running maximum

ES · Lee el máximo acumulado

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

s=stats.accumulator()
s.add(3)
s.add(1)
show s.maximum()
```

**Expected output / Salida esperada:**

```output
3.000000
```

#### stats.StatsAccumulator.reset

```tripol
func stats.StatsAccumulator.reset() ->bool
```

EN · Clear observations and moments

ES · Reinicia observaciones y momentos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stats

s=stats.accumulator()
s.add(1)
show s.reset(),s.count()
```

**Expected output / Salida esperada:**

```output
true 0
```

### tripol.stream — 6 functions, 0 methods

#### stream.create

```tripol
func stream.create() ->ints
```

EN · Allocate a byte cursor positioned at the start of an array.

ES · Crea un cursor de bytes situado al comienzo de un arreglo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stream

cursor=stream.create()
show stream.position(cursor)
```

**Expected output / Salida esperada:**

```output
0
```

#### stream.position

```tripol
func stream.position(cursor:ints) ->int
```

EN · Read the cursor's zero-based byte offset.

ES · Lee la posición en bytes del cursor, a partir de cero.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stream

cursor=stream.create()
show stream.position(cursor)
```

**Expected output / Salida esperada:**

```output
0
```

#### stream.remaining

```tripol
func stream.remaining(cursor:ints,data:ints) ->int
```

EN · Count bytes available from the current offset to the end of the data.

ES · Cuenta los bytes disponibles desde la posición actual hasta el final de los datos.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stream

cursor=stream.create()
data=ints(3)
show stream.remaining(cursor,data)
```

**Expected output / Salida esperada:**

```output
3
```

#### stream.seek

```tripol
func stream.seek(cursor:ints,data:ints,offset:int) ->int
```

EN · Set the cursor to an offset within the data, including the end.

ES · Coloca el cursor en una posición de los datos, incluido el final.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stream

cursor=stream.create()
data=ints(3)
show stream.seek(cursor,data,2)
```

**Expected output / Salida esperada:**

```output
2
```

#### stream.read_byte

```tripol
func stream.read_byte(cursor:ints,data:ints) ->int
```

EN · Read a byte and advance the cursor by one.

ES · Lee un byte y avanza el cursor una posición.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stream

cursor=stream.create()
data=ints(1)
data[0]=255
show stream.read_byte(cursor,data)
```

**Expected output / Salida esperada:**

```output
255
```

#### stream.read_u16

```tripol
func stream.read_u16(cursor:ints,data:ints) ->int
```

EN · Read two bytes as a little-endian unsigned integer and advance the cursor.

ES · Lee dos bytes como un entero sin signo en orden little-endian y avanza el cursor.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.stream

cursor=stream.create()
data=ints(2)
data[0]=52
data[1]=18
show stream.read_u16(cursor,data)
```

**Expected output / Salida esperada:**

```output
4660
```

### tripol.system — 5 functions, 0 methods

#### system.platform

```tripol
func system.platform() -> string
```

EN · Return the current target platform name.

ES · Devuelve el nombre de la plataforma de ejecución.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Examples: windows, linux or web on the corresponding target.

ES · Ejemplos: windows, linux o web según el destino.

```tripol
import tripol.system

show system.platform()
```

#### system.architecture

```tripol
func system.architecture() -> string
```

EN · Return the target architecture name.

ES · Devuelve el nombre de la arquitectura de ejecución.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Native x86_64; web target wasm32 where the adapter is enabled.

ES · x86_64 nativo; wasm32 en la web cuando el adaptador está habilitado.

```tripol
import tripol.system

show system.architecture()
```

#### system.compiler

```tripol
func system.compiler() -> string
```

EN · Return the compiler version string.

ES · Devuelve el texto con la versión del compilador.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.system

show system.compiler()
```

#### system.is_windows

```tripol
func system.is_windows() -> bool
```

EN · Check whether the target is Windows.

ES · Comprueba si el destino es Windows.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.system

show system.is_windows()
```

#### system.is_linux

```tripol
func system.is_linux() -> bool
```

EN · Check whether the target is Linux.

ES · Comprueba si el destino es Linux.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.system

show system.is_linux()
```

### tripol.testing — 4 functions, 0 methods

#### testing.equal_int

```tripol
func testing.equal_int(actual:int,expected:int) ->bool
```

EN · Assert that two integers are equal; return true when they match.

ES · Comprueba que dos enteros sean iguales; devuelve true si coinciden.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · A mismatch triggers an assertion rather than returning false.

ES · Una diferencia provoca una aserción en vez de devolver false.

```tripol
import tripol.testing

show testing.equal_int(2 + 3, 5)
```

**Expected output / Salida esperada:**

```output
true
```

#### testing.equal_text

```tripol
func testing.equal_text(actual:string,expected:string) ->bool
```

EN · Assert that two strings are equal.

ES · Comprueba que dos textos sean iguales.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.testing

show testing.equal_text("TRI" + "POL", "TRIPOL")
```

**Expected output / Salida esperada:**

```output
true
```

#### testing.equal_bool

```tripol
func testing.equal_bool(actual:bool,expected:bool) ->bool
```

EN · Assert that two boolean values are equal.

ES · Comprueba que dos valores booleanos sean iguales.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.testing

show testing.equal_bool(5 > 2, true)
```

**Expected output / Salida esperada:**

```output
true
```

#### testing.near

```tripol
func testing.near(actual:float,expected:float,tolerance:float) ->bool
```

EN · Assert that a decimal is within a nonnegative tolerance of the expected value.

ES · Comprueba que un decimal esté dentro de una tolerancia no negativa del valor esperado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.testing

show testing.near(3.14, 3.141, 0.01)
```

**Expected output / Salida esperada:**

```output
true
```

### tripol.text — 50 functions, 0 methods

#### text.size

```tripol
func text.size(s:string) -> int
```

EN · Count UTF-8 bytes, not necessarily visible characters.

ES · Cuenta bytes UTF-8, no necesariamente caracteres visibles.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.size("TRIPOL")
```

**Expected output / Salida esperada:**

```output
6
```

#### text.empty

```tripol
func text.empty(s:string) -> bool
```

EN · Check whether a string is empty.

ES · Comprueba si una cadena está vacía.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.empty("")
```

**Expected output / Salida esperada:**

```output
true
```

#### text.from_int

```tripol
func text.from_int(n:int) -> string
```

EN · Convert an integer to text.

ES · Convierte un entero en texto.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.from_int(42)
```

**Expected output / Salida esperada:**

```output
42
```

#### text.to_int

```tripol
func text.to_int(s:string) -> int
```

EN · Convert valid integer text into a number.

ES · Convierte texto entero válido en un número.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.to_int("42") + 1
```

**Expected output / Salida esperada:**

```output
43
```

#### text.part

```tripol
func text.part(s:string, start:int, end:int) -> string
```

EN · Copy bytes from start (included) to end (excluded).

ES · Copia bytes desde start (incluido) hasta end (excluido).

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · UTF-8 characters may use several bytes.

ES · Los caracteres UTF-8 pueden ocupar varios bytes.

```tripol
import tripol.text

show text.part("TRIPOL", 0, 3)
```

**Expected output / Salida esperada:**

```output
TRI
```

#### text.starts_with

```tripol
func text.starts_with(s:string, prefix:string) -> bool
```

EN · Check whether text begins with a prefix.

ES · Comprueba si un texto comienza por un prefijo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.starts_with("TRIPOL", "TRI")
```

**Expected output / Salida esperada:**

```output
true
```

#### text.ends_with

```tripol
func text.ends_with(s:string, suffix:string) -> bool
```

EN · Check whether text ends with a suffix.

ES · Comprueba si un texto termina con un sufijo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.ends_with("main.tri", ".tri")
```

**Expected output / Salida esperada:**

```output
true
```

#### text.index_of

```tripol
func text.index_of(s:string,needle:string) ->int
```

EN · Find the first byte index of a substring, or -1.

ES · Encuentra el primer índice por bytes de un fragmento, o -1.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.index_of("TRIPOL", "POL")
```

**Expected output / Salida esperada:**

```output
3
```

#### text.contains

```tripol
func text.contains(s:string,needle:string) ->bool
```

EN · Check whether text contains a substring.

ES · Comprueba si un texto contiene un fragmento.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.contains("Hello TRIPOL", "TRIPOL")
```

**Expected output / Salida esperada:**

```output
true
```

#### text.length

```tripol
func text.length(s:string) ->int
```

EN · Count Unicode scalar values

ES · Cuenta valores escalares Unicode

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.length("aé😀")
```

**Expected output / Salida esperada:**

```output
3
```

#### text.valid_utf8

```tripol
func text.valid_utf8(s:string) ->bool
```

EN · Validate UTF-8

ES · Valida UTF-8

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.valid_utf8("España")
```

**Expected output / Salida esperada:**

```output
true
```

#### text.last_index_of

```tripol
func text.last_index_of(s:string,needle:string) ->int
```

EN · Find the last byte index

ES · Busca el último índice por bytes

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.last_index_of("ababa","ba")
```

**Expected output / Salida esperada:**

```output
3
```

#### text.count

```tripol
func text.count(s:string,needle:string) ->int
```

EN · Count non-overlapping matches

ES · Cuenta coincidencias no solapadas

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.count("aaaa","aa")
```

**Expected output / Salida esperada:**

```output
2
```

#### text.replace

```tripol
func text.replace(s:string,needle:string,value:string) ->string
```

EN · Replace all matches

ES · Reemplaza todas las coincidencias

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.replace("a-b-a","a","x")
```

**Expected output / Salida esperada:**

```output
x-b-x
```

#### text.replace_first

```tripol
func text.replace_first(s:string,needle:string,value:string) ->string
```

EN · Replace first match

ES · Reemplaza la primera coincidencia

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.replace_first("aba","a","x")
```

**Expected output / Salida esperada:**

```output
xba
```

#### text.replace_last

```tripol
func text.replace_last(s:string,needle:string,value:string) ->string
```

EN · Replace last match

ES · Reemplaza la última coincidencia

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.replace_last("aba","a","x")
```

**Expected output / Salida esperada:**

```output
abx
```

#### text.remove

```tripol
func text.remove(s:string,needle:string) ->string
```

EN · Remove all matches

ES · Elimina todas las coincidencias

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.remove("a-b","-")
```

**Expected output / Salida esperada:**

```output
ab
```

#### text.insert

```tripol
func text.insert(s:string,index:int,value:string) ->string
```

EN · Insert at a byte boundary

ES · Inserta en un límite de bytes

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.insert("ab",1,"X")
```

**Expected output / Salida esperada:**

```output
aXb
```

#### text.before

```tripol
func text.before(s:string,delimiter:string) ->string
```

EN · Text before delimiter

ES · Texto antes del delimitador

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.before("a:b",":")
```

**Expected output / Salida esperada:**

```output
a
```

#### text.after

```tripol
func text.after(s:string,delimiter:string) ->string
```

EN · Text after delimiter

ES · Texto después del delimitador

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.after("a:b",":")
```

**Expected output / Salida esperada:**

```output
b
```

#### text.between

```tripol
func text.between(s:string,left:string,right:string) ->string
```

EN · Text between delimiters

ES · Texto entre delimitadores

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.between("[ok]","[","]")
```

**Expected output / Salida esperada:**

```output
ok
```

#### text.trim_start

```tripol
func text.trim_start(s:string) ->string
```

EN · Trim leading whitespace

ES · Elimina espacios iniciales

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.trim_start("  hola")
```

**Expected output / Salida esperada:**

```output
hola
```

#### text.trim_end

```tripol
func text.trim_end(s:string) ->string
```

EN · Trim trailing whitespace

ES · Elimina espacios finales

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.trim_end("hola  ")
```

**Expected output / Salida esperada:**

```output
hola
```

#### text.trim

```tripol
func text.trim(s:string) ->string
```

EN · Trim both ends

ES · Elimina espacios exteriores

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.trim("  hola  ")
```

**Expected output / Salida esperada:**

```output
hola
```

#### text.is_blank

```tripol
func text.is_blank(s:string) ->bool
```

EN · Check blank or empty text

ES · Comprueba texto vacío o en blanco

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.is_blank("  ")
```

**Expected output / Salida esperada:**

```output
true
```

#### text.reverse

```tripol
func text.reverse(s:string) ->string
```

EN · Reverse Unicode scalars

ES · Invierte valores escalares Unicode

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.reverse("aé😀")
```

**Expected output / Salida esperada:**

```output
😀éa
```

#### text.repeat_text

```tripol
func text.repeat_text(s:string,times:int) ->string
```

EN · Repeat a string

ES · Repite una cadena

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.repeat_text("ab",3)
```

**Expected output / Salida esperada:**

```output
ababab
```

#### text.split

```tripol
func text.split(s:string,delimiter:string) ->string_list
```

EN · Split into a string list

ES · Separa en una lista de textos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

parts=text.split("a,b",",")
show len(parts),parts[0],parts[1]
```

**Expected output / Salida esperada:**

```output
2 a b
```

#### text.join

```tripol
func text.join(items:string_list,delimiter="") ->string
```

EN · Join a string list

ES · Une una lista de textos

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

parts=text.split("a,b",",")
show text.join(parts,"-")
```

**Expected output / Salida esperada:**

```output
a-b
```

#### text.words

```tripol
func text.words(s:string) ->string_list
```

EN · Split on whitespace

ES · Separa palabras por espacios

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

parts=text.words("  uno dos ")
show len(parts),parts[0],parts[1]
```

**Expected output / Salida esperada:**

```output
2 uno dos
```

#### text.lines

```tripol
func text.lines(s:string) ->string_list
```

EN · Split CR/LF/CRLF lines

ES · Separa líneas CR/LF/CRLF

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

parts=text.lines("a\nb")
show len(parts),parts[0],parts[1]
```

**Expected output / Salida esperada:**

```output
2 a b
```

#### text.word_count

```tripol
func text.word_count(s:string) ->int
```

EN · Count whitespace-separated words

ES · Cuenta palabras separadas por espacios

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.word_count("uno dos")
```

**Expected output / Salida esperada:**

```output
2
```

#### text.line_count

```tripol
func text.line_count(s:string) ->int
```

EN · Count lines

ES · Cuenta líneas

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.line_count("a\nb")
```

**Expected output / Salida esperada:**

```output
2
```

#### text.normalize_spaces

```tripol
func text.normalize_spaces(s:string) ->string
```

EN · Collapse whitespace

ES · Normaliza espacios

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.normalize_spaces("  a  b " )
```

**Expected output / Salida esperada:**

```output
a b
```

#### text.truncate

```tripol
func text.truncate(s:string,width:int) ->string
```

EN · Keep at most N Unicode scalars

ES · Conserva como máximo N escalares Unicode

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.truncate("aé😀",2)
```

**Expected output / Salida esperada:**

```output
aé
```

#### text.pad_start

```tripol
func text.pad_start(s:string,width:int,pad=" ") ->string
```

EN · Pad at the start

ES · Rellena al inicio

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.pad_start("x",3,"0")
```

**Expected output / Salida esperada:**

```output
00x
```

#### text.pad_end

```tripol
func text.pad_end(s:string,width:int,pad=" ") ->string
```

EN · Pad at the end

ES · Rellena al final

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.pad_end("x",3,".")
```

**Expected output / Salida esperada:**

```output
x..
```

#### text.center

```tripol
func text.center(s:string,width:int,pad=" ") ->string
```

EN · Center with padding

ES · Centra con relleno

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.center("x",3,"-")
```

**Expected output / Salida esperada:**

```output
-x-
```

#### text.upper

```tripol
func text.upper(s:string) ->string
```

EN · Uppercase per Unicode scalar

ES · Convierte a mayúsculas por escalar Unicode

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.upper("España")
```

**Expected output / Salida esperada:**

```output
ESPAÑA
```

#### text.lower

```tripol
func text.lower(s:string) ->string
```

EN · Lowercase per Unicode scalar

ES · Convierte a minúsculas por escalar Unicode

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.lower("ÁÉÑ")
```

**Expected output / Salida esperada:**

```output
áéñ
```

#### text.capitalize

```tripol
func text.capitalize(s:string) ->string
```

EN · Uppercase first scalar and lowercase the rest

ES · Capitaliza el primer escalar y convierte el resto a minúsculas

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.capitalize("hOLA")
```

**Expected output / Salida esperada:**

```output
Hola
```

#### text.title

```tripol
func text.title(s:string) ->string
```

EN · Capitalize whitespace-separated words

ES · Capitaliza palabras separadas por espacios

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.title("hola MUNDO")
```

**Expected output / Salida esperada:**

```output
Hola Mundo
```

#### text.is_numeric

```tripol
func text.is_numeric(s:string) ->bool
```

EN · Check Unicode decimal digits

ES · Comprueba dígitos decimales Unicode

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.is_numeric("123")
```

**Expected output / Salida esperada:**

```output
true
```

#### text.is_alpha

```tripol
func text.is_alpha(s:string) ->bool
```

EN · Check Unicode letters

ES · Comprueba letras Unicode

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.is_alpha("España")
```

**Expected output / Salida esperada:**

```output
true
```

#### text.is_alphanumeric

```tripol
func text.is_alphanumeric(s:string) ->bool
```

EN · Check Unicode letters and decimal digits

ES · Comprueba letras y dígitos decimales Unicode

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.is_alphanumeric("A1")
```

**Expected output / Salida esperada:**

```output
true
```

#### text.is_upper

```tripol
func text.is_upper(s:string) ->bool
```

EN · Check uppercase cased text

ES · Comprueba texto con mayúsculas

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.is_upper("Á")
```

**Expected output / Salida esperada:**

```output
true
```

#### text.is_lower

```tripol
func text.is_lower(s:string) ->bool
```

EN · Check lowercase cased text

ES · Comprueba texto con minúsculas

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.is_lower("ñ")
```

**Expected output / Salida esperada:**

```output
true
```

#### text.equals_ignore_case

```tripol
func text.equals_ignore_case(s:string,other:string) ->bool
```

EN · Compare scalar lowercase forms

ES · Compara formas minúsculas por escalar

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.equals_ignore_case("HOLA","hola")
```

**Expected output / Salida esperada:**

```output
true
```

#### text.remove_accents

```tripol
func text.remove_accents(s:string) ->string
```

EN · Remove supported Latin accents

ES · Elimina acentos latinos compatibles

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.remove_accents("Árbol")
```

**Expected output / Salida esperada:**

```output
Arbol
```

#### text.slug

```tripol
func text.slug(s:string) ->string
```

EN · Create an ASCII lowercase URL slug

ES · Crea un slug ASCII en minúsculas

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.text

show text.slug("Mi canción")
```

**Expected output / Salida esperada:**

```output
mi-cancion
```

### tripol.thread — 3 functions, 0 methods

#### thread.supported

```tripol
func thread.supported() ->bool
```

EN · Check whether the Windows native worker is available on the target.

ES · Comprueba si el destino ofrece el trabajador nativo de Windows.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.thread

show thread.supported()
```

**Expected output / Salida esperada:**

```output
false
```

#### thread.sum

```tripol
func thread.sum(data:ints) ->int
```

EN · Sum integers with checked arithmetic in a joined Windows worker.

ES · Suma enteros con aritmética comprobada en un trabajador de Windows al que se espera antes de continuar.

**Example environment / Entorno:** Windows native / Nativo Windows.

EN · Requires native Windows.

ES · Requiere Windows nativo.

```tripol
import tripol.thread

data=ints(2)
data[0]=3
data[1]=4
show thread.sum(data)
```

#### thread.sleep

```tripol
func thread.sleep(milliseconds:int) ->int
```

EN · Wait for the given number of milliseconds under the target's limits.

ES · Espera la cantidad de milisegundos indicada dentro de los límites del destino.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.thread

show thread.sleep(0)
```

**Expected output / Salida esperada:**

```output
0
```

### tripol.time — 17 functions, 10 methods

#### time.now_ms

```tripol
func time.now_ms() -> int
```

EN · Read a monotonic timestamp in milliseconds.

ES · Lee una marca de tiempo monotónica en milisegundos.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Not a calendar date or Unix timestamp.

ES · No es una fecha ni una marca de tiempo Unix.

```tripol
import tripol.time

show time.now_ms()
```

#### time.elapsed

```tripol
func time.elapsed(start:int) -> int
```

EN · Calculate milliseconds elapsed since a previous timestamp.

ES · Calcula los milisegundos transcurridos desde una marca anterior.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

start = time.now_ms()
show time.elapsed(start) >= 0
```

**Expected output / Salida esperada:**

```output
true
```

#### time.sleep

```tripol
func time.sleep(ms:int) -> int
func time.sleep(value:int,unit:string) ->int
```

EN · Pause execution for a number of milliseconds.

ES · Pausa la ejecución durante varios milisegundos.

**Example environment / Entorno:** Native / Nativo.

EN · Browser sleep requires an isolated worker with the relevant capability.

ES · La pausa web requiere un Worker aislado con la capacidad correspondiente.

```tripol
import tripol.time

time.sleep(100)
show "Ready"
```

**Expected output / Salida esperada:**

```output
Ready
```

#### time.seconds

```tripol
func time.seconds(ms:int) -> float
```

EN · Convert milliseconds into decimal seconds.

ES · Convierte milisegundos en segundos decimales.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

show time.seconds(2500)
```

**Expected output / Salida esperada:**

```output
2.500000
```

#### time.now_ns

```tripol
func time.now_ns() -> int
```

EN · Read a high-resolution monotonic timestamp in nanoseconds.

ES · Lee una marca monotónica de alta resolución en nanosegundos.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Origin and precision depend on the target.

ES · El origen y la precisión dependen del destino.

```tripol
import tripol.time

show time.now_ns()
```

#### time.elapsed_ns

```tripol
func time.elapsed_ns(start:int) -> int
```

EN · Calculate nanoseconds elapsed since a previous timestamp.

ES · Calcula los nanosegundos transcurridos desde una marca anterior.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

start = time.now_ns()
show time.elapsed_ns(start) >= 0
```

**Expected output / Salida esperada:**

```output
true
```

#### time.to_ms

```tripol
func time.to_ms(value:int,unit="s") ->int
```

EN · Convert an integer duration to milliseconds, checking overflow.

ES · Convierte una duración entera a milisegundos y comprueba el desbordamiento.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

show time.to_ms(2, unit: "min")
```

**Expected output / Salida esperada:**

```output
120000
```

#### time.minutes

```tripol
func time.minutes(ms:int) ->float
```

EN · Convert milliseconds to decimal minutes.

ES · Convierte milisegundos a minutos decimales.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

show time.minutes(120000)
```

**Expected output / Salida esperada:**

```output
2.000000
```

#### time.hours

```tripol
func time.hours(ms:int) ->float
```

EN · Convert milliseconds to decimal hours.

ES · Convierte milisegundos a horas decimales.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

show time.hours(7200000)
```

**Expected output / Salida esperada:**

```output
2.000000
```

#### time.days

```tripol
func time.days(ms:int) ->float
```

EN · Convert milliseconds to decimal days of 24 hours.

ES · Convierte milisegundos a días decimales de 24 horas.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

show time.days(86400000)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### time.convert

```tripol
func time.convert(ms:int,unit:string) ->float
```

EN · Convert milliseconds to ms, s, min, h or d.

ES · Convierte milisegundos a ms, s, min, h o d.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

show time.convert(1500, "s")
```

**Expected output / Salida esperada:**

```output
1.500000
```

#### time.format

```tripol
func time.format(ms:int,style="clock") ->string
```

EN · Format a nonnegative duration, truncating fractional seconds; hours are not wrapped.

ES · Formatea una duración no negativa, truncando segundos fraccionarios y sin reiniciar las horas.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

show time.format(3661000)
show time.format(3661000, style: "human")
```

**Expected output / Salida esperada:**

```output
01:01:01
1h 1m 1s
```

#### time.deadline

```tripol
func time.deadline(value:int,unit="ms") ->int
```

EN · Create a monotonic deadline in milliseconds.

ES · Crea un plazo monotónico en milisegundos.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

show time.deadline(0) <= time.now_ms()
```

**Expected output / Salida esperada:**

```output
true
```

#### time.remaining

```tripol
func time.remaining(until:int) ->int
```

EN · Return milliseconds remaining, clamped to zero.

ES · Devuelve milisegundos restantes, con mínimo cero.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

show time.remaining(time.now_ms())
```

**Expected output / Salida esperada:**

```output
0
```

#### time.expired

```tripol
func time.expired(until:int) ->bool
```

EN · Check if a monotonic deadline has passed.

ES · Comprueba si venció un plazo monotónico.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

show time.expired(time.now_ms())
```

**Expected output / Salida esperada:**

```output
true
```

#### time.timer

```tripol
func time.timer() ->Timer
```

EN · Create and start a monotonic stopwatch.

ES · Crea e inicia un cronómetro monotónico.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

t=time.timer()
show t.running()
```

**Expected output / Salida esperada:**

```output
true
```

#### time.countdown

```tripol
func time.countdown(value:int,unit="ms") ->Countdown
```

EN · Start a countdown with a nonnegative duration.

ES · Inicia una cuenta regresiva con duración no negativa.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

c=time.countdown(0)
show c.finished()
```

**Expected output / Salida esperada:**

```output
true
```

#### time.Timer.elapsed

```tripol
func time.Timer.elapsed() ->int
```

EN · Read accumulated milliseconds, excluding pauses.

ES · Lee los milisegundos acumulados, sin contar las pausas.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

t=time.timer()
show t.elapsed()>=0
```

**Expected output / Salida esperada:**

```output
true
```

#### time.Timer.seconds

```tripol
func time.Timer.seconds() ->float
```

EN · Read accumulated decimal seconds.

ES · Lee los segundos decimales acumulados.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

t=time.timer()
show t.seconds()>=0.0
```

**Expected output / Salida esperada:**

```output
true
```

#### time.Timer.running

```tripol
func time.Timer.running() ->bool
```

EN · Check whether the stopwatch is running.

ES · Comprueba si el cronómetro está en marcha.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

t=time.timer()
show t.running()
```

**Expected output / Salida esperada:**

```output
true
```

#### time.Timer.pause

```tripol
func time.Timer.pause() ->bool
```

EN · Pause once; return false if already paused.

ES · Pausa una vez; devuelve false si ya estaba pausado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

t=time.timer()
show t.pause(),t.pause()
```

**Expected output / Salida esperada:**

```output
true false
```

#### time.Timer.resume

```tripol
func time.Timer.resume() ->bool
```

EN · Resume once; return false if already running.

ES · Reanuda una vez; devuelve false si ya estaba activo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

t=time.timer()
t.pause()
show t.resume(),t.resume()
```

**Expected output / Salida esperada:**

```output
true false
```

#### time.Timer.reset

```tripol
func time.Timer.reset() ->bool
```

EN · Clear elapsed time and restart the stopwatch.

ES · Borra el tiempo acumulado y reinicia el cronómetro.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

t=time.timer()
t.pause()
show t.reset(),t.running()
```

**Expected output / Salida esperada:**

```output
true true
```

#### time.Countdown.remaining

```tripol
func time.Countdown.remaining() ->int
```

EN · Read milliseconds left, clamped to zero.

ES · Lee milisegundos restantes, con mínimo cero.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

c=time.countdown(0)
show c.remaining()
```

**Expected output / Salida esperada:**

```output
0
```

#### time.Countdown.finished

```tripol
func time.Countdown.finished() ->bool
```

EN · Check whether the countdown has expired.

ES · Comprueba si terminó la cuenta regresiva.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

c=time.countdown(0)
show c.finished()
```

**Expected output / Salida esperada:**

```output
true
```

#### time.Countdown.elapsed

```tripol
func time.Countdown.elapsed() ->int
```

EN · Read elapsed milliseconds, capped at the original duration.

ES · Lee milisegundos transcurridos, limitados a la duración original.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

c=time.countdown(0)
show c.elapsed()
```

**Expected output / Salida esperada:**

```output
0
```

#### time.Countdown.reset

```tripol
func time.Countdown.reset() ->bool
```

EN · Restart with the original duration.

ES · Reinicia con la duración original.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.time

c=time.countdown(0)
show c.reset(),c.finished()
```

**Expected output / Salida esperada:**

```output
true true
```

### tripol.ui — 7 functions, 0 methods

#### ui.message

```tripol
func ui.message(title:string, message:string) ->bool
```

EN · Show an informational dialog and report whether it was acknowledged.

ES · Muestra un diálogo informativo e indica si fue aceptado.

**Example environment / Entorno:** Native / Nativo.

EN · Native Windows, ASCII text only; result depends on the user.

ES · Windows nativo, solo ASCII; el resultado depende del usuario.

```tripol
import tripol.ui

show ui.message("TRIPOL", "Hello!")
```

#### ui.confirm

```tripol
func ui.confirm(title:string, message:string) ->bool
```

EN · Ask a yes/no question and return true for Yes.

ES · Hace una pregunta de sí o no y devuelve true al elegir Sí.

**Example environment / Entorno:** Native / Nativo.

EN · Native Windows, ASCII text only.

ES · Windows nativo, solo texto ASCII.

```tripol
import tripol.ui

show ui.confirm("Continue?", "Start the demo?")
```

#### ui.form

```tripol
func ui.form(title:string,label:string,button:string) ->string
```

EN · Open a modal form and read text entered by the user.

ES · Abre un formulario modal y lee el texto introducido.

**Example environment / Entorno:** Native / Nativo.

EN · Native Windows, ASCII labels; input depends on the user.

ES · Windows nativo, etiquetas ASCII; la entrada depende del usuario.

```tripol
import tripol.ui

name = ui.form("Profile", "Name", "Save")
show name
```

#### ui.warning

```tripol
func ui.warning(title:string,message:string) ->bool
```

EN · Show a warning dialog.

ES · Muestra un diálogo de advertencia.

**Example environment / Entorno:** Native / Nativo.

EN · Native Windows, ASCII text only.

ES · Windows nativo, solo ASCII.

```tripol
import tripol.ui

show ui.warning("Warning", "Check your input")
```

#### ui.error

```tripol
func ui.error(title:string,message:string) ->bool
```

EN · Show an error dialog.

ES · Muestra un diálogo de error.

**Example environment / Entorno:** Native / Nativo.

EN · Native Windows, ASCII text only.

ES · Windows nativo, solo ASCII.

```tripol
import tripol.ui

show ui.error("Error", "Invalid input")
```

#### ui.retry

```tripol
func ui.retry(title:string,message:string) ->bool
```

EN · Ask whether to retry; return true when Retry is selected.

ES · Pregunta si se desea reintentar; devuelve true al elegir Reintentar.

**Example environment / Entorno:** Native / Nativo.

EN · Native Windows, ASCII text only.

ES · Windows nativo, solo ASCII.

```tripol
import tripol.ui

show ui.retry("Retry", "Try again?")
```

#### ui.choose

```tripol
func ui.choose(title:string,message:string) ->int
```

EN · Display Yes, No and Cancel choices and return the selected code.

ES · Muestra las opciones Sí, No y Cancelar y devuelve el código elegido.

**Example environment / Entorno:** Native / Nativo.

EN · Native Windows: Yes = 6, No = 7, Cancel = 2.

ES · Windows nativo: Sí = 6, No = 7, Cancelar = 2.

```tripol
import tripol.ui

choice = ui.choose("Save", "Save changes?")
show choice
```

### tripol.utf8 — 5 functions, 0 methods

#### utf8.continuation

```tripol
func utf8.continuation(b:int) ->bool
```

EN · Check whether a byte is a UTF-8 continuation byte.

ES · Comprueba si el valor corresponde a un byte de continuación UTF-8.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.utf8

show utf8.continuation(169)
```

**Expected output / Salida esperada:**

```output
true
```

#### utf8.width_at

```tripol
func utf8.width_at(s:string,i:int) ->int
```

EN · Return the byte width of the UTF-8 scalar at a byte offset, or zero for an invalid sequence.

ES · Devuelve el ancho en bytes del carácter Unicode en la posición indicada o cero si la secuencia es inválida.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.utf8

show utf8.width_at("é",0)
```

**Expected output / Salida esperada:**

```output
2
```

#### utf8.valid

```tripol
func utf8.valid(s:string) ->bool
```

EN · Validate all UTF-8 sequences in the text.

ES · Valida todas las secuencias UTF-8 del texto.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.utf8

show utf8.valid("café")
```

**Expected output / Salida esperada:**

```output
true
```

#### utf8.count

```tripol
func utf8.count(s:string) ->int
```

EN · Count the Unicode scalar values in valid UTF-8 text.

ES · Cuenta los valores escalares Unicode de un texto UTF-8 válido.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.utf8

show utf8.count("café")
```

**Expected output / Salida esperada:**

```output
4
```

#### utf8.scalar_at

```tripol
func utf8.scalar_at(s:string,i:int) ->int
```

EN · Decode the Unicode scalar beginning at the given byte offset.

ES · Decodifica el carácter Unicode que comienza en la posición en bytes indicada.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.utf8

show utf8.scalar_at("é",0)
```

**Expected output / Salida esperada:**

```output
233
```

### tripol.validate — 6 functions, 0 methods

#### validate.digit

```tripol
func validate.digit(n:int) -> bool
```

EN · Check whether an ASCII byte represents a digit.

ES · Comprueba si un byte ASCII representa un dígito.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.validate

show validate.digit(57)
```

**Expected output / Salida esperada:**

```output
true
```

#### validate.letter

```tripol
func validate.letter(n:int) -> bool
```

EN · Check whether an ASCII byte represents an English letter.

ES · Comprueba si un byte ASCII representa una letra inglesa.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.validate

show validate.letter(65)
```

**Expected output / Salida esperada:**

```output
true
```

#### validate.whitespace

```tripol
func validate.whitespace(n:int) -> bool
```

EN · Check for space, tab, line feed or carriage return.

ES · Comprueba si es espacio, tabulador, salto de línea o retorno de carro.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.validate

show validate.whitespace(32)
```

**Expected output / Salida esperada:**

```output
true
```

#### validate.integer

```tripol
func validate.integer(s:string) -> bool
```

EN · Check the spelling of a signed integer, without checking its numeric range.

ES · Comprueba la escritura de un entero con signo, sin comprobar su rango numérico.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Use errors.is_int() to check the full int64 range.

ES · Usa errors.is_int() para comprobar todo el rango int64.

```tripol
import tripol.validate

show validate.integer("-42")
show validate.integer("3.5")
```

**Expected output / Salida esperada:**

```output
true
false
```

#### validate.ascii

```tripol
func validate.ascii(s:string) -> bool
```

EN · Check whether every byte is in the ASCII range.

ES · Comprueba si todos los bytes pertenecen al rango ASCII.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.validate

show validate.ascii("TRIPOL")
show validate.ascii("á")
```

**Expected output / Salida esperada:**

```output
true
false
```

#### validate.identifier

```tripol
func validate.identifier(s:string) -> bool
```

EN · Check an ASCII identifier beginning with a letter or underscore.

ES · Comprueba un identificador ASCII que comienza por letra o guion bajo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Does not check whether the name is a reserved keyword.

ES · No comprueba si el nombre es una palabra reservada.

```tripol
import tripol.validate

show validate.identifier("player_1")
show validate.identifier("1player")
```

**Expected output / Salida esperada:**

```output
true
false
```

### tripol.vector — 7 functions, 0 methods

#### vector.dot2

```tripol
func vector.dot2(x:float,y:float,u:float,v:float) ->float
```

EN · Calculate the 2D dot product.

ES · Calcula el producto escalar de dos vectores 2D.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.vector

show vector.dot2(1.0, 2.0, 3.0, 4.0)
```

**Expected output / Salida esperada:**

```output
11.000000
```

#### vector.cross2

```tripol
func vector.cross2(x:float,y:float,u:float,v:float) ->float
```

EN · Calculate the signed scalar 2D cross product.

ES · Calcula el producto cruzado escalar con signo de dos vectores 2D.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.vector

show vector.cross2(1.0, 0.0, 0.0, 1.0)
```

**Expected output / Salida esperada:**

```output
1.000000
```

#### vector.length2

```tripol
func vector.length2(x:float,y:float) ->float
```

EN · Calculate the length of a 2D vector.

ES · Calcula la longitud de un vector 2D.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.vector

show vector.length2(3.0, 4.0)
```

**Expected output / Salida esperada:**

```output
5.000000
```

#### vector.distance2

```tripol
func vector.distance2(x:float,y:float,u:float,v:float) ->float
```

EN · Calculate the distance between two 2D points.

ES · Calcula la distancia entre dos puntos 2D.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.vector

show vector.distance2(0.0, 0.0, 3.0, 4.0)
```

**Expected output / Salida esperada:**

```output
5.000000
```

#### vector.normalized_x

```tripol
func vector.normalized_x(x:float,y:float) ->float
```

EN · Return the x component after normalizing a nonzero vector.

ES · Devuelve la componente x después de normalizar un vector no nulo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.vector

show vector.normalized_x(3.0, 4.0)
```

**Expected output / Salida esperada:**

```output
0.600000
```

#### vector.normalized_y

```tripol
func vector.normalized_y(x:float,y:float) ->float
```

EN · Return the y component after normalizing a nonzero vector.

ES · Devuelve la componente y después de normalizar un vector no nulo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.vector

show vector.normalized_y(3.0, 4.0)
```

**Expected output / Salida esperada:**

```output
0.800000
```

#### vector.scale

```tripol
func vector.scale(a:ints,k:int) ->ints
```

EN · Return a new integer array multiplied by a scalar.

ES · Devuelve un arreglo nuevo de enteros multiplicados por un escalar.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

```tripol
import tripol.vector

a = [1, 2, 3]
show vector.scale(a, 2)
```

**Expected output / Salida esperada:**

```output
[2, 4, 6]
```

### tripol.web — 18 functions, 45 methods

#### web.get_raw

```tripol
func web.get_raw(address:int,port:int,host:string,path:string) ->string
```

EN · Send a legacy HTTP/1.0 request and return the raw message.

ES · Hace una petición HTTP/1.0 antigua y devuelve el mensaje completo.

**Example environment / Entorno:** Native / Nativo.

EN · Plain HTTP legacy transport. Uses the original platform TCP support.

ES · Transporte antiguo HTTP sin TLS. Usa el TCP original de la plataforma.

```tripol
import tripol.web

show web.get_raw(2130706433,8765,"localhost","/health")
```

#### web.status

```tripol
func web.status(response:string) ->int
```

EN · Extract the status from a raw HTTP/1.x message.

ES · Extrae el estado de un mensaje HTTP/1.x sin procesar.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

show web.status("HTTP/1.0 200 OK\r\n\r\nHello")
```

**Expected output / Salida esperada:**

```output
200
```

#### web.body

```tripol
func web.body(response:string) ->string
```

EN · Extract the body of a raw HTTP/1.x message.

ES · Extrae el cuerpo de un mensaje HTTP/1.x.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

show web.body("HTTP/1.0 200 OK\r\n\r\nHello")
```

**Expected output / Salida esperada:**

```output
Hello
```

#### web.request

```tripol
func web.request(method:string,url:string) ->Request
```

EN · Build a request from a method and URL.

ES · Construye una petición a partir del método y la URL.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.method
```

**Expected output / Salida esperada:**

```output
GET
```

#### web.secure_request

```tripol
func web.secure_request(method:string,url:string) ->Request
```

EN · Build a request that requires HTTPS.

ES · Construye una petición que exige HTTPS.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

r=web.secure_request("GET","https://example.com/")
show r.url
```

**Expected output / Salida esperada:**

```output
https://example.com/
```

#### web.parse_response

```tripol
func web.parse_response(raw:string) ->Response
```

EN · Decode the launcher response into a Response object.

ES · Decodifica el resultado del lanzador en un objeto Response.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

r=web.parse_response("{\"status\":200,\"text\":\"{\\\"ok\\\":true}\",\"headers\":{\"x-test\":\"ready\"}}")
show r.status
```

**Expected output / Salida esperada:**

```output
200
```

#### web.client

```tripol
func web.client() ->Client
```

EN · Create a client with connection pooling and optional cookies.

ES · Crea un cliente con conexiones reutilizadas y cookies opcionales.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
show c.timeout(5000)
```

**Expected output / Salida esperada:**

```output
true
```

#### web.secure_client

```tripol
func web.secure_client() ->Client
```

EN · Create a client restricted to HTTPS.

ES · Crea un cliente restringido a HTTPS.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

c=web.secure_client()
show c.base_url("https://example.com")
```

**Expected output / Salida esperada:**

```output
true
```

#### web.secure_get

```tripol
func web.secure_get(url:string) ->Response
func web.secure_get(host:string,path:string) ->string
```

EN · Get a full HTTPS URL or use the original host/path call.

ES · Consulta una URL HTTPS completa o usa la llamada antigua de host y ruta.

**Example environment / Entorno:** Native / Nativo.

EN · Uses TLS with the system trust store. The older get(host,path) overload uses Windows WinHTTP.

ES · Usa TLS con certificados del sistema. La sobrecarga antigua get(host,path) usa WinHTTP en Windows.

```tripol
import tripol.web

r=web.secure_get("https://example.com/")
show r.status
```

#### web.get

```tripol
func web.get(url:string) ->Response
```

EN · Read a resource.

ES · Lee un recurso.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

r=web.get("http://127.0.0.1:8765/health")
show r.status
```

#### web.delete

```tripol
func web.delete(url:string) ->Response
```

EN · Send a DELETE request.

ES · Envía una petición DELETE.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

r=web.delete("http://127.0.0.1:8765/health")
show r.status
```

#### web.head

```tripol
func web.head(url:string) ->Response
```

EN · Fetch resource headers without its body.

ES · Consulta los encabezados de un recurso.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

r=web.head("http://127.0.0.1:8765/health")
show r.status
```

#### web.options

```tripol
func web.options(url:string) ->Response
```

EN · Send an OPTIONS request.

ES · Envía una petición OPTIONS.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

r=web.options("http://127.0.0.1:8765/health")
show r.status
```

#### web.post

```tripol
func web.post(url:string,body:string) ->Response
func web.post(url:string,body:json.Object) ->Response
```

EN · Send JSON in a POST.

ES · Envía JSON en una petición POST.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

r=web.post("http://127.0.0.1:8765/echo", {"name":"Alex","active":true})
show r.status
```

#### web.put

```tripol
func web.put(url:string,body:string) ->Response
```

EN · Send JSON in a PUT.

ES · Envía JSON en una petición PUT.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

r=web.put("http://127.0.0.1:8765/echo", "{}")
show r.status
```

#### web.patch

```tripol
func web.patch(url:string,body:string) ->Response
```

EN · Send JSON in a PATCH.

ES · Envía JSON en una petición PATCH.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

r=web.patch("http://127.0.0.1:8765/echo", "{}")
show r.status
```

#### web.download

```tripol
func web.download(url:string,path:string) ->Response
func web.download(url:string,path:string,callback:func(Progress)->void) ->Response
```

EN · Stream a file to a new path with optional progress updates.

ES · Transmite un archivo a una ruta nueva con progreso opcional.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

r=web.download("http://127.0.0.1:8765/health","health.json",func(progress) {show progress.percent})
show r.ok()
```

#### web.group

```tripol
func web.group() ->TaskGroup
```

EN · Create an empty group of HTTP tasks.

ES · Crea un grupo vacío de tareas HTTP.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the native launcher and the local HTTP fixture.

ES · Ejecuta con el lanzador nativo y el servidor HTTP local.

```tripol
import tripol.web

group=web.group()
task=async {web.get("http://127.0.0.1:8765/health")}
group.add(task)
responses=await group
show responses[0].status
```

#### web.Response.ok

```tripol
func web.Response.ok() ->bool
```

EN · Check for a successful 2xx result.

ES · Comprueba si el resultado es 2xx.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

r=web.parse_response("{\"status\":200,\"text\":\"{\\\"ok\\\":true}\",\"headers\":{\"x-test\":\"ready\"}}")
show r.ok()
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Response.json

```tripol
func web.Response.json() ->string
```

EN · Read the validated response body as JSON text.

ES · Lee el cuerpo validado como texto JSON.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

r=web.parse_response("{\"status\":200,\"text\":\"{\\\"ok\\\":true}\",\"headers\":{\"x-test\":\"ready\"}}")
show r.json()
```

**Expected output / Salida esperada:**

```output
{"ok":true}
```

#### web.Response.header

```tripol
func web.Response.header(name:string) ->string
```

EN · Read the first value of a response header.

ES · Lee el primer valor de un encabezado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

r=web.parse_response("{\"status\":200,\"text\":\"{\\\"ok\\\":true}\",\"headers\":{\"x-test\":\"ready\"}}")
show r.header("X-Test")
```

**Expected output / Salida esperada:**

```output
ready
```

#### web.Request.header

```tripol
func web.Request.header(name:string,value:string) ->bool
```

EN · Add a header to a request.

ES · Añade un encabezado a la petición.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.header("Accept","application/json")
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Request.query

```tripol
func web.Request.query(name:string,value:string) ->bool
```

EN · Append a URL-encoded query value.

ES · Añade un valor codificado a la consulta.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.query("q","a & b")
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Request.form

```tripol
func web.Request.form(name:string,value:string) ->bool
```

EN · Append a URL-encoded or multipart field.

ES · Añade un campo codificado en URL o multipart.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.form("name","Alex")
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Request.file

```tripol
func web.Request.file(name:string,path:string) ->bool
```

EN · Add a local file part to a multipart upload.

ES · Añade un archivo local a una subida multipart.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.file("report","report.txt")
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Request.bearer

```tripol
func web.Request.bearer(token:string) ->bool
```

EN · Set Bearer authorization.

ES · Configura la autorización Bearer.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.bearer("fixture-token")
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Request.basic

```tripol
func web.Request.basic(user:string,password:string) ->bool
```

EN · Set HTTP Basic authorization.

ES · Configura la autorización HTTP Basic.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.basic("demo","demo")
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Request.api_key

```tripol
func web.Request.api_key(name:string,value:string) ->bool
```

EN · Set an API key header.

ES · Configura un encabezado de clave API.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.api_key("X-API-Key","fixture")
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Request.timeout

```tripol
func web.Request.timeout(milliseconds:int) ->bool
```

EN · Set the timeout in milliseconds.

ES · Configura el tiempo de espera en milisegundos.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.timeout(5000)
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Request.redirects

```tripol
func web.Request.redirects(policy="same-origin") ->bool
```

EN · Choose no redirects or same-origin GET and HEAD redirects.

ES · Elige sin redirecciones o redirecciones GET y HEAD del mismo origen.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.redirects("same-origin")
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Request.retries

```tripol
func web.Request.retries(count=1) ->bool
```

EN · Set the number of safe retries for bodyless reads.

ES · Configura los reintentos seguros de lecturas sin cuerpo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.retries(2)
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Request.text

```tripol
func web.Request.text(value:string) ->bool
```

EN · Set a plain text request body.

ES · Configura un cuerpo de texto.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.text("Hola")
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Request.json

```tripol
func web.Request.json(value:string) ->bool
func web.Request.json(value:json.Object) ->bool
```

EN · Set a JSON string or typed object as the body.

ES · Configura una cadena JSON u objeto tipado como cuerpo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.json({"active":true})
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Request.download_to

```tripol
func web.Request.download_to(path:string) ->bool
```

EN · Set a destination for a streaming GET.

ES · Configura un destino para un GET por flujo.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
show r.download_to("health.json")
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Request.send

```tripol
func web.Request.send() ->Response
func web.Request.send(callback:func(Progress)->void) ->Response
```

EN · Send the prepared request and wait for its response.

ES · Envía la petición preparada y espera su respuesta.

**Example environment / Entorno:** Native / Nativo.

EN · Use the launcher on Windows or Linux. A progress callback receives file upload and response download bytes.

ES · Usa el lanzador en Windows o Linux. El callback recibe el progreso de los archivos de subida y de la respuesta.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
response=r.send()
show response.status
```

#### web.Request.start

```tripol
func web.Request.start() ->Task
```

EN · Execute the request in the launcher background.

ES · Ejecuta la petición en segundo plano en el lanzador.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
task=r.start()
response=task.await()
show response.status
```

#### web.Task.poll

```tripol
func web.Task.poll() ->Response
```

EN · Collect a completed response without blocking.

ES · Recoge una respuesta terminada sin bloquear.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
task=r.start()
response=task.poll()
show response.error
```

#### web.Task.await

```tripol
func web.Task.await() ->Response
```

EN · Wait for a response and collect it once.

ES · Espera la respuesta y recógela una vez.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
task=r.start()
response=task.await()
show response.status
```

#### web.Task.cancel

```tripol
func web.Task.cancel() ->bool
```

EN · Request cancellation of a job.

ES · Solicita la cancelación de la tarea.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
task=r.start()
show task.cancel()
task.await()
```

#### web.Task.progress

```tripol
func web.Task.progress() ->Progress
```

EN · Read the bytes transferred and the expected total.

ES · Lee los bytes transferidos y el total esperado.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
task=r.start()
progress=task.progress()
show progress.bytes
task.await()
```

#### web.Client.base_url

```tripol
func web.Client.base_url(url:string) ->bool
```

EN · Set the base URL of the client.

ES · Configura la URL base del cliente.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
show c.base_url("https://example.com/")
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Client.cookies

```tripol
func web.Client.cookies(enabled=true) ->bool
```

EN · Enable or disable cookies before opening a session.

ES · Habilita o deshabilita cookies antes de abrir la sesión.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
show c.cookies(false)
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Client.cookie_file

```tripol
func web.Client.cookie_file(path:string) ->bool
```

EN · Save expiring cookies in an isolated file for the base origin.

ES · Guarda cookies con caducidad en un archivo aislado para el origen base.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Configure before opening the client. Use a private directory and select a separate file for each client.

ES · Configura antes de abrir el cliente. Usa un directorio privado y un archivo por cliente.

```tripol
import tripol.web

c=web.client()
c.base_url("https://example.com")
show c.cookie_file("private-cookies.json")
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Client.timeout

```tripol
func web.Client.timeout(milliseconds:int) ->bool
```

EN · Set the default timeout in milliseconds.

ES · Configura el tiempo de espera predeterminado.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
show c.timeout(5000)
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Client.bearer

```tripol
func web.Client.bearer(token:string) ->bool
```

EN · Set the client Bearer credential.

ES · Configura la credencial Bearer del cliente.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
show c.bearer("fixture-token")
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Client.basic

```tripol
func web.Client.basic(user:string,password:string) ->bool
```

EN · Set the client Basic credential.

ES · Configura la credencial Basic del cliente.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
show c.basic("demo","demo")
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Client.api_key

```tripol
func web.Client.api_key(name:string,value:string) ->bool
```

EN · Set the client API key header.

ES · Configura el encabezado de clave API del cliente.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
show c.api_key("X-API-Key","fixture")
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Client.redirects

```tripol
func web.Client.redirects(policy="same-origin") ->bool
```

EN · Set the default redirect policy.

ES · Configura la política de redirección.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
show c.redirects("same-origin")
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Client.retries

```tripol
func web.Client.retries(count=1) ->bool
```

EN · Set the client retry count for safe methods.

ES · Configura los reintentos para métodos seguros.

**Example environment / Entorno:** Catalog offline example / Ejemplo de catálogo sin requisito nativo.

EN · Runs offline. The example does not open a socket.

ES · Funciona sin red. El ejemplo no abre una conexión.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
show c.retries(2)
```

**Expected output / Salida esperada:**

```output
true
```

#### web.Client.metrics

```tripol
func web.Client.metrics() ->ClientMetrics
```

EN · Read request, error, connection, transfer and elapsed time counters for this client.

ES · Consulta contadores de peticiones, errores, conexiones, transferencia y latencia para este cliente.

**Example environment / Entorno:** Native / Nativo.

EN · Requires the Windows or Linux launcher. Follow the authorized Discord validation guide or use the local HTTP fixture.

ES · Requiere el lanzador de Windows o Linux. Usa la guía de validación autorizada de Discord o el servidor HTTP local.

```tripol
import tripol.web

c=web.client()
r=c.get("http://127.0.0.1:8765/health")
stats=c.metrics()
show stats.completed,stats.connections
c.close()
```

#### web.Client.request

```tripol
func web.Client.request(method:string,url:string) ->Request
```

EN · Prepare a request using the client defaults.

ES · Prepara una petición con los valores predeterminados del cliente.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
r=c.request("GET","/health")
response=r.send()
show response.status
c.close()
```

#### web.Client.close

```tripol
func web.Client.close() ->bool
```

EN · Close the connection pool and cancel its jobs.

ES · Cierra las conexiones y cancela las tareas del cliente.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
r=c.get("/health")
show c.close()
```

#### web.Client.get

```tripol
func web.Client.get(url:string) ->Response
```

EN · Read a resource. Reuse the client session.

ES · Lee un recurso. Reutiliza la sesión.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
r=c.get("http://127.0.0.1:8765/health")
show r.status
c.close()
```

#### web.Client.delete

```tripol
func web.Client.delete(url:string) ->Response
```

EN · Send a DELETE request. Reuse the client session.

ES · Envía una petición DELETE. Reutiliza la sesión.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
r=c.delete("http://127.0.0.1:8765/health")
show r.status
c.close()
```

#### web.Client.head

```tripol
func web.Client.head(url:string) ->Response
```

EN · Fetch resource headers without its body. Reuse the client session.

ES · Consulta los encabezados de un recurso. Reutiliza la sesión.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
r=c.head("http://127.0.0.1:8765/health")
show r.status
c.close()
```

#### web.Client.options

```tripol
func web.Client.options(url:string) ->Response
```

EN · Send an OPTIONS request. Reuse the client session.

ES · Envía una petición OPTIONS. Reutiliza la sesión.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
r=c.options("http://127.0.0.1:8765/health")
show r.status
c.close()
```

#### web.Client.post

```tripol
func web.Client.post(url:string,body:string) ->Response
func web.Client.post(url:string,body:json.Object) ->Response
```

EN · Send JSON in a POST. Reuse the client session.

ES · Envía JSON en una petición POST. Reutiliza la sesión.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
r=c.post("http://127.0.0.1:8765/echo", {"name":"Alex","active":true})
show r.status
c.close()
```

#### web.Client.put

```tripol
func web.Client.put(url:string,body:string) ->Response
```

EN · Send JSON in a PUT. Reuse the client session.

ES · Envía JSON en una petición PUT. Reutiliza la sesión.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
r=c.put("http://127.0.0.1:8765/echo", "{}")
show r.status
c.close()
```

#### web.Client.patch

```tripol
func web.Client.patch(url:string,body:string) ->Response
```

EN · Send JSON in a PATCH. Reuse the client session.

ES · Envía JSON en una petición PATCH. Reutiliza la sesión.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

c=web.client()
c.base_url("http://127.0.0.1:8765")
r=c.patch("http://127.0.0.1:8765/echo", "{}")
show r.status
c.close()
```

#### web.Task.id

```tripol
func web.Task.id() ->int
```

EN · Return the current job identifier.

ES · Devuelve el identificador de la tarea actual.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the Windows or Linux launcher. Examples using 127.0.0.1 use the local fixture described in the guide.

ES · Ejecuta con el lanzador en Windows o Linux. Los ejemplos con 127.0.0.1 usan el servidor local descrito en la guía.

```tripol
import tripol.web

r=web.request("GET","http://127.0.0.1:8765/health")
task=r.start()
show task.id()
task.await()
```

#### web.TaskGroup.add

```tripol
func web.TaskGroup.add(job:Task) ->bool
```

EN · Add a submitted task once.

ES · Añade una tarea iniciada una sola vez.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the native launcher and the local HTTP fixture.

ES · Ejecuta con el lanzador nativo y el servidor HTTP local.

```tripol
import tripol.web

g=web.group()
t=async {web.get("http://127.0.0.1:8765/health")}
show g.add(t)
responses=await g
```

#### web.TaskGroup.cancel

```tripol
func web.TaskGroup.cancel() ->int
```

EN · Request cancellation for every outstanding task.

ES · Solicita la cancelación de cada tarea pendiente.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the native launcher and the local HTTP fixture.

ES · Ejecuta con el lanzador nativo y el servidor HTTP local.

```tripol
import tripol.web

g=web.group()
t=async {web.get("http://127.0.0.1:8765/health")}
g.add(t)
show g.cancel()
responses=await g
```

#### web.TaskGroup.await

```tripol
func web.TaskGroup.await() ->list[Response]
```

EN · Collect responses in insertion order.

ES · Recoge las respuestas en el orden de alta.

**Example environment / Entorno:** Native / Nativo.

EN · Run with the native launcher and the local HTTP fixture.

ES · Ejecuta con el lanzador nativo y el servidor HTTP local.

```tripol
import tripol.web

g=web.group()
t=async {web.get("http://127.0.0.1:8765/health")}
g.add(t)
responses=await g
show responses[0].status
```

## Sources and validation / Fuentes y validación

Release source: [v0.31.0](https://github.com/tripollang/Tripol/blob/v0.31.0/README.md) (commit `aaa5389291ed478aa721e2fc594481a90e8cdb8a`). API inventory: [v0.31 catalog](https://github.com/tripollang/Tripol/blob/200f9fcd912a43261a35da2c4c5326963ab90bc6/playground/library-catalog-v031.js). Release coverage: [Compiler CI](https://github.com/tripollang/Tripol/actions/runs/47355624422), [stability report](https://github.com/tripollang/Tripol/blob/v0.31.0/docs/phase6-stability.md). This document does not introduce new language features. It reorganizes the release's published examples and documented behavior; individual native integrations still require their stated environment.

End of TRIPOL v0.31.0 AI reference.

## API nativa v0.32 / v0.32 native API

Las ocho bibliotecas nativas ampliadas se incluyen por defecto en la distribución desde v0.32.0. Usa <code>tripc build archivo.tri</code>; ejecuta programas con servicios nativos mediante <code>tripol-net-run</code>. Para compilar desde el repositorio, genera un árbol aparte con <code>python compiler/development_stdlib.py DIR</code> y usa <code>--stdlib DIR</code>. / The eight expanded native libraries are included by default since v0.32.0. Use the native launcher for programs requiring native services. Source builds can stage this catalog separately. The browser retains the v0.31 compatibility catalog.

Las guías bilingües documentan las firmas, ejemplos y límites de cada módulo ampliado. / The bilingual guides document signatures, examples, and limits for each expanded module. [Guía v0.32 / v0.32 guide](https://github.com/tripollang/Tripol/blob/main/docs/standard-library-v032.md)

## SYNTAX R4 — v0.33.0

TRIPOL v0.33.0 incluye genéricos `func first[T](items:list[T])->T`, lambdas `n => n * 2`, listas explícitas `let rows:list[int] = [1, 2]`, diccionarios `dict[T]`, desestructuración, `??`, `?.`, colas variádicas y `try … catch … => …`. Los arreglos de enteros sin anotación conservan su comportamiento fijo. / The self-hosted compiler includes static generics, contextual lambdas, explicit dynamic list literals, typed dictionaries, destructuring, optional operators, variadic tails, and catch expressions. Unannotated integer array literals keep their fixed behavior.

Una cadena directa `filter(n => n > 20).map(n => n * 2)` admite fusión de un recorrido cuando el compilador comprueba que la evaluación conserva sus efectos y errores. Los genéricos pueden deducir tipos a partir de argumentos posteriores y del tipo de resultado esperado. Una lista anidada como `list([[], [2, 3]])` adopta el tipo de la fila que contiene elementos. / A direct scalar filter/map chain can run in one pass when the compiler proves that it preserves effects and errors. Generic inference uses later arguments and the expected result type. Nested lists can infer their element type from a later populated row.

Las tareas cooperativas `async => expression` y Discord se ejecutan en el binario nativo. Para iniciar un comando, usa `bot.command(name, description, handler).option(...)` y lee el autor con `ctx.author`. El Playground independiente compila las características portables de SYNTAX R4. / Run cooperative tasks and Discord natively. Use the slash command builder and typed author access. The independent Playground compiles portable SYNTAX R4 examples. [Guía / Guide](https://github.com/tripollang/Tripol/blob/main/docs/syntax-r4.md) · [Discord](https://github.com/tripollang/Tripol/blob/main/examples/discord_userinfo_r4.tri)
