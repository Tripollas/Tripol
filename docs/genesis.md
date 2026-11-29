# self en TRIPOL v0.31.0 / self in TRIPOL v0.31.0

`self` puede recompilar su propio código fuente en Windows y Linux x86-64. El compilador de referencia `tripc` en Go genera Stage 1. Stage 1 compila `compiler/self.tri` e importaciones reales para generar Stage 2, y Stage 2 recompila los mismos archivos para generar Stage 3. Verificamos los ejecutables nativos y exigimos SHA-256 idénticos para las dos últimas generaciones en cada plataforma.

`self` can recompile its source on Windows and Linux x86-64. The Go reference compiler `tripc` builds Stage 1. Stage 1 compiles the real `compiler/self.tri` with its imports to produce Stage 2, and Stage 2 recompiles those files to produce Stage 3. The bootstrap runs the native executables and requires byte-identical Stage 2 and Stage 3 on each platform.

## Uso / Usage

El artefacto `self-bootstrap-Linux` o `self-bootstrap-Windows` de Compiler CI incluye el ejecutable `tripc` o `tripc.exe` y el directorio `stdlib/`. Extrae ambos juntos. Para otro directorio de bibliotecas, pasa `--stdlib DIR` o define `TRIPOL_STDLIB`. La CLI busca también `stdlib/` junto a la ruta del ejecutable o en el directorio actual.

The `self-bootstrap-Linux` or `self-bootstrap-Windows` Compiler CI artifact includes the `tripc` or `tripc.exe` executable and the `stdlib/` directory. Extract them together. To select another library directory, pass `--stdlib DIR` or set `TRIPOL_STDLIB`. The CLI also checks for `stdlib/` alongside the executable path or in the working directory.

```sh
./tripc new demo
./tripc check demo/main.tri
./tripc test demo/main.tri
./tripc run demo/main.tri
./tripc build demo/main.tri --target linux --profile fast -o demo-app
./tripc fmt demo/main.tri
./tripc compile-report demo/main.tri --json
./tripc bench demo/main.tri --runs 5
./tripc libs
./tripc docs math
```

`new` ofrece la plantilla básica. `build` crea una salida nueva de forma exclusiva. `fmt` acepta un archivo o `--stdin` y escribe en stdout. `bench` mide el tiempo de pared de cada ejecución e incluye el arranque del proceso. `compile-report` informa carga y análisis, validación, generación y enlazado, y tamaño de imagen. Su esquema JSON tiene menos campos que el de Go. `test` ejecuta un archivo o los `*.test.tri` inmediatos de un directorio en orden, con un directorio temporal por caso, stdin cerrado y stdout/stderr acotados. Aplica 10 segundos por ejecutable y 2 minutos para la suite. Ejecuta código de confianza. En Windows las rutas usan la página de códigos del sistema.

`new` provides the basic template. `build` creates its output exclusively. `fmt` accepts a file or `--stdin` and writes to stdout. `bench` measures wall time per run, including process startup. `compile-report` reports loading and parsing, validation, emission and linking, and image size. Its JSON schema has fewer fields than the Go implementation. `test` runs one file or immediate `*.test.tri` entries in order, with a per-test temporary directory, closed stdin, and bounded stdout/stderr. It allows 10 seconds per executable and two minutes for the suite. It runs trusted code. Windows paths use the system code page.

| Perfil / Profile | Emisión nativa / Native emission |
| --- | --- |
| `debug` | Conserva todas las rutinas comprobadas / Retains all checked routines |
| `compact` | Emite los cuerpos alcanzables desde el programa, incluidas referencias de callbacks / Emits bodies reachable from the program, including callback references |
| `balanced` | Añade plegado seguro de suma, resta y multiplicación literales / Adds safe folding of literal additions, subtractions and multiplications |
| `fast` | Añade instrucciones inmediatas con comprobación de desbordamiento / Adds immediate instructions with overflow checks |

Desde la raíz del repositorio en Linux x86-64 puedes generar y usar también el driver histórico por stdin. En Windows añade `.exe` a los ejecutables y elige `--target windows`.

From the repository root on Linux x86-64 you can also build and use the historical stdin driver. On Windows append `.exe` to the executables and select `--target windows`.

```sh
go build -o tripc-go ./cmd/tripc
./tripc-go build compiler/self.tri --profile fast --target linux -o self
./tripc-go self ./self examples/projects/genesis_functions.tri --check
./tripc-go self ./self examples/projects/genesis_functions.tri -o demo --target linux
./demo
```

