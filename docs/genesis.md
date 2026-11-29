# self en TRIPOL v0.31.0 / self in TRIPOL v0.31.0

`self` es el compilador nativo en desarrollo escrito en TRIPOL. `tripc`, el compilador de referencia en Go, genera su primer ejecutable. Ese ejecutable analiza, comprueba y emite programas compatibles por su cuenta. El compilador Go sigue siendo la implementación de referencia y conserva el backend WebAssembly.

`self` is the native compiler in development written in TRIPOL. The Go reference compiler `tripc` builds its first executable. That executable parses, checks and emits supported programs independently. The Go compiler remains the reference implementation and retains the WebAssembly backend.

## Uso / Usage

En Linux x86-64, desde la raíz del repositorio. En Windows x86-64 usa `tripc.exe`, `self.exe` y `--target windows` para generar programas PE32+.

On Linux x86-64, run the following from the repository root. On Windows x86-64, use `tripc.exe`, `self.exe` and `--target windows` to emit a PE32+ program.

```sh
go build -o tripc ./cmd/tripc
./tripc build compiler/self.tri --profile fast --target linux -o self
./tripc self ./self examples/projects/genesis_functions.tri --check
./tripc self ./self examples/projects/genesis_functions.tri -o demo --target linux
./demo
```

El ejecutable `self` también funciona por sí solo. Lee `check`, `linux` o `windows` en la primera línea de la entrada estándar y la ruta de la fuente en la segunda. Una compilación recibe la ruta de un archivo nuevo en la tercera línea. En Linux, da permiso de ejecución al archivo si invocas `self` directamente. El ejemplo imprime de 0 a 45 en incrementos de 5. El puente heredado de `compiler/file.tri` conserva el protocolo hexadecimal y el límite anterior de 4 KiB. Para proyectos nuevos usa `compiler/self.tri`.

The `self` executable also runs on its own. It reads `check`, `linux` or `windows` from the first stdin line and the source path from the second. Builds take a new destination on the third line. On Linux, grant execute permission when invoking `self` directly. The example prints 0 through 45 in steps of 5. The legacy `compiler/file.tri` bridge retains its hex protocol and 4 KiB limit. Use `compiler/self.tri` for new projects.

## Implementación y compatibilidad / Implementation and coverage

| Componente / Component | Alcance verificado / Verified scope |
| --- | --- |
| Lexer, parser y AST | TRIPOL. Los tokens conservan ubicaciones y el AST contiene funciones y sentencias completas del subconjunto. Los errores incluyen archivo, línea y columna. [Lexer](../compiler/lexer.tri) · [Parser](../compiler/frontend.tri) |
| Símbolos y tipos / Symbols and types | TRIPOL. Tablas hash dinámicas, ámbitos, tipos escalares, inferencia de variables y retornos, sobrecarga estática, argumentos nombrados y valores predeterminados escalares. Las referencias recursivas pueden requerir retorno explícito. [Análisis](../compiler/semantic.tri) |
| Módulos / Modules | TRIPOL resuelve las importaciones locales entre comillas, evita repetir archivos y detecta ciclos. Todos los módulos importados contienen solo funciones y sus importaciones. El runtime obtiene rutas canónicas en ambos sistemas y el compilador comprueba el límite del proyecto. [Resolución](../compiler/modules.tri) |
| Generador nativo / Native emitter | TRIPOL emite x86-64, saltos, llamadas, referencias relativas y ejecutables ELF64 y PE32+. Admite enteros con comprobaciones, decimales binary64, booleanos, cadenas, arreglos locales de enteros con límites, control de flujo y `try/catch/finally`. Las llamadas evalúan los argumentos de izquierda a derecha, incluidos los nombrados. [Backend](../compiler/runtime.tri) · [Pruebas diferenciales](../core/self_test.go) |
| Compilador de referencia / Reference compiler | Go mantiene el conjunto completo del lenguaje, la CLI, las bibliotecas estándar, los perfiles `compact`, `balanced`, `fast` y `debug`, las optimizaciones y WebAssembly. El backend de `self` emite un único perfil. [Código de tripc](../core/) |
| Pendiente / Pending | Listas y arreglos dinámicos, diccionarios, estructuras y métodos, opcionales `T?`, inferencia contextual general de parámetros, closures, callbacks, áreas temporales de memoria e importación de bibliotecas estándar. El AST tipado ya se separa del emisor. TIR universal y sus pases de optimización quedan para la fase siguiente. |

