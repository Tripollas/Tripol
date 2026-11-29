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
./tripc ir demo/main.tri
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

El lector crece en bloques de hasta 64 KiB y devuelve a la arena el espacio que sobra. El lexer divide el texto en ventanas de 512 bytes con una sola pasada para medirlo. Los presupuestos son 4 MiB por archivo, 8 MiB por proyecto, 1.024 módulos y una imagen de hasta 4 MiB. Se mantienen los límites de profundidad de importación, 16.384 slots por frame y 256 MiB reservados para la arena. La prueba CI de escala compila 24.000 funciones en un proyecto de 4.497.975 bytes con un archivo superior al antiguo límite de 1 MiB y ejecuta la imagen de depuración.

The reader grows in blocks of up to 64 KiB and returns unused bytes to the arena. The lexer splits text into 512-byte windows after a single length scan. Budgets are 4 MiB per file, 8 MiB per project, 1,024 modules and up to 4 MiB per image. Import depth, 16,384 slots per frame and a 256 MiB arena reservation remain bounded. The CI scale test builds 24,000 functions in a 4,497,975-byte project containing a source file beyond the old 1 MiB limit and runs the resulting debug image. [Prueba / Test](../compiler/test_scale.py)

## WebAssembly experimental / Experimental WebAssembly

```sh
./tripc build demo/main.tri --target wasm --profile compact -o demo.wasm
./tripc ir demo/main.tri
```

El emisor escrito en TRIPOL genera binarios WASM directamente. El perfil `compact` admite funciones, recursión, control de flujo, arreglos comprobados, estructuras y escalares. El módulo exporta `_start` y `memory` e importa `tripol.print`. El adaptador JavaScript ofrece `runTripolWasm` para Node y el navegador. El arnés valida el módulo, compara la salida con la imagen nativa y verifica 11 errores de ejecución. Si falta una operación, como `input`, el compilador informa la ubicación de origen. El Playground sigue usando el motor Web R3 de Go. [Emisor WASM](../compiler/wasm.tri) · [Adaptador JavaScript](../compiler/wasm-host.js) · [Prueba diferencial](../compiler/test_wasm.cjs)

The TRIPOL emitter writes WASM binaries directly. The `compact` profile supports functions, recursion, control flow, checked arrays, records and scalar types. A module exports `_start` and `memory` and imports `tripol.print`. The JavaScript adapter provides `runTripolWasm` for Node and browsers. The harness validates the module, compares output with the native image and checks 11 runtime traps. Unsupported operations such as `input` produce a source diagnostic. The Playground still uses the Go-based Web Engine R3. [WASM emitter](../compiler/wasm.tri) · [JavaScript adapter](../compiler/wasm-host.js) · [Differential test](../compiler/test_wasm.cjs)

## Sustitución del compilador Go / Replacing the Go compiler

| Área / Area | Evidencia y alcance / Evidence and scope |
| --- | --- |
| Biblioteca estándar / Standard library | 63 de 64 bibliotecas pasan la sonda de importación con `self`. Se ejecutan por separado 60 firmas seleccionadas en Linux y 68 en Windows. `game`, `events` y `ui` enlazan el runtime existente. Las ventanas, diálogos y el controlador de juegos conservan su alcance de plataforma. |
| HTTP y HTTPS | `http.get_raw` trabaja por TCP directo. El arnés prueba encabezados, tareas y TLS con el lanzador explícito `tripc-go net-run`. En Linux, rechaza un certificado no confiable y acepta el certificado que se confía explícitamente para esa prueba. La paridad de HTTP administrado sin Go sigue pendiente. |
| Discord | El cliente nativo intercambia siete tramas verificadas sobre tuberías privadas con un servidor local simulado. La importación de `tripol.discord` todavía queda bloqueada por las reglas de vida útil de callbacks en `scratch`. Las pruebas de red real requieren una aplicación y un servidor autorizados. |
| CLI y editor | `tripc ir` lista módulos, aristas de importación, firmas y nodos enlazados del AST. `pkg`, `update`, `lsp` y la distribución de producción siguen en Go. |
| ABI y optimización / ABI and optimization | Los binarios llaman al sistema operativo mediante el ABI de la plataforma. FFI de usuario, DLL/SO arbitrarias y enlace externo siguen pendientes. El emisor consume el AST con tipos. `optimizer.tri` reúne las reglas aritméticas verificadas. CFG, SSA y TIR universal siguen pendientes. |

63 of 64 libraries pass the native import probe. Selected API coverage is tracked separately. Desktop Windows tests create a window, present a GDI frame, close a message box and submit a text form. Managed HTTP still uses the explicitly selected Go launcher. The Discord local bridge test checks framing without Discord credentials. The library import still requires sound callback lifetime analysis inside temporary regions. `tripc ir` prints the compiler's bound AST. Package management, update, LSP and production packaging still use Go. General async tasks and public FFI remain open. [Sondas / Probes](../compiler/native_api_test.py) · [Discord](../compiler/test_discord_adapter.py) · [AST](../compiler/inspect_ir.tri)

