# Distribución nativa 0.32 / 0.32 native distribution

El paquete 0.32 incluye las ocho bibliotecas ampliadas por defecto. / The 0.32 package includes all eight expanded libraries by default.

Use `tripc build app.tri` and `tripol-net-run ./app` for programs requiring the native launcher.

Usa `tripol-net-run --tripc` para iniciar la CLI administrada desde el directorio del paquete. `tripol-net-run --tripc update` instala y activa una versión firmada desde la fuente configurada. Ejecuta `tripol-net-run --tripc update --rollback` para restaurar la selección anterior. [Actualizador](update.md)

Use `tripol-net-run --tripc` to run the managed CLI from the package directory. `tripol-net-run --tripc update` installs and activates a signed version from the configured feed. Run `tripol-net-run --tripc update --rollback` to restore the previous selection. [Updater](update.md)

Descarga `native-development-Linux` o `native-development-Windows` desde Compiler CI y extrae el archivo interno en una carpeta propia. Ejecuta `tripc --version`, `tripc check fuente.tri` y `tripc build fuente.tri` mediante la ruta explícita al ejecutable. Conserva `stdlib` al lado de `tripc`. Para HTTP, HTTPS y usos compatibles de Discord y sockets, ejecuta tu programa bajo el lanzador `tripol-net-run` de la misma distribución. [Compiler CI](https://github.com/tripollang/Tripol/actions/workflows/ci.yml)

Download `native-development-Linux` or `native-development-Windows` from Compiler CI and unpack the inner archive into your own directory. Run `tripc --version`, `tripc check source.tri` and `tripc build source.tri` with the executable's explicit path. Keep `stdlib` beside `tripc`. Run applications that use HTTP, HTTPS or supported Discord and socket APIs under the bundled `tripol-net-run`. [Compiler CI](https://github.com/tripollang/Tripol/actions/workflows/ci.yml)

En Linux x86-64, la CLI de desarrollo usa glibc 2.34 o posterior. El lanzador del candidato se compila en Ubuntu 24.04 y requiere las bibliotecas indicadas en `DEPENDENCIES.txt` y un almacén de certificados TLS. En Windows x86-64, conserva las DLL distribuidas junto al lanzador y el compilador. La CLI utiliza el manifiesto de página de códigos UTF-8 disponible a partir de Windows 10 1903 para rutas Unicode en argumentos. Los programas ordinarios conservan sus dependencias nativas según las funciones que utilizan. La instalación y la comprobación del manifiesto se pueden realizar mediante el actualizador nativo con una clave de confianza.

On x86-64 Linux, the development CLI requires glibc 2.34 or later. The candidate launcher is built on Ubuntu 24.04 and needs the libraries listed in `DEPENDENCIES.txt` and a TLS certificate store. On x86-64 Windows, keep the packaged DLLs beside the launcher and compiler. The CLI uses the UTF-8 code page manifest supported starting with Windows 10 1903 for Unicode paths passed as arguments. Ordinary compiled programs link only the native dependencies required by their operations. The native updater installs and verifies a signed manifest with a trusted public key. [Actualizador / Updater](update.md)

## Instalación del candidato / Candidate installation

### Windows x86-64

Descarga `release-candidate-setup-Windows` desde Compiler CI. Comprueba la huella del EXE contra `setup-reports/SHA256SUMS.txt` mediante `Get-FileHash`. Abre el instalador y elige instalación, reparación o desinstalación. La instalación se realiza por usuario. La descarga de CI es un candidato y el EXE carece de firma Authenticode. / Download `release-candidate-setup-Windows` from Compiler CI. Compare the EXE digest against `setup-reports/SHA256SUMS.txt` with `Get-FileHash`. Open Setup and choose install, repair or uninstall. Setup runs per user. The CI candidate EXE does not carry an Authenticode signature.

```powershell
Get-FileHash ./TRIPOL-v0.32.1-Setup-x64.exe -Algorithm SHA256
Start-Process ./TRIPOL-v0.32.1-Setup-x64.exe -Wait
tripc --version
```

Extrae el ZIP de `native-development-Windows` para usarlo de forma portátil. Conserva el lanzador, las DLL y `stdlib` en el directorio extraído. / For portable use, extract the ZIP in `native-development-Windows`. Keep the launcher, DLLs and `stdlib` together.

### Linux x86-64

Descarga el archivo `native-development-Linux`. Usa el SHA-256 de su informe `distribution-Linux.json`. Ejecuta desde la raíz de la descarga. / Download the `native-development-Linux` artifact. Use the SHA-256 stated in `distribution-Linux.json`. Run these commands from the extracted artifact directory.

```sh
sh installer/install.sh tripol-v0.32-rc-linux-x64.tar.gz SHA256_FROM_REPORT
"$HOME/.local/bin/tripc" --version
```

Puedes indicar un prefijo alternativo como tercer argumento. Usa el prefijo de usuario que ya esté en tu PATH o agrega su directorio `bin` en el perfil de tu terminal. El script utiliza `sh`, GNU coreutils, GNU tar y diffutils. / You can provide a different prefix as the third argument. Use a user prefix already on PATH or add its `bin` directory in your shell profile. The script uses `sh`, GNU coreutils, GNU tar and diffutils. [Compiler CI](https://github.com/tripollang/Tripol/actions/workflows/ci.yml)

## Bootstrap sin Go / Bootstrap without Go

Con una CLI nativa confiable y las fuentes de la revisión, emite el primer compilador. Luego ejecuta cada etapa con cuatro líneas por entrada estándar. Indica el destino, la ruta absoluta a `compiler/self.tri`, la salida y la ruta absoluta a `stdlib`. Compara los bytes de las dos últimas etapas.

With a trusted native CLI and matching sources, emit the first compiler. Then pass four lines on stdin to each stage. Provide the target, absolute path to `compiler/self.tri`, output path and absolute path to `stdlib`. Compare the output of the last two stages.

```sh
/path/to/dev/tripc build compiler/self.tri --profile fast --stdlib stdlib -o /tmp/self1
printf 'linux\n%s/compiler/self.tri\n/tmp/self2\n%s/stdlib\n' "$PWD" "$PWD" | /tmp/self1
chmod +x /tmp/self2
printf 'linux\n%s/compiler/self.tri\n/tmp/self3\n%s/stdlib\n' "$PWD" "$PWD" | /tmp/self2
cmp /tmp/self2 /tmp/self3
sha256sum /tmp/self2 /tmp/self3
```

En Windows usa el destino `windows`, añade `.exe` a los nombres de salida y compara ambos SHA-256 con `Get-FileHash`. / On Windows, use the `windows` target, add `.exe` to the output names and compare the SHA-256 hashes with `Get-FileHash`.

El canal de desarrollo incluye un manifiesto SHA-256 de integridad. Los paquetes de CI y las pruebas de firma locales usan canales de confianza distintos. La distribución pública v0.30.0 conserva su instalador y las herramientas `tripol` documentadas. En v0.31, usa `tripc` para los proyectos nuevos y configura el VSIX de prueba para usar el servidor nativo.

The development channel includes a SHA-256 integrity manifest. CI packages and local signing fixtures have separate trust sources. Public v0.30.0 retains its installer and documented `tripol` tools. For v0.31 development, use `tripc` in new projects and enable its native server in the test VSIX. [CLI](genesis.md) · [LSP](lsp.md)
