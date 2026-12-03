# Distribución nativa v0.31 en desarrollo / Native v0.31 development distribution

Descarga `native-development-Linux` o `native-development-Windows` desde Compiler CI y extrae el archivo interno en una carpeta propia. Ejecuta `tripc --version`, `tripc check fuente.tri` y `tripc build fuente.tri` mediante la ruta explícita al ejecutable. Conserva `stdlib` al lado de `tripc`. Para HTTP, HTTPS y usos compatibles de Discord y sockets, ejecuta tu programa bajo el lanzador `tripol-net-run` de la misma distribución. [Compiler CI](https://github.com/tripollang/Tripol/actions/workflows/ci.yml)

Download `native-development-Linux` or `native-development-Windows` from Compiler CI and unpack the inner archive into your own directory. Run `tripc --version`, `tripc check source.tri` and `tripc build source.tri` with the executable's explicit path. Keep `stdlib` beside `tripc`. Run applications that use HTTP, HTTPS or supported Discord and socket APIs under the bundled `tripol-net-run`. [Compiler CI](https://github.com/tripollang/Tripol/actions/workflows/ci.yml)

En Linux x86-64, la CLI de desarrollo usa glibc 2.34 o posterior. El lanzador requiere las bibliotecas indicadas en `DEPENDENCIES.txt` y un almacén de certificados TLS. En Windows x86-64, conserva las DLL distribuidas junto al lanzador y el compilador. Los programas ordinarios conservan sus dependencias nativas según las funciones que utilizan. La instalación y la comprobación del manifiesto se pueden realizar mediante el actualizador nativo con una clave de confianza.

On x86-64 Linux, the development CLI requires glibc 2.34 or later. The launcher needs the libraries listed in `DEPENDENCIES.txt` and a TLS certificate store. On x86-64 Windows, keep the packaged DLLs beside the launcher and compiler. Ordinary compiled programs link only the native dependencies required by their operations. The native updater installs and verifies a signed manifest with a trusted public key. [Actualizador / Updater](update.md)

## Bootstrap sin Go / Bootstrap without Go

Con una CLI nativa confiable y el árbol de fuentes de la revisión, recompila el compilador propio dos veces. Usa `--target windows` y nombres de salida con `.exe` en Windows. La primera orden usa la CLI de la distribución. Las dos siguientes ejecutan los compiladores recién emitidos. Ambos resultados deben tener el mismo SHA-256.

With a trusted native CLI and the source tree for the revision, rebuild the self-hosted compiler twice. Use `--target windows` and add `.exe` to the output names on Windows. The first command uses the distribution CLI. The next two execute the newly produced compilers. Both results should have the same SHA-256.

```sh
/path/to/dev/tripc build compiler/tripc.tri --profile fast --stdlib stdlib -o /work/tripc
/work/tripc build compiler/self.tri --profile fast --stdlib stdlib -o /work/self
/work/tripc build compiler/self.tri --profile fast --stdlib stdlib -o /work/self-repeat
sha256sum /work/self /work/self-repeat
```

Para probar que una etapa reconstruye el compilador siguiente, envía cuatro líneas a la entrada estándar de `self` en este orden. Indica el destino, la ruta a `compiler/self.tri`, la ruta de salida y la ruta absoluta a `stdlib`. En Linux marca el resultado como ejecutable. Compara sus bytes con el primer `self`.

To test self-rebuild, send four lines to the standard input of `self`. Provide the target, path to `compiler/self.tri`, output path and absolute `stdlib` path, in that order. Mark the output executable on Linux and compare its bytes with the first `self` output.

El canal de desarrollo incluye un manifiesto SHA-256 de integridad. Los paquetes de CI y las pruebas de firma locales usan canales de confianza distintos. La distribución pública v0.30.0 conserva su instalador y las herramientas `tripol` documentadas. En v0.31, usa `tripc` para los proyectos nuevos y configura el VSIX de prueba para usar el servidor nativo.

The development channel includes a SHA-256 integrity manifest. CI packages and local signing fixtures have separate trust sources. Public v0.30.0 retains its installer and documented `tripol` tools. For v0.31 development, use `tripc` in new projects and enable its native server in the test VSIX. [CLI](genesis.md) · [LSP](lsp.md)
