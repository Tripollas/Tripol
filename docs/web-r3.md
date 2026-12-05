# WEB R3 · Referencia nativa / Native reference

Genera el catálogo con <code>python compiler/development_stdlib.py /ruta/stdlib --modules web</code>, compila con <code>--stdlib /ruta/stdlib</code> y usa el lanzador nativo de la misma revisión. Conserva las funciones cliente publicadas de v0.31. / Stage the development library, build with its standard-library path, and run with the matching launcher. The existing v0.31 client functions remain available.

Incluido por defecto en el paquete nativo desde 0.32.0, también en 0.33.0. Solo necesitas preparar el catálogo aparte si compilas desde el código fuente. / Bundled by default since native 0.32.0, including 0.33.0. Stage a separate catalog only when building from source.

## Servidor, rutas y filtros / Server, routes, and middleware

<code>listen(port, host: "127.0.0.1")</code> abre un servidor TCP. Configura <code>router()</code> con rutas exactas mediante <code>route(method, path, callback)</code>. Los filtros <code>use(callback)</code> pueden rechazar la solicitud con 403. <code>serve_once(router, timeout)</code> acepta y atiende una solicitud. / <code>listen</code> binds to loopback by default. Register exact routes on a router and use a Boolean middleware callback to reject a request with 403. <code>serve_once</code> accepts and serves one request.

