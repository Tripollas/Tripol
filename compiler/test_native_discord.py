"""Exercise the native launcher against TLS REST and WebSocket loopback fixtures."""

import argparse
import base64
from email import policy
from email.parser import BytesParser
import hashlib
import json
import os
from pathlib import Path
import re
import socketserver
import ssl
import struct
import subprocess
import tempfile
from threading import Event, Thread
import traceback
import time
import zlib


def tls_context(directory):
    cert = directory / "discord-ca.pem"
    key = directory / "discord.key"
    subprocess.run([os.environ.get("TRIPOL_TEST_OPENSSL", "openssl"), "req", "-x509",
                    "-newkey", "rsa:2048", "-nodes", "-days", "1",
                    "-subj", "/CN=discord.com", "-addext", "subjectAltName=DNS:discord.com,DNS:gateway.discord.gg",
                    "-keyout", key, "-out", cert], check=True, capture_output=True, timeout=15)
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    tls.load_cert_chain(cert, key)
    return tls, cert


def request(stream):
    line = stream.readline().decode("ascii").strip().split()
    if not line:
        return None, None
    assert len(line) == 3, line
    headers = {}
    while True:
        data = stream.readline()
        if data == b"\r\n":
            break
        assert data, line
        name, value = data.decode("ascii").split(":", 1)
        headers[name.lower()] = value.strip()
    return line, headers


def response(tls, status, value, **headers):
    reasons = {200: "OK", 201: "Created", 202: "Accepted", 204: "No Content", 429: "Too Many Requests"}
    payload = json.dumps(value, separators=(",", ":")).encode() if value is not None else b""
    data = f"HTTP/1.1 {status} {reasons[status]}\r\nConnection: close\r\nContent-Length: {len(payload)}\r\n"
    for name, item in headers.items():
        data += f"{name.replace('_', '-')}: {item}\r\n"
    tls.sendall(data.encode() + b"\r\n" + payload)


def exact(stream, size):
    data = stream.read(size)
    assert len(data) == size, (len(data), size)
    return data


def frame(tls, opcode, payload, final=True):
    if len(payload) < 126:
        length = bytes([len(payload)])
    else:
        length = b"\x7e" + struct.pack("!H", len(payload))
    tls.sendall(bytes([(0x80 if final else 0) | opcode]) + length + payload)


def client_frame(stream):
    first, length = exact(stream, 2)
    assert length & 128
    length &= 127
    if length == 126:
        length, = struct.unpack("!H", exact(stream, 2))
    assert length <= 65535
    mask = exact(stream, 4)
    payload = bytes(byte ^ mask[i % 4] for i, byte in enumerate(exact(stream, length)))
    return first & 15, payload


