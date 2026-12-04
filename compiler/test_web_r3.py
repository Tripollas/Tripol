"""Loopback integration tests for the development WEB R3 server."""
import http.client
import os
from pathlib import Path
from queue import Queue
import socket
import ssl
import subprocess
import sys
import tempfile
from threading import Thread

from bootstrap import run
from development_stdlib import stage
from native_api_test import local_tls

SOURCE = '''
import tripol.web
import tripol.json
import tripol.files

func home(request:web.Incoming)->web.ServerReply {
    return web.text_response("health:"+request.query)
}
func echo(request:web.Incoming)->web.ServerReply {
    assert request.cookie("theme")=="dark"
    output=json.object()
    output.set("text",request.body())
    result=web.json_response(output,201)
    assert result.header("Set-Cookie","seen=1; HttpOnly; SameSite=Lax")
    assert not result.header("X-Invalid","one\\r\\ntwo")
    assert not result.header("Content-Length","999")
    return result
}
func chunks(index:int)->string {
    if index==0 {return "first"}
    if index==1 {return "東京"}
    return ""
}
func stream(request:web.Incoming)->web.ServerReply {return web.stream_response(chunks)}
func file(request:web.Incoming)->web.ServerReply {return web.file_response("bytes.bin")}
func large(request:web.Incoming)->web.ServerReply {
    block="0123456789ABCDEF"
    repeat 9 {block+=block}
    return web.text_response(block)
}
func member(request:web.Incoming)->web.ServerReply {
    return web.text_response("member:"+request.param("id"))
}
func gate(request:web.Incoming)->bool {return request.path!="/private"}
store=web.sessions()
token=store.issue("",1)
assert len(token)==64 and store.get(token).found and store.get(token).value==""
assert store.revoke(token) and not store.get(token).found
assert store.issue("bad",0)==""
persistent=store.issue("sesión",60)
assert store.save("sessions.json")
assert find_bytes(files.read("sessions.json"),persistent)<0
restored=web.sessions()
assert restored.load("sessions.json") and restored.get(persistent).value=="sesión"
assert files.write_atomic("sessions.json","{}")==1
assert not restored.load("sessions.json") and restored.get(persistent).found
cookie=web.response()
assert cookie.cookie("session",token,max_age:20)
assert not cookie.cookie("session", "no;")
app=web.router()
assert app.use(gate)
assert app.route("GET","/health",home)
assert app.route("HEAD","/health",home)
assert app.route("POST","/echo",echo)
assert app.route("GET","/stream",stream)
assert app.route("GET","/asset",file)
assert app.route_template("GET","/members/:id",member)
assert not app.route_template("GET","/members/:id/:id",member)
assert app.route("GET","/members/static",home)
assert app.route("GET","/large",large)
assert not app.route("GET","/health",home)
server=web.listen(0)
assert server.error=="" and server.port>0
show server.port
repeat 12 {
    served=server.serve_once(app,5000)
    assert served.status>0
}
kept=server.serve(app,3)
assert kept.status==200 and kept.error==""
assert server.close()
invalid_tls=web.listen_tls(0,"missing.pem","localhost.key")
assert invalid_tls.error=="tls_certificate"
secure=web.listen_tls(0,"localhost.pem","localhost.key")
assert secure.error==""
show secure.port
served=secure.serve_once(app)
assert served.status==200 and served.error==""
assert secure.close()
show "WEB R3 verified"
'''


def request(port, method, path, body=None, headers=None):
    client = http.client.HTTPConnection("127.0.0.1", port, timeout=8)
    try:
        client.request(method, path, body=body, headers=headers or {})
        response = client.getresponse()
        return response.status, response.read(), dict(response.getheaders())
    finally:
        client.close()


def raw_request(port, *parts):
    with socket.create_connection(("127.0.0.1", port), 8) as stream:
        for part in parts:
            stream.sendall(part)
        response = http.client.HTTPResponse(stream)
        response.begin()
        return response.status, response.read()


