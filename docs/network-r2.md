# NETWORK R2 · Candidata nativa / Native candidate

Prepara la biblioteca con <code>python compiler/development_stdlib.py /ruta/stdlib --modules network</code>. Compila con <code>--stdlib /ruta/stdlib</code> y ejecuta con el lanzador de la misma revisión. / Stage the development library, build with its standard-library path, and run with the matching launcher.

## DNS y conexión / DNS and connection

<code>resolve(host)</code> devuelve las direcciones IPv4 e IPv6 que proporciona el resolver del sistema. La consulta DNS es síncrona. Pasa una dirección numérica a <code>connect</code> o <code>connect_start</code>. <code>connect_start</code> devuelve un handle que permite consultar <code>status()</code> o esperar con <code>wait(timeout)</code>. / <code>resolve(host)</code> returns the system resolver's addresses and runs synchronously. Numeric addresses are accepted by <code>connect</code> and <code>connect_start</code>. The latter returns a handle for checking status or waiting with a timeout.

## Servidores TCP / TCP servers

<code>listen(port, host: "127.0.0.1")</code> abre un listener. El puerto <code>0</code> elige un puerto libre. <code>try_accept()</code> devuelve inmediatamente y <code>accept(timeout)</code> permite avanzar al planificador mientras espera. Cierra el listener y cada conexión cuando termines. / <code>listen</code> binds to loopback by default. Port zero requests an available port. Use nonblocking <code>try_accept()</code> or cooperative <code>accept(timeout)</code>. Close every connection and its listener when done.

## Intercambio persistente / Persistent I/O

<code>send</code> y <code>send_hex</code> devuelven el número de bytes escritos. <code>send_all</code> gestiona escrituras parciales de texto. <code>read</code> extrae los bytes disponibles, <code>receive</code> espera con plazo, <code>shutdown_write</code> envía EOF sin cerrar la lectura y <code>close</code> libera el handle. <code>StreamRead</code> expone <code>hex</code>, <code>bytes()</code>, <code>length</code>, <code>error</code> y <code>eof</code>. Ensambla el texto fragmentado antes de llamar a <code>decode_text</code>. / Nonblocking send methods report the bytes written. <code>send_all</code> handles partial text writes. Read methods provide binary data, errors, and EOF, while <code>shutdown_write</code> keeps the read side open. Assemble fragmented UTF-8 before decoding.

Los métodos de datagramas UDP y las tareas de intercambio TCP de v0.31 siguen disponibles. Quedan pendientes DNS asíncrono y servidores UDP persistentes. / The existing UDP and TCP exchange tasks remain available. Asynchronous DNS and persistent UDP servers remain pending.
