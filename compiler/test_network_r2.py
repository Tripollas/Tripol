"""Exercise persistent native connections without external DNS or servers."""
import os
from pathlib import Path
import sys
import tempfile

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


def main():
    compiler, launcher = (Path(value).resolve() for value in sys.argv[1:])
    with tempfile.TemporaryDirectory(prefix="tripol-network-r2-") as tmp:
        work = Path(tmp)
        library = work / "stdlib"
        stage(library, ("network",))
        source = work / "network.tri"
        source.write_text("\n".join(f'{line}, "NETWORK line {i}"' if line.startswith("assert ") else line
                                    for i, line in enumerate(SOURCE.splitlines(), 1)), encoding="utf-8")
        for profile in ("compact", "balanced", "fast", "debug"):
            binary = work / (profile + (".exe" if os.name == "nt" else ""))
            run([compiler, "build", source, "--stdlib", library, "--profile", profile, "-o", binary], cwd=work)
            actual = run([launcher, binary], cwd=work, isolated=True).strip()
            assert actual == "NETWORK R2 verified", (profile, actual)
            print(profile + ": " + actual)


if __name__ == "__main__":
    main()