def gateway(tls, stream, headers, state):
    assert headers["upgrade"].lower() == "websocket"
    accept = base64.b64encode(hashlib.sha1(headers["sec-websocket-key"].encode() +
                              b"258EAFA5-E914-47DA-95CA-C5AB0DC85B11").digest()).decode()
    tls.sendall(("HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                 f"Sec-WebSocket-Accept: {accept}\r\n\r\n").encode())
    compression = zlib.compressobj()

    def deliver(op, data, seq=None, kind=None, fragment=False):
        encoded = json.dumps({"op": op, "d": data, "s": seq, "t": kind}, separators=(",", ":")).encode()
        compressed = compression.compress(encoded) + compression.flush(zlib.Z_SYNC_FLUSH)
        if fragment:
            split = len(compressed) // 2
            frame(tls, 2, compressed[:split], False)
            frame(tls, 0, compressed[split:], True)
        else:
            frame(tls, 2, compressed)

    state["connections"] += 1
    deliver(10, {"heartbeat_interval": 1000 if state["connections"] == 1 else 10000}, fragment=True)
    opcode, first = client_frame(stream)
    assert opcode == 1
    packet = json.loads(first)
    if state["connections"] == 1:
        assert packet["op"] == 2 and packet["d"]["token"] == "local.native.test", packet
        deliver(0, {"session_id": "local-session", "resume_gateway_url": "wss://gateway.discord.gg"}, 40, "READY")
        deliver(0, {"id": "123", "name": "TRIPOL"}, 41, "GUILD_CREATE", fragment=True)
        for beat_number in range(2):
            opcode, data = client_frame(stream)
            beat = json.loads(data)
            assert opcode == 1 and beat["op"] == 1 and beat["d"] in ((None, 40, 41) if beat_number == 0 else (41,)), beat
            state["heartbeats"] += 1
            deliver(11, None)
        deliver(7, None)
    else:
        assert packet == {"op": 6, "d": {"token": "local.native.test", "session_id": "local-session", "seq": 41}}, packet
        state["resume"] = True
        deliver(0, {}, 41, "GUILD_CREATE")
        deliver(0, {}, 42, "RESUMED")
        interaction = {"id": "71", "application_id": "72", "token": "token", "type": 2,
                       "data": {"type": 1, "name": "fixture"}}
        if state.get("syntax_r4"):
            interaction["data"] = {"type": 1, "name": "userinfo",
                                   "options": [{"type": 6, "name": "usuario", "value": "175928847299117063"}],
                                   "resolved": {"users": {"175928847299117063": {
                                       "id": "175928847299117063", "username": "Ana", "avatar": None,
                                   }}}}
        deliver(0, interaction, 43, "INTERACTION_CREATE", fragment=True)
        assert state["edit_received"].wait(8), "Queued REST edit never arrived"
        frame(tls, 8, struct.pack("!H", 4004))


def serve(tls_config, state):
    overwrite = {"type": 0, "allow": "3072", "deny": "16"}
    roles = [
        {"id": "90", "position": 0, "permissions": "0"},
        {"id": "96", "position": 4, "permissions": str((1 << 2) | (1 << 40))},
        {"id": "93", "position": 3, "permissions": str((1 << 2) | (1 << 40))},
        {"id": "95", "position": 1, "permissions": "0"},
        {"id": "97", "position": 1, "permissions": "8"},
        {"id": "98", "position": 5, "permissions": "0"},
        {"id": "99", "position": 6, "permissions": str(1 << 2)},
    ]
    members = {"91": [], "92": ["96"], "93": ["93"], "95": ["95"], "97": ["97"],
               "98": ["98"], "99": ["99"], "100": ["10000"]}

    class Proxy(socketserver.BaseRequestHandler):
        def handle(self):
            self.request.settimeout(10)
            try:
                with self.request.makefile("rb") as plain:
                    line, _ = request(plain)
                    if not line:
                        return
                    assert line[0] == "CONNECT" and line[1] in ("discord.com:443", "gateway.discord.gg:443"), line
                    self.request.sendall(b"HTTP/1.1 200 Connection established\r\n\r\n")
                with tls_config.wrap_socket(self.request, server_side=True) as tls, tls.makefile("rb") as data:
                    line, headers = request(data)
                    if line is None:
                        return
                    method, path, _ = line
                    if line[1].startswith("/?v=10&"):
                        assert line[1] == "/?v=10&encoding=json&compress=zlib-stream", line
                        gateway(tls, data, headers, state)
                    elif path == "/api/v10/gateway/bot":
                        assert method == "GET" and headers.get("authorization") == "Bot local.native.test"
                        state["discoveries"] += 1
                        response(tls, 200, {"url": "wss://gateway.discord.gg", "session_start_limit": {"remaining": 3}})
                    elif path == "/api/v10/guilds/123":
                        assert method == "GET" and headers.get("authorization") == "Bot local.native.test"
                        state["guild_attempts"] += 1
                        if state["guild_attempts"] == 1:
                            response(tls, 429, {"retry_after": 0.08, "global": True}, X_RateLimit_Global="true")
                        else:
                            response(tls, 200, {"id": "123"})
                    elif path == "/api/v10/channels/22/messages":
                        assert method == "POST" and headers.get("authorization") == "Bot local.native.test"
                        raw = exact(data, int(headers["content-length"]))
                        mime = BytesParser(policy=policy.default).parsebytes(
                            (f"Content-Type: {headers['content-type']}\r\n\r\n").encode() + raw)
                        parts = {item.get_param("name", header="content-disposition"): item for item in mime.iter_parts()}
                        metadata = json.loads(parts["payload_json"].get_payload(decode=True))
                        assert metadata["attachments"] == [{"id": 0, "filename": "fixture.txt"}]
                        assert metadata["components"][0]["type"] == 13
                        assert metadata["components"][0]["file"]["url"] == "attachment://fixture.txt"
                        assert parts["files[0]"].get_payload(decode=True) == b"multipart \x00 fixture"
                        state["uploads"] += 1
                        response(tls, 200, {"id": "24"})
                    elif path == "/api/v10/channels/33":
                        assert method == "GET" and headers.get("authorization") == "Bot local.native.test"
                        response(tls, 200, {"id": "33", "guild_id": "90", "type": 0,
                                            "permission_overwrites": [{"id": "90", **overwrite}]})
                    elif path == "/api/v10/channels/33/permissions/90":
                        assert method == "PUT" and headers.get("authorization") == "Bot local.native.test"
                        changed = json.loads(exact(data, int(headers["content-length"])))
                        if state["channel_writes"] in (0, 2):
                            assert changed == {"type": 0, "allow": "1024", "deny": "2064"}, changed
                        elif state["channel_writes"] == 1:
                            assert changed == {"type": 0, "allow": "3072", "deny": "16"}, changed
                        else:
                            assert state["channel_writes"] == 3 and changed == {"type": 0, "allow": "0", "deny": "8192"}
                        overwrite.update(changed)
                        state["channel_writes"] += 1
                        response(tls, 204, None)
                    elif path == "/api/v10/guilds/90":
                        assert method == "GET" and headers.get("authorization") == "Bot local.native.test"
                        state["guild_reads"] += 1
                        response(tls, 200, {"owner_id": "91", "roles": roles})
                    elif path.startswith("/api/v10/guilds/90/members/"):
                        assert method == "GET" and headers.get("authorization") == "Bot local.native.test"
                        response(tls, 200, {"roles": members[path.rsplit("/", 1)[1]]})
                    elif path == "/api/v10/users/@me":
                        assert method == "GET" and headers.get("authorization") == "Bot local.native.test"
                        response(tls, 200, {"id": "92"})
                    elif path == "/api/v10/oauth2/applications/@me":
                        assert method == "GET" and headers.get("authorization") == "Bot local.native.test"
                        response(tls, 200, {"id": "72"})
                    elif path == "/api/v10/applications/72/commands":
                        assert headers.get("authorization") == "Bot local.native.test"
                        if method == "GET":
                            response(tls, 200, [])
                        else:
                            payload = json.loads(exact(data, int(headers["content-length"])))
                            assert method == "POST"
                            if state.get("syntax_r4"):
                                assert payload["name"] == "userinfo"
                                option, = payload["options"]
                                assert option["name"] == "usuario" and option["type"] == 6
                            else:
                                assert payload["name"] == "fixture"
                            state["commands"] += 1
                            response(tls, 200, {"id": "75"})
                    elif path == "/api/v10/webhooks/95/web-token?wait=true&with_components=true":
                        payload = json.loads(exact(data, int(headers["content-length"])))
                        assert method == "POST" and "authorization" not in headers
                        assert payload["flags"] == 32768 and payload["components"][0]["type"] == 17
                        state["webhooks"] += 1
                        response(tls, 200, {"id": "96"})
                    elif path == "/api/v10/interactions/71/token/callback":
                        payload = json.loads(exact(data, int(headers["content-length"])))
                        assert method == "POST" and "authorization" not in headers
                        if state.get("syntax_r4"):
                            assert payload["type"] == 4 and payload["data"]["flags"] == 32768
                            root, = payload["data"]["components"]
                            assert root["type"] == 17 and root["accent_color"] == 0x5865F2
                            assert any(item.get("content") == "**Usuario:** Ana" for item in root["components"])
                            section, = [item for item in root["components"] if item["type"] == 9]
                            assert section["accessory"]["type"] == 11
                        else:
                            assert payload == {"type": 5}
                        if state.get("chained"):
                            state["chain_steps"].append("ack")
                        state["callback_received"].set()
                        response(tls, 204, None)
                        if state.get("syntax_r4"):
                            state["edit_received"].set()
                    elif path == "/api/v10/fixture":
                        assert "authorization" not in headers and state["callback_received"].is_set()
                        if state.get("configured_request"):
                            assert method == "POST" and headers.get("x-tripol-fixture") == "preserved"
                            assert exact(data, int(headers["content-length"])) == b"fixture body"
                        else:
                            assert method == "GET"
                        if state.get("chained"):
                            state["chain_steps"].append("first")
                        response(tls, 200, {"message": "through the HTTP worker"})
                    elif path == "/api/v10/fixture-next":
                        assert state.get("chained") and method == "POST" and "authorization" not in headers
                        assert headers.get("x-tripol-fixture") == "chained"
                        assert exact(data, int(headers["content-length"])) == b"through the HTTP worker"
                        state["chain_steps"].append("second")
                        response(tls, 201, {"accepted": True})
                    elif path == "/api/v10/fixture-last?sum=401":
                        assert state.get("chained") and method == "GET" and "authorization" not in headers
                        state["chain_steps"].append("third")
                        response(tls, 202, {"accepted": True})
                    elif path == "/api/v10/webhooks/72/token/messages/@original":
                        payload = json.loads(exact(data, int(headers["content-length"])))
                        assert method == "PATCH" and "authorization" not in headers
                        assert payload.get("content") == "through the HTTP worker", payload
                        if state.get("chained"):
                            state["chain_steps"].append("edit")
                        response(tls, 200, {"id": "73"})
                        state["edit_received"].set()
                    else:
                        raise AssertionError(f"Unexpected REST request {line}")
            except Exception:
                state["errors"].append(traceback.format_exc())

    return socketserver.ThreadingTCPServer(("127.0.0.1", 0), Proxy)


PROGRAM = r"""
import tripol.discord
import tripol.web
import tripol.json
import tripol.time

func command(ctx:discord.Interaction)->string {
 assert ctx.defer_http(web.request("GET","https://discord.com/api/v10/fixture"),"local-test",false)
 return ""
}

func complete(event:discord.GatewayEvent)->bool {
 result=event.http_response()
 assert result.status==200
 content=json.unquote(json.get_raw_large(result.text,"message"))
 assert event.queue_http(content)
 assert not event.queue_http("duplicate")
 return true
}

func authorize(actor:string,target:string,permission:int)->string {
 payload="{\"guild\":\"90\",\"actor\":"+json.quote(actor)+",\"target\":"+json.quote(target)+",\"permission\":"+text(permission)+"}"
 return discord_rest(9,"","local.native.test",payload)
}

assert discord_rest(1,"/api/v10/guilds/123","local.native.test","")=="{\"id\":\"123\"}"
assert discord.login("local.native.test")
files=discord.components()
assert files.file("fixture.txt")
assert discord.send_attachments("22",files.payload(),list(["fixture.txt"]))=="24"
assert discord.send_attachments("22",files.payload(),list(["fixture.txt","fixture.txt"]))==""
panel=discord.container("#FFFFFF")
assert panel.text("webhook fixture")
assert discord.webhook_ref("95","web-token").send(panel)=="96"
channel=discord.channel_ref("33")
assert channel.lock() and channel.lock(),"idempotent channel lock"
assert channel.unlock(),"restore the original overwrite"
assert channel.lock(),"second lock"
assert discord_rest(3,"/api/v10/channels/33/permissions/90","local.native.test","{\"type\":0,\"allow\":\"0\",\"deny\":\"8192\"}")=="{}"
assert not channel.unlock(),"do not overwrite an administrator's change"
assert authorize("93","95",2)=="1","lower-ranked target"
assert authorize("93","91",2)=="owner","guild owner protection"
assert authorize("93","93",2)=="self","self protection"
assert authorize("93","92",2)=="self","bot protection"
assert authorize("98","95",2)=="actor_permission","actor authorization"
assert authorize("93","99",2)=="actor_role","actor role precedence"
assert authorize("91","99",2)=="bot_role","bot role limits a guild owner"
assert authorize("93","97",40)=="target_admin","administrator timeout protection"
assert authorize("93","100",2)=="unavailable","unknown role denies moderation"
assert gw_host_start("{\"op\":2,\"d\":{\"token\":\"local.native.test\",\"intents\":1}}")=="1"
ready=false
guilds=0
resumed=false
interacted=false
edited=false
finished=false
until=time.now_ms()+20000
while not finished and time.now_ms()<until {
 scratch {
  raw=gw_host_poll()
  if raw=="!" {finished=true}
  else if raw!="" {
   typ=json.get_raw_large(raw,"t")
   if typ=="\"READY\"" {
    ready=true
    time.sleep(2400)
   }
   if typ=="\"GUILD_CREATE\"" {guilds+=1}
   if typ=="\"RESUMED\"" {resumed=true}
   if typ=="\"INTERACTION_CREATE\"" {
    assert discord.deliver_interaction(raw,"sfixture/",&command)
    interacted=true
   }
   if typ=="\"TRIPOL_HTTP:local-test\"" {
    assert discord.deliver_gateway_event(raw,"TRIPOL_HTTP:local-test",&complete)
   }
   if typ=="\"TRIPOL_HTTP_DELIVERY:local-test\"" {
    edited=json.get_raw_large(json.get_raw_large(raw,"d"),"ok")=="true"
   }
  }
 }
}
assert ready and guilds==1 and resumed and interacted and edited and finished
assert gw_host_stop()=="1"
show "native Discord verified"
"""

COOLDOWNS = r"""
import tripol.discord
mode=input("")
bucket="{\"command\":\"sconfigure/\",\"scope\":\"user\",\"subject\":\"91\",\"seconds\":60}"
wide_bucket="{\"command\":\"sconfigure/\",\"scope\":\"global\",\"subject\":\"\",\"seconds\":30}"
expected="0"
if mode=="blocked" or mode=="malformed" {expected=""}
assert discord_rest(8,"load","","\"cooldown.json\"")==expected,"open cooldown store"
if mode=="hold" {show "locked";input("")}
if mode=="make" {
 assert discord_rest(8,"use","",bucket)=="0"
 assert discord_rest(8,"use","",bucket)!="0"
 assert discord_rest(8,"use","",wide_bucket)=="0"
 assert discord_rest(8,"use","","{\"command\":\"sconfigure/\",\"scope\":\"guild\",\"subject\":\"0\",\"seconds\":60}")==""
}
if mode=="read" {
 assert discord.cooldown_bucket("configure","user","91").remaining()>0
 assert discord.cooldown_bucket("configure","global").remaining()>0
 assert discord.cooldown_bucket("configure","user","92").remaining()==0
 assert discord.cooldown_bucket("configure","user","91").reset()
 assert discord.cooldown_bucket("configure","user","91").remaining()==0
}
if mode=="expired" {assert discord.cooldown_bucket("configure","user","91").remaining()==0}
show "cooldowns verified"
"""


def validate_cooldowns(compiler, launcher, reference, directory):
    source = directory / "cooldown.tri"
    source.write_text(COOLDOWNS, encoding="utf-8")
    binary = directory / ("cooldown.exe" if os.name == "nt" else "cooldown")
    library = Path(__file__).resolve().parents[1] / "stdlib"
    build = subprocess.run([compiler, "build", source, "-o", binary, "--stdlib", library],
                           capture_output=True, text=True, timeout=30)
    assert build.returncode == 0, (build.stdout, build.stderr)
    native = [launcher, binary]
    reference = [reference, "net-run", binary] if reference is not None else None
    env = dict(os.environ, PATH="", TRIPOL_NO_UPDATE="1")
    snapshot = directory / "cooldown.json"

    def run_case(command, mode):
        result = subprocess.run(command, cwd=directory, env=env, input=mode + "\n", text=True,
                                capture_output=True, timeout=12)
        assert result.returncode == 0 and result.stdout.strip() == "cooldowns verified", (mode, result)

    run_case(native, "make")
    assert json.loads(snapshot.read_text())["Version"] == 1
    run_case(reference or native, "read")
    snapshot.unlink()
    if reference:
        run_case(reference, "make")
        run_case(native, "read")
    with subprocess.Popen(native, cwd=directory, env=env, text=True, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE) as holder:
        try:
            holder.stdin.write("hold\n")
            holder.stdin.flush()
            line = holder.stdout.readline()
            while line and not line.strip():
                line = holder.stdout.readline()
            assert line.strip() == "locked"
            run_case(native, "blocked")
            if reference:
                run_case(reference, "blocked")
        finally:
            output, diagnostics = holder.communicate("stop\n", timeout=12)
        assert holder.returncode == 0 and output.strip() == "cooldowns verified", diagnostics
    snapshot.write_text(json.dumps({"Version": 1, "Entries": {"sconfigure/:user:91": int(time.time() * 1000) - 100}}))
    snapshot.chmod(0o600)
    run_case(native, "expired")
    snapshot.write_text('{"Version":2,"Entries":{}}')
    run_case(native, "malformed")
    assert snapshot.read_text() == '{"Version":2,"Entries":{}}'


AUTOMATIC = r"""
import tripol.discord
import tripol.web
import tripol.json
bot=discord.bot()
bot.slash("fixture","Local HTTP continuation",func(ctx) {
 ctx.respond(ctx.defer(false))
 reply=await web.get("https://discord.com/api/v10/fixture")
 ctx.edit_reply(json.unquote(json.get_raw_large(reply.text,"message")))
})
bot.start()
show "automatic continuation verified"
"""


AUTOMATIC_NAMED = r"""
import tripol.discord
import tripol.https
import tripol.json
bot=discord.bot()
func status(ctx) {
 ctx.respond(body:ctx.defer(ephemeral:false))
 let reply = await https.get(url:"https://discord.com/api/v10/fixture")
 content=json.unquote(json.get_raw_large(reply.text,"message"))
 ctx.edit_reply(content:content)
}
bot.slash("fixture","Local HTTPS continuation",status)
bot.start()
show "automatic continuation verified"
"""


AUTOMATIC_REQUEST = r"""
import tripol.discord
import tripol.web
import tripol.json
bot=discord.bot()
bot.slash("fixture","Configured HTTP continuation",func(ctx) {
 request=web.request("POST","https://discord.com/api/v10/fixture")
 assert request.header("X-Tripol-Fixture","preserved")
 assert request.text("fixture body")
 assert request.timeout(3000)
 ctx.respond(ctx.defer(false))
 reply=await request.send()
 ctx.edit_reply(json.unquote(json.get_raw_large(reply.text,"message")))
})
bot.start()
show "automatic continuation verified"
"""


AUTOMATIC_CHAIN = r"""
import tripol.discord
import tripol.web
import tripol.https
import tripol.json
bot=discord.bot()
bot.slash("fixture","Three HTTP continuations",func(ctx) {
 ctx.respond(ctx.defer(false))
 first=await web.get("https://discord.com/api/v10/fixture")
 const label=json.unquote(json.get_raw_large(first.text,"message"))
 count=first.status
 ok=first.ok()
 request=web.request("POST","https://discord.com/api/v10/fixture-next")
 assert request.header("X-Tripol-Fixture","chained") and request.text(label)
 second=await request.send()
 count+=second.status
 ok=ok and second.ok()
 third=await https.get("https://discord.com/api/v10/fixture-last?sum="+text(count))
 assert ok and count==401 and third.status==202
 ctx.edit_reply(label)
})
bot.start()
show "automatic continuation verified"
"""


def run_program(launcher, binary, tls, cert, directory, state):
    with serve(tls, state) as proxy:
        thread = Thread(target=proxy.serve_forever)
        thread.start()
        try:
            address = f"http://127.0.0.1:{proxy.server_address[1]}"
            return subprocess.run([launcher, binary], cwd=directory, capture_output=True, stdin=subprocess.DEVNULL,
                                  env=dict(os.environ, PATH="", NO_PROXY="", no_proxy="", TRIPOL_CA_BUNDLE=str(cert),
                                           DISCORD_TOKEN="local.native.test",
                                           HTTPS_PROXY=address, https_proxy=address, WSS_PROXY=address, wss_proxy=address,
                                           ALL_PROXY=address, all_proxy=address),
                                  timeout=30, text=True)
        finally:
            proxy.shutdown()
            thread.join()


def validate_automatic(source_compiler, launcher, tls, cert, directory, library=None, program=AUTOMATIC, configured_request=False, chained=False):
    source = directory / "automatic.tri"
    source.write_text(program, encoding="utf-8")
    binary = directory / ("automatic.exe" if os.name == "nt" else "automatic")
    binary.unlink(missing_ok=True)
    command = [source_compiler, "build", source, "-o", binary]
    command.extend(["--stdlib", library] if library else ["--external-transport"])
    built = subprocess.run(command, cwd=directory, capture_output=True, text=True, timeout=30,
                           env=dict(os.environ, PATH="", TRIPOL_NO_UPDATE="1"))
    assert built.returncode == 0, (built.returncode, built.stdout, built.stderr)
    marker = b"\0TRIPOL-DISCORD-ELF-V1\0"
    image = binary.read_bytes()
    assert not image.endswith(marker)
    keys = set(re.findall(rb"TRIPOL_HTTP:tr-await-[0-9a-f]{16}\x00", image))
    assert len(keys) == (3 if chained else 1), keys
    state = dict(connections=0, discoveries=0, heartbeats=0, commands=0, resume=False,
                 configured_request=configured_request, chained=chained, chain_steps=[], errors=[], callback_received=Event(), edit_received=Event())
    result = run_program(launcher, binary, tls, cert, directory, state)
    assert result.returncode == 0 and result.stdout.splitlines()[-1] == "automatic continuation verified", (
        result.returncode, result.stdout, result.stderr, state)
    assert not state["errors"] and state["edit_received"].is_set(), state
    assert state["commands"] == 1 and state["heartbeats"] == 2 and state["resume"], state
    if chained:
        assert state["chain_steps"] == ["ack", "first", "second", "third", "edit"], state
    if library is None and os.name != "nt":
        bundled = directory / "automatic-bundled"
        build = subprocess.run([source_compiler, "build", source, "-o", bundled], cwd=directory,
                               capture_output=True, text=True, timeout=30)
        assert build.returncode == 0 and bundled.read_bytes().endswith(marker), (build.stdout, build.stderr)
        denied = subprocess.run([launcher, bundled], cwd=directory, capture_output=True, stdin=subprocess.DEVNULL,
                                env=dict(os.environ, PATH="", TRIPOL_NO_UPDATE="1"), timeout=5, text=True)
        assert denied.returncode == 15 and "rebuild with --external-transport" in denied.stderr, denied
        invalid = subprocess.run([launcher, directory], cwd=directory, capture_output=True, stdin=subprocess.DEVNULL,
                                 env=dict(os.environ, PATH=""), timeout=5, text=True)
        assert invalid.returncode == 15 and "a readable regular executable" in invalid.stderr, invalid


def validate_syntax_r4(compiler, launcher, tls, cert, directory, library):
    source = library.parent / "examples" / "discord_userinfo_r4.tri"
    binary = directory / ("userinfo.exe" if os.name == "nt" else "userinfo")
    built = subprocess.run([compiler, "build", source, "-o", binary, "--stdlib", library],
                           cwd=directory, capture_output=True, text=True, timeout=30,
                           env=dict(os.environ, PATH="", TRIPOL_NO_UPDATE="1"))
    assert built.returncode == 0, built
    state = dict(syntax_r4=True, connections=0, discoveries=0, heartbeats=0, commands=0, resume=False,
                 errors=[], callback_received=Event(), edit_received=Event())
    result = run_program(launcher, binary, tls, cert, directory, state)
    assert result.returncode == 0 and not state["errors"], (result, state)
    assert state["commands"] == 1 and state["callback_received"].is_set() and state["resume"], state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=Path)
    parser.add_argument("launcher", type=Path)
    parser.add_argument("--reference", type=Path, help="check cooldown interoperability and compile an automatic continuation")
    args = parser.parse_args()
    compiler = args.compiler.resolve()
    launcher = args.launcher.resolve()
    state = dict(connections=0, discoveries=0, heartbeats=0, guild_attempts=0, uploads=0, webhooks=0,
                 channel_writes=0, guild_reads=0,
                 resume=False, errors=[], callback_received=Event(), edit_received=Event())
    with tempfile.TemporaryDirectory(prefix="tripol-native-discord-") as path:
        directory = Path(path)
        reference = args.reference.resolve() if args.reference else None
        validate_cooldowns(compiler, launcher, reference, directory)
        tls, cert = tls_context(directory)
        (directory / "fixture.txt").write_bytes(b"multipart \x00 fixture")
        source = directory / "bot.tri"
        source.write_text(PROGRAM, encoding="utf-8")
        binary = directory / ("bot.exe" if os.name == "nt" else "bot")
        library = Path(__file__).resolve().parents[1] / "stdlib"
        result = subprocess.run([compiler, "build", source, "-o", binary, "--stdlib", library],
                                capture_output=True, text=True, timeout=30)
        assert result.returncode == 0, (result.stdout, result.stderr)
        result = run_program(launcher, binary, tls, cert, directory, state)
        assert result.returncode == 0 and result.stdout.strip() == "native Discord verified", (
            result.returncode, result.stdout, result.stderr, state)
        assert not state.pop("errors"), state
        assert state.pop("callback_received").is_set()
        assert state.pop("edit_received").is_set()
        assert state == dict(connections=2, discoveries=1, guild_attempts=2, heartbeats=2,
                             resume=True, uploads=1, webhooks=1, channel_writes=4, guild_reads=8), state
        validate_automatic(compiler, launcher, tls, cert, directory, library)
        validate_automatic(compiler, launcher, tls, cert, directory, library, AUTOMATIC_NAMED)
        validate_automatic(compiler, launcher, tls, cert, directory, library, AUTOMATIC_REQUEST, configured_request=True)
        validate_automatic(compiler, launcher, tls, cert, directory, library, AUTOMATIC_CHAIN, chained=True)
        captured = directory / "captured.tri"
        captured.write_text(AUTOMATIC.replace('bot=discord.bot()', 'bot=discord.bot()\nheld="outer"')
                            .replace('ctx.edit_reply(json.', 'ctx.edit_reply(held+json.'), encoding="utf-8")
        rejected = subprocess.run([compiler, "check", captured, "--stdlib", library], capture_output=True,
                                  text=True, timeout=30, env=dict(os.environ, PATH=""))
        assert rejected.returncode != 0 and "Unknown variable held" in rejected.stdout + rejected.stderr, rejected
        validate_syntax_r4(compiler, launcher, tls, cert, directory, library)
        if reference:
            validate_automatic(reference, launcher, tls, cert, directory)
    print(json.dumps(dict(path_empty=True, wss=True, zlib_stream=True, fragmentation=True,
                          callback=True, syntax_r4_userinfo=True, http_continuation=True, cooldown_persistence=True,
                          reference_cooldown_format=bool(args.reference), protected_moderation=True,
                          channel_restore=True, automatic_callbacks_from_self=4, configured_request_preserved=True,
                          chained_http_stages=3, continuation_scalar_state=True, continuation_capture_rejected=True,
                          automatic_callback_from_reference=bool(args.reference), **state)))


if __name__ == "__main__":
    main()
