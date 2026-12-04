"""Exercise native SYSTEM R2 against the local operating system."""
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile

from bootstrap import run
from development_stdlib import stage

SOURCE = '''
import tripol.system
assert system.os()==system.platform()
assert system.architecture()=="x86_64"
assert system.cwd()!="" and system.executable()!=""
assert system.env("TRIPOL_SYSTEM_TEST")=="present"
who=system.identity()
assert who.hostname!="" and who.username!="" and who.release!=""
assert who.hostname==system.hostname() and who.username==system.username()
assert system.temp_dir()!="" and system.home_dir()!=""
assert system.uptime()>0
cpu=system.cpu(40)
assert cpu.valid() and cpu.cores>0 and cpu.usage<=100.0 and cpu.sample_ms==40
assert not system.cpu(1).valid()
memory=system.ram()
assert memory.valid() and memory.total==memory.used()+memory.available
assert memory.usage()>=0.0 and memory.usage()<=100.0
volumes=system.disks()
assert volumes.size()>0
for d in volumes {
    assert d.name!="" and d.mount!="" and d.total>0
    assert d.free>=d.available and d.used()+d.free==d.total
}
hw=system.hardware()
assert hw.vendor!="" and hw.logical_cores==cpu.cores and hw.page_size>=4096
detail=system.memory_details()
assert detail.page_size==hw.page_size and detail.cached>=0 and detail.commit_limit>0 and detail.committed>0
current_disk=system.disk_space(".")
assert current_disk.total>0 and current_disk.total>current_disk.available
assert system.disk_space("").total==-1
show who.hostname
show memory.total
show "SYSTEM R2 verified"
'''


def main():
    compiler, launcher = (Path(arg).resolve() for arg in sys.argv[1:])
    expected_memory = None
    if Path("/proc/meminfo").exists():
        expected_memory = int(Path("/proc/meminfo").read_text().splitlines()[0].split()[1]) * 1024
    with tempfile.TemporaryDirectory(prefix="tripol-system-") as directory:
        directory = Path(directory)
        libraries = directory / "stdlib"
        stage(libraries, ("system",))
        source = directory / "system.tri"
        source.write_text(SOURCE, encoding="utf-8")
        for profile in ("compact", "balanced", "fast", "debug"):
            binary = directory / (profile + (".exe" if os.name == "nt" else ""))
            run([compiler, "build", source, "--stdlib", libraries, "--profile", profile, "-o", binary], cwd=directory)
            env = dict(os.environ, PATH="", TRIPOL_SYSTEM_TEST="present")
            result = subprocess.run([launcher, binary], cwd=directory, env=env, encoding="utf-8",
                                    capture_output=True, timeout=30)
            assert result.returncode == 0, (profile, result.stdout, result.stderr)
            host, total, marker = result.stdout.splitlines()
            assert host.casefold() == socket.gethostname().split(".")[0].casefold(), host
            if expected_memory is not None:
                assert int(total) == expected_memory
            assert marker == "SYSTEM R2 verified"
            print(profile + ": " + marker)


if __name__ == "__main__":
    main()
