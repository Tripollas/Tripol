"""Exercise the generated Discord bridge client using private local pipes."""

import os
from pathlib import Path
import struct
import subprocess
import tempfile
from threading import Thread
import time

from bootstrap import native_build


def read_exact(pipe, size):
    data = pipe.read(size)
    if len(data) != size:
        raise EOFError("client closed the request pipe in the middle of a frame")
    return data


def bridge_worker(read_fd, write_fd, errors, transactions):
    try:
        with os.fdopen(read_fd, "rb") as requests, os.fdopen(write_fd, "wb") as replies:
            for operation, arguments, response in transactions:
                actual, *sizes = struct.unpack("<IIII", read_exact(requests, 16))
                assert actual == operation, (actual, operation)
                assert sizes == [len(value) for value in arguments]
                assert [read_exact(requests, size) for size in sizes] == arguments
                replies.write(struct.pack("<I", len(response)))
                replies.write(response)
                replies.flush()
    except Exception as error:
        errors.append(error)


def run_bridge(binary, transactions):
    read_request, write_request = os.pipe()
    read_response, write_response = os.pipe()
    env = dict(os.environ, PATH="", TRIPOL_NO_UPDATE="1")
    errors = []
    with tempfile.TemporaryFile() as stdout:
        if os.name == "nt":
            import msvcrt

            outgoing = msvcrt.get_osfhandle(write_request)
            incoming = msvcrt.get_osfhandle(read_response)
            env.update(TRIPOL_DISCORD_WRITE=f"{outgoing:016x}", TRIPOL_DISCORD_READ=f"{incoming:016x}")
            startup = subprocess.STARTUPINFO()
            startup.lpAttributeList = {"handle_list": [outgoing, incoming]}
            os.set_handle_inheritable(outgoing, True)
            os.set_handle_inheritable(incoming, True)
            child = subprocess.Popen([binary], env=env, startupinfo=startup, close_fds=True,
                                     stdin=subprocess.DEVNULL, stdout=stdout, stderr=subprocess.STDOUT)
        else:
            import fcntl

            # The native ABI expects descriptors 3 and 4. Move sources above
            # that range before duplicating them so the actions cannot alias.
            outgoing = fcntl.fcntl(write_request, fcntl.F_DUPFD_CLOEXEC, 10)
            incoming = fcntl.fcntl(read_response, fcntl.F_DUPFD_CLOEXEC, 10)
            log = fcntl.fcntl(stdout.fileno(), fcntl.F_DUPFD_CLOEXEC, 10)
            env["TRIPOL_DISCORD_PIPE"] = "1"
            try:
                child = os.posix_spawn(binary, [binary], env, file_actions=[
                    (os.POSIX_SPAWN_DUP2, outgoing, 3),
                    (os.POSIX_SPAWN_DUP2, incoming, 4),
                    (os.POSIX_SPAWN_DUP2, log, 1),
                    (os.POSIX_SPAWN_DUP2, log, 2),
                ])
            finally:
                for fd in (outgoing, incoming, log):
                    os.close(fd)
        os.close(write_request)
        os.close(read_response)
        worker = Thread(target=bridge_worker, args=(read_request, write_response, errors, transactions), daemon=True)
        worker.start()
        if os.name == "nt":
            try:
                status = child.wait(timeout=10)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait(timeout=5)
                raise
        else:
            deadline = time.monotonic() + 10
            while True:
                result, raw_status = os.waitpid(child, os.WNOHANG)
                if result:
                    status = os.waitstatus_to_exitcode(raw_status)
                    break
                if time.monotonic() >= deadline:
                    os.kill(child, 9)
                    os.waitpid(child, 0)
                    raise TimeoutError("Discord bridge fixture did not exit")
                time.sleep(0.01)
        worker.join(timeout=2)
        if errors:
            raise errors[0]
        assert not worker.is_alive(), "local bridge fixture did not receive all frames"
        stdout.seek(0)
        output = stdout.read().decode("utf-8")
        assert status == 0 and output.strip() == "Discord adapter", (status, output)


def verify_discord_adapter(stage, directory, extension, target, library):
    source = directory / "discord-bridge.tri"
    binary = directory / ("discord-bridge" + extension)
    source.write_text(r"""assert gw_host_start("{\"op\":2}")=="1"
assert gw_host_poll()=="{\"t\":\"READY\"}"
scratch {assert bot_slot_set(1,"local test")}
assert bot_slot_get(1)=="local test"
assert discord_request("/api/v10/local","fixture","{}")=="legacy"
assert discord_rest(1,"/api/v10/local","fixture","")=="rest"
assert discord_callback("/api/v10/local/callback","{}")=="callback"
assert discord_edit("/api/v10/local/message","{}")=="edit"
assert gw_host_stop()=="1"
show "Discord adapter"
""", encoding="utf-8")
    native_build(stage, source, binary, target, library)
    cases = [
        (1, [b'{"op":2}', b'', b''], b'1'),
        (2, [b'', b'', b''], b'{"t":"READY"}'),
        (4, [b'/api/v10/local', b'fixture', b'{}'], b'legacy'),
        (7, [b'/api/v10/local', b'fixture', b''], b'rest'),
        (5, [b'/api/v10/local/callback', b'', b'{}'], b'callback'),
        (6, [b'/api/v10/local/message', b'', b'{}'], b'edit'),
        (3, [b'', b'', b''], b'1'),
    ]
    run_bridge(binary, cases)
    return {"local_bridge_frames_verified": len(cases)}
