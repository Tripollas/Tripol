"""Exercise the generated Discord bridge client using private local pipes."""

import json
import os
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
                assert all(size <= 65535 for size in sizes), sizes
                observed = [read_exact(requests, size) for size in sizes]
                for value, expected in zip(observed, arguments):
                    if callable(expected):
                        assert expected(json.loads(value)), (operation, value)
                    else:
                        assert value == expected, (operation, value, expected)
                replies.write(struct.pack("<I", len(response)))
                replies.write(response)
                replies.flush()
    except Exception as error:
        errors.append(error)


def run_bridge(binary, transactions, output_lines, **extra_env):
    read_request, write_request = os.pipe()
    read_response, write_response = os.pipe()
    env = dict(os.environ, PATH="", TRIPOL_NO_UPDATE="1", **extra_env)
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
        assert status == 0 and output.splitlines() == output_lines, (status, output)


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
    run_bridge(binary, cases, ["Discord adapter"])
    return {"local_bridge_frames_verified": len(cases)}


def verify_discord_library(stage, directory, extension, target, library):
    source = directory / "discord-stdlib.tri"
    binary = directory / ("discord-stdlib" + extension)
    source.write_text('''import tripol.discord
import tripol.http

struct Seen {event:string; delivered:bool}
seen=Seen("",false)
bot=discord.bot()
registry=discord.events()
registry.on("RESUMED",func(event) {seen.event=event.name;return true})
registry.on_http("refresh",func(event) {
    response=event.http_response()
    assert response.status==200
    event.queue_http("HTTP response: "+response.text)
})
registry.on_http_delivery("refresh",func(event) {seen.delivered=event.http_delivered();return true})

bot.slash("panel","Open a test panel",func(ctx) {
    panel=discord.container("#FFFFFF")
    panel.text("Testing")
    panel.button("Open","open","primary")
    panel.button("Refresh","refresh","secondary")
    ctx.reply(panel)
})
bot.on_button("open",func(ctx) {
    form=discord.modal("feedback","Feedback")
    form.text("note","Note")
    ctx.open_modal(form)
})
bot.on_modal("feedback",func(ctx) {
    embed=discord.embed()
    embed.title(ctx.field("note"))
    ctx.reply(embed,true)
})
bot.on_button("refresh",func(ctx) {
    request=http.request("GET","https://example.test/status")
    assert ctx.defer_http_task(request,"refresh")>0
    return ""
})
assert bot.start_with_events(registry)==1
assert seen.event=="RESUMED" and seen.delivered
guild=discord.guild("321")
assert guild.member("45").kick()
show "Discord library verified"
''', encoding="utf-8")
    native_build(stage, source, binary, target, library)

    def poll(name, seq, data):
        return (2, [b'', b'', b''], json.dumps({"op": 0, "t": name, "s": seq, "d": data},
                                              separators=(",", ":")).encode())

    def interaction(seq, identifier, kind, data):
        return poll("INTERACTION_CREATE", seq, {"type": kind, "id": identifier,
                    "application_id": "890", "token": "local-only", "data": data})

    def response(identifier, verify):
        path = f"/api/v10/interactions/{identifier}/local-only/callback"
        return (5, [path.encode(), b'', verify], b'{}')

    token = b'fixture-token'
    command_path = b'/api/v10/applications/890/commands'
    cases = [
        (4, [b'/api/v10/oauth2/applications/@me', token, b''], b'{"id":"890"}'),
        (4, [command_path, token, b''], b'[]'),
        (4, [command_path, token, lambda body: body["name"] == "panel"], b'{"id":"922"}'),
        (1, [lambda body: body["op"] == 2 and body["d"]["intents"] == 1, b'', b''], b'1'),
        poll("READY", 1, {}),
        interaction(2, "710", 2, {"type": 1, "name": "panel"}),
        response("710", lambda body: body["type"] == 4 and body["data"]["flags"] == 32768
                 and body["data"]["components"][0]["type"] == 17),
        poll("RESUMED", 3, {}),
        interaction(4, "713", 3, {"component_type": 2, "custom_id": "refresh"}),
        response("713", lambda body: body["type"] == 5 and body["data"]["flags"] == 64),
        (19, [b'startget', b'', b'https://example.test/status'], b'31'),
        (19, [b'route', b'', lambda body: body == {"id": 31, "name": "refresh",
              "path": "/api/v10/webhooks/890/local-only/messages/@original"}], b'1'),
        interaction(5, "711", 3, {"component_type": 2, "custom_id": "open"}),
        response("711", lambda body: body["type"] == 9 and body["data"]["custom_id"] == "feedback"),
        interaction(6, "712", 5, {"custom_id": "feedback", "components": [
            {"type": 18, "component": {"type": 4, "custom_id": "note", "value": "Local answer"}},
        ]}),
        response("712", lambda body: body["type"] == 4 and body["data"]["flags"] == 64
                 and body["data"]["embeds"][0]["title"] == "Local answer"),
        poll("TRIPOL_HTTP:refresh", 7, {"receipt": 31, "result": {"status": 200, "text": "ready"}}),
        (19, [b'queue', b'', lambda body: body["id"] == 31
              and body["body"]["content"] == "HTTP response: ready"], b'1'),
        poll("TRIPOL_HTTP_DELIVERY:refresh", 8, {"receipt": 31, "ok": True}),
        (2, [b'', b'', b''], b'!'),
        (3, [b'', b'', b''], b'1'),
        (11, [b'/api/v10/guilds/321/members/45', token, b''], b'{}'),
    ]
    run_bridge(binary, cases, ["TRIPOL Discord Gateway connecting...",
               "TRIPOL Discord Gateway READY - Ctrl+C to stop.", "Discord library verified"],
               DISCORD_TOKEN=token.decode())
    return {"library_frames_verified": len(cases), "explicit_http_continuation": True}