\`\`\`tripol
import tripol.web

func health(request:web.Incoming)->web.ServerReply {
    return web.text_response("ok")
}

app = web.router()
app.route("GET", "/health", health)
server = web.listen(3000)
assert server.error == "", "Unable to start the server"
while true {
    scratch {server.serve_once(app)}
}
\`\`\`

## Solicitudes y respuestas / Requests and responses

<code>Incoming</code> proporciona método, ruta, consulta, cabeceras, cookies y cuerpo en hexadecimal o texto UTF-8. El servidor comprueba Host, longitud, sintaxis, plazos y tamaño. Acepta HTTP/1.0 y HTTP/1.1 con cuerpo de longitud declarada. / Incoming requests expose the method, path, query, headers, cookies, and the body in hex or UTF-8. The server validates Host, framing, syntax, deadlines, and bounds. It serves HTTP/1.0 and HTTP/1.1 with declared request lengths.

Usa <code>text_response</code>, <code>json_response</code> y <code>file_response</code> para respuestas de texto, JSON o archivos binarios. Configura la ruta del archivo en la aplicación. El tamaño máximo de archivo y cuerpo es 8.192 bytes. <code>stream_response(callback)</code> envía fragmentos a medida que el callback los produce y finaliza cuando éste devuelve texto vacío. HTTP/1.1 usa transferencia por fragmentos. / Use the typed text, JSON, and binary file responses. Configure file paths in application code. File and body size are capped at 8,192 bytes. The streaming producer supplies chunks until it returns an empty string. HTTP/1.1 uses chunked transfer.

## Cookies y sesiones / Cookies and sessions

<code>reply.cookie</code> crea una cookie de aplicación con HttpOnly, SameSite=Lax y Secure por defecto. <code>sessions()</code> administra tokens aleatorios, vencimiento y revocación en memoria. Un almacenamiento nuevo comienza vacío. Usa TLS para atender clientes externos con cookies Secure. / Response cookies default to HttpOnly, SameSite=Lax, and Secure. The session store supports random tokens, expiry, and revocation in memory. A new store starts empty. Serve external clients over TLS when using Secure cookies.

## Rutas dinámicas y conexiones reutilizables / Dynamic routes and reusable connections

`app.route_template("GET", "/users/:id", handler)` admite segmentos con nombre. Lee el valor original, incluida su codificación porcentual, con `request.param("id")`. Las rutas exactas tienen prioridad. `server.serve(app, max_requests: 32, timeout: 5000)` procesa varias solicitudes por conexión en orden. El plazo se aplica a cada operación y las peticiones con `Connection: close` cierran el intercambio. `serve_once` conserva su comportamiento de una sola solicitud. / Named path segments are available through `request.param` with percent-encoding intact. Exact routes take precedence. Use `serve` for HTTP keep-alive and pipelining, or `serve_once` for one request.

## TLS, sesiones persistentes y WebSocket / TLS, persistent sessions, and WebSocket

`web.listen_tls(port, certificate, key)` negocia TLS 1.2 o posterior desde archivos PEM locales. Protege la ruta de la clave privada y usa certificados confiables para el cliente. / Terminate TLS directly with a local PEM certificate chain and private key. Protect the key and use a certificate trusted by the client.

`sessions.save(path)` escribe una instantánea atómica de hasta 64 KiB. `sessions.load(path)` valida el archivo completo antes de reemplazar el estado en memoria y omite las sesiones caducadas. El archivo guarda el digest de cada token y su vencimiento. Los valores de la sesión se guardan como texto, así que usa un directorio de acceso restringido. / Save and load bounded, atomic snapshots. A failed load leaves the existing store intact. Snapshots hold token digests and expiration times, with session values stored in plaintext.

`server.websocket("/events", protocols: string_list(["chat.v2", "chat.v1"]))` selecciona el primer subprotocolo del servidor que ofreció el cliente. `socket.protocol` indica el resultado. Una lista vacía mantiene el handshake sin subprotocolo solicitado por el servidor. / The server selects its first preferred subprotocol offered by the client. An empty list preserves WebSocket negotiation without a required subprotocol.

<!-- Generated development signatures -->

## Firmas públicas / Public signatures

- `func get_raw(address:int,port:int,host:string,path:string) ->string`
- `func status(response:string) ->int`
- `func body(response:string) ->string`
- `func Response.ok(self:Response) ->bool`
- `func Response.json(self:Response) ->string`
- `func Response.header(self:Response,name:string) ->string`
- `func request(method:string,url:string) ->Request`
- `func secure_request(method:string,url:string) ->Request`
- `func Request.header(self:Request,name:string,value:string) ->bool`
- `func Request.query(self:Request,name:string,value:string) ->bool`
- `func Request.form(self:Request,name:string,value:string) ->bool`
- `func Request.file(self:Request,name:string,path:string) ->bool`
- `func Request.bearer(self:Request,token:string) ->bool`
- `func Request.basic(self:Request,user:string,password:string) ->bool`
- `func Request.api_key(self:Request,name:string,value:string) ->bool`
- `func Request.timeout(self:Request,milliseconds:int) ->bool`
- `func Request.redirects(self:Request,policy="same-origin") ->bool`
- `func Request.retries(self:Request,count=1) ->bool`
- `func Request.text(self:Request,value:string) ->bool`
- `func Request.json(self:Request,value:string) ->bool`
- `func Request.json(self:Request,value:json.Object) ->bool`
- `func Request.download_to(self:Request,path:string) ->bool`
- `func parse_response(raw:string) ->Response`
- `func Request.send(self:Request) ->Response`
- `func Request.start(self:Request) ->Task`
- `func Task.poll(self:Task) ->Response`
- `func Task.await(self:Task) ->Response`
- `func Task.cancel(self:Task) ->bool`
- `func Task.progress(self:Task) ->Progress`
- `func client() ->Client`
- `func secure_client() ->Client`
- `func Client.base_url(self:Client,url:string) ->bool`
- `func Client.cookies(self:Client,enabled=true) ->bool`
- `func Client.cookie_file(self:Client,path:string) ->bool`
- `func Client.timeout(self:Client,milliseconds:int) ->bool`
- `func Client.bearer(self:Client,token:string) ->bool`
- `func Client.basic(self:Client,user:string,password:string) ->bool`
- `func Client.api_key(self:Client,name:string,value:string) ->bool`
- `func Client.redirects(self:Client,policy="same-origin") ->bool`
- `func Client.retries(self:Client,count=1) ->bool`
- `func Client.metrics(self:Client) ->ClientMetrics`
- `func Client.request(self:Client,method:string,url:string) ->Request`
- `func Client.close(self:Client) ->bool`
- `func Client.get(self:Client,url:string) ->Response`
- `func Client.delete(self:Client,url:string) ->Response`
- `func Client.head(self:Client,url:string) ->Response`
- `func Client.options(self:Client,url:string) ->Response`
- `func Client.post(self:Client,url:string,body:string) ->Response`
- `func Client.post(self:Client,url:string,body:json.Object) ->Response`
- `func Client.put(self:Client,url:string,body:string) ->Response`
- `func Client.patch(self:Client,url:string,body:string) ->Response`
- `func secure_get(url:string) ->Response`
- `func secure_get(host:string,path:string) ->string`
- `func get(url:string) ->Response`
- `func delete(url:string) ->Response`
- `func head(url:string) ->Response`
- `func options(url:string) ->Response`
- `func post(url:string,body:string) ->Response`
- `func post(url:string,body:json.Object) ->Response`
- `func put(url:string,body:string) ->Response`
- `func patch(url:string,body:string) ->Response`
- `func download(url:string,path:string) ->Response`
- `func download(url:string,path:string,callback:func(Progress)->void) ->Response`
- `func Request.send(self:Request,callback:func(Progress)->void) ->Response`
- `func Task.id(self:Task) ->int`
- `func group() ->TaskGroup`
- `func TaskGroup.add(self:TaskGroup,job:Task) ->bool`
- `func TaskGroup.cancel(self:TaskGroup) ->int`
- `func TaskGroup.await(self:TaskGroup) ->list[Response]`
- `func Incoming.header(self:Incoming,name:string) ->string`
- `func Incoming.param(self:Incoming,name:string) ->string`
- `func Incoming.cookie(self:Incoming,name:string) ->string`
- `func Incoming.body(self:Incoming) ->string`
- `func Incoming.content_length(self:Incoming) ->int`
- `func response(status=200) ->ServerReply`
- `func stream_response(next:func(int)->string,status=200) ->ServerReply`
- `func file_response(path:string,content_type="application/octet-stream") ->ServerReply`
- `func ServerReply.header(self:ServerReply,name:string,value:string) ->bool`
- `func text_response(value:string,status=200) ->ServerReply`
- `func json_response(value:json.Object,status=200) ->ServerReply`
- `func router() ->Router`
- `func Router.route(self:Router,method:string,path:string,callback:func(Incoming)->ServerReply) ->bool`
- `func Router.route_template(self:Router,method:string,path:string,callback:func(Incoming)->ServerReply) ->bool`
- `func Router.use(self:Router,middleware:func(Incoming)->bool) ->bool`
- `func Router.dispatch(self:Router,request:Incoming) ->ServerReply`
- `func listen(port:int,host="127.0.0.1") ->Server`
- `func listen_tls(port:int,certificate:string,key:string,host="127.0.0.1") ->Server`
- `func Server.close(self:Server) ->bool`
- `func Server.serve(self:Server,app:Router,max_requests=32,timeout=5000) ->ServeResult`
- `func Server.serve_once(self:Server,app:Router,timeout=5000) ->ServeResult`
- `func ServerReply.cookie(self:ServerReply,name:string,value:string,max_age=3600,secure=true) ->bool`
- `func sessions() ->Sessions`
- `func Sessions.prune(self:Sessions) ->int`
- `func Sessions.issue(self:Sessions,value:string,seconds=3600) ->string`
- `func Sessions.get(self:Sessions,id:string) ->SessionValue`
- `func Sessions.revoke(self:Sessions,id:string) ->bool`
- `func Sessions.save(self:Sessions,path:string) ->bool`
- `func Sessions.load(self:Sessions,path:string) ->bool`
- `func WebSocketMessage.text(self:WebSocketMessage) ->string`
- `func WebSocket.open(self:WebSocket) ->bool`
- `func Server.websocket(self:Server,path:string,timeout=5000,origin="") ->WebSocket`
- `func Server.websocket(self:Server,path:string,protocols:string_list,timeout=5000,origin="") ->WebSocket`
- `func WebSocket.send_text(self:WebSocket,value:string,timeout=5000) ->bool`
- `func WebSocket.send_binary(self:WebSocket,hex:string,timeout=5000) ->bool`
- `func WebSocket.close(self:WebSocket,code=1000) ->bool`
- `func WebSocket.receive(self:WebSocket,timeout=5000) ->WebSocketMessage`
