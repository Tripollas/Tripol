# Sockets nativos / Native sockets

`tripol.network` incluye intercambios UDP y TCP para Windows y Linux x86-64. Compila el programa con la CLI de desarrollo y ejecútalo con `tripol-net-run`. El lanzador abre sockets no bloqueantes. Un trabajador multiplexa hasta 16 descriptores mediante `select` de Winsock en Windows y `curl_multi_poll` en Linux. Los resultados se conservan hasta recogerlos.

`tripol.network` includes UDP and TCP exchanges for x86-64 Windows and Linux. Build the program with the development CLI and run it with `tripol-net-run`. The launcher opens nonblocking sockets. One worker multiplexes up to 16 descriptors using Winsock `select` on Windows and `curl_multi_poll` on Linux. Results are retained until collected.

```tripol
import tripol.network

request = network.datagram("127.0.0.1", 9000, "ping", 500)
reply = request.wait()
if reply.ok() {
    show reply.data
} else {
    show reply.error
}
```

| API | Español | English |
| --- | --- | --- |
| `datagram(address, port, text, timeout=1000)` | Envía un datagrama UTF-8 y recibe una respuesta del mismo destino. | Sends one UTF-8 datagram and receives one reply from that peer. |
| `datagram_hex(address, port, data, timeout=1000)` | Envía bytes codificados en hexadecimal minúsculo. Devuelve la respuesta con la misma codificación. | Sends lowercase hex-encoded bytes. The reply uses the same encoding. |
| `tcp(address, port, text, timeout=5000)` | Conecta, escribe el texto, finaliza la escritura y recibe hasta EOF. | Connects, writes the text, half-closes the write side and reads until EOF. |
| `task.poll()` | Devuelve `pending` si aún espera. Una respuesta final consume la tarea. | Returns `pending` while waiting. A final result consumes the task. |
| `task.wait()` | Espera y permite al planificador ejecutar tareas pendientes fuera de `scratch`. | Waits and lets the scheduler run queued tasks outside `scratch`. |
| `task.cancel()` | Solicita cancelar. Recoge el resultado `canceled` con `poll` o `wait`. | Requests cancellation. Collect the `canceled` result with `poll` or `wait`. |
| `task.close()` | Abandona la tarea y libera su ranura. | Abandons the task and frees its slot. |

Usa direcciones IPv4 o IPv6 numéricas y plazos de 1 a 60.000 ms, medidos desde el inicio de la tarea. Se admiten hasta 16 tareas simultáneas y 8.192 bytes enviados o recibidos por intercambio. El tiempo de espera de UDP señala la ausencia de una respuesta dentro del plazo. La API no reenvía datagramas. Para TLS, DNS y conexiones HTTP persistentes usa el [transporte HTTP](native-transport.md). Las APIs de escucha, sockets persistentes, DNS general e integración directa de `await` con un socket quedan pendientes.

Use numeric IPv4 or IPv6 addresses and 1–60,000 ms deadlines, measured from the start of the task. The worker supports up to 16 outstanding tasks and 8,192 bytes sent or received per exchange. A UDP timeout means no reply arrived before the deadline. The API does not resend datagrams. For TLS, DNS and persistent HTTP connections, use the [HTTP transport](native-transport.md). Listening sockets, persistent socket ownership, general DNS and direct `await` for sockets remain pending.

```sh
python3 compiler/test_native_sockets.py ./tripc ./tripol-net-run --rounds 2500
```

[Prueba y carga local / Local fixture and load](../compiler/test_native_sockets.py)
