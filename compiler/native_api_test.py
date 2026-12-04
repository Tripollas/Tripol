"""Test selected API signatures separately from the import audit."""

from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import shutil
import ssl
import subprocess
from threading import Thread
import time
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

        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(length)
            if (self.path != "/parity" or self.headers.get_content_type() != "application/json"
                    or json.loads(body) != {"name": "TRIPOL", "nested": {"active": True}}):
                self.send_error(400)
                return
            body = b"json verified"
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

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


def local_tls(directory, openssl="openssl"):
    cert, key = directory / "localhost.pem", directory / "localhost.key"
    subprocess.run([openssl, "req", "-x509", "-newkey", "rsa:2048", "-nodes",
                    "-days", "1", "-subj", "/CN=127.0.0.1",
                    "-addext", "subjectAltName=IP:127.0.0.1", "-keyout", key, "-out", cert],
                   check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15)
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    tls.load_cert_chain(cert, key)
    return tls, cert


def interact_with_dialog(binary, directory, title, replacement=None):
    import ctypes
    from ctypes import wintypes

    user = ctypes.WinDLL("user32", use_last_error=True)
    user.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
    user.FindWindowW.restype = wintypes.HWND
    user.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user.GetDlgItem.argtypes = [wintypes.HWND, ctypes.c_int]
    user.GetDlgItem.restype = wintypes.HWND
    user.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    user.SendMessageTimeoutW.argtypes = [
        wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM,
        wintypes.UINT, wintypes.UINT, ctypes.POINTER(ctypes.c_size_t),
    ]
    user.SendMessageTimeoutW.restype = wintypes.LPARAM
    env = dict(os.environ, PATH="", TRIPOL_NO_UPDATE="1")
    with subprocess.Popen([binary], cwd=directory, env=env, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as child:
        try:
            deadline = time.monotonic() + 10
            hwnd = None
            while time.monotonic() < deadline and child.poll() is None:
                found = user.FindWindowW("#32770", title)
                owner = wintypes.DWORD()
                if found and user.GetWindowThreadProcessId(found, ctypes.byref(owner)) and owner.value == child.pid:
                    hwnd = found
                    break
                time.sleep(0.02)
            if hwnd is None:
                raise AssertionError(f"The test process did not open {title!r}")
            if replacement is not None:
                field = user.GetDlgItem(hwnd, 101)
                buffer = ctypes.create_unicode_buffer(replacement)
                response = ctypes.c_size_t()
                assert field and user.SendMessageTimeoutW(field, 0x000C, 0, ctypes.addressof(buffer),
                                                          2, 2000, ctypes.byref(response))
            # IDOK closes the form, IDYES responds to a confirmation dialog.
            assert user.PostMessageW(hwnd, 0x0111, 1 if replacement is not None else 6, 0)
            output, _ = child.communicate(timeout=5)
            assert child.returncode == 0, output
            return output.decode("utf-8").strip()
        finally:
            if child.poll() is None:
                child.kill()
                child.communicate(timeout=5)


def verify_apis(stage0, stage2, directory, extension, target, library):
    verified = {}
    # Keep native graphics regressions exercising the runtime without shipping
    # the retired standard library modules in installed distributions.
    legacy_library = directory / "legacy-stdlib"
    legacy_library.mkdir()
    for module in [*library.glob("*.tri"), *(library / "legacy").glob("*.tri")]:
        shutil.copy2(module, legacy_library / module.name)

    def build(name, code, signatures):
        source = directory / (name + ".tri")
        source.write_text(code, encoding="utf-8")
        binary = directory / (name + extension)
        libraries = legacy_library if name in {"desktop_events", "desktop_window"} else library
        native_build(stage2, source, binary, target, libraries)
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
for i in range(64) {
    assert random.int(-13,9)>=-13
    assert random.int(-13,9)<=9
    sample=random.unit()
    assert sample>=0.0 and sample<1.0
}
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

    _, binary = build("desktop_events", """import tripol.events
import tripol.game
import tripol.ui
import tripol.time
assert events.left()==37 and events.right()==39 and events.up()==38
assert events.down()==40 and events.escape()==27 and events.space()==32
assert events.mouse_x(64)==-1 and events.mouse_y(64)==-1
assert game.wait(0)==0
before=time.now_ns()
assert time.now_ns()>=before and unix_seconds()>0
if not events.pad_connected() {
    assert events.pad_buttons()==-1
    assert events.pad_axis(0)==-1 and events.pad_trigger(0)==-1
}
triangles=ints(0)
assert not game.gl_frame(triangles)
if platform_name()=="windows" {
    assert not game.running() and not game.key(1)
    assert game.close()
}
show "desktop no-window behavior"
""", ["events.left", "events.right", "events.up", "events.down", "events.escape", "events.space",
      "events.mouse_x", "events.mouse_y", "events.pad_connected", "events.pad_buttons",
      "events.pad_axis", "events.pad_trigger", "game.wait", "game.gl_frame"]
      + (["game.running", "game.key", "game.close"] if target == "windows" else []))
    assert run([binary], cwd=directory, isolated=True).strip() == "desktop no-window behavior"

    _, binary = build("desktop_ui_validation", 'import tripol.ui\nui.message("non-ASCII é","x")\n', [])
    result = invoke([binary], cwd=directory, isolated=True)
    assert result.returncode != 0 and "ASCII" in result.stdout

    if target == "linux":
        _, binary = build("desktop_ui_unavailable", 'import tripol.ui\nui.form("T","Entry","Ok")\n', [])
        result = invoke([binary], cwd=directory, isolated=True)
        assert result.returncode == 17 and "dialogs require Windows" in result.stdout

    if target == "windows":
        title = f"TRIPOL compiler CI {os.getpid()}"
        _, binary = build("desktop_window", f"""import tripol.game
import tripol.canvas
pixels=canvas.create(16,16)
canvas.clear(pixels,65280)
assert game.window("{title} window",128,128)
assert game.running()
assert game.present(pixels,16,16)
assert game.close()
show "presented frame"
""", ["game.window", "game.present"])
        assert run([binary], cwd=directory, isolated=True).strip() == "presented frame"
        _, binary = build("desktop_confirmation", f'import tripol.ui\nshow ui.confirm("{title} confirm","Confirm")\n',
                          ["ui.confirm"])
        assert interact_with_dialog(binary, directory, title+" confirm") == "true"
        _, binary = build("desktop_form", f'import tripol.ui\nshow ui.form("{title} form","Text","Accept")\n',
                          ["ui.form"])
        assert interact_with_dialog(binary, directory, title+" form", "self hosted") == "self hosted"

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
    download=http.download(url,"managed-download.bin",func(progress) {{
        assert progress.percent>=-1 and progress.percent<=100,"Invalid download progress"
        if progress.percent==100 {{show "managed download finished"}}
    }})
    assert download.ok(),"Managed download failed"
    group=http.group()
    left=async {{http.get(url)}}
    right=async {{http.request("GET",url)}}
    assert group.add(left) and group.add(right)
    responses=await group
    assert responses.size()==2 and responses[0].ok() and responses[1].text==response.text
    direct=await http.get(url)
    assert direct.text==response.text
    assert http.post(url,{{"name":"TRIPOL","nested":{{"active":true}}}}).text=="json verified"
    client=http.client()
    assert client.post(url,{{"name":"TRIPOL","nested":{{"active":true}}}}).text=="json verified"
    client.close()
    request=http.request("POST",url)
    assert request.json({{"name":"TRIPOL","nested":{{"active":true}}}})
    assert request.send().ok()
    secure=https.get(url)
    assert not secure.ok() and len(secure.error)>0
    show "managed HTTP and HTTPS scheme check"
}}
""", [
            "http.get", "http.Response.ok", "http.Response.header", "http.request",
            "http.Request.start", "http.Task.id", "http.Task.await",
            "http.download(string,string,func(Progress)->void)", "https.get(string)",
            "http.group", "http.TaskGroup.add", "http.TaskGroup.await",
            "http.post(string,json.Object)", "http.Client.post(string,json.Object)",
            "http.Request.json(json.Object)",
        ])
        assert run([binary], cwd=directory, isolated=True).strip() == "launcher_required"
        assert run([stage0, "net-run", binary], cwd=directory,
                   isolated=True).strip() == "managed download finished\nmanaged HTTP and HTTPS scheme check"
        assert (directory / "managed-download.bin").read_bytes() == b"bridge and sockets"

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
