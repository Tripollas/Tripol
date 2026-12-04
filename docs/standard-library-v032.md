# TRIPOL v0.32 · Biblioteca estándar en desarrollo / Development standard library

Las candidatas de v0.32 se prueban con el compilador nativo de desarrollo. La versión pública 0.31.0 conserva su documentación y su Playground. / The v0.32 candidates use the development native compiler. Public v0.31.0 retains its documentation and Playground.

## Preparar un proyecto / Prepare a project

El paquete nativo de desarrollo incluye las API candidatas. Úsalas con el lanzador. En VS Code activa `tripol.developmentMode` y usa `tripol.nativeLauncherPath` si el lanzador está fuera de PATH. / The native development package includes the candidate APIs. Use the launcher to select them. Enable `tripol.developmentMode` in VS Code and configure the launcher path if necessary.

```sh
tripol-net-run --tripc-dev build examples/web_r3_server.tri -o server
tripol-net-run ./server
```

### Compilar desde el repositorio / Build from source

```sh
python compiler/development_stdlib.py /absolute/path/to/tripol-stdlib-dev
tripc build examples/web_r3_server.tri --stdlib /absolute/path/to/tripol-stdlib-dev -o server
tripol-net-run ./server
```

El script genera un directorio nuevo. Usa <code>--modules</code> si solo necesitas algunas candidatas. En Windows el compilador, lanzador y programa usan la extensión <code>.exe</code>. En VS Code establece <code>tripol.nativeCompilerPath</code> y <code>tripol.developmentStdlib</code> con rutas absolutas. / The script creates a fresh directory. Use <code>--modules</code> to select candidates. On Windows use the <code>.exe</code> extension for the compiler, launcher and program. In VS Code point the two settings at the native compiler and the staged libraries.

| Módulo / Module | Entradas únicas / Unique entries | Variantes / Variants | Referencia / Reference |
| --- | ---: | ---: | --- |
| FILES R2 | 80 | 80 | [FILES](files-r2.md) |
| PROCESS R2 | 47 | 49 | [PROCESS](process-r2.md) |
| SYSTEM R2 | 27 | 27 | [SYSTEM](system-r2.md) |
| CRYPTO R2 | 32 | 35 | [CRYPTO](crypto-r2.md) |
| REGEX R2 | 23 | 23 | [REGEX](regex-r2.md) |
| JSON R2 | 57 | 72 | [JSON](json-r2.md) |
| NETWORK R2 | 50 | 50 | [NETWORK](network-r2.md) |
| WEB R3 | 99 | 106 | [WEB](web-r3.md) |

El inventario cuenta funciones y métodos públicos presentes, incluidas las operaciones publicadas que cada revisión conserva. Los límites y pendientes de cada candidata aparecen en sus guías. Se comprueban los cuatro perfiles nativos. / The inventory counts public functions and methods, including the existing APIs preserved by each revision. Each reference records its current limits and outstanding work. All four native profiles are exercised.


## Pruebas / Tests

`Compiler CI` ejecuta los cuatro perfiles (`compact`, `balanced`, `fast`, `debug`) en Windows y Linux. Las comprobaciones de TLS, HTTP y WebSocket usan conexiones de loopback. / Compiler CI runs the four profiles on Windows and Linux. TLS, HTTP, and WebSocket tests connect over loopback.

- [PROCESS](../compiler/test_process_r2.py), [SYSTEM](../compiler/test_system_r2.py) y [FILES](../compiler/test_files_r2.py)
- [CRYPTO](../compiler/test_crypto_r2.py), [REGEX](../compiler/test_regex_r2.py) y [JSON](../compiler/test_json_r2.py)
- [NETWORK](../compiler/test_network_r2.py), [WEB / HTTP-TLS](../compiler/test_web_r3.py) y [WEB / WebSocket](../compiler/test_websocket_r3.py)
- [Paquete nativo / Native package](../compiler/test_native_distribution.py) · [GitHub Actions](https://github.com/tripollang/Tripol/actions)
