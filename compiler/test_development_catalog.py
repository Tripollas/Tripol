"""Check published and staged module completion in the actual native language server."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from development_stdlib import ROOT, stage
from test_lsp import frame, response_frames


def completion(compiler, work, library):
    target = work / "development.tri"
    target.touch()
    uri = target.as_uri()
    document = {"uri": uri}
    source = "import tripol.process\nshow process.id()\n"
    messages = [
        {"id": 1, "method": "initialize", "params": {}},
        {"method": "initialized", "params": {}},
        {"method": "textDocument/didOpen", "params": {
            "textDocument": {**document, "languageId": "tripol", "text": source, "version": 1}
        }},
        {"id": 2, "method": "textDocument/completion", "params": {
            "textDocument": document, "position": {"line": 1, "character": len("show process.")}
        }},
        {"id": 3, "method": "shutdown"},
        {"method": "exit"},
    ]
    result = subprocess.run([compiler, "lsp"], cwd=work, input=b"".join(
        frame({"jsonrpc": "2.0", **item}) for item in messages), capture_output=True,
        env=dict(os.environ, PATH="", TRIPOL_STDLIB=str(library)), timeout=30)
    assert result.returncode == 0, result.stderr
    reply = next(item for item in response_frames(result.stdout) if item.get("id") == 2)
    return {item["label"] for item in reply["result"]}


def main():
    compiler = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory(prefix="tripol-dev-catalog-") as tmp:
        root = Path(tmp)
        development = root / "catalog Ω"
        stage(development)
        assert completion(compiler, root, ROOT / "stdlib") == {"id", "platform", "exit"}
        expanded = completion(compiler, root, development)
        assert {"id", "platform", "exit", "start", "command", "run"} <= expanded
        print("Published and development LSP catalogs verified")


if __name__ == "__main__":
    main()