def serve(launcher, binary, cwd):
    env = dict(os.environ, PATH="", TRIPOL_NO_UPDATE="1")
    with subprocess.Popen([launcher, binary], cwd=cwd, env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, encoding="utf-8") as process:
        ready = Queue()
        start = Thread(target=lambda: ready.put(process.stdout.readline()), daemon=True)
        start.start()
        try:
            message = ready.get(timeout=15)
            assert message, process.stderr.read()
            port = int(message)
            assert request(port, "GET", "/health?source=probe")[:2] == (200, b"health:source=probe")
            status, payload, headers = request(port, "POST", "/echo", "東京".encode(), {"Cookie": "mode=1; theme=dark"})
            assert status == 201 and payload.decode() == '{"text":"東京"}' and "HttpOnly" in headers["Set-Cookie"]
            response = request(port, "HEAD", "/health")
            assert response[:2] == (200, b"") and response[2]["Content-Length"] == "7"
            assert request(port, "GET", "/private")[0] == 403
            assert request(port, "GET", "/absent")[0] == 404
            assert raw_request(port, b"GET /health HTTP/1.1\r\n", b"Host: localhost\r\n\r\n")[0] == 200
            assert raw_request(port, b"POST /echo HTTP/1.1\r\nHost: test\r\nContent-Length: 0\r\nContent-Length: 0\r\n\r\n")[0] == 400
            assert raw_request(port, b"POST /echo HTTP/1.1\r\nHost: test\r\nTransfer-Encoding: chunked\r\n\r\n")[0] == 400
            assert raw_request(port, b"POST /echo HTTP/1.1\r\nHost: test\r\nContent-Length: 9000\r\n\r\n")[0] == 413
            assert raw_request(port, b"GET /health HTTP/1.1\r\n\r\n")[0] == 400
            status, text, headers = request(port, "GET", "/stream")
            assert status == 200 and text.decode() == "first東京" and headers["Transfer-Encoding"] == "chunked"
            assert request(port, "GET", "/asset")[:2] == (200, b"\x00\x01\xff")
            with socket.create_connection(("127.0.0.1", port), 8) as stream:
                # Pipeline two requests to exercise the buffer across HTTP messages.
                stream.sendall(b"GET /members/abc%20def HTTP/1.1\r\nHost: test\r\n\r\n"
                               b"GET /members/static HTTP/1.1\r\nHost: test\r\n\r\n"
                               b"GET /large HTTP/1.1\r\nHost: test\r\nConnection: close\r\n\r\n")
                chunks = []
                while payload := stream.recv(4096):
                    chunks.append(payload)
                first, second, third = b"".join(chunks).split(b"HTTP/1.1 ")[1:]
                assert b"Connection: keep-alive" in first and first.endswith(b"member:abc%20def"), first
                assert b"Connection: keep-alive" in second and second.endswith(b"health:"), second
                headers, body = third.split(b"\r\n\r\n", 1)
                assert b"Connection: close" in headers and b"Content-Length: 8192" in headers
                assert body == b"0123456789ABCDEF" * 512
            ssl_ready = Queue()
            Thread(target=lambda: ssl_ready.put(process.stdout.readline()), daemon=True).start()
            tls_port = int(ssl_ready.get(timeout=10))
            context = ssl.create_default_context(cafile=str(cwd / "localhost.pem"))
            client = http.client.HTTPSConnection("127.0.0.1", tls_port, timeout=8, context=context)
            try:
                client.request("GET", "/health?tls=direct")
                response = client.getresponse()
                assert response.status == 200 and response.read() == b"health:tls=direct"
            finally:
                client.close()
            text, issues = process.communicate(timeout=10)
            assert process.returncode == 0 and text.strip() == "WEB R3 verified", (text, issues)
        finally:
            if process.poll() is None:
                process.kill()


def main():
    compiler, launcher = (Path(value).resolve() for value in sys.argv[1:])
    with tempfile.TemporaryDirectory(prefix="tripol-web-r3-") as tmp:
        work = Path(tmp)
        local_tls(work, os.environ.get("TRIPOL_TEST_OPENSSL", "openssl"))
        (work / "bytes.bin").write_bytes(b"\x00\x01\xff")
        libraries = work / "stdlib"
        stage(libraries, ("web",))
        source = work / "server.tri"
        source.write_text(SOURCE, encoding="utf-8")
        for profile in ("compact", "balanced", "fast", "debug"):
            binary = work / (profile + (".exe" if os.name == "nt" else ""))
            run([compiler, "build", source, "--stdlib", libraries, "--profile", profile, "-o", binary], cwd=work)
            serve(launcher, binary, work)
            print(profile + ": WEB R3 verified")


if __name__ == "__main__":
    main()
