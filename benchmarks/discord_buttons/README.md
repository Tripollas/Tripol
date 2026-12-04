# Latencia de botones / Button latency

Cada bot usa el Gateway oficial de su SDK para recibir el mismo evento y el cliente REST del SDK para responder en privado con «Confirmed». El servidor TLS valida la interacción, el contenido y el indicador privado. Envía el siguiente botón después de escribir la confirmación HTTP del anterior. Los SDK que piden `with_response` reciben la estructura JSON de confirmación. El resto recibe HTTP 204. El lanzador nativo usa un proxy CONNECT local para conservar la ruta habitual de TLS. Los adaptadores de Node y Python se conectan directamente al mismo servidor. Se usan un token sintético y certificados temporales.

Each bot receives the same event through its SDK's normal Gateway implementation and replies privately with “Confirmed” through its REST client. The TLS fixture checks the interaction, content and ephemeral flag before acknowledging it. The fixture sends the next button after writing the preceding HTTP acknowledgement. SDKs requesting `with_response` receive the JSON acknowledgement structure. Other clients receive HTTP 204. The native launcher uses a local CONNECT proxy to preserve its ordinary TLS route. The Node and Python adapters connect directly to the same fixture. The token and certificates are local fixtures.

## Reproducción / Reproduction

Linux x86-64, Python 3.12, OpenSSL, Node 24 and the native `tripc` and `tripol-net-run` development executables.

```sh
repo=$(pwd)
mkdir -p /tmp/tripol-button-bench
tripc build benchmarks/discord_buttons/button.tri --profile fast --stdlib stdlib \
  -o /tmp/tripol-button-bench/button
cd benchmarks/discord_buttons
python -m venv /tmp/tripol-button-bench/venv
/tmp/tripol-button-bench/venv/bin/pip install -r requirements.txt
npm ci --ignore-scripts
./node_modules/.bin/tsc --target ES2022 --module Node16 --skipLibCheck --outDir dist button.cts
cd "$repo"
python benchmarks/discord_buttons/run.py --tripol /tmp/tripol-button-bench/button \
  --launcher /path/to/tripol-net-run --python /tmp/tripol-button-bench/venv/bin/python \
  --count 80 --warmup 12 --runs 7 --out /tmp/tripol-button-bench/report.json
```

Para comparar revisiones, compila el mismo `button.tri` con el compilador y `--stdlib` de la base. Añade `--tripol-before /path/to/baseline-button`. Usa el mismo lanzador para ambas revisiones. / To compare revisions, compile the same `button.tri` with the baseline compiler and its `--stdlib`. Add `--tripol-before /path/to/baseline-button`. Use the same launcher for both revisions.

## Límites de las métricas / Measurement boundaries

La recepción empieza al enviar el evento y termina al entrar en el callback, por lo que incluye Gateway, decodificación y despacho. El callback decide el texto. La construcción de la respuesta mide la preparación de las opciones del SDK o del cuerpo TRIPOL. La serialización posterior del SDK queda en el tramo HTTP. La confirmación incluye procesar la respuesta en el cliente. Los percentiles usan todas las interacciones posteriores al calentamiento. El arranque termina cuando el servidor emite READY. En cada ejecución se acumula CPU con `wait4` y se suma RSS de los procesos observados cada 5 ms, incluida la memoria compartida contabilizada en cada proceso. Los tiempos corresponden a loopback TLS en Linux. Para validar un bot conectado a Discord hace falta una aplicación y un servidor autorizados.

Reception covers Gateway transmission, decoding and dispatch up to callback entry. The callback selects the text. Reply construction measures preparing SDK options or the TRIPOL body. Later SDK encoding belongs to the HTTP interval. Confirmation includes client-side handling of the server response. Percentiles pool post-warmup interactions. Startup ends at the fixture's READY dispatch. Each run records CPU with `wait4` and samples aggregate process RSS every 5 ms, counting shared resident pages in each process. Times apply to Linux loopback TLS. Connected Discord validation requires an authorized application and server.