El driver nativo acepta hasta 1 MiB de fuente por proyecto, 256 archivos y 64 niveles de importación. El emisor permite hasta 512 KiB de código y datos en su segmento nativo. El frame usa hasta 480 slots simultáneos para mantener el ajuste de pila por debajo de una página en Windows. La tabla de funciones, el AST y el buffer de código crecen según su uso. El compilador rechaza el código fuera del subconjunto que reconoce.

The native driver accepts up to 1 MiB of project source, 256 files and 64 import levels. The emitter allows up to 512 KiB of code and data in its native segment. Frames use up to 480 simultaneous slots to keep the Windows stack adjustment below one page. The function table, AST and code buffer grow as needed. The compiler rejects source outside its supported subset.

## Bootstrap reproducible

```sh
python3 compiler/bootstrap.py ./tripc
python3 compiler/bootstrap.py ./tripc --require-self-hosting
```

| Etapa / Stage | Estado / Status |
| --- | --- |
| 0 | El compilador Go `tripc` se construye y compila `compiler/self.tri`. |
| 1 | El ejecutable escrito en TRIPOL genera programas nativos y coincide con la salida de referencia en las pruebas diferenciales. La compilación repetida de un mismo programa produce el mismo SHA-256. |
| 2 | La comprobación estricta intenta compilar el archivo real `compiler/self.tri` con Stage 1. Se detiene al llegar al tipo `list` en `compiler/runtime.tri`. |
| 3 | Depende de Stage 2. El script ya exige que Stage 2 genere Stage 3, compara la salida funcional de las tres generaciones y exige SHA-256 idénticos para Stage 2 y Stage 3. |

La prueba estricta termina con error mientras haya una etapa pendiente. Para sustituir a Go hacen falta el modelo de datos agregado y sus reglas de propiedad, el soporte de bibliotecas y el resto de la semántica que usa el propio compilador. Después se puede ejecutar el bootstrap completo y ampliar la comparación diferencial a toda la biblioteca estándar.

Strict mode exits with an error while a required stage fails. Replacing Go requires aggregate storage and ownership, library loading and the rest of the semantics used by the compiler source. Full bootstrap and differential standard library validation follow that work.

[Prueba de bootstrap](../compiler/bootstrap.py) · [Comparación de rendimiento](../compiler/benchmark.py)

## Rendimiento medido / Measured performance

Prueba local en Linux x86-64, AMD EPYC 9V74 con cuota de dos CPU, Go 1.23.12 y Python 3.12.14. Medianas de siete compilaciones alternadas por carga. El arnés incluye arranque y escritura del ejecutable en el tiempo medido. Ejecuta cada binario para validar la salida fuera de ese intervalo.

Local x86-64 Linux run on an AMD EPYC 9V74 with a two-CPU quota, Go 1.23.12 and Python 3.12.14. Medians from seven rotated builds per workload. Timings include startup and writing the executable. The harness verifies each program's output after timing.

| Fuente / Source | Compilador / Compiler | Tiempo / Time | Pico RSS KiB | Ejecutable / Image |
| --- | --- | ---: | ---: | ---: |
| 1.371 bytes, 24 funciones | `tripc` Go | 3,553 ms | — | 1.715 bytes |
| 1.371 bytes, 24 funciones | `self` anterior, `6427e24` | 1,835 ms | — | 3.287 bytes |
| 1.371 bytes, 24 funciones | `self` v0.31.0 | 1,019 ms | — | 3.022 bytes |
| 94.579 bytes, 1.500 funciones | `tripc` Go | 32,206 ms | 16.896 | 111.290 bytes |
| 94.579 bytes, 1.500 funciones | `self` v0.31.0 | 47,364 ms | 13.184 | 146.194 bytes |

Para la carga pequeña, `wait4` informó el mismo piso de 12.800 KiB para los tres procesos. La medición no permite distinguir sus picos reales. La carga grande excede el límite de fuente de `self` anterior. Estos tiempos caracterizan dos cargas escalares. Queda por medir el rendimiento de `self` al compilar bibliotecas y al ejecutar el bootstrap completo.

For the small workload, `wait4` reported the same 12,800 KiB floor for all three processes, so their true peaks could not be distinguished. The large workload exceeds the legacy stage’s source limit. These timings cover two scalar workloads. Library compilation and full bootstrap performance remain unmeasured.

```sh
python3 compiler/benchmark.py ./tripc ./self --samples 7
```

Para incluir `6427e24`, compila `compiler/direct.tri` con el `tripc` de ese commit y añade `--legacy /ruta/al/self-anterior`. [Datos de la ejecución](../benchmarks/self-v0.31-linux.json)
