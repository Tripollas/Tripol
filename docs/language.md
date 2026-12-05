# Language reference

## SYNTAX R4 (v0.33 development / en desarrollo)

The new language syntax is available in the self-hosted v0.33 development compiler. Portable examples run in the independent WebAssembly Playground; native tasks and Discord require the native toolchain. The public v0.32.1 release retains its earlier syntax.

La sintaxis nueva está disponible en el compilador autoalojado v0.33 en desarrollo. Los ejemplos portables se ejecutan en el Playground independiente de WebAssembly; las tareas nativas y Discord requieren la cadena de herramientas nativa. La v0.32.1 publicada conserva la sintaxis anterior.

### Colecciones y lambdas / Collections and lambdas

```tripol
numbers = [10, 20, 30, 40]
result = numbers
    .filter(n => n > 20)
    .map(n => n * 2)

show result
```

El compilador deduce el parámetro de cada lambda a partir de los elementos y comprueba su retorno. `filter` exige un booleano y `map` deduce el nuevo tipo. Ambos métodos devuelven listas nuevas. Las líneas que comienzan con `.` continúan la expresión anterior. / The element type determines each lambda parameter. Filter callbacks must return a Boolean, and map infers the resulting element type. Both methods return new lists. A leading dot continues the preceding expression.

El compilador puede fusionar `filter().map()` en un recorrido para callbacks escalares con una sola expresión, incluidas capturas de enteros, booleanos y decimales. El filtro debe ser puro y seguro para todos los valores de entrada. Si el compilador no puede comprobarlo o la transformación tiene efectos observables, evalúa primero todo el filtro y luego la transformación. Las cadenas con la misma estructura y los mismos tipos comparten código, incluso con distintos literales. La lista resultante conserva su orden, longitud y capacidad visibles. / The compiler can fuse `filter().map()` for single-expression scalar callbacks, including integer, Boolean, and floating-point captures. It requires a pure, total predicate and a mapper without side effects. Other pipelines evaluate the entire filter before mapping. Chains with the same structure and types share code, including across different literal values. The result preserves its visible order, length, and capacity.

`numbers = [10, 20]` conserva un arreglo fijo. Usa `let numbers:list[int] = [10, 20]` para obtener una lista dinámica o `let names:list[string] = []` para una lista vacía de texto. `list([...])` sigue disponible. / An unannotated integer literal keeps its fixed-array behavior. A list annotation selects a dynamic list, also for an empty initializer.

### Genéricos y argumentos variables / Generics and variadic arguments

```tripol
func first[T](items:list[T])->T => items[0]
func apply[T,U](action:func(T)->U,value:T)->U => action(value)
func empty[T]()->list[T] => []
let names:list[string] = empty()
show first([10, 20]), apply(n => text(n * 2), 21)

func total(base:int, ...values:int)->int {
    result = base
    for n in values {result += n}
    return result
}
show total(10), total(10, 20, 30)
```

Cada combinación de tipos comparte una especialización compilada. El compilador usa argumentos y tipos de retorno declarados para inferir los parámetros genéricos. Un argumento posterior puede dar tipo a una lambda, a una referencia a función o a un `null` anterior. También puede inferir el elemento de una lista anidada a partir de otra fila, como en `list([[], [2, 3]])`. Un inicializador sin información suficiente requiere una anotación. Envuelve una función genérica en una lambda cuando la pases como callback. Las funciones ordinarias admiten una cola variádica tipada en llamadas posicionales. / Each type combination shares a compiled specialization. Inference uses arguments and declared return types. A later argument can supply the type for an earlier lambda, function reference, or `null`. Nested lists can infer an element type from a later row. Add an annotation when the initializer supplies insufficient information. Wrap generic functions in a contextual lambda when passing them as callbacks. Ordinary functions support a typed variadic tail in positional calls.

### Diccionarios y desestructuración / Dictionaries and destructuring

