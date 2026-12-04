# Transporte nativo / Native transport

La v0.31.0 en desarrollo ofrece `tripol-net-run` para ejecutar programas del compilador propio que usan `tripol.http` o `tripol.https`. El proceso nativo comparte el protocolo privado de solicitudes y respuestas con los ejecutables actuales y utiliza libcurl. El programa y las transferencias se ejecutan sin el lanzador anterior. Usa el artefacto `native-transport-Linux` o `native-transport-Windows` de Compiler CI con el artefacto `self-bootstrap` del mismo host.

TRIPOL v0.31.0 development includes `tripol-net-run` for programs that use `tripol.http` or `tripol.https`. The native process implements the existing private request/reply protocol with libcurl. The generated application and transfers run without the reference launcher. Use the Compiler CI `native-transport-Linux` or `native-transport-Windows` artifact alongside the corresponding `self-bootstrap` archive.

```sh
./tripc build client.tri --profile fast -o client
./tripol-net-run ./client
```

En Windows, usa `tripc.exe build client.tri -o client.exe` y ejecuta `tripol-net-run.exe client.exe`. Conserva las DLL junto al lanzador. El artefacto de Linux de CI integra libcurl 8.23.0 e identifica las dependencias dinámicas en `DEPENDENCIES.txt`. Una compilación local requiere C++17, pkg-config, libcurl 7.87 o posterior, zlib, OpenSSL, PCRE2, Argon2, c-ares y las cabeceras de nlohmann JSON. Compila libcurl con HTTP/2 y WSS para usar ambas capacidades.

On Windows, run `tripc.exe build client.tri -o client.exe` and then `tripol-net-run.exe client.exe`. Keep the staged DLLs next to the launcher. The CI Linux artifact embeds libcurl 8.23.0 and lists dynamic dependencies in `DEPENDENCIES.txt`. A local source build requires C++17, pkg-config, libcurl 7.87 or later, zlib, OpenSSL, PCRE2, Argon2, c-ares, and nlohmann JSON headers. Enable HTTP/2 and WSS in libcurl to use both features.

```sh
bash native/transport/build.sh ./tripol-net-run
python compiler/test_native_transport.py ./tripc ./tripol-net-run
```

## Capacidades / Capabilities

HTTP/1.1 y HTTP/2 por ALPN, DNS y conexión IPv4/IPv6, reutilización de conexiones, autenticación, cabeceras, compresión negociada, cookies temporales y persistentes por cliente, JSON, multipart y descargas en streaming. Las descargas se publican solo al completarse y conservan el destino si ya existe. El progreso multipart cuenta bytes de los archivos. Los reintentos automáticos se limitan a operaciones de lectura sin cuerpo y los tiempos de espera incluyen los reintentos. Las redirecciones automáticas se limitan a GET y HEAD dentro del mismo origen.

HTTP/1.1 and HTTP/2 over ALPN, DNS and IPv4/IPv6 connections, connection reuse, authorization, headers, negotiated compression, per-client session and persistent cookies, JSON, multipart and streamed downloads. Downloads publish only after completion and preserve an existing destination. Multipart progress counts file bytes. Automatic retries apply to bodyless read operations, and deadlines include retry time. Automatic redirects apply to GET and HEAD within the same origin.

El lanzador permite hasta 32 clientes, 16 operaciones HTTP pendientes, 16 conexiones HTTP, 8 por host, 32 archivos por multipart y 48 KiB de salida de texto por respuesta. Si un cliente sobrepasa 512 cookies o 1 MiB de metadatos de cookies, devuelve `cookie_store_full` y vacía su almacén de sesión. Un trabajador multiplexa peticiones y conserva los resultados hasta recogerlos. Recoger o abandonar una tarea libera su ranura. Cancelar una descarga elimina su temporal. Agrupa operaciones desechables en `scratch` para recuperar la arena de la aplicación.

The launcher supports up to 32 clients, 16 outstanding HTTP operations, 16 HTTP connections, 8 per host, 32 files per multipart request and 48 KiB of inline text per response. A client that exceeds 512 cookies or 1 MiB of cookie metadata returns `cookie_store_full` and clears its session store. One worker multiplexes transfers and keeps completion data until collected. Collecting or abandoning a task releases its slot. Canceling a download removes its temporary file. Use `scratch` for disposable operations in TRIPOL's arena.

## Cookies persistentes / Persistent cookies

```tripol
import tripol.http
session = http.client()
session.base_url("https://example.com")
session.cookie_file("session.json")
response = session.get("/")
show response.status
session.close()
```

El archivo v1 es compatible con el lanzador de referencia. El almacén se fija al esquema, host y puerto de `base_url`. Conserva cookies con vencimiento explícito y descarta las temporales al cerrar. Se bloquea el archivo con un bloqueo de sistema operativo. Los cambios se publican de forma atómica y se rechazan archivos con formato inválido o de otro origen. Guarda el archivo en un directorio privado. En Linux se exige que otros usuarios no tengan acceso al archivo ni permiso de escritura en el directorio contenedor.

