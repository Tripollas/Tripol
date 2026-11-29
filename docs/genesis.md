# self en TRIPOL v0.31.0 / self in TRIPOL v0.31.0

`self` puede recompilar su propio código fuente en Windows y Linux x86-64. El compilador de referencia `tripc` en Go genera Stage 1. Stage 1 compila `compiler/self.tri` e importaciones reales para generar Stage 2, y Stage 2 recompila los mismos archivos para generar Stage 3. Verificamos los ejecutables nativos y exigimos SHA-256 idénticos para las dos últimas generaciones en cada plataforma.

`self` can recompile its source on Windows and Linux x86-64. The Go reference compiler `tripc` builds Stage 1. Stage 1 compiles the real `compiler/self.tri` with its imports to produce Stage 2, and Stage 2 recompiles those files to produce Stage 3. The bootstrap runs the native executables and requires byte-identical Stage 2 and Stage 3 on each platform.

## Uso / Usage

Desde la raíz del repositorio en Linux x86-64. Para Windows usa `tripc.exe`, `self.exe` y `--target windows`.

Run from the repository root on Linux x86-64. On Windows use `tripc.exe`, `self.exe` and `--target windows`.

```sh
go build -o tripc ./cmd/tripc
./tripc build compiler/self.tri --profile fast --target linux -o self
./tripc self ./self examples/projects/genesis_functions.tri --check
./tripc self ./self examples/projects/genesis_functions.tri -o demo --target linux
./demo
```

Para usar bibliotecas en un proyecto fuera del árbol de TRIPOL, añade `--stdlib /ruta/a/Tripol/stdlib` al comando `tripc self`. En ejecución directa, el driver nativo recibe `check`, `linux` o `windows` en la primera línea de stdin, la ruta del fuente en la segunda, la ruta del archivo nuevo si compila y, opcionalmente, el directorio de las bibliotecas. Cuando se omite el directorio, busca `../stdlib` relativo al directorio del archivo principal. La variante heredada de `compiler/file.tri` conserva el protocolo hexadecimal.

For projects outside the TRIPOL tree, add `--stdlib /path/to/Tripol/stdlib` to `tripc self`. When run directly, the native driver reads `check`, `linux` or `windows`, the input path, a new destination for builds and an optional standard library directory, each on a separate stdin line. Without a library directory it looks for `../stdlib` relative to the source directory. The legacy `compiler/file.tri` driver retains its hex protocol.

## Bootstrap estricto / Strict bootstrap

```sh
python3 compiler/bootstrap.py ./tripc --require-self-hosting --report bootstrap.json --library-report libraries.json
```

| Etapa / Stage | Evidencia / Evidence |
| --- | --- |
| 0 | `tripc` en Go compila Stage 1. Sirve como referencia diferencial y su ejecutable se registra en el informe. |
| 1 | Compila programas, supera las pruebas e inicia Stage 2 con el árbol real de fuentes. |
| 2 | Compila los mismos programas y vuelve a compilar el árbol de fuentes. |
| 3 | Repite las pruebas y produce el mismo SHA-256 que Stage 2 en la plataforma correspondiente. |

El script ejecuta los compiladores nativos con `PATH` vacío. Prueba importaciones locales y estándar, estructuras y alias, listas, opcionales, closures, orden de evaluación, entrada y salida de archivos y excepciones. Incluye 64 expresiones generadas con una semilla reproducible, 16 fuentes inválidas y un programa nativo con 1.000 variables locales que reutiliza más de 400 MB acumulados de asignaciones con `scratch`. El caso de 1.000 slots se verifica directamente, ya que excede el límite del compilador Go. GitHub Actions guarda los hashes y la auditoría de bibliotecas para ambos sistemas.

