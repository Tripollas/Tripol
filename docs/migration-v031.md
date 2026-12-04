# Migración a TRIPOL v0.31 / Migrating to TRIPOL v0.31

## CLI y proyectos / CLI and projects

Instala el candidato en una carpeta propia o usa el Setup de Windows por usuario. El comando nuevo es `tripc`. Conserva el `tripol` de v0.30 para reproducir proyectos históricos. Con VS Code, activa `tripol.nativeLanguageServer` y configura `tripol.nativeCompilerPath` si `tripc` queda fuera del PATH. / Install the candidate in its own directory or use Windows Setup per user. The new command is `tripc`. Keep v0.30's `tripol` to reproduce historical projects. In VS Code, enable `tripol.nativeLanguageServer` and set `tripol.nativeCompilerPath` if `tripc` is outside PATH. [Instalación / Installation](native-distribution.md)

## HTTP y HTTPS / HTTP and HTTPS

| Antes / Before | v0.31 |
| --- | --- |
| `import tripol.http` | `import tripol.web` |
| `http.get(url)`, `http.request(method,url)`, `http.client()` | `web.get(url)`, `web.request(method,url)`, `web.client()` |
| `http.Request`, `http.Response` | `web.Request`, `web.Response` |
| `https.get(url)`, `https.request(method,url)`, `https.client()` | `web.secure_get(url)`, `web.secure_request(method,url)`, `web.secure_client()` |

Las variantes `secure_*` conservan la exigencia de HTTPS que tenían los clientes antiguos. Los imports históricos siguen resolviendo al mismo motor de transporte. `web.secure_get(host, path)` conserva la variante WinHTTP de dos argumentos. Para usar TLS y HTTP/2 en Linux y Windows, ejecuta el programa con `tripol-net-run`. `tripol.network` sigue ofreciendo TCP y UDP de bajo nivel. / The `secure_*` variants preserve the old HTTPS-only requirement. Historical imports resolve to the same transport engine. `web.secure_get(host, path)` retains the two-argument WinHTTP operation. Run the program with `tripol-net-run` to use TLS and HTTP/2 on Linux and Windows. `tripol.network` still provides low-level TCP and UDP. [Referencia de web / Web reference](web.md)

## Alcance del catálogo / Catalog scope

La distribución candidata incluye 56 bibliotecas oficiales. `game`, `physics`, `particles`, `sprite`, `camera`, `animation` y `canvas` se conservan para las pruebas históricas. Para ejecutar proyectos que las importen, usa la versión v0.30 y su catálogo público. `image` y `events` siguen disponibles en v0.31. / The release candidate ships 56 official libraries. Historical tests retain `game`, `physics`, `particles`, `sprite`, `camera`, `animation` and `canvas`. Use v0.30 and its public catalog for projects that import them. `image` and `events` remain available in v0.31. [Catálogo histórico / Historical catalog](https://tripollang.github.io/Tripol/docs/libraries.html) · [Matriz de equivalencia / Equivalence matrix](phase6-equivalence.json)
