"""End-to-end RFC 6455 handshake and framing on localhost."""
from base64 import b64encode
import http.client
import os
from pathlib import Path
from queue import Queue
import socket
import subprocess
import sys
import tempfile
from threading import Thread

from bootstrap import run
from development_stdlib import stage

PROGRAM = '''
import tripol.web
server=web.listen(0)
assert server.error==""
show server.port
wrong=server.websocket("/events",3000,"https://client.test")
assert not wrong.open() and wrong.error=="handshake"
protocols=string_list(["chat.v2","chat.v1"])
unsupported=server.websocket("/events",protocols,3000,"https://client.test")
assert not unsupported.open() and unsupported.error=="handshake"
session=server.websocket("/events",protocols,3000,"https://client.test")
assert session.open() and session.protocol=="chat.v2"
message=session.receive()
assert message.error=="" and message.text()=="東京"
assert session.send_text(message.text())
message=session.receive()
assert message.kind=="binary" and len(message.hex)==400
assert session.send_binary(message.hex)
ending=session.receive()
assert ending.kind=="close" and not session.open()
invalid=server.websocket("/events",3000,"https://client.test")
assert invalid.open()
assert invalid.receive().error=="protocol" and not invalid.open()
assert server.close()
show "WEB R3 WebSocket verified"
'''


def handshake(port, origin="https://client.test", protocol="", extra=b""):
    stream = socket.create_connection(("127.0.0.1",port),timeout=8)
    nonce = b64encode(b"the sample nonce").decode("ascii")  # RFC 6455 section 1.3
    headers = (
        "GET /events HTTP/1.1\r\nHost: loopback\r\nUpgrade: websocket\r\n"
        "Connection: keep-alive, Upgrade\r\nSec-WebSocket-Version: 13\r\n"
        f"Sec-WebSocket-Key: {nonce}\r\nOrigin: {origin}\r\n"
    )
    if protocol:
        headers += f"Sec-WebSocket-Protocol: {protocol}\r\n"
    stream.sendall((headers + "\r\n").encode() + extra)
    response = http.client.HTTPResponse(stream)
    response.begin()
    return stream, response


def encode_frame(op, data, final=True):
    mask = b"\x12\x34\x56\x78"
    head = bytes([op | (128 if final else 0)])
    if len(data) < 126:
        head += bytes([128 + len(data)])
    else:
        head += b"\xfe" + len(data).to_bytes(2, "big")
    return head + mask + bytes(byte ^ mask[i % 4] for i, byte in enumerate(data))


def read_frame(reader):
    first, length = reader.read(2)
    assert first & 128 and length < 128
    if length == 126:
        length = int.from_bytes(reader.read(2), "big")
    return first & 15, reader.read(length)


def verify(launcher,binary,work):
    with subprocess.Popen([launcher,binary],cwd=work,env=dict(os.environ,PATH=""),
                          stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding="utf-8") as process:
        port_result = Queue()
        reader = Thread(target=lambda: port_result.put(process.stdout.readline()),daemon=True)
        reader.start()
        try:
            port = int(port_result.get(timeout=15))
            stream, response = handshake(port,"https://invalid.test")
            with stream:
                assert response.status == 400
                response.read()
            stream, response = handshake(port, protocol="unknown")
            with stream:
                assert response.status == 400
                response.read()
            text = "東京".encode()
            stream, response = handshake(port, protocol="chat.v1, chat.v2", extra=encode_frame(1,text[:2],False))
            with stream, response.fp as frames:
                assert response.status == 101
                assert response.getheader("Sec-WebSocket-Accept") == "s3pPLMBiTxaQ9kYGzzhZRbK+xOo="
                assert response.getheader("Sec-WebSocket-Protocol") == "chat.v2"
                stream.sendall(encode_frame(9,b"ping"))
                assert read_frame(frames) == (10,b"ping")
                stream.sendall(encode_frame(0,text[2:]))
                assert read_frame(frames) == (1,text)
                payload = bytes(range(200))
                stream.sendall(encode_frame(2,payload))
                assert read_frame(frames) == (2,payload)
                stream.sendall(encode_frame(8,b"\x03\xe8"))
                assert read_frame(frames) == (8,b"\x03\xe8")
            stream, response = handshake(port)
            with stream, response.fp as frames:
                assert response.status == 101
                stream.sendall(b"\x81\x01x")  # A client frame must be masked.
                assert read_frame(frames) == (8,b"\x03\xea")
            stdout, stderr = process.communicate(timeout=10)
            assert process.returncode==0 and stdout.strip()=="WEB R3 WebSocket verified",(stdout,stderr)
        finally:
            if process.poll() is None:
                process.kill()


def main():
    compiler, launcher = (Path(value).resolve() for value in sys.argv[1:])
    with tempfile.TemporaryDirectory(prefix="tripol-rfc6455-") as directory:
        work=Path(directory)
        library=work/"stdlib"
        stage(library,("web",))
        source=work/"websocket.tri"
        source.write_text(PROGRAM,encoding="utf-8")
        for profile in ("compact","balanced","fast","debug"):
            binary=work/(profile+(".exe" if os.name=="nt" else ""))
            run([compiler,"build",source,"--stdlib",library,"--profile",profile,"-o",binary],cwd=work)
            verify(launcher,binary,work)
            print(profile+": WEB R3 WebSocket verified")


if __name__=="__main__":
    main()
