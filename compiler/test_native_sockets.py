"""Verify native UDP and TCP with local sockets and an empty runtime PATH."""

import argparse
from contextlib import ExitStack
import json
import os
from pathlib import Path
import socket
import socketserver
import struct
import subprocess
import tempfile
from threading import Thread

from bootstrap import run


class Datagram(socketserver.BaseRequestHandler):
    def handle(self):
        data, sock = self.request
        if data != b"drop":
            sock.sendto(data, self.client_address)


class Stream(socketserver.BaseRequestHandler):
    def handle(self):
        with self.request.makefile("rb") as reader:
            incoming = reader.read(9000)
        value = b"x" * 8193 if incoming == b"oversized" else b"utf8:" + incoming
        for off in range(0, len(value), 524):
            self.request.sendall(value[off:off + 524])


def start(stack, server_type, handler, address):
    server = stack.enter_context(server_type((address, 0), handler))
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    stack.callback(worker.join, 5)
    stack.callback(server.shutdown)
    return server.server_address[1]


class IPv6UDP(socketserver.UDPServer):
    address_family = socket.AF_INET6


class IPv6TCP(socketserver.TCPServer):
    address_family = socket.AF_INET6


class Reset(socketserver.BaseRequestHandler):
    def handle(self):
        layout = "hh" if os.name == "nt" else "ii"
        self.request.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack(layout, 1, 0))


class ResetTCP(socketserver.TCPServer):
    def shutdown_request(self, request):
        self.close_request(request)


PROGRAM = r"""
import tripol.network

struct Flag {started:bool}

assert network.datagram("not-a-number",UDP_PORT,"data").wait().error=="invalid_address", "invalid address"
assert network.datagram_hex("127.0.0.1",UDP_PORT,"zz").wait().error=="invalid_data", "invalid hexadecimal input"
none=network.datagram("127.0.0.1",UDP_PORT,"drop",150)
flag=Flag(false)
scheduler=async {flag.started=true;1}
assert none.wait().error=="timeout", "packet loss deadline"
assert flag.started and (await scheduler)==1, "cooperative wait"
cancel=network.datagram("127.0.0.1",UDP_PORT,"drop",5000)
assert cancel.cancel(), "cancel request"
assert cancel.wait().error=="canceled", "cancel result"
assert cancel.poll().error=="closed", "collected task closed"
abandon=network.datagram("127.0.0.1",UDP_PORT,"drop",5000)
assert abandon.close(), "abandon request"
assert abandon.poll().error=="closed", "abandoned task closed"
assert network.datagram_hex("127.0.0.1",UDP_PORT,"0001ff").wait().data=="0001ff", "binary UDP round trip"
empty=network.datagram("127.0.0.1",UDP_PORT,"").wait()
assert empty.ok() and empty.data=="", "empty UDP datagram"
assert network.tcp("127.0.0.1",TCP_PORT,"東京").wait().data=="utf8:東京", "TCP UTF-8 response"
assert network.tcp("127.0.0.1",TCP_PORT,"oversized").wait().error=="data_limit", "TCP response limit"
refusal=network.tcp("127.0.0.1",CLOSED_PORT,"closed",6000).wait()
show refusal.error
assert refusal.error=="connect" REFUSAL_ALTERNATIVE,"refused TCP connection"
reset=network.tcp("127.0.0.1",RESET_PORT,"interrupted").wait()
assert reset.error=="connect" or reset.error=="send" or reset.error=="shutdown" or reset.error=="receive","TCP reset"
IPV6_TEST
repeat ROUNDS {
 scratch {
  queue=list([network.datagram("127.0.0.1",UDP_PORT,"echo")])
  repeat 7 {
   queue.add(network.datagram("127.0.0.1",UDP_PORT,"echo"))
  }
  for index in range(queue.size()) {
   reply=queue[index].wait()
   assert reply.ok() and reply.data=="echo", "concurrent UDP reply"
  }
 }
}
show "native sockets verified"
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=Path)
    parser.add_argument("launcher", type=Path)
    parser.add_argument("--rounds", type=int, default=250)
    options = parser.parse_args()
    assert options.rounds > 0
    with tempfile.TemporaryDirectory(prefix="tripol-native-sockets-") as path, ExitStack() as fixtures:
        directory = Path(path)
        udp = start(fixtures, socketserver.UDPServer, Datagram, "127.0.0.1")
        tcp = start(fixtures, socketserver.TCPServer, Stream, "127.0.0.1")
        reset = start(fixtures, ResetTCP, Reset, "127.0.0.1")
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as closed:
            closed.bind(("127.0.0.1", 0))
            closed_port = closed.getsockname()[1]
        ipv6 = False
        ipv6_code = ""
        if socket.has_ipv6:
            try:
                udp6 = start(fixtures, IPv6UDP, Datagram, "::1")
                tcp6 = start(fixtures, IPv6TCP, Stream, "::1")
            except OSError:
                pass
            else:
                ipv6 = True
                ipv6_code = f'assert network.datagram("::1",{udp6},"IPv6").wait().data=="IPv6"\n'
                ipv6_code += f'assert network.tcp("::1",{tcp6},"IPv6").wait().data=="utf8:IPv6"'
        program = PROGRAM.replace("IPV6_TEST", ipv6_code).replace("UDP_PORT", str(udp)).replace("TCP_PORT", str(tcp))
        program = program.replace("CLOSED_PORT", str(closed_port)).replace("ROUNDS", str(options.rounds))
        program = program.replace("RESET_PORT", str(reset))
        # A refused loopback connect can surface after the client deadline on Windows.
        alternate = 'or refusal.error=="timeout"' if os.name == "nt" else ''
        program = program.replace("REFUSAL_ALTERNATIVE", alternate)
        source = directory / "sockets.tri"
        source.write_text(program, encoding="utf-8")
        binary = directory / ("sockets.exe" if os.name == "nt" else "sockets")
        library = Path(__file__).resolve().parents[1] / "stdlib"
        run([options.compiler.resolve(), "build", source, "--stdlib", library, "-o", binary], cwd=directory)
        run_env = dict(os.environ, PATH="", TRIPOL_NO_UPDATE="1")
        result = subprocess.run([options.launcher.resolve(), binary], cwd=directory, env=run_env,
                                stdin=subprocess.DEVNULL, capture_output=True, timeout=45, text=True)
        lines = result.stdout.splitlines()
        assert result.returncode == 0 and len(lines) == 2 and lines[1] == "native sockets verified", (
            result.returncode, result.stdout, result.stderr)
        print(json.dumps(dict(path_empty=True, ipv4=True, ipv6=ipv6, packets=options.rounds * 8,
                              binary=True, udp_loss=True, tcp_eof=True, tcp_limit=True,
                              cancel=True, cooperative_wait=True, tcp_reset=True, closed_port_result=lines[0])))


if __name__ == "__main__":
    main()