Para usar bibliotecas en un proyecto fuera del árbol de TRIPOL, añade `--stdlib /ruta/a/Tripol/stdlib` al comando `tripc-go self`. En ejecución directa, el driver nativo recibe `check`, `linux` o `windows` en la primera línea de stdin, la ruta del fuente en la segunda, la ruta del archivo nuevo si compila y, opcionalmente, el directorio de las bibliotecas. Cuando se omite el directorio, busca `../stdlib` relativo al directorio del archivo principal. La variante heredada de `compiler/file.tri` conserva el protocolo hexadecimal.

For projects outside the TRIPOL tree, add `--stdlib /path/to/Tripol/stdlib` to `tripc-go self`. When run directly, the native driver reads `check`, `linux` or `windows`, the input path, a new destination for builds and an optional standard library directory, each on a separate stdin line. Without a library directory it looks for `../stdlib` relative to the source directory. The legacy `compiler/file.tri` driver retains its hex protocol.

## Bootstrap estricto / Strict bootstrap

El arnés de Linux usa OpenSSL para generar el certificado efímero de la prueba TLS. The Linux harness uses OpenSSL to create the temporary TLS test certificate.

```sh
python3 compiler/bootstrap.py ./tripc-go --require-self-hosting --report bootstrap.json --library-report libraries.json --native-cli dist/tripc
```

| Etapa / Stage | Evidencia / Evidence |
| --- | --- |
| 0 | `tripc` en Go compila Stage 1. Sirve como referencia diferencial y su ejecutable se registra en el informe. |
| 1 | Compila programas, supera las pruebas e inicia Stage 2 con el árbol real de fuentes. |
| 2 | Compila los mismos programas y vuelve a compilar el árbol de fuentes. |
| 3 | Repite las pruebas y produce el mismo SHA-256 que Stage 2 en la plataforma correspondiente. |

El script ejecuta los compiladores nativos con `PATH` vacío. Prueba importaciones locales y estándar, estructuras y alias, listas, opcionales, closures, orden de evaluación, entrada y salida de archivos y excepciones. Incluye 64 expresiones generadas con una semilla reproducible, 16 fuentes inválidas y un programa nativo con 1.000 variables locales que reutiliza más de 400 MB acumulados de asignaciones con `scratch`. El caso de 1.000 slots se verifica directamente, ya que excede el límite del compilador Go. GitHub Actions guarda los hashes y la auditoría de bibliotecas para ambos sistemas.

The script runs native compilers with an empty `PATH`. It tests local and standard imports, record aliasing, lists, optionals, closures, evaluation order, file I/O and exceptions. It includes 64 expressions generated from a reproducible seed, 16 invalid sources, and a native test with 1,000 local variables and more than 400 MB of cumulative allocation reused through `scratch`. The wide frame is checked directly because it exceeds the Go compiler’s slot limit. GitHub Actions stores the hashes and library audit results for both hosts.

