"""Exercise persistent native connections without external DNS or servers."""
import os
import socket
import struct
from pathlib import Path
import sys
import tempfile
from threading import Event, Thread

from bootstrap import run
from development_stdlib import stage

SOURCE = '''
import tripol.network
lookup=network.resolve_async("localhost")
numeric=network.resolve_async("127.0.0.1")
assert lookup.error=="" and numeric.error==""
result=lookup.wait()
assert result.error=="" and result.addresses.size()>0
assert numeric.wait().addresses.contains("127.0.0.1")
assert numeric.poll().error=="closed"
cancelled=network.resolve_async("localhost")
assert cancelled.cancel() and cancelled.poll().error=="cancelled"
assert network.resolve_async("localhost",0).poll().error=="invalid_timeout"
remote=network.resolve_async("full.tripol.test.",timeout:2000,nameserver:DNS_SERVER)
partial=network.resolve_async("partial.tripol.test.",timeout:500,nameserver:DNS_SERVER)
assert remote.error=="" and partial.error==""
resolved=remote.wait()
assert resolved.error=="" and resolved.addresses.contains("192.0.2.44")
assert resolved.addresses.contains("2001:db8::44")
limited=partial.wait()
assert limited.error=="" and limited.addresses.contains("192.0.2.44") and limited.addresses.size()==1
assert network.resolve_async("example.com",nameserver:"invalid").error=="invalid_nameserver"
names=network.resolve("localhost")
assert names.error=="" and names.addresses.size()>0
assert network.connect("localhost",1).error=="invalid_address"
server=network.listen(0)
assert server.open() and server.port>0
assert server.try_accept().error=="pending"
assert server.accept(2).error=="timeout"
client=network.connect_start("127.0.0.1",server.port)
assert client.wait(2000)
assert client.keep_alive() and client.no_delay() and client.no_delay(false)
peer=server.accept(2000)
assert peer.open()
assert client.send_hex("00ff01").sent==3
observed=""
while len(observed)<6 {
    part=peer.receive(1,2000)
    assert part.ok() and not part.eof
    observed+=part.hex
}
assert observed=="00ff01"
assert client.send_all("東京").sent==6
raw=""
while len(raw)<12 {
    part=peer.receive(1,2000)
    assert part.ok() and not part.eof
    raw+=part.hex
}
assert network.decode_text(raw)=="東京"
assert network.decode_text("00")=="" and network.decode_text("c080")==""
assert peer.receive(1,2).error=="timeout"
assert peer.send_all("response").sent==8
assert client.shutdown_write()
assert peer.receive(16,2000).eof
raw=""
while len(raw)<16 {
    part=client.receive(8,2000)
    assert part.ok() and not part.eof
    raw+=part.hex
}
assert network.decode_text(raw)=="response"
assert peer.close() and client.close() and server.close()
assert client.read().error=="closed"
udp=network.bind_datagram(0)
origin=network.bind_datagram(0)
assert udp.open() and origin.open()
assert udp.read().error=="pending"
assert udp.receive(2).error=="timeout"
assert origin.send_hex("127.0.0.1",udp.port,"00FF01").sent==3
packet=udp.receive(2000)
assert packet.error=="" and packet.hex=="00ff01" and packet.address=="127.0.0.1" and packet.port==origin.port
assert udp.send(packet.address,packet.port,"東京").sent==6
assert origin.receive(2000).text()=="東京"
assert origin.send("127.0.0.1",udp.port,"").error==""
empty=udp.receive(2000)
assert empty.error=="" and empty.length==0 and empty.port==origin.port
assert origin.close() and udp.close()
show "NETWORK R2 verified"
'''


def dns_fixture(sock, stop):
    """Answer A and AAAA over real UDP. Deliberately drop one address family."""
    sock.settimeout(0.2)
    while not stop.is_set():
        try:
            query, source = sock.recvfrom(512)
        except TimeoutError:
            continue
        identifier = query[:2]
        end = 12
        while query[end]:
            end += 1 + query[end]
        question = query[12:end + 5]
        name = query[12:end].lower()
        qtype = struct.unpack("!H", question[-4:-2])[0]
        if qtype == 1:
            address = socket.inet_aton("192.0.2.44")
        elif qtype == 28 and name.startswith(b"\x04full"):
            address = socket.inet_pton(socket.AF_INET6, "2001:db8::44")
        else:
            continue
        header = identifier + struct.pack("!HHHHH", 0x8180, 1, 1, 0, 0)
        answer = b"\xc0\x0c" + struct.pack("!HHIH", qtype, 1, 60, len(address)) + address
        sock.sendto(header + question + answer, source)

def main():
    compiler, launcher = (Path(value).resolve() for value in sys.argv[1:])
    with tempfile.TemporaryDirectory(prefix="tripol-network-r2-") as tmp, socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as dns:
        work = Path(tmp)
        library = work / "stdlib"
        stage(library, ("network",))
        dns.bind(("127.0.0.1", 0))
        stop = Event()
        worker = Thread(target=dns_fixture, args=(dns, stop))
        worker.start()
        try:
            source = work / "network.tri"
            program = SOURCE.replace("DNS_SERVER", f'"127.0.0.1:{dns.getsockname()[1]}"')
            source.write_text("\n".join(f'{line}, "NETWORK line {i}"' if line.startswith("assert ") else line
                                        for i, line in enumerate(program.splitlines(), 1)), encoding="utf-8")
            for profile in ("compact", "balanced", "fast", "debug"):
                binary = work / (profile + (".exe" if os.name == "nt" else ""))
                run([compiler, "build", source, "--stdlib", library, "--profile", profile, "-o", binary], cwd=work)
                actual = run([launcher, binary], cwd=work, isolated=True).strip()
                assert actual == "NETWORK R2 verified", (profile, actual)
                print(profile + ": " + actual)
        finally:
            stop.set()
            worker.join(3)


if __name__ == "__main__":
    main()
