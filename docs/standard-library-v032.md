# TRIPOL v0.32 · Biblioteca estándar en desarrollo / Development standard library

Las candidatas de v0.32 se prueban con el compilador nativo de desarrollo. La versión pública 0.31.0 conserva su documentación y su Playground. / The v0.32 candidates use the development native compiler. Public v0.31.0 retains its documentation and Playground.

## Preparar un proyecto / Prepare a project

```sh
python compiler/development_stdlib.py /absolute/path/to/tripol-stdlib-dev
tripc build examples/web_r3_server.tri --stdlib /absolute/path/to/tripol-stdlib-dev -o server
tripol-net-run ./server
```

El script genera un directorio nuevo. Usa <code>--modules</code> si solo necesitas algunas candidatas. En Windows el compilador, lanzador y programa usan la extensión <code>.exe</code>. En VS Code establece <code>tripol.nativeCompilerPath</code> y <code>tripol.developmentStdlib</code> con rutas absolutas. / The script creates a fresh directory. Use <code>--modules</code> to select candidates. On Windows use the <code>.exe</code> extension for the compiler, launcher and program. In VS Code point the two settings at the native compiler and the staged libraries.

| Módulo / Module | Entradas únicas / Unique entries | Variantes / Variants | Referencia / Reference |
| --- | ---: | ---: | --- |
| FILES R2 | 80 | 80 | [FILES](files-r2.md) |
| PROCESS R2 | 40 | 42 | [PROCESS](process-r2.md) |
| SYSTEM R2 | 24 | 24 | [SYSTEM](system-r2.md) |
| CRYPTO R2 | 19 | 22 | [CRYPTO](crypto-r2.md) |
| REGEX R2 | 12 | 12 | [REGEX](regex-r2.md) |
| JSON R2 | 53 | 68 | [JSON](json-r2.md) |
| NETWORK R2 | 43 | 43 | [NETWORK](network-r2.md) |
| WEB R3 | 93 | 99 | [WEB](web-r3.md) |

El inventario cuenta funciones y métodos públicos presentes, incluidas las operaciones publicadas que cada revisión conserva. Los límites y pendientes de cada candidata aparecen en sus guías. Se comprueban los cuatro perfiles nativos. / The inventory counts public functions and methods, including the existing APIs preserved by each revision. Each reference records its current limits and outstanding work. All four native profiles are exercised.
