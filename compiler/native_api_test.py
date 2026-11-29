"""Test selected API signatures separately from the import audit."""

from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

from bootstrap import invoke, native_build, run


@contextmanager
def http_endpoint():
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
        worker = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
        worker.start()
        try:
            yield server.server_port
        finally:
            server.shutdown()
            worker.join()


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

    return {
        "unique_signatures": len({name for signatures in verified.values() for name in signatures}),
        "cases": verified,
        "managed_http_launcher": "explicit Stage 0 net-run",
    }
