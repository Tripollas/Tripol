"""Test selected API signatures separately from the import audit."""

from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
import ssl
import subprocess
from threading import Thread
from unittest.mock import patch

from bootstrap import invoke, native_build, run


@contextmanager
def http_endpoint(tls=None):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path != "/parity":
                self.send_error(404)
                return
            body = b"bridge and sockets"
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Parity", "verified")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_args):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        if tls:
            server.socket = tls.wrap_socket(server.socket, server_side=True)
        worker = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
        worker.start()
        try:
            yield server.server_port
        finally:
            server.shutdown()
            worker.join()


def local_tls(directory):
    cert, key = directory / "localhost.pem", directory / "localhost.key"
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
                    "-days", "1", "-subj", "/CN=127.0.0.1",
                    "-addext", "subjectAltName=IP:127.0.0.1", "-keyout", key, "-out", cert],
                   check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15)
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    tls.load_cert_chain(cert, key)
    return tls, cert


def verify_apis(stage0, stage2, directory, extension, target, library):
    verified = {}

    def build(name, code, signatures):
        source = directory / (name + ".tri")
        source.write_text(code, encoding="utf-8")
        binary = directory / (name + extension)
        native_build(stage2, source, binary, target, library)
        verified[name] = signatures
        return source, binary

    source, binary = build("process_and_data", """import tripol.atomic
import tripol.audio
import tripol.crypto
import tripol.env
import tripol.process
import tripol.random
import tripol.io
import tripol.files
assert env.get("TRIPOL_NO_UPDATE")=="1"
assert env.get("TRIPOL_SELF_TEST_ABSENT_ENTRY")==""
assert process.id()>0
assert process.platform()==platform_name()
assert files.write("platform.txt","a")==1
assert files.append("platform.txt","b")==1
assert files.read("platform.txt")=="ab"
payload=ints(3)
payload[0]=0;payload[1]=255;payload[2]=1
assert io.write("platform.bin",payload)==3
copy=io.read("platform.bin",3)
assert len(copy)==3 and copy[1]==255
values=ints(3)
assert atomic.load(values,1)==0
assert atomic.exchange(values,1,5)==0
assert atomic.add(values,1,-2)==3
assert atomic.compare_exchange(values,1,3,42)
assert not atomic.compare_exchange(values,1,3,10)
assert atomic.load(values,1)==42 and atomic.load(values,2)==0
assert crypto.sha256_text("abc")=="ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
empty=ints(0)
assert crypto.sha256(empty)=="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
assert len(crypto.sha256_bytes(empty))==32
tone=audio.square_wave(500,4,8000)
wave=audio.wav_mono(tone,8000)
assert len(wave)==108 and wave[0]==82 and wave[40]==64
assert audio.save_wav("platform.wav",tone,8000)==108
assert audio.playback_supported()==(process.platform()=="windows")
random.seed(42)
first=random.int(0,1000000)
second=random.unit()
random.reset()
assert random.int(0,1000000)==first and random.unit()==second
generator=random.generator(42)
assert generator.int(0,1000000)==first and generator.unit()==second
generator.reset()
assert generator.int(0,1000000)==first
generator.seed(42)
assert generator.int(0,1000000)==first
show first,second,random.unit(42)
""", [
        "atomic.load", "atomic.exchange", "atomic.add", "atomic.compare_exchange",
        "audio.square_wave", "audio.wav_mono", "audio.save_wav", "audio.playback_supported",
        "crypto.sha256_text", "crypto.sha256", "crypto.sha256_bytes", "env.get",
        "process.id", "process.platform", "files.write", "files.append", "files.read",
        "io.write", "io.read", "random.seed", "random.int", "random.unit()", "random.unit(int)",
        "random.reset", "random.generator", "random.Generator.int", "random.Generator.unit",
        "random.Generator.reset", "random.Generator.seed",
    ])
    reference = run([stage0, "run", source], cwd=directory)
    assert run([binary], cwd=directory, isolated=True) == reference

    for name, code, expected in (
        ("atomic_bounds", "show atomic.load(values,-1)", 11),
        ("atomic_overflow", "atomic.exchange(values,0,9223372036854775807);show atomic.add(values,0,1)", 10),
    ):
        _, binary = build(name, "import tripol.atomic\nvalues=ints(1)\n"+code+"\n", [])
        assert invoke([binary], cwd=directory, isolated=True).returncode == expected

    thread_source = """import tripol.thread
assert thread.supported()==(platform_name()=="windows")
assert thread.sleep(0)==0
show "thread support"
"""
    if target == "windows":
        thread_source += """values=ints(3)
values[0]=11;values[1]=-4;values[2]=8
assert thread.sum(values)==15
values[0]=9223372036854775807;values[1]=1
raised=0
try {thread.sum(values)} catch code {raised=code}
assert raised==10
"""
    signatures = ["thread.supported", "thread.sleep"]
    if target == "windows":
        signatures.append("thread.sum")
    _, binary = build("thread_api", thread_source, signatures)
    assert run([binary], cwd=directory, isolated=True).strip() == "thread support"
    if target == "linux":
        _, binary = build("thread_error", "import tripol.thread\nvalues=ints(0)\nshow thread.sum(values)\n", [])
        result = invoke([binary], cwd=directory, isolated=True)
        assert result.returncode == 16 and "native thread unavailable" in result.stdout

    with http_endpoint() as port:
        url = f"http://127.0.0.1:{port}/parity"
        _, binary = build("raw_http", f"""import tripol.http
import tripol.network
assert network.ipv4(127,0,0,1)==network.loopback()
raw=http.get_raw(network.loopback(),{port},"127.0.0.1","/parity")
assert http.status(raw)==200
assert http.body(raw)=="bridge and sockets"
assert http.parse_response("invalid").error=="invalid_response"
show "raw HTTP"
""", [
            "network.ipv4", "network.loopback", "network.exchange",
            "http.get_raw", "http.status", "http.body", "http.parse_response",
        ])
        assert run([binary], cwd=directory, isolated=True).strip() == "raw HTTP"

        _, binary = build("hosted_http", f"""import tripol.http
import tripol.https
url="{url}"
response=http.get(url)
if response.error=="launcher_required" {{show response.error}}
else {{
    assert response.ok() and response.text=="bridge and sockets"
    assert response.header("X-Parity")=="verified"
    task=http.request("GET",url).start()
    assert task.id()>0 and task.await().text==response.text
    secure=https.get(url)
    assert not secure.ok() and len(secure.error)>0
    show "managed HTTP and HTTPS scheme check"
}}
""", [
            "http.get", "http.Response.ok", "http.Response.header", "http.request",
            "http.Request.start", "http.Task.id", "http.Task.await", "https.get(string)",
        ])
        assert run([binary], cwd=directory, isolated=True).strip() == "launcher_required"
        assert run([stage0, "net-run", binary], cwd=directory,
                   isolated=True).strip() == "managed HTTP and HTTPS scheme check"

    tls_verified = []
    if target == "linux":
        # The generated certificate is trusted only by one child process
        # through its own SSL_CERT_FILE. The host trust store stays untouched.
        tls, cert = local_tls(directory)
        with http_endpoint(tls) as port:
            _, binary = build("hosted_https", f"""import tripol.https
response=https.get("https://127.0.0.1:{port}/parity")
if response.ok() {{show response.text}} else {{show "certificate rejected",len(response.error)>0}}
""", ["https.get(string)"])
            argv = [stage0, "net-run", binary]
            assert run(argv, cwd=directory, isolated=True).strip() == "certificate rejected true"
            with patch.dict(os.environ, SSL_CERT_FILE=str(cert)):
                assert run(argv, cwd=directory, isolated=True).strip() == "bridge and sockets"
            tls_verified = ["untrusted certificate rejected", "explicitly trusted certificate accepted"]

    return {
        "managed_https_tls": tls_verified,
        "unique_signatures": len({name for signatures in verified.values() for name in signatures}),
        "cases": verified,
        "managed_http_launcher": "explicit Stage 0 net-run",
    }
