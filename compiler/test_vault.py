"""Check Vault lock compatibility and native package transactions."""

from contextlib import contextmanager
import hashlib
import json
import os
import subprocess
import shutil

from bootstrap import invoke, run


@contextmanager
def hold_transaction(path):
    if os.name != "nt":
        import fcntl

        with path.open("a+b") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            yield
        return

    import ctypes
    from ctypes import wintypes

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
                                   wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    kernel.CreateFileW.restype = wintypes.HANDLE
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel.CloseHandle.restype = wintypes.BOOL
    handle = kernel.CreateFileW(str(path), 0xC0000000, 0, None, 4, 0, None)
    if handle == wintypes.HANDLE(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        yield
    finally:
        assert kernel.CloseHandle(handle)


def verify_transactions(stage0, compiler, directory, library, base, upper):
    root = directory / "native-vault-project"
    root.mkdir()
    env = dict(os.environ, PATH="", TRIPOL_NO_UPDATE="1", TRIPOL_STDLIB=str(library))

    def command(*args):
        return subprocess.run([compiler, "pkg", *args], cwd=root, env=env, capture_output=True,
                              text=True, encoding="utf-8", timeout=30)

    def success(*args):
        result = command(*args)
        assert result.returncode == 0, result
        return result.stdout

    lock = root / "tripol.lock"
    assert "Locked base 1.0.0" in success("add", "base", base, "--version", "1.0.0")
    assert "Locked upper 2.0.0" in success("add", "upper", upper, "--version", "2.0.0")
    parsed = json.loads(lock.read_bytes())
    for name, source in (("base", base), ("upper", upper)):
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        assert parsed["packages"][name]["sha256"] == digest
        assert (root / ".tripol" / "packages" / (digest + ".tri")).read_bytes() == source.read_bytes()
    assert success("verify") == run([stage0, "pkg", "verify"], cwd=root, isolated=True)
    previous = lock.read_bytes()

    def rejected(message, *args):
        result = command(*args)
        assert result.returncode == 101 and message in result.stdout, result
        assert lock.read_bytes() == previous

    modified = root / "modified.tri"
    modified.write_text('func add(n:int)->int {return n+3}\n', encoding="utf-8")
    rejected("Version already locked", "add", "base", modified, "--version", "1.0.0")
    invalid = root / "invalid.tri"
    invalid.write_text('import vault.missing\nfunc value()->int {return 1}\n', encoding="utf-8")
    rejected("Vault package is not locked: missing", "add", "invalid", invalid, "--version", "1.0.0")
    rejected("Vault package is not locked: base", "remove", "base")
    rejected("Choose a version newer", "update", "base", modified, "--version", "0.9.0")
    rejected("Vault package is not locked: unknown", "update", "unknown", modified, "--version", "1.0.0")
    offline = root / "offline sources"
    offline.mkdir()
    shutil.copy2(base, offline / "base.tri")
    (offline / "upper.tri").write_bytes(b"tampered")
    cache = root / ".tripol" / "packages"
    for entry in parsed["packages"].values():
        (cache / (entry["sha256"] + ".tri")).unlink()
    rejected("Missing cached Vault package base", "install")
    before_install = sorted(cache.iterdir())
    rejected("Vault integrity check failed: upper", "install", "--from", offline)
    assert sorted(cache.iterdir()) == before_install
    shutil.copy2(upper, offline / "upper.tri")
    assert "Installed 2 locked packages" in success("install", "--from", offline)
    assert "Installed 2 locked packages" in success("install")
    assert lock.read_bytes() == previous
    with hold_transaction(root / ".tripol" / "transaction.lock"):
        rejected("Cannot lock Vault for writing", "remove", "upper")
        rejected("Cannot lock Vault for writing", "install")

    # Simulate an interrupted operation after staging but before replacing the manifest.
    interrupted = root / "pkg-interrupted.tmp"
    interrupted.write_bytes(b'{"format":1,"packages":')
    assert success("verify").strip() == "Verified 2 locked packages"
    assert "Locked base 1.0.1" in success("update", "base", modified, "--version", "1.0.1")
    assert "Removed upper" in success("remove", "upper")
    assert "Removed base" in success("remove", "base")
    assert success("list").strip() == "0 local packages"
    assert json.loads(lock.read_bytes())["packages"] == {}
    return {"lock_unchanged_on_rejection": 9, "offline_install": True, "explicit_update": True, "interrupted_staging_ignored": True, "go_reads_native_lock": True}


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
    return {"reference_lock_parity": True, "compiled_locked_imports": 2, "rejections": rejections,
            "transactions": verify_transactions(stage0, compiler, directory, library, base, upper)}
