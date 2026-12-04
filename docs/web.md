# tripol.web

`tripol.web` reúne las operaciones HTTP y HTTPS de TRIPOL. Los clientes eligen el protocolo por URL. Usa `web.secure_request` o `web.secure_client` cuando necesites exigir HTTPS. / `tripol.web` unifies TRIPOL's HTTP and HTTPS operations. Clients choose the protocol from the URL. Use `web.secure_request` or `web.secure_client` when HTTPS is required.

```tripol
import tripol.web

response = web.get("https://example.com")
show response.status
show response.text
```

Compila el ejemplo con `tripc build main.tri` y ejecútalo con `tripol-net-run ./main` o `tripol-net-run.exe .\main.exe`. Las peticiones de red de esta biblioteca se ejecutan en el lanzador nativo. El Playground permite construir peticiones, preparar JSON e inspeccionar respuestas locales. / Build the example with `tripc build main.tri` and run it with `tripol-net-run ./main` or `tripol-net-run.exe .\main.exe`. Native networking uses the launcher. The Playground can build requests, prepare JSON and inspect local response fixtures.

| Tarea / Task | API |
| --- | --- |
| Peticiones directas / Direct requests | `get`, `post`, `put`, `patch`, `delete`, `head`, `options` |
| Cabeceras, parámetros y cuerpos / Headers, query and bodies | `Request.header`, `query`, `text`, `json`, `form`, `file` |
| Credenciales / Credentials | `Request.basic`, `bearer`, `api_key` |
| Política de petición / Request policy | `Request.timeout`, `redirects`, `retries` |
| Sesiones y cookies / Sessions and cookies | `web.client`, `Client.base_url`, `cookies`, `cookie_file`, `metrics`, `close` |
| Descargas e I/O asíncrona / Downloads and asynchronous I/O | `web.download`, `Request.download_to`, `Request.start`, `Task.progress`, `Task.poll`, `Task.await`, `Task.cancel`, `web.group` |
| Respuesta / Response | `status`, `text`, `error`, `protocol`, `bytes`, `elapsed_ms`, `attempts`, `ok()`, `json()`, `header(name)` |

```tripol
import tripol.web

client = web.secure_client()
client.base_url("https://example.com")
client.cookies()
client.timeout(5000)
request = client.request("GET", "/")
request.header("Accept", "text/html")
response = await request.send()
show response.ok()
show client.metrics().completed
client.close()
```

El lanzador negocia HTTP/2 cuando el servidor y TLS lo permiten, verifica certificados y nombres de host y aplica la política de redirección configurada. `Response.error` informa los errores de transporte. En un callback diferido de Discord, usa `await web.get(url)` o `await request.send()` y edita después la respuesta. / The launcher negotiates HTTP/2 when the server and TLS allow it, verifies certificates and host names, and applies the chosen redirect policy. `Response.error` reports transport errors. In a deferred Discord callback, use `await web.get(url)` or `await request.send()` before editing the response. [Firmas y ejemplos / Signatures and examples](https://tripollang.github.io/Tripol/docs/libraries/web.html) · [Transporte / Transport](native-transport.md)
