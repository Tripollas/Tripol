# TRIPOL update — first stage

Interactive commands can print a notice on stderr when a newer numbered release is available. Checks are cached for 24 hours (including failed offline attempts), with a 700 ms HTTP deadline on a cache miss. Redirected output, CI, benchmarks, machine-oriented commands and --version are unaffected. Set TRIPOL_NO_UPDATE=1 to disable automatic checks. Explicit commands still work.

- `tripol update --check`: refresh the official GitHub release list and report status.
- `tripol update`: download the platform-specific official distribution into a private cache directory, validate its exact published size and GitHub SHA-256 digest, then print installation instructions.
- No installation, execution or source-code changes occur automatically. Windows setup remains unsigned. Numbered public pre-releases are eligible because TRIPOL is a public preview; drafts and unrecognized version tags are excluded.

No tokens are required. Release checks contact api.github.com and explicit downloads contact GitHub release assets. No source files are sent. The cache holds public release metadata. SHA-256 detects changes to the downloaded asset relative to GitHub's release metadata; it does not replace code signing.

New in QUANTUM X: interactive transfer progress, `tripol update --download-only` (verified download without installation instructions), and `tripol update --history` (local verified download receipts, not installed-version history). Default `tripol update` still prints manual installation instructions. Automated installation, backup and rollback are not yet implemented. Receipts contain public asset name/digest and local path; they remain on the user's machine.

## update transaction (0.27.1)

`tripol update --install` downloads the official compiler (raw Windows asset or Linux archive), verifies SHA-256, asks for confirmation and replaces only the managed per-user compiler. Interactive default update offers installation when a supported asset is available; `--download-only` never installs. Windows copies the current compiler to a temporary worker and waits for the parent to exit before replacement. The worker reports the result in its printed local log. Linux extracts only the known regular `tripol` member; other paths, special files and oversized archives are rejected. The candidate and installed binary are probed using --version. An exclusive lock prevents simultaneous replacement. The previous executable and its digest are retained in a .tripol-rollback-* directory next to the installation; `tripol update --rollback` confirms before restoring the newest intact backup. If a verification step fails the original is restored when possible; if restoration is blocked, the error identifies the preserved original. Close other TRIPOL processes. Portable/system/symlink installs remain manual. No admin rights or PATH changes are requested. Unsigned Windows binaries remain experimental; digests are from official release metadata, not independent code signing. The 0.27.0 updater requires manual installation of 0.27.1, and the worker is used for subsequent releases.

## Repository transfer / Transferencia del repositorio

Some published binaries still request metadata from the old GitHub repository URL. That URL returns an HTTP 301 after the transfer. Clients that reject redirects can fail to discover updates. Use the pinned installer for the published release from the official site if the update check fails. The reference compiler on main queries the official repository directly and retains its redirect and SHA-256 verification rules.

Algunos binarios publicados consultan la URL anterior del repositorio. Tras la transferencia, esa URL devuelve HTTP 301. Los clientes que rechazan redirecciones pueden fallar al buscar actualizaciones. Si falla la comprobación, usa el instalador fijado de la versión publicada en el sitio oficial. El compilador de referencia de main consulta directamente el repositorio oficial y mantiene las reglas de redirecciones y SHA-256.

[Official installers / Instaladores oficiales](https://tripollang.github.io/Tripol/#download)

## Actualizador nativo de desarrollo / Native development updater

`tripc update --check --bundle DIR --key public.pem` verifica los bytes exactos del manifiesto JSON mediante Ed25519. `tripc update --bundle DIR --key public.pem --to DESTINO` comprueba el tamaño y SHA-256 de cada archivo y publica el directorio de la versión mediante un único cambio de nombre, sin reemplazar versiones existentes. Para solicitar una versión concreta usa `--version X.Y.Z`. Una instalación fallida conserva la anterior. El ejecutable en uso, las configuraciones y los paquetes del proyecto quedan en su ubicación. Usa la ruta del nuevo `tripc` para activar la versión verificada.

`tripc update --check --bundle DIR --key public.pem` authenticates the exact JSON manifest bytes with Ed25519. `tripc update --bundle DIR --key public.pem --to DESTINATION` verifies each file's size and SHA-256 and publishes the version directory with one rename, without replacing existing versions. Request a specific version using `--version X.Y.Z`. A failed installation leaves the previous version available. The running executable, settings and project packages keep their locations. Use the new `tripc` path to activate the verified version.

El manifiesto v1 declara `version`, `platform`, `arch` y un mapa `files` de rutas a tamaños y SHA-256. `manifest.sig` contiene la firma Ed25519 de 64 bytes en hexadecimal. Selecciona una clave pública obtenida de una fuente de confianza. En ausencia de `--key`, se lee `tripol-update.pub` al lado del ejecutable. La verificación usa OpenSSL. Linux proporciona `libcrypto.so.3` mediante el sistema. La distribución de Windows incluye la DLL correspondiente a OpenSSL 3 o 4.

Version-one manifests declare `version`, `platform`, `arch` and a `files` map from paths to sizes and SHA-256 digests. `manifest.sig` holds the 64-byte Ed25519 signature in hexadecimal. Use a public key obtained from a trusted source. With no `--key`, the updater reads `tripol-update.pub` beside the executable. Verification uses OpenSSL. Linux provides `libcrypto.so.3` through the OS. The Windows distribution includes the DLL for OpenSSL 3 or 4.

Para descargar, usa `tripol-net-run /ruta/tripc update --feed https://servidor/paquete/ --key public.pem`. El lanzador verifica TLS y el actualizador autentica el manifiesto antes de solicitar los archivos. La prueba usa un servidor TLS local y claves desechables. El flujo de la versión pública v0.30.0 sigue disponible. La publicación de una fuente oficial firmada y la activación automática de la versión instalada siguen pendientes.

To download, use `tripol-net-run /path/to/tripc update --feed https://host/package/ --key public.pem`. The launcher verifies TLS and the updater authenticates the manifest before downloading files. The fixture uses a local TLS server and disposable keys. The public v0.30.0 update process remains available. An official signed feed and automatic activation of the installed version remain pending. [Prueba / Test](../compiler/test_update.py)
