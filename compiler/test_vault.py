"""Verify reference-created Vault locks through the native CLI and loader."""

import hashlib
import json
import os

from bootstrap import invoke, run


def verify_vault(stage0, compiler, directory, library):
    root = directory / "vault-project"
    root.mkdir()

    def call(tool, *args):
        return run([tool, *args], cwd=root, isolated=True)

    assert call(compiler, "pkg", "list").strip() == "0 local packages"
    base = root / "base.tri"
    base.write_text('func add(n:int)->int {return n+2}\n' + '// hash the full file\n' * 3300,
                    encoding="utf-8")
    upper = root / "upper.tri"
    upper.write_text('import vault.base\nimport tripol.math\n'
                     'func solve(n:int)->int {return math.square(base.add(n))}\n', encoding="utf-8")
    call(stage0, "pkg", "add", "base", base, "--version", "1.0.0")
    call(stage0, "pkg", "add", "upper", upper, "--version", "2.0.0")
    assert call(compiler, "pkg", "list") == call(stage0, "pkg", "list")
    assert call(compiler, "pkg", "verify", "--stdlib", library) == call(stage0, "pkg", "verify")
    source = root / "main.tri"
    source.write_text('import vault.upper\nshow upper.solve(5)\n', encoding="utf-8")
    assert call(compiler, "run", source, "--stdlib", library) == "49\n"

    # Integrity and graph diagnostics must still reject tampered manifests
    # when every executable is launched with PATH empty.
    lock_file = root / "tripol.lock"
    original = lock_file.read_text(encoding="utf-8")
    lock = json.loads(original)
    cache = root / ".tripol" / "packages"
    cached = cache / (lock["packages"]["base"]["sha256"] + ".tri")
    before = cached.read_bytes()
    cached.write_bytes(before + b'// tampered\n')
    result = invoke([compiler, "pkg", "verify", "--stdlib", library], cwd=root, isolated=True)
    assert result.returncode == 101 and "Vault integrity check failed: base" in result.stdout
    cached.write_bytes(before)
    rejections = 3
    if os.name != "nt":
        outside = directory / "outside-vault.tri"
        outside.write_bytes(before)
        cached.unlink()
        cached.symlink_to(outside)
        result = invoke([compiler, "pkg", "verify", "--stdlib", library], cwd=root, isolated=True)
        assert result.returncode == 101 and "outside the project" in result.stdout
        cached.unlink()
        cached.write_bytes(before)
        rejections += 1

    body = b'import vault.upper\nfunc add(n:int)->int {return upper.solve(n)}\n'
    digest = hashlib.sha256(body).hexdigest()
    (cache / (digest + ".tri")).write_bytes(body)
    lock["packages"]["base"]["sha256"] = digest
    lock_file.write_text(json.dumps(lock), encoding="utf-8")
    result = invoke([compiler, "pkg", "verify", "--stdlib", library], cwd=root, isolated=True)
    assert result.returncode == 101 and "Cyclic import" in result.stdout

    lock_file.write_text('{"format":1,"format":2,"packages":{}}', encoding="utf-8")
    result = invoke([compiler, "pkg", "list"], cwd=root, isolated=True)
    assert result.returncode == 101 and "repeated key" in result.stdout
    return {"reference_lock_parity": True, "compiled_locked_imports": 2, "rejections": rejections}
