# FFI nativa / Native FFI

La CLI `tripc` compilada desde `main` puede cargar una biblioteca de confianza y llamar a símbolos C en Linux y Windows x86-64. Usa System V AMD64 para ELF y Microsoft x64 para PE. La firma literal determina los registros y los argumentos en pila antes de generar el ejecutable.

The `tripc` CLI built from `main` can load a trusted library and call C symbols on x86-64 Linux and Windows. ELF uses System V AMD64 and PE uses Microsoft x64. The literal signature determines the registers and stack arguments at compile time.

```tripol
// Linux example. On Windows use the drive-qualified path to the DLL.
library = ffi_open("/opt/example/libcounter.so")
assert library != 0, "No se pudo abrir la biblioteca"
increment = ffi_symbol(library, "increment")
assert increment != 0, "No se encontró increment"
show ffi_call(increment, "i32(i32)", 41)
assert ffi_close(library), "No se pudo cerrar la biblioteca"
```

- `ffi_open(path)` devuelve un handle como `int`, o cero si la carga falla. La ruta debe ser absoluta. En Windows se convierte la ruta UTF-8 a UTF-16 y se buscan DLL dependientes en el directorio de la biblioteca y en System32. En Linux se usan las reglas del cargador glibc y `RTLD_LOCAL`.
- `ffi_symbol(library, name)` devuelve la dirección del símbolo o cero. Un nombre ausente se informa sin invocar código extranjero.
- `ffi_call(symbol, "retorno(parámetros)", args...)` acepta hasta 32 parámetros posicionales en funciones no variádicas. Un símbolo cero produce el error de ejecución 129, que puede manejarse con `try/catch`.
- `ffi_callback(&función, "retorno(parámetros)")` devuelve la dirección de un callback C para una función TRIPOL con nombre y sin capturas.
- `ffi_close(library)` libera la referencia del cargador y devuelve un booleano. El programa controla cuándo se cierra y cuándo deben liberarse los recursos C.

- `ffi_open(path)` returns an integer handle or zero on failure. An absolute path is required. Windows converts the UTF-8 path to UTF-16 and loads dependency DLLs from the library directory and System32. Linux uses glibc loader rules and `RTLD_LOCAL`.
- `ffi_symbol(library, name)` returns a symbol address or zero when absent.
- `ffi_call(symbol, "result(parameters)", args...)` supports up to 32 positional parameters in a fixed-arity C function. A zero symbol raises runtime error 129, which can be caught with `try/catch`.
- `ffi_callback(&function, "result(parameters)")` returns a C callback address for a named TRIPOL function without captures.
- `ffi_close(library)` releases the loader reference and reports success as a boolean. The program controls library and foreign resource lifetime.

La caché de longitudes de TRIPOL se invalida en las llamadas y callbacks C. Las cadenas pasadas por `utf8` siguen siendo prestadas y de solo lectura. Retén o modifica únicamente buffers propios de C según su contrato.

