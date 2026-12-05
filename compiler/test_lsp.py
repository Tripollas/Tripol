"""Exercise the native LSP using real streams and compiler diagnostics."""

import io
import json
import os
import subprocess


def frame(message):
    body = message if isinstance(message, bytes) else json.dumps(
        message, ensure_ascii=False, separators=(",", ":")).encode()
    return f"Content-Length: {len(body)}\r\n\r\n".encode() + body


def response_frames(data):
    stream = io.BytesIO(data)
    messages = []
    while stream.tell() < len(data):
        header = stream.readline()
        assert header.startswith(b"Content-Length: "), header
        length = int(header.split(b":")[1])
        assert stream.readline() == b"\r\n"
        messages.append(json.loads(stream.read(length)))
    return messages


def verify_lsp(compiler, directory, library):
    folder = directory / "editor project Ω"
    folder.mkdir()
    target = folder / "principal 🚀.tri"
    imported = folder / "support.tri"
    imported.write_text('func old()->int {return 1}\n', encoding="utf-8")
    target.touch()
    document_folder = folder
    if os.name != "nt":
        document_folder = directory / "editor alias Ω"
        document_folder.symlink_to(folder, target_is_directory=True)
    uri = (document_folder / target.name).as_uri()
    other = (document_folder / imported.name).as_uri()
    env = dict(os.environ, PATH="", TRIPOL_STDLIB=str(library))
    requests = []

    def send(method, params=None, identity=None):
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        if identity is not None:
            msg["id"] = identity
        requests.append(frame(msg))

    def did_open(document_uri, body):
        send("textDocument/didOpen", {"textDocument": {
            "uri": document_uri, "languageId": "tripol", "version": 1, "text": body,
        }})

    def did_change(version, body):
        send("textDocument/didChange", {"textDocument": {"uri": uri, "version": version},
                                        "contentChanges": [{"text": body}]})

    def request(method, identity, line=None, column=None):
        params = {"textDocument": {"uri": uri}}
        if line is not None:
            params["position"] = {"line": line, "character": column}
        send("textDocument/" + method, params, identity)

    send("initialize", {}, 1)
    requests.append(frame(b"{"))
    send("initialized")
    did_open(other, 'func helper(value:int, step:int=1) => value+step\n')
    source = ('import "support.tri"\nimport tripol.math\nfunc sample()->int {\n'
              ' show "🚀", helper(1)\n return math.square(2)\n}\n'
              'show helper(math.square(1), 2)\n'
              'func select[T](value:T, fallback:T)->T => value\nshow select(1, 2)\n')
    did_open(uri, source)
    request("completion", "members", 4, 17)
    request("hover", 2, 4, 17)
    request("signatureHelp", "imported-signature", 6, len("show helper(math.square(1), "))
    request("signatureHelp", "generic-signature", 8, len("show select(1, "))
    request("signatureHelp", "library-signature", 4, len(" return math.square("))
    request("definition", 3, 3, 15)
    request("documentSymbol", 4)
    request("formatting", 5)
    request("definition", 6, 3, 8)  # the middle of the emoji surrogate pair
    send("unimplemented", {}, 7)
    did_change(2, source.replace("helper(1)", "missing(1)"))
    did_change(1, source)  # Stale full text is ignored.
    did_change(3, source.replace(' show "🚀", helper(1)', ' show "invalid'))
    big = ("// line for a large editor buffer\n" * 2200) + "show 1\n"
    did_change(4, big)
    send("textDocument/didClose", {"textDocument": {"uri": uri}})
    send("shutdown", None, 8)
    send("exit")

    result = subprocess.run([compiler, "lsp"], input=b"".join(requests), capture_output=True,
                            cwd=folder, env=env, timeout=40)
    assert result.returncode == 0 and result.stderr == b"", result
    messages = response_frames(result.stdout)
    replies = {msg["id"]: msg for msg in messages if "id" in msg}
    initialized = replies[1]["result"]
    assert initialized["serverInfo"]["name"] == "TRIPOL native"
    assert initialized["capabilities"]["positionEncoding"] == "utf-16"
    assert replies[None]["error"]["code"] == -32700
    assert any(item["label"] == "square" for item in replies["members"]["result"]), replies["members"]
    assert "square" in replies[2]["result"]["contents"]["value"]
    signature = replies["imported-signature"]["result"]
    assert signature["activeParameter"] == 1
    assert signature["signatures"][0]["parameters"] == [{"label": "value:int"}, {"label": "step:int=1"}]
    assert replies["library-signature"]["result"]["signatures"][0]["parameters"] == [{"label": "n:int"}]
    generic = replies["generic-signature"]["result"]
    assert generic["activeParameter"] == 1
    assert generic["signatures"][0]["parameters"] == [{"label": "value:T"}, {"label": "fallback:T"}]
    definitions = replies[3]["result"]
    assert len(definitions) == 1 and definitions[0]["uri"] == other, replies[3]
    assert replies[4]["result"][0]["name"] == "sample"
    assert '\n    show "🚀"' in replies[5]["result"][0]["newText"]
    assert replies[6]["error"]["code"] == -32602, replies[6]
    assert replies[7]["error"]["code"] == -32601
    assert replies[8]["result"] is None

    diagnostics = [msg["params"] for msg in messages if
                   msg.get("method") == "textDocument/publishDiagnostics" and msg["params"]["uri"] == uri]
    assert [item.get("version") for item in diagnostics] == [1, 2, 3, 4, None], diagnostics
    assert diagnostics[0]["diagnostics"] == [] and diagnostics[3]["diagnostics"] == [], diagnostics
    invalid = diagnostics[1]["diagnostics"][0]
    assert "missing" in invalid["message"]
    assert invalid["range"]["start"] == {"line": 3, "character": 12}, invalid
    assert "string" in diagnostics[2]["diagnostics"][0]["message"]
    assert diagnostics[-1]["diagnostics"] == []

    for invalid_frame in (b"Content-Length: 1\r\nContent-Length: 1\r\n\r\n1",
                          b"Content-Length: 1048577\r\n\r\n",
                          b"Content-Length: 10\r\n\r\n{}"):
        rejected = subprocess.run([compiler, "lsp"], input=invalid_frame, capture_output=True,
                                  cwd=folder, env=env, timeout=10)
        assert rejected.returncode == 65 and not rejected.stdout, rejected
    return {"utf16": True, "overlay": True, "large_buffer_bytes": len(big), "invalid_frames": 3,
            "completion": True, "hover": True, "signature_help": True, "definition": True, "symbols": True, "formatting": True}
