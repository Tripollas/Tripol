"""Verify signed native updates against disposable local releases."""

import argparse
from functools import partial
import hashlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from threading import Thread

from native_api_test import local_tls


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def handle(self):
        try:
            super().handle()
        except (BrokenPipeError, ConnectionResetError):
            pass


def verify_updates(compiler, launcher, workspace):
    openssl = os.environ.get("TRIPOL_TEST_OPENSSL") or shutil.which("openssl")
    target = "windows" if os.name == "nt" else "linux"
    extension = ".exe" if os.name == "nt" else ""
    bundle = workspace / "fixture package"
    bundle.mkdir()
    installed = workspace / "installed"
    installed.mkdir()
    key = workspace / "fixture-private.pem"
    public = workspace / "fixture-public.pem"

    def sign_command(*args):
        subprocess.run([openssl, *args], cwd=workspace, check=True,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15)

    sign_command("genpkey", "-algorithm", "ED25519", "-out", key)
    sign_command("pkey", "-in", key, "-pubout", "-out", public)

    source = workspace / "fixture.tri"
    source.write_text('show "TRIPOL 0.32.2"\n', encoding="utf-8")
    fixture = bundle / ("tripc" + extension)
    subprocess.run([compiler, "build", source, "-o", fixture], check=True, capture_output=True)
    shutil.copy2(launcher, bundle / ("tripol-net-run" + extension))
    large_asset = (b"binary\0asset" * 500000)
    (bundle / "large-asset.bin").write_bytes(large_asset)
    stdlib = bundle / "stdlib"
    stdlib.mkdir()
    library_source = b"func triple(n:int)->int {return n*3}\n"
    (stdlib / "math.tri").write_bytes(library_source)
    manifest = bundle / "manifest.json"
    shutil.copy2(public, bundle / "tripol-update.pub")
    signature = bundle / "manifest.sig"
    signed = workspace / "signature.bin"
    entries = {}
    for file in bundle.rglob("*"):
        if file.is_file():
            data = file.read_bytes()
            entries[file.relative_to(bundle).as_posix()] = {"size": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    payload = {"format": 1, "version": "0.32.2", "platform": target, "arch": "x86_64", "files": entries}

    def publish():
        manifest.write_text(json.dumps(payload) + "\n", encoding="utf-8")
        sign_command("pkeyutl", "-sign", "-rawin", "-inkey", key, "-in", manifest, "-out", signed)
        signature.write_text(signed.read_bytes().hex() + "\n", encoding="ascii")

    manifest.write_text(json.dumps(payload) + "\n", encoding="utf-8")
    signer = Path(__file__).resolve().parents[1] / "native" / "sign_update.py"
    sign = [sys.executable, signer, bundle, key, "--openssl", openssl, "--require-trust-anchor"]
    other_key = workspace / "fixture-other.pem"
    sign_command("genpkey", "-algorithm", "ED25519", "-out", other_key)
    wrong = subprocess.run([sys.executable, signer, bundle, other_key, "--openssl", openssl,
                            "--require-trust-anchor"], capture_output=True, timeout=45)
    assert wrong.returncode != 0 and b"does not match" in wrong.stderr
    assert not signature.exists()
    subprocess.run(sign, check=True, capture_output=True, timeout=45)
    clean = dict(os.environ, PATH="", NO_PROXY="127.0.0.1", no_proxy="127.0.0.1",
                 TEMP=str(workspace), TMPDIR=str(workspace))
    clean.pop("TRIPOL_CA_BUNDLE", None)

    def run(*args, feed=False, env=clean):
        prefix = [launcher, compiler] if feed else [compiler]
        return subprocess.run([*prefix, "update", "--key", public, *args], cwd=workspace, env=env,
                              capture_output=True, text=True, encoding="utf-8", timeout=45)

    def local(*args):
        return run("--bundle", bundle, "--to", installed, *args)

    def fail(result, message):
        assert result.returncode == 101 and message in result.stdout, result
        assert not list(installed.iterdir())

    assert "Verified update available: 0.32.2" in local("--check").stdout
    fail(local("--check", "--version", "0.32.3"), "requested version")
    signature.write_text("0" * 128 + "\n")
    fail(local("--check"), "signature verification failed")
    publish()
    entries["../escape.txt"] = next(iter(entries.values()))
    publish()
    fail(local("--check"), "Unsafe or duplicate update path")
    entries.pop("../escape.txt")
    publish()
    preserved = fixture.read_bytes()
    fixture.write_bytes(bytes([preserved[0] ^ 1]) + preserved[1:])
    fail(local(), "Update integrity check failed")
    fixture.write_bytes(preserved[:-1])
    fail(local(), "Update integrity check failed")
    fixture.write_bytes(preserved)
    options = local("--version", "0.32.2")
    assert options.returncode == 0, options
    assert "Installed TRIPOL 0.32.2" in options.stdout
    activated = installed / "0.32.2" / ("tripc" + extension)
    assert subprocess.check_output([activated, "--version"], env=clean).strip() == b"TRIPOL 0.32.2"
    assert activated.read_bytes() == preserved
    assert (activated.parent / "large-asset.bin").read_bytes() == large_asset
    assert (activated.parent / "stdlib" / "math.tri").read_bytes() == library_source
    assert local().returncode == 101 and activated.read_bytes() == preserved

    tls, cert = local_tls(workspace, openssl)
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=bundle)) as server:
        server.socket = tls.wrap_socket(server.socket, server_side=True)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            feed = f"https://127.0.0.1:{server.server_port}/"
            rejected_cert = run("--feed", feed, "--check", feed=True)
            assert rejected_cert.returncode == 101 and "certificate" in rejected_cert.stdout, rejected_cert
            network = dict(clean, TRIPOL_CA_BUNDLE=str(cert))
            destination = workspace / "network installation"
            result = run("--feed", feed, "--to", destination, feed=True, env=network)
            assert result.returncode == 0, result
            assert (destination / "0.32.2" / ("tripc" + extension)).read_bytes() == preserved
            assert (destination / "0.32.2" / "stdlib" / "math.tri").read_bytes() == library_source
        finally:
            server.shutdown()
            thread.join()

    managed = workspace / "managed product Ω"
    managed.mkdir()
    managed_launcher = managed / ("tripol-net-run" + extension)
    shutil.copy2(launcher, managed_launcher)
    shutil.copy2(compiler, managed / ("tripc" + extension))
    for dll in compiler.parent.glob("*.dll"):
        shutil.copy2(dll, managed / dll.name)
    shutil.copy2(public, managed / "tripol-update.pub")

    def manage(*args):
        return subprocess.run([managed_launcher, "--tripc", *args], env=clean, cwd=workspace,
                              capture_output=True, text=True, encoding="utf-8", timeout=45)

    def change_signed_compiler(data):
        fixture.write_bytes(data)
        entries[fixture.name] = {"size": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        publish()

    current = managed / "updates" / "current"
    assert manage("--version").stdout.strip() == "TRIPOL 0.32.1"
    bad_source = workspace / "fail-startup.tri"
    bad_source.write_text("throw 125\n", encoding="utf-8")
    bad_binary = workspace / ("fail-startup" + extension)
    subprocess.run([compiler, "build", bad_source, "-o", bad_binary], check=True, capture_output=True)
    change_signed_compiler(bad_binary.read_bytes())
    rejected = manage("update", "--bundle", bundle)
    assert rejected.returncode == 101 and "startup check" in rejected.stdout, rejected
    assert not current.exists() and manage("--version").stdout.strip() == "TRIPOL 0.32.1"
    change_signed_compiler(preserved)
    deployed = manage("update", "--bundle", bundle)
    assert deployed.returncode == 0 and "Activated TRIPOL 0.32.2" in deployed.stdout, deployed
    assert current.read_bytes() == b"0.32.2\nbundled\n"
    assert manage("--version").stdout.strip() == "TRIPOL 0.32.2"
    active = managed / "updates" / "0.32.2" / fixture.name
    parked = active.with_name("temporary compiler")
    active.rename(parked)
    assert manage("--version").stdout.strip() == "TRIPOL 0.32.1"
    parked.rename(active)
    restored = manage("update", "--rollback")
    assert restored.returncode == 0 and current.read_bytes() == b"bundled\n0.32.2\n", restored
    assert manage("--version").stdout.strip() == "TRIPOL 0.32.1" and active.read_bytes() == preserved
    return {"ed25519": True, "sha256": True, "wrong_version": True, "unsafe_route": True,
            "truncated_asset": True, "large_asset_bytes": len(large_asset), "nested_library_asset": True,
            "unchanged_installed_version": True, "managed_activation": True, "rollback": True,
            "failed_startup_preserved_selection": True,
            "tls_trust_and_rejection": True, "path_empty": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=Path)
    parser.add_argument("launcher", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="tripol-update-") as temp:
        print(json.dumps(verify_updates(args.compiler.resolve(), args.launcher.resolve(), Path(temp))))


if __name__ == "__main__":
    main()