The script runs native compilers with an empty `PATH`. It tests local and standard imports, record aliasing, lists, optionals, closures, evaluation order, file I/O and exceptions. It includes 64 expressions generated from a reproducible seed, 16 invalid sources, and a native test with 1,000 local variables and more than 400 MB of cumulative allocation reused through `scratch`. The wide frame is checked directly because it exceeds the Go compiler’s slot limit. GitHub Actions stores the hashes and library audit results for both hosts.

[Script de bootstrap](../compiler/bootstrap.py) · [Compiler CI](https://github.com/Tripollas/Tripol/actions/workflows/ci.yml?query=branch%3Acompiler-v0.31)

## Implementación y alcance / Implementation and scope

| Componente / Component | Implementación / Implementation |
| --- | --- |
| Frontend y tipos | TRIPOL. Lexer, AST de programa, símbolos dinámicos y resolución de tipos. Incluye listas anidadas, arreglos de enteros, estructuras, campos, métodos, diccionarios de forma estática, opcionales y closures con capturas escalares o por referencia. La inferencia es monomórfica y usa llamadas o un tipo esperado de callback. Algunas sobrecargas y referencias recursivas requieren anotaciones explícitas. |
| Memoria | Los arreglos dinámicos comprueban sus límites. Los alias de listas comparten un identificador estable cuando crece el almacenamiento. `scratch` recupera memoria al salir normalmente o al propagar una excepción. El análisis restringe referencias externas a agregados y llamadas indirectas dentro de un bloque temporal. El resto de los datos de la arena vive hasta la salida del proceso. |
| Backend | TRIPOL genera instrucciones, resuelve relocaciones relativas y escribe ELF64 y PE32+. Linux separa código ejecutable y estado de arena. Windows construye la tabla de importaciones en función de las rutinas usadas, comprueba las páginas al ampliar la pila y respeta Microsoft x64 al llamar al sistema. Las funciones generadas conservan una convención interna. Quedan pendientes el ABI público para enlazar código externo y la reubicación dinámica de la base PE. |
| Runtime | Las rutinas nativas compartidas se mantienen en `native/liberty.S`. La representación generada contiene instrucciones y relocaciones para el linker de `self`. La ejecución de las etapas usa esas rutinas. La regeneración de plantillas es una tarea de mantenimiento externa al bootstrap. |
| Biblioteca estándar | Se cargan archivos `.tri` reales bajo `tripol.*` y sus dependencias, con nombres calificados y comprobación de rutas. La auditoría compila todas las declaraciones del módulo importado, ejecuta la sonda y guarda el primer diagnóstico cuando un módulo falla. La sonda de importación cubre la capacidad de compilar el módulo. Las pruebas diferenciales ejercitan APIs seleccionadas. |

La fuente sigue limitada a 1 MiB por proyecto para acotar las asignaciones del frontend. Las imágenes admiten casi 1 MiB de código y datos, con espacio reservado para las cabeceras. Los frames admiten 16.384 slots de ocho bytes con comprobaciones al cruzar páginas. El límite de reserva de la arena sigue siendo 256 MiB.

Project source remains bounded at 1 MiB to constrain frontend allocations. Images support nearly 1 MiB of code and data with room for headers. Frames allow 16,384 eight-byte slots and probe each crossed page. The arena reservation remains 256 MiB.

## Sustitución del compilador Go / Replacing the Go compiler

Stage 2 y Stage 3 acreditan self-hosting del compilador nativo para el lenguaje que necesita su propio código. La paridad para sustituir al compilador publicado requiere ampliar la sintaxis y verificar las APIs de las 64 bibliotecas. Quedan en Go la CLI y el empaquetado, perfiles y optimizaciones avanzadas, el backend WebAssembly, el lanzador HTTP y Discord, el editor/LSP y otras herramientas. Las capacidades de red, audio, gráficos de escritorio, concurrencia y otros módulos que requieren más intrínsecos tienen diagnósticos trazables en los informes. Conservamos el compilador Go como referencia y Stage 0. TIR universal y el optimizador pertenecen a fases posteriores.

Stage 2 and Stage 3 establish self-hosting of the native compiler for the language required to compile itself. Replacing the published compiler calls for broader syntax and full API verification across the 64 libraries. Go still provides the CLI, packaging, development profiles and advanced optimizations, WebAssembly, the HTTP and Discord launcher, the editor/LSP and other tools. The reports identify network, audio, desktop graphics, concurrency and other modules that still require native intrinsics. Go remains the reference compiler and Stage 0. Universal TIR and its optimizer belong to later phases.

[Frontend](../compiler/frontend.tri) · [Tipos](../compiler/semantic.tri) · [Linker](../compiler/link.tri) · [Auditoría](../compiler/library_audit.py)

## Rendimiento medido / Measured performance

Medianas locales de 11 compilaciones alternadas en Linux x86-64, AMD EPYC 9V74 con cuota de dos CPU, Go 1.23.12 y Python 3.12.14. Los tiempos incluyen arranque, compilación y escritura. El arnés ejecuta cada binario para verificar su salida fuera del intervalo medido. La Fase 1 se repitió desde `4b87f32` con las mismas cargas.

Local x86-64 Linux medians from 11 rotated builds on an AMD EPYC 9V74 with a two-CPU quota, Go 1.23.12 and Python 3.12.14. Timings include startup, compilation and writing the image. The harness verifies output after timing. Phase 1 was repeated from `4b87f32` on the same workloads.

| Carga / Workload | Go `tripc` | Fase 1 | Stage 1 | Stage 2 |
| --- | ---: | ---: | ---: | ---: |
| 24 funciones | 3,566 ms | 1,018 ms | 1,028 ms | 1,045 ms |
| 250 funciones | 7,403 ms | 5,300 ms | 4,428 ms | 5,052 ms |
| 1.500 funciones | 35,622 ms | 29,498 ms | 25,180 ms | 29,165 ms |
| Fuentes del compilador | 36,851 ms | — | 37,444 ms | 41,574 ms |

En la carga de 1.500 funciones, `wait4` registró un pico RSS mediano de 13.312 KiB en Stage 2 y 17.292 KiB en Go. Al compilar las propias fuentes, registró 14.864 y 18.136 KiB, respectivamente. Las cargas pequeñas alcanzaron el piso común de medición. Las imágenes de Stage 2 fueron mayores que las de Go. Las mediciones de rendimiento y RSS corresponden al host Linux indicado.

For 1,500 functions, `wait4` reported median peak RSS of 13,312 KiB for Stage 2 and 17,292 KiB for Go. For compiler sources it reported 14,864 and 18,136 KiB respectively. Small workloads hit the common measurement floor. Stage 2 generated larger images than Go. The reported performance and RSS measurements are from the Linux host above.

Una segunda medición instrumentó carga y análisis sintáctico, comprobación de tipos y generación/enlazado para las 1.500 funciones. La fase de carga y análisis sintáctico pasó de 19,859 a 14,518 ms en la mediana de nueve muestras con Stage 1. Se redujeron accesos repetidos a bytes y tokens y búsquedas en la tabla de símbolos.

A separate instrumented run measured loading/parsing, semantic checks and code generation/linking for 1,500 functions. Median loading/parsing dropped from 19.859 to 14.518 ms over nine Stage 1 samples. The changes reduced repeated byte and token access and symbol-table probes.

```sh
python3 compiler/benchmark.py ./tripc ./stage1 --reference /ruta/a/self-fase1 --stage2 ./stage2 --samples 11
./tripc build compiler/profile.tri --profile fast --target linux -o self-profile
printf 'linux\n%s\n%s\n' /ruta/a/programa.tri /ruta/a/ejecutable-nuevo | ./self-profile
```

[Datos de la ejecución](../benchmarks/self-v0.31-phase2-linux.json) · [Arnés](../compiler/benchmark.py)
