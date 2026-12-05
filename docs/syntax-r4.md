# SYNTAX R4 · TRIPOL v0.33 en desarrollo / TRIPOL v0.33 development

Prueba estos ejemplos con un compilador autoalojado construido desde `main`. El paquete publicado v0.32.1 conserva su catálogo y su sintaxis. / Try these examples with a self-hosted compiler built from `main`. The published v0.32.1 package retains its catalog and syntax.

## Colecciones y lambdas / Collections and lambdas

```tripol
func double(n) => n * 2

numbers = [10, 20, 30, 40]
result = numbers
    .filter(n => n > 20)
    .map(n => double(n))

show result
```

El compilador deduce el parámetro de cada lambda a partir de los elementos y comprueba su retorno. `filter` exige un booleano y `map` deduce el nuevo tipo. Ambos métodos devuelven listas nuevas. Las líneas que comienzan con `.` continúan la expresión anterior. / The element type determines each lambda parameter. Filter callbacks must return a Boolean, and map infers the resulting element type. Both methods return new lists. A leading dot continues the preceding expression.

`numbers = [10, 20]` conserva un arreglo fijo. Usa `let numbers:list[int] = [10, 20]` para obtener una lista dinámica o `let names:list[string] = []` para una lista vacía de texto. `list([...])` sigue disponible. / An unannotated integer literal keeps its fixed-array behavior. A list annotation selects a dynamic list, also for an empty initializer.

## Genéricos y argumentos variables / Generics and variadic arguments

```tripol
func first[T](items:list[T])->T => items[0]
show first(list([10, 20])), first(string_list(["Ana"]))

func total(base:int, ...values:int)->int {
    result = base
    for n in values {result += n}
    return result
}
show total(10), total(10, 20, 30)
```

Cada conjunto de tipos inferidos comparte una especialización compilada. Los parámetros genéricos se deducen de los argumentos y conservan el tipado estático. Para pasar una función genérica como callback, envuélvela en una lambda con contexto. La variante inicial admite una cola variádica tipada en funciones ordinarias y llamadas posicionales. / Each inferred type combination shares one compiled specialization. Type parameters are inferred from arguments. Wrap a generic function in a contextual lambda when passing it as a callback. The initial variadic form supports one typed tail on ordinary functions with positional calls.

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

El planificador cooperativo nativo acepta `task = async => expression` y `await task`. También conserva `async { … }` y las continuaciones HTTP de Discord. Las tareas y el bot requieren ejecución nativa. Los ejemplos portables de esta guía se ejecutan en el Playground independiente con WebAssembly. / The native cooperative scheduler accepts expression tasks alongside async blocks and Discord HTTP continuations. Browser examples cover the portable language features, while tasks and the bot run natively.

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
