# NETWORK R2 · Referencia nativa / Native reference

Prepara la biblioteca con <code>python compiler/development_stdlib.py /ruta/stdlib --modules network</code>. Compila con <code>--stdlib /ruta/stdlib</code> y ejecuta con el lanzador de la misma revisión. / Stage the development library, build with its standard-library path, and run with the matching launcher.

Incluido por defecto en el paquete nativo desde 0.32.0, también en 0.33.0. Solo necesitas preparar el catálogo aparte si compilas desde el código fuente. / Bundled by default since native 0.32.0, including 0.33.0. Stage a separate catalog only when building from source.

## DNS y conexión / DNS and connection

<code>resolve(host)</code> devuelve las direcciones IPv4 e IPv6 que proporciona el resolver del sistema. La consulta DNS es síncrona. Pasa una dirección numérica a <code>connect</code> o <code>connect_start</code>. <code>connect_start</code> devuelve un handle que permite consultar <code>status()</code> o esperar con <code>wait(timeout)</code>. / <code>resolve(host)</code> returns the system resolver's addresses and runs synchronously. Numeric addresses are accepted by <code>connect</code> and <code>connect_start</code>. The latter returns a handle for checking status or waiting with a timeout.

## Servidores TCP / TCP servers

<code>listen(port, host: "127.0.0.1")</code> abre un listener. El puerto <code>0</code> elige un puerto libre. <code>try_accept()</code> devuelve inmediatamente y <code>accept(timeout)</code> permite avanzar al planificador mientras espera. Cierra el listener y cada conexión cuando termines. / <code>listen</code> binds to loopback by default. Port zero requests an available port. Use nonblocking <code>try_accept()</code> or cooperative <code>accept(timeout)</code>. Close every connection and its listener when done.

## Intercambio persistente / Persistent I/O

<code>send</code> y <code>send_hex</code> devuelven el número de bytes escritos. <code>send_all</code> gestiona escrituras parciales de texto. <code>read</code> extrae los bytes disponibles, <code>receive</code> espera con plazo, <code>shutdown_write</code> envía EOF sin cerrar la lectura y <code>close</code> libera el handle. <code>StreamRead</code> expone <code>hex</code>, <code>bytes()</code>, <code>length</code>, <code>error</code> y <code>eof</code>. Ensambla el texto fragmentado antes de llamar a <code>decode_text</code>. / Nonblocking send methods report the bytes written. <code>send_all</code> handles partial text writes. Read methods provide binary data, errors, and EOF, while <code>shutdown_write</code> keeps the read side open. Assemble fragmented UTF-8 before decoding.

Los métodos de datagramas UDP y las tareas de intercambio TCP de v0.31 siguen disponibles. Usa `bind_datagram` para abrir un endpoint UDP persistente. / Existing TCP and UDP exchange tasks remain available. Use `bind_datagram` for a persistent UDP endpoint.

## DNS asíncrono y opciones TCP / Asynchronous DNS and TCP options

`resolve_async(host, timeout: 5000)` inicia una consulta IPv4/IPv6 de c-ares. `poll()` devuelve `pending` mientras la consulta progresa. `wait()` cede tiempo al planificador y `cancel()` libera la consulta. Admite varias consultas simultáneas y un servidor DNS numérico opcional, por ejemplo `nameserver: "127.0.0.1:5353"`. Al vencer el plazo, la respuesta conserva las direcciones que ya llegaron de cualquiera de las dos familias. Para la resolución completa del sistema, incluidas reglas adicionales de NSS cuando correspondan, usa `resolve`. / The asynchronous handle uses c-ares for IPv4/IPv6 queries and can be polled, waited on cooperatively, or cancelled. Pass an optional numeric nameserver and port to override the system servers for this query. The result retains answers from either address family that arrived before the deadline. Use the synchronous resolver for the full system resolution policy.