```tripol
let scores:dict[int] = {"Ana": 80}
scores.set("Luz", 99)
show scores["Ana"] ?? 0

struct Profile {name:string;active:bool}
let {name:label,active} = Profile("Ana", true)
let [first, second] = [1, 2]
show label, active, first, second
```

`dict[T]` indexa claves de texto por hash, crece al insertar y devuelve `T?` al consultar. Usa `set`, `get`, `has`, `remove`, `size` y `keys`. `keys()` devuelve una copia. Los diccionarios de claves estáticas ya existentes conservan su sintaxis. La desestructuración con `let` o `const` evalúa el origen una sola vez. La de estructuras admite renombrar campos y la de secuencias accede por índice. / Dynamic dictionaries grow on insertion and return optional values. The legacy fixed-shape dictionaries keep their syntax. Destructuring evaluates the source once and supports renamed record fields or positional collection bindings.

### Valores opcionales, errores y tareas / Optional values, errors, and tasks

```tripol
struct User {name:string}
let user:User? = null
show user?.name ?? "Unknown"
show f"User: {user?.name ?? "Unknown"}"

func read_count()->int {throw 141;return 0}
count = try read_count() catch code => 0
show count
```

`?.` lee campos de un objeto opcional y devuelve otro opcional. `??` usa el valor alternativo solo cuando falta el primero. Se asocia de derecha a izquierda y tiene menor precedencia que las comparaciones y `or`. `try … catch … => …` exige el mismo tipo en ambas ramas. Los getters de cero argumentos que devuelven un valor también se pueden leer como propiedades. / Optional field access propagates absence. Coalescing lazily evaluates its fallback, associates to the right, and binds below comparisons and logical OR. A catch expression returns the same type as the protected expression. Zero-argument getters that return a value can be read as properties.

El planificador cooperativo nativo acepta `task = async => expression` y `await task`. Un tipo de destino puede resolver el resultado de una tarea local, por ejemplo `let pending:task[string?] = async => null`. Los ejemplos portables de esta guía se ejecutan en el Playground independiente con WebAssembly. / The native cooperative scheduler accepts expression tasks alongside async blocks and Discord HTTP continuations. An expected type can supply a local task's result type. The independent WebAssembly Playground runs the portable examples.