[Script de bootstrap](../compiler/bootstrap.py) · [Compiler CI](https://github.com/Tripollas/Tripol/actions/workflows/ci.yml?query=branch%3Amain)

## Implementación y alcance / Implementation and scope

| Componente / Component | Implementación / Implementation |
| --- | --- |
| Frontend y tipos | TRIPOL. Lexer, AST de programa, símbolos dinámicos y resolución de tipos. Incluye listas anidadas, arreglos de enteros, estructuras, campos, métodos, diccionarios de forma estática, opcionales y closures con capturas escalares o por referencia. La inferencia es monomórfica y usa llamadas o un tipo esperado de callback. Algunas sobrecargas y referencias recursivas requieren anotaciones explícitas. |
| Memoria | Los arreglos dinámicos comprueban sus límites. Los alias de listas comparten un identificador estable cuando crece el almacenamiento. `scratch` recupera memoria al salir normalmente o al propagar una excepción. El análisis restringe referencias externas a agregados y llamadas indirectas dentro de un bloque temporal. El resto de los datos de la arena vive hasta la salida del proceso. |
| Backend | TRIPOL genera instrucciones, resuelve relocaciones relativas y escribe ELF64 y PE32+. Linux separa código ejecutable y estado de arena. Windows construye grupos de importaciones por DLL, comprueba las páginas al ampliar la pila y respeta Microsoft x64 en las llamadas al sistema. La sección `.reloc` permite ASLR y la prueba ocupa la base preferida para comprobar que el cargador aplica el ajuste. Las funciones TRIPOL usan una convención interna. El ABI público y el enlazado general de código externo siguen pendientes. |
| Runtime | Las rutinas nativas compartidas se mantienen en `native/liberty.S`. La representación generada contiene instrucciones y relocaciones para el linker de `self`. La ejecución de las etapas usa esas rutinas. La regeneración de plantillas es una tarea de mantenimiento externa al bootstrap. |
| Biblioteca estándar | Se cargan archivos `.tri` reales bajo `tripol.*` y sus dependencias, con nombres calificados y comprobación de rutas. La auditoría compila todas las declaraciones del módulo importado, ejecuta la sonda y guarda el primer diagnóstico cuando un módulo falla. La sonda de importación cubre la capacidad de compilar el módulo. Las pruebas diferenciales ejercitan APIs seleccionadas. |

La fuente sigue limitada a 1 MiB por proyecto para acotar las asignaciones del frontend. Las imágenes admiten casi 1 MiB de código y datos, con espacio reservado para las cabeceras. Los frames admiten 16.384 slots de ocho bytes con comprobaciones al cruzar páginas. El límite de reserva de la arena sigue siendo 256 MiB.

Project source remains bounded at 1 MiB to constrain frontend allocations. Images support nearly 1 MiB of code and data with room for headers. Frames allow 16,384 eight-byte slots and probe each crossed page. The arena reservation remains 256 MiB.

## Sustitución del compilador Go / Replacing the Go compiler

| Área / Area | Evidencia y alcance / Evidence and scope |
| --- | --- |
| Biblioteca estándar | 60 de 64 bibliotecas superan la sonda de importación y ejecución. El informe de bootstrap enumera por separado las 46 firmas seleccionadas que se ejecutan en Linux y 47 en Windows, incluida la reducción con un trabajador. Las demás firmas requieren cobertura individual. |
| HTTP y HTTPS | `http.get_raw` se ejecuta directamente. El arnés comprueba solicitudes HTTP, encabezados y tareas contra un servidor local con el lanzador explícito `tripc-go net-run PROGRAMA`. Linux comprueba TLS con un certificado temporal aceptado solo por el proceso al que se le proporciona explícitamente. El GET HTTPS de dos argumentos conserva el comportamiento de WinHTTP en Windows. La API de URL conserva la política TLS del transporte administrado. |
| Discord, gráficos y herramientas | Quedan pendientes las sondas de `discord`, `events`, `game` y `ui`. El compilador de referencia mantiene el transporte, el backend WebAssembly, tareas generales, el empaquetado final, VS Code y LSP. También mantiene `pkg`, `update` e `ir`. |
| TIR | El frontend entrega el AST tipado al emisor. `optimizer.tri` concentra las decisiones verificadas sobre aritmética entera. El IR universal, CFG, SSA y demás análisis siguen pendientes. |

60 of 64 standard libraries pass the compile-and-run import probe. The bootstrap report lists API signatures exercised separately. Raw HTTP runs directly, while managed HTTP uses the explicitly requested Go launcher. The Go reference retains Discord, browser compilation, general tasks and the tools listed in the table. Phase 3 maintains the original stdin protocol for bootstrap compatibility.

La auditoría del catálogo compila un ejemplo por función o método público y ejecuta los ejemplos aptos para comparar con Go. En Linux, 735 de 1.076 ejemplos compilaron, 696 reprodujeron la salida de Go y 35 quedaron solo compilados por requerir ejecución nativa especializada. Los cuatro resultados distintos corresponden a lecturas de reloj, un cronómetro y el contador de bytes de la arena. El informe de CI conserva el diagnóstico de los 341 ejemplos que no compilaron. El número de sobrecargas declaradas se registra por entrada y cada ejemplo prueba las variantes que invoca.

The catalog audit builds one example per public function or method and runs eligible examples against Go. On Linux, 735 of 1,076 examples compiled, 696 reproduced Go's output, and 35 were compile-only because they require specialized native execution. The four output differences come from clock readings, a profiler measurement and arena byte accounting. The CI report records diagnostics for the 341 examples that failed to compile and lists the declared overload count for each entry.

```sh
node compiler/audit_examples.cjs ./dist/tripc ./tripc-go /path/to/gh-pages \
  "$(git -C /path/to/gh-pages rev-parse HEAD)" native-api-examples.json
```

[Auditoría de ejemplos](../compiler/audit_examples.cjs)

[Frontend](../compiler/frontend.tri) · [Tipos](../compiler/semantic.tri) · [Optimizador](../compiler/optimizer.tri) · [Linker](../compiler/link.tri) · [Auditoría](../compiler/library_audit.py) · [Pruebas de API](../compiler/native_api_test.py)

## Integración futura del TIR / Future TIR integration

El límite inicial está entre el AST tipado y la selección de instrucciones. `self_check` resuelve símbolos, tipos y sobrecargas. El emisor consume ese resultado y `optimizer.tri` concentra las decisiones aritméticas que ya ejecutan los perfiles. La emisión directa sigue siendo la ruta de verificación durante la incorporación gradual del TIR.

The initial boundary lies between the typed AST and instruction selection. `self_check` resolves symbols, types and overloads. The emitter consumes that result and `optimizer.tri` holds the arithmetic rules already used by the build profiles. Direct emission provides the reference path during gradual TIR integration.

| Etapa / Stage | Contrato / Contract |
| --- | --- |
| Bajada del AST | Cada función conserva tipos, ubicaciones de origen y orden de evaluación. Las operaciones comprobadas mantienen su salida excepcional. Los saltos registran la limpieza de `scratch` y la propagación de excepciones. |
| Flujo y SSA | Los bloques tienen un terminador y sucesores explícitos. CFG y dominadores permiten comprobar usos, definiciones y valores por predecesor antes de promover temporales a registros SSA. |
| Memoria y llamadas | Las referencias a agregados, las capturas y las llamadas tienen efectos registrados. SROA, alias analysis y MemorySSA necesitan esos efectos para preservar objetos compartidos y vida útil. Una llamada desconocida conserva efectos conservadores. |
| Optimizaciones | Los análisis interprocedurales y de bucles consumen el CFG verificado. SCCP, GVN, LICM y vectorización preservan los efectos, las excepciones y la semántica numérica. Las transformaciones se validan con el verificador y pruebas diferenciales. |
| Backend | La selección de instrucciones y el enlazado reciben el TIR verificado. La ubicación de argumentos, la alineación de la pila y las relocaciones se resuelven por destino y por convención de llamada. |

This design keeps exceptional edges and memory effects explicit before constructing SSA. Dominance and predecessor coverage belong to the verifier. Integer traps, floating-point ordering and the lifetime of captured or temporary objects remain part of differential validation before any optimizing pass replaces the direct path.

## Rendimiento medido / Measured performance

Medianas de 15 compilaciones alternadas en Linux x86-64, AMD EPYC 9V74 con cuota de dos CPU. El arnés mide arranque, compilación y escritura. Verifica la salida del programa fuera de la medición. En la fila de bootstrap cada generación usa sus propias fuentes. Las demás filas usan exactamente el mismo programa con todos los compiladores.

Medians of 15 rotated builds on x86-64 Linux, AMD EPYC 9V74 with a two-CPU quota. The harness measures startup, compilation and writing the image. Output is verified outside the timed interval. The bootstrap row uses the source tree from each revision. The other rows use identical inputs across compilers.

| Carga / Workload | Go `fast` | Stage 2 `ad022a3` | Stage 2 Fase 3 | CLI nativa `compact` |
| --- | ---: | ---: | ---: | ---: |
| 24 funciones | 3,573 ms | 1,023 ms | 0,987 ms | 0,913 ms |
| 250 funciones | 8,269 ms | 5,166 ms | 4,868 ms | 4,707 ms |
| 1.500 funciones | 34,853 ms | 29,072 ms | 27,919 ms | 27,287 ms |
| Fuentes del compilador | 46,418 ms | 45,959 ms | 56,084 ms | 51,614 ms |

En 1.500 funciones, Stage 2 usó 13.312 KiB de RSS pico mediano. `ad022a3` usó 13.312 KiB y Go usó 16.724 KiB. La imagen nativa ocupó 146.194 bytes y la de Go 111.290. El nuevo árbol tarda más en compilar sus propias fuentes. La CLI `compact` produjo una imagen del compilador de 240.462 bytes y Stage 2 una de 264.689.

For 1,500 functions, Stage 2 used 13,312 KiB median peak RSS. The `ad022a3` build used 13,312 KiB and Go used 16,724 KiB. The native image measured 146,194 bytes and Go's measured 111,290. The new compiler takes longer to compile its own sources. The `compact` CLI produced a 240,462-byte compiler image and Stage 2 produced a 264,689-byte image.

```sh
python3 compiler/benchmark.py ./tripc-go ./stage1 --stage2 ./stage2 \
  --reference /path/to/ad022a3-stage2 --reference-source /path/to/ad022a3/compiler/self.tri \
  --native-cli ./dist/tripc --samples 15
```

[Datos de la Fase 3](../benchmarks/self-v0.31-phase3-linux.json) · [Datos históricos de la Fase 2](../benchmarks/self-v0.31-phase2-linux.json) · [Arnés](../compiler/benchmark.py)
