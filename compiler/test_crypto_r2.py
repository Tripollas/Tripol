"""Official FIPS, RFC, and NIST known-answer tests for the native crypto candidate."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from bootstrap import run

SOURCE = '''
import tripol.crypto

assert crypto.sha256_text("abc")=="ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
hash=crypto.sha512_text("abc")
assert hash.success and hash.hex=="ddaf35a193617abacc417349ae20413112e6fa4e89a97ea20a9eeee64b55d39a2192992a274fc1a836ba3c23a3feebbd454d4423643ce80e2a9ac94fa54ca49f"
key=ints(20)
for i in range(20) {key[i]=11}
data=[72,105,32,84,104,101,114,101]
assert crypto.hmac_sha256(key,data).hex=="b0344c61d8db38535ca8afceaf0bf12b881dc200c9833da726e9376c2e32cff7"
assert crypto.hmac_sha512(key,data).hex=="87aa7cdea5ef619d4ff0b4241a1d6cb02379f4e2ce4ec2787ad0b30545e17cdedaa833b7d6b8a702038b274eaea3f4e4be9d914eeb61f1702e696c203a126854"
zero=ints(16)
nonce=ints(12)
seal=crypto.aes_gcm_encrypt(zero,nonce,zero)
assert seal.success and seal.hex=="0388dace60b6a392f328c2b971b2fe78" and seal.tag=="ab6e47d42cec13bdf53a67b21257bddf"
plain=crypto.open(zero,seal)
assert plain.success and plain.hex=="00000000000000000000000000000000"
bad=crypto.Ciphertext(true,seal.hex,seal.nonce,"bb6e47d42cec13bdf53a67b21257bddf","")
rejected=crypto.open(zero,bad)
assert not rejected.ok() and rejected.hex=="" and rejected.error=="authentication_failed"
key256=ints(32)
aad=[1,2]
bad_aad=[1,3]
structured=crypto.seal(key256,data,aad)
assert structured.ok() and len(structured.nonce)==24
assert crypto.open(key256,structured,aad).ok()
assert not crypto.open(key256,structured,bad_aad).ok()
assert crypto.open(key256,crypto.seal(key256,ints(0))).ok()

// RFC 8032, section 7.1, TEST 1 (empty message).
seed=SEED
public_key=crypto.ed25519_public_key(seed)
assert public_key.hex=="d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
signed=crypto.ed25519_sign(seed,ints(0))
assert signed.hex=="e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b"
assert crypto.ed25519_verify(public_key.bytes(),ints(0),signed.bytes())
other=[0]
assert not crypto.ed25519_verify(public_key.bytes(),other,signed.bytes())
assert not crypto.ed25519_verify(public_key.bytes(),ints(0),ints(63))

a=crypto.random_bytes(32)
b=crypto.random_bytes(32)
assert a.ok() and b.ok() and len(a.bytes())==32 and a.hex!=b.hex
assert not crypto.random_bytes(0).ok()
invalid=[256]
assert not crypto.sha512(invalid).ok()
show "CRYPTO R2 verified"
'''
SEED = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")


def main():
    compiler, launcher = (Path(arg).resolve() for arg in sys.argv[1:])
    root = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(prefix="tripol-crypto-") as temporary:
        directory = Path(temporary)
        libraries = directory / "stdlib"
        shutil.copytree(root / "stdlib", libraries)
        shutil.copy2(root / "compiler/crypto-r2/crypto.tri", libraries / "crypto.tri")
        source = directory / "crypto.tri"
        numbered = [f'{line}, "crypto assertion on line {i}"' if line.startswith("assert ") else line
                    for i, line in enumerate(SOURCE.splitlines(), 1)]
        source.write_text("\n".join(numbered).replace("SEED", repr(list(SEED))), encoding="utf-8")
        for profile in ("compact", "balanced", "fast", "debug"):
            binary = directory / (profile + (".exe" if os.name == "nt" else ""))
            run([compiler, "build", source, "--stdlib", libraries, "--profile", profile, "-o", binary], cwd=directory)
            result = subprocess.run([launcher, binary], cwd=directory, env=dict(os.environ, PATH=""),
                                    encoding="utf-8", capture_output=True, timeout=30)
            assert result.returncode == 0 and result.stdout.strip() == "CRYPTO R2 verified", (
                profile, result.stdout, result.stderr)
            print(profile + ": " + result.stdout.strip())


if __name__ == "__main__":
    main()
