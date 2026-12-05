# SYNTAX R4 · TRIPOL v0.33 en desarrollo / TRIPOL v0.33 development

Prueba estos ejemplos con un compilador autoalojado construido desde `main`. El paquete publicado v0.32.1 conserva su catálogo y su sintaxis. / Try these examples with a self-hosted compiler built from `main`. The published v0.32.1 package retains its catalog and syntax.

## Colecciones y lambdas / Collections and lambdas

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

## Genéricos y argumentos variables / Generics and variadic arguments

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

## Diccionarios y desestructuración / Dictionaries and destructuring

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

## Valores opcionales, errores y tareas / Optional values, errors, and tasks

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

## Bibliotecas y validación / Libraries and validation

Combina las nuevas listas y lambdas con arrays, collections y text, y usa opcionales al trabajar con las respuestas de JSON, archivos, web y Discord. El ejemplo de Discord muestra el comando `userinfo` con usuario tipado, valores opcionales, registro encadenado y Components V2. / Use the new collection syntax with arrays, collections, and text. Optional values help handle data coming from JSON, files, web, and Discord. The Discord example demonstrates typed interaction data and Components V2.

[Ejemplo de sintaxis / Syntax example](../examples/syntax_r4.tri) · [Bibliotecas / Library integration](../examples/syntax_r4_libraries.tri) · [Ejemplo de Discord / Discord example](../examples/discord_userinfo_r4.tri) · [Pruebas / Tests](../compiler/test_syntax_r4.py)

## Rendimiento local / Local performance

Medianas de once compilaciones intercaladas con perfil `fast`, Linux x86-64 y AMD EPYC 9V74. Ambos compiladores se autoalojaron con la misma etapa inicial. El generador `workload` de `compiler/benchmark.py` produjo una función y una llamada por elemento. La tabla mide el tiempo de compilación, RSS pico del compilador y tamaño del ELF emitido. / Medians from eleven interleaved fast-profile builds on Linux x86-64 and AMD EPYC 9V74. Both compilers used the same bootstrap seed. The existing benchmark workload produces one function and call per item.

| Funciones / Functions | v0.32.1 | SYNTAX R4 | RSS pico / Peak RSS | ELF |
| ---: | ---: | ---: | ---: | ---: |
| 250 | 3.64 ms | 3.68 ms | 12,288 KiB en ambos | 7,937 B |
| 2,500 | 27.60 ms | 28.51 ms | 12,928 KiB en ambos | 73,187 B |

El tamaño del binario del compilador pasó de 618.936 a 655.800 bytes. El tamaño de ambos ejecutables de prueba fue idéntico. / The compiler binary grew from 618,936 to 655,800 bytes. The two workloads emitted identically sized executables.

### Fusión de colecciones / Collection fusion

Medianas de 25 muestras intercaladas en Linux x86-64 con AMD EPYC 9V74, perfil `fast`. El programa hizo 200 recorridos sobre 5.000 enteros y conservó la suma de control `1999200`. Los dos compiladores se construyeron con la misma semilla autoalojada. El RSS pico se midió por separado con GNU time. / Medians from 25 interleaved samples on the same Linux x86-64 host. Each program made 200 iterations over 5,000 integers and produced the same checksum. Both compilers used the same self-hosted seed. GNU time measured peak RSS in separate runs.

| Ejecución / Execution | `abed74e` | Fusión / Fusion |
| --- | ---: | ---: |
| `filter().map()` | 15.534 ms | 7.927 ms |
| Bucles explícitos, dos pasadas / Explicit two-pass | 13.566 ms | 13.579 ms |
| Bucle explícito, una pasada / Explicit single-pass | 8.106 ms | 7.913 ms |
| RSS pico de `filter().map()` / Peak RSS | 11,776 KiB | 7,936 KiB |
| Arena del programa / Program arena | 12,146,836 B | 8,137,436 B |
| ELF de `filter().map()` | 2,337 B | 1,989 B |

| Compilación / Compilation | `abed74e` | Fusión / Fusion |
| --- | ---: | ---: |
| Caso de `filter().map()` / Pipeline workload | 1.241 ms, 1,060 KiB | 1.245 ms, 1,076 KiB |
| 250 cadenas con literales distintos / 250 chains with different literals | 7.431 ms, 3,876 KiB | 6.473 ms, 3,252 KiB |
| ELF de las 250 cadenas / ELF for 250 chains | 63,426 B | 15,553 B |
| 2.500 funciones / 2,500 functions | 28.008 ms, 9,764 KiB | 28.323 ms, 9,780 KiB |
| Binario del compilador `fast` / Compiler binary | 602,552 B | 618,936 B |

Usa los dos compiladores con las bibliotecas estándar de sus revisiones. El guion incluye los tres programas, valida la suma de control y genera JSON. Los casos de listas vacías, capturas, orden de efectos y capacidad visible se comprueban en las pruebas de regresión. / Build both compilers against the standard library for their revisions. The script includes all three programs, validates the checksum, and emits JSON. Regression tests cover empty results, captures, effect order, and visible capacity.

```sh
python3 compiler/benchmark_syntax_r4.py ./tripc-abed74e ./tripc-candidate \
  --baseline-stdlib ./base/stdlib --samples 25 --gnu-time /usr/bin/time
```

[Guion de medición / Benchmark script](../compiler/benchmark_syntax_r4.py)