TRIPOL invalidates its length cache across C calls and callbacks. Strings passed by `utf8` remain read-only borrows. Retain or modify C-owned buffers according to their lifetime contract. [Memoria y cadenas / Memory and strings](memory-async.md#cadenas-y-json--strings-and-json)

| Tipo C / C type | Tipo TRIPOL / TRIPOL type |
| --- | --- |
| `i8`, `u8`, `i16`, `u16`, `i32`, `u32`, `i64`, `u64` | `int`. El estrechamiento usa los bits inferiores según la firma. Narrowing uses the low bits specified by the signature. |
| `f32`, `f64` | `float`. La ABI usa `float` o `double`. The ABI uses C `float` or `double`. |
| `bool` | `bool` y C `_Bool` / C `_Bool` and TRIPOL `bool`. |
| `ptr` | Dirección como `int`. Abarca estructuras administradas por C y pasadas por referencia. An integer address, including pointers to C-owned structures. |
| `utf8` | `string` prestada y terminada en NUL durante la llamada. Solo se acepta como parámetro. A NUL-terminated string borrowed for the call, available as a parameter. |
| `utf16` | `string` convertida a un buffer UTF-16LE terminado en NUL para un parámetro `const uint16_t*`. A string converted to a NUL-terminated UTF-16LE buffer for a `const uint16_t*` parameter. |
| `Record[i32;f64]` | Estructura TRIPOL con campos `int` y `float`, empaquetada según la ABI de C. A TRIPOL record with `int` and `float` fields, passed or returned using the C ABI. |
| `void` | Sin valor de retorno / No return value. |

La firma verifica los tipos de TRIPOL. Usa bibliotecas de confianza y declara la firma C exacta. La biblioteca conserva la propiedad de los punteros que devuelve, salvo que su API transfiera la propiedad. Libera los recursos mediante su API antes de cerrarla y vacía los buffers C que necesites antes de salir.

The signature checks TRIPOL argument types. Use trusted libraries and declare the exact C signature. The library owns returned pointers unless its API transfers ownership. Release resources through its API before unloading it and flush any buffered C output you need.

## Estructuras por valor / By-value records

```tripol
struct Point {x:int; y:float}

move = ffi_symbol(library, "point_move")
a = Point(-4, 6.25)
b = ffi_call(move, "Point[i32;f64](Point[i32;f64],i64)", a, 5)
show b.x, b.y
```

Declara los campos en el mismo orden y usa el tipo escalar C exacto. Este ejemplo corresponde a `struct Point {int32_t x; double y;}` en C. TRIPOL prepara una copia con alineación natural, la entrega en registros o en pila según la ABI y construye una estructura nueva para cada retorno. El almacenamiento temporal se libera al retornar de C. Un puntero contenido en un campo conserva las reglas de propiedad de la biblioteca. Usa un puntero explícito para estructuras empaquetadas, estructuras anidadas, uniones, arrays internos o bit fields.

Declare fields in the same order and specify their exact C scalar types. This example matches `struct Point {int32_t x; double y;}` in C. TRIPOL packs a naturally aligned copy, passes it in registers or on the stack per ABI and constructs a fresh record on return. Temporary storage ends when the foreign call returns. Pointer fields keep the library's ownership rules. Use an explicit pointer for packed or nested records, unions, array fields and bit fields. [C fixtures / Pruebas C](../compiler/test_ffi.py)

## Buffers UTF-16 / UTF-16 buffers

```tripol
assert ffi_call(ffi_symbol(library, "check_utf16"), "bool(utf16)", "Niño東🚀")
pointer = ffi_call(ffi_symbol(library, "greeting"), "ptr()")
show ffi_read_utf16(pointer, 7)
```

Usa `ffi_read_utf16(pointer, units)` con el número exacto de unidades UTF-16LE legibles, sin contar un terminador. Devuelve una copia UTF-8 propiedad de TRIPOL. Una secuencia inválida, un NUL dentro de las unidades indicadas, un puntero nulo con longitud positiva o una conversión que exceda 65.535 bytes produce el error 130. El llamador garantiza que la dirección y el rango sean legibles. El buffer prestado de un argumento `utf16` dura como mínimo la llamada y se recupera con la arena que lo creó. C debe copiarlo si necesita conservarlo.

Call `ffi_read_utf16(pointer, units)` with the exact number of readable UTF-16LE code units, excluding the terminator. It returns a UTF-8 copy owned by TRIPOL. Invalid sequences, embedded NUL, a null pointer with positive length, and decoded strings longer than 65,535 bytes raise error 130. The caller guarantees that the address and range are readable. The borrowed `utf16` argument lasts for the call and is reclaimed with the arena that allocated it. C must copy it for later use. [C fixture / Prueba C](../compiler/test_ffi.py)

## Callbacks síncronos / Synchronous callbacks

```tripol
func twice(value:int)->int {return value*2}
callback = ffi_callback(&twice, "i64(i64)")
invoke = ffi_symbol(library, "callback_twice")
show ffi_call(invoke, "i64(ptr)", callback)
```

El ejemplo usa `callback_twice` de la biblioteca C de prueba. El puntero apunta a código estático válido durante el proceso. Solo ejecuta la función en el hilo propietario mientras esté activa una llamada `ffi_call`. Una invocación fuera de ese contexto devuelve cero. El trampolín preserva registros de la ABI y admite llamadas FFI anidadas. Si el callback lanza una excepción con `throw`, devuelve cero a C. Cuando C retorna, `ffi_call` propaga esa excepción a TRIPOL. Pasa cadenas de C como `ptr` con propiedad explícita. [Biblioteca C de prueba](../compiler/test_ffi.py)

The example uses the test C library's `callback_twice` function. The pointer refers to static code for the lifetime of the process. The function runs only on the owning thread during an active `ffi_call`. Calls outside that context return zero. The trampoline preserves ABI registers and supports nested FFI calls. If the callback raises with `throw`, it returns zero to C. After C returns, `ffi_call` propagates the exception to TRIPOL. Pass C strings as `ptr` with explicit ownership. [Test C library](../compiler/test_ffi.py)

En Linux, los ejecutables que usan el cargador FFI necesitan glibc 2.34 o posterior y `/lib64/ld-linux-x86-64.so.2`. En Windows, usan las funciones de carga de Kernel32. Los programas que no llaman al cargador mantienen sus formatos de enlace anteriores. Para verificar el ABI se compila una biblioteca C de prueba y se ejecuta el programa con `PATH` vacío. [Prueba](../compiler/test_ffi.py)

On Linux, binaries using the FFI loader require glibc 2.34 or later and `/lib64/ld-linux-x86-64.so.2`. Windows uses Kernel32 loading functions. Programs that avoid the loader keep their previous linkage. The ABI test builds a C library and runs the generated program with an empty `PATH`. [Test](../compiler/test_ffi.py)
