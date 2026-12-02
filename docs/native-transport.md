# Transporte HTTP nativo / Native HTTP transport

La v0.31.0 en desarrollo ofrece `tripol-net-run` para ejecutar programas del compilador propio que usan `tripol.http` o `tripol.https`. El proceso nativo comparte el protocolo privado de solicitudes y respuestas con los ejecutables actuales y utiliza libcurl. El programa y las transferencias se ejecutan sin el lanzador anterior. Usa el artefacto `native-transport-Linux` o `native-transport-Windows` de Compiler CI con el artefacto `self-bootstrap` del mismo host.

TRIPOL v0.31.0 development includes `tripol-net-run` for programs that use `tripol.http` or `tripol.https`. The native process implements the existing private request/reply protocol with libcurl. The generated application and transfers run without the reference launcher. Use the Compiler CI `native-transport-Linux` or `native-transport-Windows` artifact alongside the corresponding `self-bootstrap` archive.

```sh
./tripc build client.tri --profile fast -o client
./tripol-net-run ./client
```

En Windows, usa `tripc.exe build client.tri -o client.exe` y ejecuta `tripol-net-run.exe client.exe`. Conserva las DLL del artefacto en el directorio del lanzador. Linux necesita libcurl 7.87 o posterior, glibc, libstdc++ y las dependencias de libcurl de la distribución. Para HTTP/2, libcurl debe anunciar esa capacidad. El árbol del código fuente requiere además un compilador C++17, pkg-config y las cabeceras de nlohmann JSON.

On Windows, run `tripc.exe build client.tri -o client.exe` and then `tripol-net-run.exe client.exe`. Keep the staged DLLs next to the launcher. Linux needs libcurl 7.87 or later, glibc, libstdc++ and the distribution's libcurl dependencies. HTTP/2 requires a libcurl build with HTTP/2 enabled. Source builds also require a C++17 toolchain, pkg-config and nlohmann JSON headers.

```sh
bash native/transport/build.sh ./tripol-net-run
python compiler/test_native_transport.py ./tripc ./tripol-net-run
```

## Capacidades / Capabilities

HTTP/1.1 y HTTP/2 por ALPN, DNS y conexión IPv4/IPv6, reutilización de conexiones, autenticación, cabeceras, compresión negociada, cookies temporales por cliente, JSON, multipart y descargas en streaming. Las descargas se publican solo al completarse y conservan el destino si ya existe. El progreso multipart cuenta bytes de los archivos. Los reintentos automáticos se limitan a operaciones de lectura sin cuerpo y los tiempos de espera incluyen los reintentos. Las redirecciones automáticas se limitan a GET y HEAD dentro del mismo origen.

HTTP/1.1 and HTTP/2 over ALPN, DNS and IPv4/IPv6 connections, connection reuse, authorization, headers, negotiated compression, per-client session cookies, JSON, multipart and streamed downloads. Downloads publish only after completion and preserve an existing destination. Multipart progress counts file bytes. Automatic retries apply to bodyless read operations, and deadlines include retry time. Automatic redirects apply to GET and HEAD within the same origin.

El lanzador permite hasta 32 clientes, 16 operaciones pendientes, 16 conexiones de transporte, 8 por host, 32 archivos por multipart y 48 KiB de salida de texto por respuesta. Si un cliente sobrepasa 512 cookies o 1 MiB de metadatos de cookies, devuelve `cookie_store_full` y vacía su almacén de sesión. Un trabajador multiplexa las operaciones de libcurl y conserva los resultados hasta que se recojan. Recoger o abandonar una tarea libera su ranura. Cancelar una descarga elimina su temporal. La arena de TRIPOL permite agrupar operaciones desechables en `scratch`; los resultados conservados por el programa tienen su propia vida útil. La API de sockets UDP y las cookies persistentes siguen pendientes en el lanzador nativo.

The launcher supports up to 32 clients, 16 outstanding operations, 16 transport connections, 8 per host, 32 files per multipart request and 48 KiB of inline text per response. A client that exceeds 512 cookies or 1 MiB of cookie metadata returns `cookie_store_full` and clears its session store. One worker multiplexes transfers and keeps completion data until collected. Collecting or abandoning a task releases its slot. Canceling a download removes its temporary file. Use `scratch` for disposable operations in TRIPOL's arena. Results retained by the program keep their lifetime. The public UDP sockets API and persistent cookies remain pending in the native launcher.

## Seguridad y compatibilidad / Security and compatibility

TLS exige certificados válidos y nombre de host. El transporte usa libcurl y su backend TLS. En Windows solicita las raíces de Windows. Configura `TRIPOL_CA_BUNDLE` con una CA de confianza cuando tu entorno lo requiera. La prueba local verifica el rechazo de un certificado no confiable y de un nombre incorrecto. Los procesos se comunican con pipes no publicados. El lanzador nativo rechaza las operaciones del Gateway de Discord. Los programas que usan Gateway administrado, continuaciones automáticas o cookies persistentes aún usan `tripc-go net-run` o la distribución de referencia correspondiente.

TLS requires a valid certificate and matching hostname. The transport uses libcurl and its TLS backend. On Windows it requests the Windows trust roots. Configure `TRIPOL_CA_BUNDLE` with a trusted CA when your environment requires it. The local test checks rejection of an untrusted certificate and a wrong hostname. The processes communicate through private inherited pipes. The native launcher rejects Discord Gateway operations. Programs that use managed Gateway features, automatic continuations or persistent cookies still use `tripc-go net-run` or the corresponding reference distribution.

[Pruebas / Tests](../compiler/test_native_transport.py) · [Licencias / Licenses](../THIRD_PARTY_NOTICES.md) · [FFI](ffi.md)
