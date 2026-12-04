"""Exercise the C++ transport from an independently generated TRIPOL executable."""

import argparse
from contextlib import contextmanager
from email.parser import BytesParser
from email.policy import default
import gzip
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
from threading import Thread
import time
from urllib.parse import parse_qs, urlsplit

from bootstrap import run
from native_api_test import local_tls


BINARY = b"\x00\x01\xFFTRIPOL " * 65536
UPLOAD = b"\x00upload\xFF" * 4096
UTF8 = "Texto en español, 你好, 🚀"


def rss_sample(*pids):
    resident = 0
    for pid in pids:
        for status in Path(f"/proc/{pid}/status").read_text().splitlines():
            if status.startswith("VmRSS:"):
                resident += int(status.split()[1])
                break
    return resident


@contextmanager
def endpoint(redirect_to="", family=socket.AF_INET):
    stats = {"connections": set(), "retry": 0, "cross": 0}
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def setup(self):
            super().setup()
            self.connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)

        def log_message(self, *_):
            pass

        def reply(self, content=b"", status=200, **headers):
            self.send_response(status)
            self.send_header("Content-Length", str(len(content)))
            for name, value in headers.items():
                self.send_header(name.replace("_", "-"), value)
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(content)

        def do_HEAD(self):
            self.do_GET()

        def do_GET(self):
            stats["connections"].add(self.client_address[1])
            path = urlsplit(self.path)
            try:
                if path.path == "/gzip":
                    self.reply(gzip.compress(UTF8.encode()), Content_Encoding="gzip", X_Result="yes")
                elif path.path == "/query":
                    assert parse_qs(path.query) == {"a": ["uno & 你好"], "n": ["2"]}
                    self.reply(b"query")
                elif path.path == "/set":
                    self.reply(b"cookie set", Set_Cookie="tripol=client; Path=/")
                elif path.path == "/cookie":
                    self.reply(self.headers.get("Cookie", "").encode())
                elif path.path == "/persist":
                    self.send_response(200)
                    self.send_header("Content-Length", "0")
                    self.send_header("Set-Cookie", "durable=kept; Max-Age=3600; HttpOnly; Path=/")
                    self.send_header("Set-Cookie", "temporary=memory; Path=/")
                    self.end_headers()
                elif path.path == "/expire":
                    self.reply(Set_Cookie="durable=; Max-Age=0; Path=/")
                elif path.path == "/auth":
                    self.reply(self.headers.get("Authorization", "").encode() + b" " +
                               self.headers.get("X-API-Key", "").encode())
                elif path.path == "/local":
                    self.reply(status=302, Location="/gzip")
                elif path.path == "/cross":
                    stats["cross"] += 1
                    self.reply(status=302, Location=redirect_to)
                elif path.path == "/follow-retry":
                    self.reply(status=302, Location="/retry")
                elif path.path == "/retry":
                    stats["retry"] += 1
                    self.reply(b"retry", 503 if stats["retry"] == 1 else 200, Retry_After="0")
                elif path.path == "/binary":
                    self.reply(BINARY)
                elif path.path == "/bad-utf8":
                    self.reply(b"\xff")
                elif path.path == "/interrupted":
                    self.send_response(200)
                    self.send_header("Content-Length", "100000")
                    self.end_headers()
                    self.wfile.write(b"incomplete")
                    self.close_connection = True
                elif path.path == "/cancel":
                    self.send_response(200)
                    self.send_header("Content-Length", "65536")
                    self.end_headers()
                    self.wfile.write(b"x" * 16384)
                    self.wfile.flush()
                    time.sleep(0.7)
                    self.wfile.write(b"y" * 49152)
                elif path.path == "/slow":
                    time.sleep(0.7)
                    self.reply(b"slow")
                else:
                    self.reply(b"OK")
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                pass

        def do_POST(self):
            payload = self.rfile.read(int(self.headers["Content-Length"]))
            if self.path == "/multipart":
                mime = BytesParser(policy=default).parsebytes(
                    b"Content-Type: " + self.headers["Content-Type"].encode() + b"\r\n\r\n" + payload)
                received = {part.get_param("name", header="Content-Disposition"): part.get_payload(decode=True)
                            for part in mime.iter_parts()}
                assert received == {"meta": b"ok", "file": UPLOAD}, received.keys()
                self.reply(b"multipart")
            else:
                assert self.headers.get_content_type() == "application/json"
                assert json.loads(payload) == {"tripol": True}
                self.reply(b"json", 201)

    class Server(ThreadingHTTPServer):
        address_family = family

        def handle_error(self, request, client_address):
            if not isinstance(sys.exception(), (BrokenPipeError, ConnectionResetError, ConnectionAbortedError)):
                super().handle_error(request, client_address)

    address = "::1" if family == socket.AF_INET6 else "127.0.0.1"
    with Server((address, 0), Handler) as server:
        worker = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True)
        worker.start()
        host = f"[{address}]" if family == socket.AF_INET6 else address
        try:
            yield f"http://{host}:{server.server_port}", stats
        finally:
            server.shutdown()
            worker.join()