The v1 file format interoperates with the reference launcher. The store is pinned to the scheme, host and port of `base_url`. Cookies with explicit expiration are persisted and session cookies are discarded on close. An OS lock excludes concurrent writers. Snapshots are published atomically. Malformed or wrong-origin files are rejected. Keep the snapshot in a private directory. On Linux, the file must exclude other users and its directory must exclude writes from other users.

## Seguridad y compatibilidad / Security and compatibility

TLS exige certificados válidos y nombre de host. El transporte usa libcurl y su backend TLS. En Windows solicita las raíces de Windows. Configura `TRIPOL_CA_BUNDLE` con una CA de confianza cuando tu entorno lo requiera. La prueba local verifica el rechazo de un certificado no confiable y de un nombre incorrecto. Los procesos se comunican con pipes privados.

TLS requires a valid certificate and matching hostname. The transport uses libcurl and its TLS backend. On Windows it requests the Windows trust roots. Configure `TRIPOL_CA_BUNDLE` with a trusted CA when your environment requires it. The local test checks rejection of an untrusted certificate and a wrong hostname. The processes communicate through private inherited pipes.

## Discord y sockets / Discord and sockets

El Gateway nativo usa WSS con certificados comprobados, una cola de 32 eventos, zlib-stream y una sesión con número de secuencia. Los heartbeats se producen en el trabajador del Gateway. Al saturarse la cola se conserva la última secuencia admitida para permitir Resume. REST usa el trabajador HTTP común. El controlador admite interacciones, webhooks y archivos multipart desde las APIs que usan el puente. Una respuesta 429 explícita puede reintentar una petición JSON hasta dos veces. Los archivos se abren como archivos regulares y se transmiten sin reabrir el archivo automáticamente ante un 429.

The native Gateway uses certificate-validated WSS, a 32-event queue, zlib-stream and a session sequence. Its worker sends heartbeats independently of the program. A full queue leaves the last admitted sequence available for Resume. REST uses the shared HTTP worker. The bridge supports interaction responses, webhooks and multipart uploads. An explicit 429 can retry a JSON request up to twice. Regular files are streamed, and an upload that gets a 429 is left to the caller to retry.

El lanzador también ejecuta cooldowns persistentes, verifica permisos y jerarquía antes de moderar y restaura los permisos de canal que guardó en el proceso. El archivo de cooldown versión 1 se comparte con el lanzador de referencia y usa un bloqueo exclusivo. El desbloqueo comprueba el valor leído antes de escribir. Discord aplica la lectura y la escritura en dos peticiones, por lo que los cambios externos simultáneos no forman parte de una transacción.

The launcher also runs persistent cooldowns, checks permissions and role hierarchy for moderation and restores channel overwrites saved by the process. The version 1 cooldown file is shared with the reference launcher and uses an exclusive lock. Unlock checks the current value before writing. Discord handles the read and the write in separate requests, so concurrent external changes are outside a transaction.

El compilador propio encadena continuaciones automáticas con `await http.get(...)`, `await https.get(...)` o `await request.send()` entre la confirmación y la edición dentro de un callback de Discord. Usa `defer_http` y `queue_http` para controlar explícitamente la continuación. En Linux, el lanzador requiere un ejecutable regular que pueda leer. Inspecciona el archivo y ejecuta el mismo descriptor. Si detecta el motor Go incorporado, pide recompilar. El compilador de referencia puede generar un ejecutable compatible mediante `build --external-transport`.

The self-hosted compiler chains automatic continuations for `await http.get(...)`, `await https.get(...)` or `await request.send()` between acknowledgement and edit in a Discord callback. Use `defer_http` and `queue_http` to control the continuation explicitly. On Linux the launcher requires a readable regular executable. It inspects the file and launches it from the same descriptor. It rejects Go-bundled programs and asks for a rebuild. The reference compiler can emit a compatible executable with `build --external-transport`. [Estado de Discord / Discord status](discord-status.md) · [Sockets TCP y UDP](network.md)

El protocolo mantiene el plazo inicial y mueve el estado escalar acotado al nuevo recibo. Solo un recibo entregado que aún espera una edición puede continuar. / The protocol keeps the initial deadline and moves bounded scalar state to the new receipt. Only a delivered receipt still awaiting its edit can advance. [Prueba de repetición y plazo / Replay and deadline test](../internal/discordtransport/http_continuation_test.go)

```sh
./tripc build bot.tri -o bot
./tripol-net-run ./bot
```

[Pruebas / Tests](../compiler/test_native_transport.py) · [Licencias / Licenses](../THIRD_PARTY_NOTICES.md) · [FFI](ffi.md)
