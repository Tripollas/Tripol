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

| Tipo C / C type | Tipo TRIPOL / TRIPOL type |
| --- | --- |
| `i8`, `u8`, `i16`, `u16`, `i32`, `u32`, `i64`, `u64` | `int`. El estrechamiento usa los bits inferiores según la firma. Narrowing uses the low bits specified by the signature. |
| `f32`, `f64` | `float`. La ABI usa `float` o `double`. The ABI uses C `float` or `double`. |
| `bool` | `bool` y C `_Bool` / C `_Bool` and TRIPOL `bool`. |
| `ptr` | Dirección como `int`. Abarca estructuras administradas por C y pasadas por referencia. An integer address, including pointers to C-owned structures. |
| `utf8` | `string` prestada y terminada en NUL durante la llamada. Solo se acepta como parámetro. A NUL-terminated string borrowed for the call, available as a parameter. |
| `void` | Sin valor de retorno / No return value. |

La firma verifica los tipos de TRIPOL. El compilador no puede verificar que el símbolo C use esa firma, que un puntero siga vivo ni que el código externo respete la propiedad de memoria. Usa bibliotecas de confianza, pasa estructuras por puntero y libera los recursos mediante la API de la biblioteca antes de cerrarla. Descarga explícitamente las bibliotecas y vacía los buffers C que necesites antes de salir. Las estructuras por valor y los argumentos de texto UTF-16 siguen pendientes.

The signature checks TRIPOL's argument types. The compiler cannot verify that the C symbol uses that signature, that a pointer is live, or that foreign code respects memory ownership. Use trusted libraries, pass structures by pointer, and release foreign resources through their API before unloading the library. Unload libraries explicitly and flush any buffered C output before exiting. By-value records and UTF-16 string arguments remain pending.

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