La auditoría del catálogo compiló 763 de 1.076 ejemplos en Linux. Reprodujo exactamente 702 salidas y verificó cuatro mediante propiedades de reloj, tiempo transcurrido y memoria. Otros 51 ejemplos quedaron compilados y seis no pudieron compararse porque la referencia falló al ejecutarlos en Linux. Entre los 313 rechazos quedan 305 importaciones de Discord, cuatro errores de análisis de cadenas interpoladas, tres sobrecargas HTTP con objetos y una inferencia de callback HTTP. Una sonda adicional de aleatoriedad comprueba el rango de los valores generados. El informe conserva el diagnóstico de cada rechazo y el número de sobrecargas de cada entrada.

The Linux catalog audit builds 763 of 1,076 examples. It matches 702 reference outputs exactly and checks four clock, elapsed-time and memory outputs by properties. Another 51 are build-only and six cannot be compared because the Linux reference run failed. The 313 rejects comprise 305 Discord imports, four interpolated string parsing errors, three HTTP object overloads and one HTTP callback inference error. A separate random test checks that draws remain in range. The report records each diagnostic and the declared overload count for each entry.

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

Medianas de 15 compilaciones alternadas en Linux x86-64, AMD EPYC 9V74 con cuota de dos CPU. Incluyen arranque y escritura. Se comprueba la salida de cada ejecutable fuera de la medición. En bootstrap, el Stage 2 base y el actual compilan sus propias fuentes. Las demás cargas usan entradas idénticas. El RSS incluye el mínimo impuesto por el proceso de medición para cargas pequeñas.

Medians of 15 rotated builds on Linux x86-64, AMD EPYC 9V74 with a two-CPU quota. Timing includes startup and writing the image. Each executable is checked outside the timed interval. The baseline and current stage each build their own compiler tree for the bootstrap workload. Other workloads use identical inputs. RSS for small workloads can reach the measurement process's floor.

| Carga / Workload | Go `fast` | Stage 2 `aa3c32b` | Stage 2 Fase 4 | CLI nativa `compact` |
| --- | ---: | ---: | ---: | ---: |
| 24 funciones / functions | 7,622 ms | 1,155 ms | 1,168 ms | 1,103 ms |
| 250 funciones / functions | 9,256 ms | 5,357 ms | 5,366 ms | 4,996 ms |
| 1.500 funciones / functions | 34,686 ms | 28,437 ms | 28,425 ms | 27,251 ms |
| Fuentes del compilador / Compiler source | 49,432 ms | 56,058 ms | 64,271 ms | 64,053 ms |

En 1.500 funciones, el Stage 2 actual usó 13.312 KiB de RSS mediano y produjo 146.194 bytes. Go usó 16.640 KiB y produjo 111.290 bytes. El Stage 2 actual tardó más en recompilar su propio árbol y generó 302.662 bytes, frente a 264.689 en `aa3c32b`. Las ejecuciones de los programas emitidos se midieron por separado, con `fast` y verificación diferencial de la salida.

For 1,500 functions, current Stage 2 used 13,312 KiB median peak RSS and emitted 146,194 bytes. Go used 16,640 KiB and emitted 111,290 bytes. Current Stage 2 took longer to rebuild its own compiler tree and emitted 302,662 bytes, up from 264,689 at `aa3c32b`. Runtime was measured separately, with `fast` and differential output checks.

| Ejecución / Runtime | Go `fast` | CLI `aa3c32b` | CLI Fase 4 |
| --- | ---: | ---: | ---: |
| 2 millones de iteraciones / 2 million iterations | 11,242 ms | 11,375 ms | 11,418 ms |
| Arreglo de un millón de enteros / Million-element integer array | 6,752 ms | 7,992 ms | 7,943 ms |

El arreglo registró 7.808 KiB de RSS pico mediano en los tres ejecutables. El pico del bucle quedó por debajo de la resolución de medición. The array measured 7,808 KiB median peak RSS for all three images. The loop fell below the measurement resolution.

```sh
python3 compiler/benchmark.py ./tripc-go ./stage1 --stage2 ./stage2 \
  --reference /path/to/aa3c32b-stage2 --reference-source /path/to/aa3c32b/compiler/self.tri \
  --native-cli ./dist/tripc --samples 15
python3 compiler/benchmark_runtime.py ./tripc-go ./dist/tripc \
  --base /path/to/aa3c32b-tripc --samples 15 --rss-tool /usr/bin/time
```

[Compilación Fase 4 / Phase 4 compilation](../benchmarks/self-v0.31-phase4-linux.json) · [Ejecución Fase 4 / Phase 4 runtime](../benchmarks/self-v0.31-phase4-runtime-linux.json) · [Datos históricos Fase 3 / Phase 3 history](../benchmarks/self-v0.31-phase3-linux.json)
