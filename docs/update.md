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

Para descargar, usa `tripol-net-run /ruta/tripc update --feed https://servidor/paquete/ --key public.pem`. El lanzador verifica TLS y el actualizador autentica el manifiesto antes de solicitar los archivos. La prueba usa un servidor TLS local y claves desechables. El flujo de la versión pública v0.30.0 sigue disponible. La fuente oficial requiere el despliegue y la clave de producción autorizados.

To download, use `tripol-net-run /path/to/tripc update --feed https://host/package/ --key public.pem`. The launcher verifies TLS and the updater authenticates the manifest before downloading files. The fixture uses a local TLS server and disposable keys. The public v0.30.0 update process remains available. The official feed requires authorized deployment and a production key. [Prueba / Test](../compiler/test_update.py)

## Activación administrada y firma / Managed activation and signing

Inicia la CLI empaquetada con `tripol-net-run --tripc`. Si ejecutas `update` desde ese lanzador y usas el destino predeterminado, la CLI verifica primero la firma y los archivos, publica el directorio versionado, prueba el arranque y cambia `updates/current` en una sola operación. El lanzador conserva la selección anterior. Si falta el ejecutable seleccionado, intenta la versión anterior o la incluida con el lanzador. `tripol-net-run --tripc update --rollback` restaura explícitamente la selección anterior. Las ejecuciones directas de `tripc update` y las instalaciones con `--to` conservan la instalación por versiones.

Start the bundled CLI with `tripol-net-run --tripc`. Updates launched this way with the default destination authenticate the signature and files, publish the versioned directory, probe startup and atomically change `updates/current`. The launcher retains the previous selection. If the selected executable is missing, it tries the previous version or the bundled one. `tripol-net-run --tripc update --rollback` explicitly restores the previous selection. Direct `tripc update` calls and installations with `--to` retain the versioned install behavior.

Para configurar una fuente HTTPS, establece `TRIPOL_UPDATE_FEED` o usa `--feed`. Empaqueta la clave pública Ed25519 de confianza mediante `native/package_native.py --public-key CLAVE_PUBLICA`. Firma el manifiesto del directorio con `python native/sign_update.py PAQUETE CLAVE_PRIVADA`. El firmador comprueba los archivos y conserva la clave privada fuera del repositorio. Publica el directorio de la versión por HTTPS después de autorizar el despliegue y la clave de producción. Las pruebas usan una clave desechable y un servidor local.

Set `TRIPOL_UPDATE_FEED` or pass `--feed` to configure an HTTPS source. Bundle a trusted Ed25519 public key with `native/package_native.py --public-key PUBLIC_KEY`. Sign the directory manifest with `python native/sign_update.py PACKAGE PRIVATE_KEY`. The signer verifies the assets and requires the private key outside the repository. Serve the version directory over HTTPS after the deployment and production key are authorized. Tests use a disposable key and a local server.

## Canal firmado de producción / Production signed channel

**Estado / Status** · Candidato verificado con claves desechables y TLS local. La activación del canal oficial requiere la clave y el despliegue autorizados. / Candidate procedure verified with disposable keys and local TLS. The official channel requires the authorized key and deployment.

El propietario conserva la clave privada Ed25519 en un equipo de firma o almacén bajo su control. La compilación y CI solo necesitan la clave pública. El propietario verifica primero los hashes de los artefactos de CI y ensambla cada paquete con `native/package_native.py --public-key TRIPOL_UPDATE_PUBLIC.pem`. En el equipo de firma revisa el manifiesto exacto, firma cada plataforma y conserva el registro de sus hashes. / The owner keeps the Ed25519 private key on a signing machine or in a store under their control. Builds and CI only need the public key. The owner first checks the CI artifact hashes and assembles each platform with `native/package_native.py --public-key TRIPOL_UPDATE_PUBLIC.pem`. On the signing machine, review the exact manifest, sign each platform and retain the resulting hashes.

```sh
python native/sign_update.py /verified/linux-x64 /private/tripol-ed25519.pem --require-trust-anchor
python native/sign_update.py /verified/windows-x64 /private/tripol-ed25519.pem --require-trust-anchor
```

El firmador verifica SHA-256, rechaza entradas duplicadas y exige que la clave coincida con `tripol-update.pub` dentro del paquete. El servidor debe exponer `manifest.json`, `manifest.sig` y cada archivo firmado en una URL HTTPS por plataforma. Publica la nueva versión primero en un prefijo inmutable y cambia la ruta del canal de forma atómica cuando todos los archivos estén disponibles. Los usuarios pueden fijar `TRIPOL_UPDATE_FEED` a esa ruta. / The signer verifies SHA-256, rejects duplicate entries and requires the key to match the `tripol-update.pub` packaged with the release. Serve `manifest.json`, `manifest.sig` and every signed file from a platform-specific HTTPS URL. Upload the new version to an immutable path first, then switch the channel atomically after all files are available. Users can point `TRIPOL_UPDATE_FEED` at that URL.

El propietario debe comprobar el canal en una instalación limpia de cada plataforma, primero con `update --check --version X.Y.Z` y después con una versión firmada posterior a la instalada. Verifica `--version`, la activación desde `tripol-net-run --tripc` y `update --rollback`. Conserva operativa la URL de la versión anterior durante la transición. / The owner verifies the channel on a clean installation of each platform with `update --check --version X.Y.Z`, then with a signed version newer than the installation. Check `--version`, activation through `tripol-net-run --tripc`, and `update --rollback`. Retain the previous version URL during the transition.