[Full guide and measurements / Guía completa y mediciones](syntax-r4.md) · [Discord R4 reference](discord-r4.md) · [Native userinfo example](../examples/discord_userinfo_r4.tri) · [Interactive example / Ejemplo interactivo](https://tripollang.github.io/Tripol/playground/?engine=independent&example=syntax-r4)

## Discord API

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

## Language reference (0.27.1)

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

## Interpolation and defaults

`f"Hello {name}, score {score}"` interpolates existing scalar bindings of type string, int or bool. Braces may be escaped as `{{` and `}}`; ordinary quoted strings remain unchanged, including JSON strings. Expressions of type int, bool or string are allowed inside braces, including arithmetic, calls, field access and indexing. Float formatting is not supported. Each field is evaluated once, left to right. Interpolation creates immutable strings using the same bounded arena, with the usual 65535-byte result cap. Use `scratch` for repeated temporary strings when safe.

Functions support trailing optional scalar parameters: `func greet(name="Guest", score:int=10)->string {return f"{name}: {score}"}`. Defaults are side-effect-free scalar constants (including checked foldable integer expressions), evaluated as literals at call sites; type inference for omitted parameter annotations is based on the default, otherwise int. Required parameters must precede optional parameters. Struct constructors may omit trailing fields with scalar defaults. No keyword arguments, dynamic defaults, overloads or callbacks.

`tripol ir FILE.tri` validates the project and prints the subset of small pure checked int64 expressions eligible for TIR lowering. This is not a full program IR. Nano may inline small zero/one-parameter functions; turbo can inline up to four parameters; trace/debug retain call boundaries. The inliner evaluates arguments exactly once and keeps overflow checks. The general backend remains unchanged.

## Growable buffers

`func twice(n) => n * 2` is shorthand for a single returning expression. The default return type is int; annotate other return types, e.g. `func title()->string => "TRIPOL"`. No anonymous functions or struct methods.

```tripol
import tripol.buffer
b = buffer.create()
b = buffer.push(b, 10)
b = buffer.push(b, 20)
show buffer.values(b)
```

`buffer.push` returns a backing array and must be assigned back. It doubles capacity as necessary up to 4,194,303 values, retaining old allocations until exit or safe scratch reclamation. Existing aliases share in-place updates until growth replaces the backing array; this is not an opaque list object. Mutating library helpers require dynamic arrays rather than borrowed stack literals. See library guide.

## Collections

`dictionary.create(capacity)` provides a fixed-capacity byte-string-to-int64 map using an integer array, 1..4096 entries, keys 1..32 bytes. `dictionary.set` returns false when full; `get` has an optional fallback. `remove` clears a slot for reuse. This is not general dictionary literal syntax or a hash table. Avoid mutating its raw storage.

CORE preserves the 0.15 syntax and signed integer division semantics (truncation toward zero, remainder sign follows dividend). Positive literal powers of two can compile to shifts and bias correction. Arithmetic overflow checks remain active for potentially overflowing operations. No new public syntax or memory ownership model in this release.

HYPER adds no new syntax. `balanced` and `turbo` preserve checked integer semantics, argument evaluation order and all source validation. Register lowering is limited to pure scalar leaves and call-free straight-line integer range loops; guards and tracing disable loop register promotion.

TITAN adds no new syntax. Eligible call-free integer range loops may have up to four promoted outer accumulators and conditional branches with break/continue. All checked arithmetic and validation remain.

APEX adds no syntax. The optimizer may reuse a total invariant expression and specialize restricted binary recurrences; integer arithmetic remains checked.

OMEGA adds no grammar changes. array specializes eligible dynamic integer array reduction loops without changing checked arithmetic or bounds semantics.

ECLIPSE adds the stateful Discord REST API (see [Discord guide](discord.md)) and native array copy/search; no new grammar.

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

An inferred function returns the value of its last expression when it reaches the end. Final `if/else` branches can each yield a value. Explicit `return` remains available. An anonymous function can capture a scalar literal declared with `const`. The compiler copies that value into the function. syntax extends capture to runtime values and arena-owned aggregates, as described below. Method overloads use distinct parameter types. The compiler selects one signature from the provided arguments and available defaults. Conflicting evidence requires a type annotation or separate functions.

TRIPOL infiere una firma por función en todo el proyecto. Las llamadas y los parámetros de callback tipados aportan contexto. En el ejemplo, `apply(twice)` aporta a `twice` la firma requerida por `apply`. El nombre de una función actúa como referencia si ninguna variable local lo oculta. `&twice` sigue siendo válido.

Las funciones con retorno inferido devuelven el valor de la última expresión al llegar al final. Las ramas terminales de un `if/else` pueden aportar un valor cada una. También puedes escribir `return`. Una función anónima puede capturar un literal escalar declarado con `const`. El compilador copia ese valor a la función. syntax amplía la captura a valores de ejecución y agregados de la arena del programa, como se explica más adelante. Las sobrecargas de un método se distinguen por los tipos de sus parámetros. El compilador elige una firma a partir de los argumentos y los valores predeterminados. Si hay conflicto, anota el tipo o escribe funciones separadas.

## syntax

Functions and methods can overload explicit parameter types. Define callbacks with `->void` when their result is unused. Calls expecting a void callback can infer it for a returnless function literal. Nested structures use typed references. A dictionary literal passed directly where `json.Object` is expected becomes a typed JSON object with nested objects, strings, booleans and integers.

Las funciones y métodos admiten sobrecargas con parámetros explícitos. Usa `->void` para callbacks sin resultado. El compilador puede inferirlo para una función anónima sin retorno cuando la firma esperada es void. Las estructuras anidadas conservan referencias tipadas. Un literal de diccionario usado directamente donde se espera `json.Object` se convierte en un objeto JSON tipado y admite objetos anidados, texto, booleanos y enteros.

## syntax collection and JSON types / Colecciones y tipos JSON

Use `list([Point(1), Point(2)])` to infer a homogeneous list of records. Declare an empty typed list with `let points:list[Point]=list()`. A nested type such as `list[list[Point]]` keeps the element type at each level. Use `rows.get(0).get(1)` to read a nested element and bind the inner list to a local variable before mutating it. Lists share a checked handle when assigned to another variable. They are allocated in the program arena. A `scratch` scope cannot extract an aggregate element from an outer list since it could let temporary storage escape. Search and sorting on object lists require an explicit field selection.

Usa `list([Point(1), Point(2)])` para inferir una lista homogénea de estructuras. Declara una lista vacía con `let points:list[Point]=list()`. Un tipo como `list[list[Point]]` conserva el tipo de cada nivel. Lee un elemento con `rows.get(0).get(1)` y asigna la lista interna a una variable local si vas a modificarla. Los alias comparten un identificador verificado. Las listas se asignan en la arena del programa. Un bloque `scratch` restringe el acceso a elementos compuestos de listas exteriores para que la memoria temporal no salga del bloque.

`json.decode(Report, raw)` uses the struct declaration at compile time. It handles user structs, nested structs, typed lists, text, booleans and signed 64-bit integers. It raises an assertion on malformed JSON, missing required fields, duplicate keys or incompatible values. Unknown fields are accepted. See Final Polish below for decimals, defaults and optional fields. Function references are outside the JSON schema. Use the same source on native targets and in the Playground. [Runnable example](../examples/simple_r3_objects.tri)

`json.decode(Report, raw)` usa la estructura en tiempo de compilación. Admite estructuras anidadas, listas tipadas, cadenas, booleanos y enteros de 64 bits. Genera un error de aserción ante JSON inválido, campos requeridos ausentes, claves duplicadas o valores incompatibles. Admite campos adicionales. Final Polish añade decimales, valores predeterminados y campos opcionales. Las referencias a funciones quedan fuera del esquema JSON. [Ejemplo ejecutable](../examples/simple_r3_objects.tri)

## syntax refinements / Acabado final de syntax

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
| `job.timeout(ms)` | Sets a deadline on a queued task for 1–86,400,000 ms. An elapsed deadline prevents dispatch or discards a successful result. A CPU-bound callback runs to completion. | Fija un plazo de 1 a 86.400.000 ms en una tarea en cola. Un plazo vencido impide su inicio o descarta el resultado exitoso. Un callback intensivo en CPU continúa hasta terminar. |

Task errors 122–127 mean cyclic or stalled wait, unsafe use inside `scratch`, full queue, cancellation, elapsed deadline and excessive scheduler nesting. Task handles and results remain in the process arena. The runtime cooperates on one thread, so a long calculation or an HTTP wait from an ordinary task holds up that thread. The HTTP launcher has its own concurrent I/O workers. General parallel workers and automatic collection of completed task records are pending. Native task scheduling is available for Linux and Windows x86-64. WebAssembly supports synchronous aggregate closures.

Los errores 122–127 corresponden a espera cíclica o bloqueada, uso no seguro en `scratch`, cola llena, cancelación, plazo vencido y anidamiento excesivo del planificador. Los identificadores y resultados permanecen en la arena del proceso. El runtime coopera en un hilo, por lo que un cálculo largo o una espera HTTP dentro de una tarea ordinaria detiene ese hilo. El lanzador HTTP tiene sus propios trabajadores de E/S concurrente. Quedan pendientes los trabajadores paralelos para tareas generales y la recuperación automática de registros terminados. La planificación de tareas nativas está disponible en Linux y Windows x86-64. WebAssembly admite closures síncronos con agregados.

[Ejemplo nativo / Native example](../examples/async_native.tri)