@contextmanager
def https2(directory):
    _, cert = local_tls(directory, os.environ.get("TRIPOL_TEST_OPENSSL", "openssl"))
    script = directory / "https2.js"
    script.write_text('''
const fs = require('node:fs');
const http2 = require('node:http2');
const server = http2.createSecureServer({
    cert: fs.readFileSync(process.argv[2]), key: fs.readFileSync(process.argv[3]), allowHTTP1: false,
});
server.on('stream', stream => { stream.respond({ ':status': 200 }); stream.end('HTTP/2 via ALPN'); });
server.listen(0, '127.0.0.1', () => console.log(server.address().port));
''', encoding="utf-8")
    with subprocess.Popen(["node", script, cert, directory / "localhost.key"], stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, text=True) as daemon:
        try:
            port = daemon.stdout.readline().strip()
            assert port.isdigit(), daemon.stderr.read()
            yield f"https://127.0.0.1:{port}", cert
        finally:
            daemon.terminate()
            daemon.communicate(timeout=5)


def verify(compiler, launcher, library, stress, reference=None):
    with tempfile.TemporaryDirectory(prefix="tripol-native-net-") as work:
        root = Path(work).resolve()
        env = dict(os.environ, PATH="", TRIPOL_NO_UPDATE="1", TRIPOL_STDLIB=str(library),
                   NO_PROXY="localhost,127.0.0.1,::1", no_proxy="localhost,127.0.0.1,::1")
        for name in ("TRIPOL_DISCORD_PIPE", "TRIPOL_DISCORD_READ", "TRIPOL_DISCORD_WRITE", "TRIPOL_CA_BUNDLE"):
            env.pop(name, None)
        installed = root / "transport"
        installed.mkdir()
        copied = installed / launcher.name
        shutil.copy2(launcher, copied)
        if os.name == "nt":
            for dependency in launcher.parent.glob("*.dll"):
                shutil.copy2(dependency, installed / dependency.name)

        resident = []

        def compile_program(name, text):
            source = root / (name + ".tri")
            image = root / (name + (".exe" if os.name == "nt" else ".elf"))
            lines = text.splitlines()
            for index, line in enumerate(lines):
                if line.strip().startswith("assert "):
                    lines[index] += "," + json.dumps(f"{name}.tri:{index + 1}")
            source.write_text("\n".join(lines) + "\n", encoding="utf-8")
            run([compiler, "build", source, "-o", image, "--stdlib", library], cwd=root, isolated=True)
            return image

        def execute(name, text, *, extra=None, timeout=20, check=True, engine=None):
            image = compile_program(name, text)
            command = [*(engine or [copied]), image]
            with subprocess.Popen(command, cwd=root, env=dict(env, **(extra or {})), stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, text=True, encoding="utf-8", stdin=subprocess.DEVNULL) as child:
                pid = child.stdout.readline().strip() if name == "stress" else ""

                def sample():
                    while child.poll() is None:
                        try:
                            resident.append(rss_sample(child.pid, pid))
                        except (ProcessLookupError, FileNotFoundError):
                            pass
                        time.sleep(0.01)

                sampler = None
                if pid.isdecimal() and sys.platform == "linux":
                    sampler = Thread(target=sample)
                    sampler.start()
                try:
                    stdout, stderr = child.communicate(timeout=timeout)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.communicate()
                    raise
                finally:
                    if sampler:
                        sampler.join()
                result = subprocess.CompletedProcess(command, child.returncode, stdout, stderr)
            if check:
                assert result.returncode == 0 and not result.stderr, result
            return result

        (root / "upload.bin").write_bytes(UPLOAD)
        (root / "existing.bin").write_bytes(b"prior content")
        with endpoint() as (other, other_stats), endpoint(other + "/auth") as (origin, stats):
            result = execute("http", f'''
import tripol.web
import tripol.thread
base="{origin}"
show web.get(base+"/gzip").text
assert web.head(base+"/gzip").header("x-result")=="yes"
q=web.request("GET",base+"/query")
q.query("a","uno & 你好")
q.query("n","2")
assert q.send().text=="query"
assert web.post(base+"/post",{{"tripol":true}}).status==201

client=web.client()
client.base_url(base)
assert client.get("/set").ok()
assert client.get("/cookie").text=="tripol=client"
assert web.client().get(base+"/cookie").text==""
client.bearer("local-only")
client.api_key("X-API-Key","test")
assert client.get("/auth").text=="Bearer local-only test"
client.basic("a","b")
assert client.get("/auth").text=="Basic YTpi test"
assert client.get("{other}").error=="cross_origin"
local=client.request("GET","/local")
local.redirects()
redirected=local.send()
if redirected.text!="{UTF8}" {{show redirected.status,redirected.error,redirected.text}}
assert redirected.text=="{UTF8}"
cross=client.request("GET","/cross")
cross.redirects()
assert cross.send().status==302
assert client.metrics().reused>0
assert client.close()
assert client.get("/cookie").error=="client_closed"

retry=web.request("GET",base+"/follow-retry")
retry.retries()
retry.redirects()
result=retry.send()
assert result.status==200 and result.attempts==2

header=web.request("GET",base)
header.header("Host","different")
assert header.send().error=="invalid_header"
assert web.get("file:///etc/passwd").error=="invalid_url"
assert web.get(base+"/bad-utf8").error=="binary_body"
assert web.get(base+"/binary").error=="body_too_large"
assert web.get(base+"/interrupted").error=="connection"

up=web.request("POST",base+"/multipart")
up.form("meta","ok")
up.file("file","upload.bin")
uploaded=up.send()
assert uploaded.text=="multipart" and uploaded.uploaded=={len(UPLOAD)} and uploaded.upload_total=={len(UPLOAD)}
assert web.download(base+"/binary","binary.out").ok()
assert web.download(base+"/binary","existing.bin").error=="file_exists"
assert not web.download(base+"/interrupted","interrupted.out").ok()
assert not web.download(base+"/interrupted","interrupted.out").ok()

slow=web.request("GET",base+"/slow")
slow.timeout(80)
job=slow.start()
fast=web.request("GET",base).start()
assert fast.await().text=="OK"
assert job.await().error=="timeout"
long=web.request("GET",base+"/cancel")
long.download_to("cancel.out")
item=long.start()
for i in range(100) {{
    if item.progress().bytes>0 {{break}}
    thread.sleep(5)
}}
assert item.progress().bytes>0
assert item.cancel()
assert item.await().error=="canceled"
show "native HTTP transactions checked"
''')
            assert result.stdout.splitlines() == [UTF8, "native HTTP transactions checked"], result
            assert not other_stats["connections"] and stats["retry"] == 2
            assert (root / "binary.out").read_bytes() == BINARY
            assert (root / "existing.bin").read_bytes() == b"prior content"
            assert not (root / "interrupted.out").exists() and not (root / "cancel.out").exists()
            assert not list(root.glob("*tripol-download-*"))
            began = time.monotonic()
            batch = execute("stress", f'''
import tripol.web
import tripol.memory
import tripol.process
show process.id()
clients=web.client()
clients.base_url("{origin}")
assert clients.metrics().error==""
before=memory.used()
for i in range({stress}) {{
    scratch {{
        a=clients.request("GET","/").start()
        b=clients.request("GET","/").start()
        assert a.await().ok()
        assert b.await().ok()
    }}
}}
growth=memory.used()-before
assert growth==0
stats=clients.metrics()
show stats.completed,stats.connections,stats.reused,growth
assert clients.close()
''', timeout=max(35, stress * 0.12))
            jobs, opened, reused, growth = map(int, batch.stdout.split())
            assert jobs == 2 * stress and 0 < opened <= 4 and reused >= jobs - opened
            stress_ms = round((time.monotonic() - began) * 1000)

            def cookies(url, filename):
                return f'''import tripol.web
c=web.client()
c.base_url("{url}")
assert c.cookie_file("{filename}")
'''

            setup = cookies(origin, "cookie-state.json")
            execute("cookie_write", setup + '''assert c.get("/persist").ok()
text=c.get("/cookie").text
assert has_prefix(text,"durable=kept") or has_suffix(text,"durable=kept")
assert c.close()
''')
            snapshot = root / "cookie-state.json"
            stored = json.loads(snapshot.read_bytes())
            assert stored["Version"] == 1 and [entry["Name"] for entry in stored["Cookies"]] == ["durable"]
            assert stored["Cookies"][0]["HttpOnly"]
            if os.name == "posix":
                assert snapshot.stat().st_mode & 0o777 == 0o600
            verify_loaded = '''assert c.get("/cookie").text=="durable=kept"
assert c.close()
'''
            execute("cookie_read", setup + verify_loaded)
            execute("cookie_bad_origin", cookies(other, "cookie-state.json") +
                    '''assert c.get("/cookie").error=="cookie_store_origin"
''')
            damaged = root / "damaged.json"
            damaged.write_bytes(b'{"Version":1,"Cookies":')
            if os.name == "posix":
                damaged.chmod(0o600)
            execute("cookie_bad_format", cookies(origin, damaged.name) +
                    'assert c.get("/cookie").error=="cookie_store_format"\n')
            assert damaged.read_bytes() == b'{"Version":1,"Cookies":'
            if os.name == "posix":
                link = root / "symlink.json"
                link.symlink_to(snapshot)
                execute("cookie_bad_file", cookies(origin, link.name) +
                        'assert c.get("/cookie").error=="cookie_store_file"\n')
                snapshot.chmod(0o644)
                execute("cookie_bad_mode", setup + 'assert c.get("/cookie").error=="cookie_store_file"\n')
                snapshot.chmod(0o600)

            holder = compile_program("cookie_holder", setup + '''assert c.get("/cookie").ok()
show "LOCKED"
input()
assert c.close()
''')
            with subprocess.Popen([copied, holder], cwd=root, env=env, stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8") as child:
                try:
                    assert child.stdout.readline().strip() == "LOCKED"
                    locked = setup + 'assert c.get("/cookie").error=="cookie_store_locked"\n'
                    execute("cookie_locked", locked)
                    if reference:
                        execute("cookie_locked_reference", locked, engine=[reference, "net-run"])
                finally:
                    _, stderr = child.communicate("\n", timeout=10)
                assert child.returncode == 0 and not stderr, stderr

            if reference:
                execute("cookie_go_reads_native", setup + verify_loaded, engine=[reference, "net-run"])
                go_setup = cookies(origin, "go-cookie-state.json")
                execute("cookie_go_writes", go_setup + 'assert c.get("/persist").ok()\nassert c.close()\n',
                        engine=[reference, "net-run"])
                execute("cookie_native_reads_go", go_setup + verify_loaded)

            execute("cookie_expire", setup + 'assert c.get("/expire").ok()\nassert c.close()\n')
            assert json.loads(snapshot.read_bytes())["Cookies"] == []
            execute("cookie_after_expiry", setup + 'assert c.get("/cookie").text==""\nassert c.close()\n')
            assert not list(root.glob("*tripol-cookies-*"))

        # A Windows runner can occasionally exhaust the connection timeout
        # while establishing local TLS. Repeat only that transient outcome,
        # with a fresh launcher; never accept a timeout as certificate rejection.
        # An accepted untrusted certificate or any other result still fails.
        tls_retries = 0
        def tls_probe(name, url, expected, extra=None, show_response=False):
            nonlocal tls_retries
            body = ('show response.error\n'
                    if not show_response else
                    'if response.ok() {show response.protocol,response.text} else {show response.error}\n')
            source = f'import tripol.web\nrequest=web.secure_request("GET","{url}")\nassert request.timeout(30000)\nresponse=request.send()\n' + body
            attempts = 3 if os.name == "nt" else 1
            for attempt in range(attempts):
                result = execute(name, source, extra=extra, timeout=40)
                observed = result.stdout.strip()
                if observed == "timeout" and attempt + 1 < attempts:
                    tls_retries += 1
                    print(f"TLS probe {name}: timeout on attempt {attempt + 1}; retrying with a fresh launcher", file=sys.stderr, flush=True)
                    continue
                assert observed == expected, (name, attempt + 1, result)
                return

        with https2(root) as (origin, cert):
            tls_probe("untrusted", origin, "tls_certificate")
            tls_probe("trusted", origin, "HTTP/2.0 HTTP/2 via ALPN",
                      extra={"TRIPOL_CA_BUNDLE": str(cert)}, show_response=True)
            tls_probe("wrong_host", origin.replace("127.0.0.1", "localhost"), "tls_certificate",
                      extra={"TRIPOL_CA_BUNDLE": str(cert)})

        ipv6 = False
        if socket.has_ipv6:
            try:
                with endpoint(family=socket.AF_INET6) as (origin, _):
                    result = execute("ipv6", f'import tripol.web\nshow web.get("{origin}").text\n')
                    assert result.stdout.strip() == "OK", result
                    ipv6 = True
            except OSError as e:
                # Some CI machines disable the IPv6 loopback interface.
                if e.errno not in (97, 99, 10047, 10049):
                    raise
        return {"path_empty": True, "ipv4": True, "ipv6": ipv6, "http1": True, "http2_alpn": True,
                "certificate_rejected": True, "hostname_rejected": True, "tls_timeout_retries": tls_retries, "requests": jobs,
                "persistent_cookies": True, "reference_cookie_interoperability": reference is not None,
                "stress_connections": opened, "stress_reuse": reused, "stress_arena_growth_bytes": growth,
                "stress_peak_observed_combined_rss_kib": max(resident, default=None),
                "stress_wall_ms_including_compile": stress_ms}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=Path)
    parser.add_argument("launcher", type=Path)
    parser.add_argument("--stress", type=int, default=1000)
    parser.add_argument("--reference", type=Path, help="optional Go CLI for two-way cookie file compatibility")
    options = parser.parse_args()
    print(json.dumps(verify(options.compiler.resolve(), options.launcher.resolve(),
                            Path(__file__).resolve().parents[1] / "stdlib", options.stress,
                            options.reference.resolve() if options.reference else None)))