`keep_alive()` activa las sondas TCP del sistema y `no_delay()` desactiva Nagle. `listen_tls(port, certificate, key)` acepta un certificado y clave privada PEM locales y negocia TLS 1.2 o posterior en la misma conexión. / Enable operating-system TCP probes or disable Nagle with typed connection methods. The TLS listener accepts a local PEM certificate chain and private key and negotiates TLS 1.2 or newer.

<!-- Generated development signatures -->

## Firmas públicas / Public signatures

- `func ipv4(a:int,b:int,c:int,d:int) ->int`
- `func exchange(address:int,port:int,request:string) ->string`
- `func loopback() ->int`
- `func SocketResult.ok(self:SocketResult) ->bool`
- `func datagram(address:string,port:int,data:string,timeout=1000) ->SocketTask`
- `func datagram_hex(address:string,port:int,data:string,timeout=1000) ->SocketTask`
- `func tcp(address:string,port:int,data:string,timeout=5000) ->SocketTask`
- `func SocketTask.poll(self:SocketTask) ->SocketResult`
- `func SocketTask.wait(self:SocketTask) ->SocketResult`
- `func SocketTask.cancel(self:SocketTask) ->bool`
- `func SocketTask.close(self:SocketTask) ->bool`
- `func resolve(host:string) ->ResolveResult`
- `func resolve_async(host:string,timeout=5000,nameserver="") ->DnsTask`
- `func DnsTask.poll(self:DnsTask) ->ResolveResult`
- `func DnsTask.cancel(self:DnsTask) ->bool`
- `func DnsTask.wait(self:DnsTask) ->ResolveResult`
- `func connect_start(host:string,port:int) ->Connection`
- `func connect(host:string,port:int,timeout=5000) ->Connection`
- `func Connection.open(self:Connection) ->bool`
- `func Connection.status(self:Connection) ->string`
- `func Connection.wait(self:Connection,timeout=5000) ->bool`
- `func Connection.close(self:Connection) ->bool`
- `func Connection.shutdown_write(self:Connection) ->bool`
- `func Connection.keep_alive(self:Connection,enabled=true) ->bool`
- `func Connection.no_delay(self:Connection,enabled=true) ->bool`
- `func Connection.send(self:Connection,data:string) ->WriteResult`
- `func Connection.send_hex(self:Connection,data:string) ->WriteResult`
- `func Connection.send_all(self:Connection,data:string,timeout=5000) ->WriteResult`
- `func Connection.send_all_hex(self:Connection,encoded:string,timeout=5000) ->WriteResult`
- `func Connection.read(self:Connection,maximum=8192) ->StreamRead`
- `func Connection.receive(self:Connection,maximum=8192,timeout=5000) ->StreamRead`
- `func StreamRead.ok(self:StreamRead) ->bool`
- `func StreamRead.bytes(self:StreamRead) ->ints`
- `func decode_text(hex:string) ->string`
- `func StreamRead.text(self:StreamRead) ->string`
- `func listen(port:int,host="127.0.0.1") ->Listener`
- `func listen_tls(port:int,certificate:string,key:string,host="127.0.0.1") ->Listener`
- `func Listener.open(self:Listener) ->bool`
- `func Listener.try_accept(self:Listener) ->Connection`
- `func Listener.accept(self:Listener,timeout=5000) ->Connection`
- `func Listener.close(self:Listener) ->bool`
- `func bind_datagram(port:int,host="127.0.0.1") ->DatagramSocket`
- `func DatagramSocket.open(self:DatagramSocket) ->bool`
- `func DatagramSocket.send_hex(self:DatagramSocket,host:string,port:int,hex:string) ->WriteResult`
- `func DatagramSocket.send(self:DatagramSocket,host:string,port:int,value:string) ->WriteResult`
- `func DatagramSocket.read(self:DatagramSocket) ->Datagram`
- `func DatagramSocket.receive(self:DatagramSocket,timeout=5000) ->Datagram`
- `func DatagramSocket.close(self:DatagramSocket) ->bool`
- `func Datagram.bytes(self:Datagram) ->ints`
- `func Datagram.text(self:Datagram) ->string`
