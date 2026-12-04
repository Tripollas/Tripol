"""Official FIPS, RFC, and NIST known-answer tests for the native crypto candidate."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from bootstrap import run
from development_stdlib import stage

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
assert crypto.sha3_256_text("abc").hex=="3a985da74fe225b2045c172d6bd390bd855f086e3e9d525b46bfe24511431532"
assert crypto.sha3_512(ints(0)).hex=="a69f73cca23a9ac5c8b567dc185a756e97c982164fe25859e0d1dcc1475c80a615b2123af1f5f94c11e3e9402c3ac558f500199d95b6d3e301758586281dcd26"
hkkey=ints(22)
for i in range(22) {hkkey[i]=11}
saltk=[0,1,2,3,4,5,6,7,8,9,10,11,12]
infok=[240,241,242,243,244,245,246,247,248,249]
assert crypto.hkdf_sha256(hkkey,saltk,infok,42).hex=="3cb25f25faacd57a90434f64d0362f2a2d2d0a90cf1a5a4c5db02d56ecc4c5bf34007208d5b887185865"
secret_a=X_FIXTURE_A
peer=X_FIXTURE_B
assert crypto.x25519_public_key(secret_a).hex=="8520f0098930a754748b7ddcb43ef75a0dbf3a0d26381af4eba4a98eaa9b4e6a"
assert crypto.x25519_shared_secret(secret_a,peer).hex=="4a5d9d5ba4ce2de1728e3bf480350f25e07e21c947d19e3376f09b3c1e161742"
assert not crypto.x25519_shared_secret(secret_a,ints(32)).ok()
// RFC 8439, section 2.8.2.
test_key=CHACHA_KEY
test_nonce=CHACHA_NONCE
test_message=CHACHA_MESSAGE
test_aad=CHACHA_AAD
reference=crypto.chacha_encrypt(test_key,test_nonce,test_message,test_aad)
assert reference.ok() and reference.hex=="d31a8d34648e60db7b86afbc53ef7ec2a4aded51296e08fea9e2b5a736ee62d63dbea45e8ca9671282fafb69da92728b1a71de0a9e060b2905d6a5b67ecd3b3692ddbd7f2d778b8c9803aee328091b58fab324e4fad675945585808b4831d7bc3ff4def08e4b7a9de576d26586cec64b6116" and reference.tag=="1ae10b594f09e26a7e902ecbd0600691"
chacha=crypto.chacha_seal(secret_a,data,aad)
assert chacha.ok() and crypto.chacha_open(secret_a,chacha,aad).hex=="4869205468657265"
assert not crypto.chacha_open(secret_a,chacha,bad_aad).ok()
passwd=crypto.password_hash("pájaro ejemplo",memory_kib:19456,passes:2)
assert passwd.ok()
assert crypto.password_verify("pájaro ejemplo",passwd.encoded)
assert not crypto.password_verify("incorrecto",passwd.encoded)
assert not crypto.password_verify("pájaro ejemplo","$argon2id$v=19$m=999999999,t=3,p=1$AA$AA")
assert not crypto.password_hash("pájaro ejemplo",memory_kib:1).ok()
assert crypto.token().ok() and len(crypto.token().hex)==64
assert not crypto.token(15).ok()
show "CRYPTO R2 verified"
'''
SEED = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")


def main():
    compiler, launcher = (Path(arg).resolve() for arg in sys.argv[1:])
    with tempfile.TemporaryDirectory(prefix="tripol-crypto-") as temporary:
        directory = Path(temporary)
        libraries = directory / "stdlib"
        stage(libraries, ("crypto",))
        source = directory / "crypto.tri"
        numbered = [f'{line}, "crypto assertion on line {i}"' if line.startswith("assert ") else line
                    for i, line in enumerate(SOURCE.splitlines(), 1)]
        vectors = {
            "SEED": SEED,
            "X_FIXTURE_A": bytes.fromhex("77076d0a7318a57d3c16c17251b26645df4c2f87ebc0992ab177fba51db92c2a"),
            "CHACHA_KEY": bytes(range(128, 160)),
            "CHACHA_NONCE": bytes.fromhex("070000004041424344454647"),
            "CHACHA_MESSAGE": (b"Ladies and Gentlemen of the class of '99: If I could offer you only one tip "
                               b"for the future, sunscreen would be it."),
            "CHACHA_AAD": bytes.fromhex("50515253c0c1c2c3c4c5c6c7"),
            "X_FIXTURE_B": bytes.fromhex("de9edb7d7b7dc1b4d35b61c2ece435373f8343c85b78674dadfc7e146f882b4f"),
        }
        program = "\n".join(numbered)
        for label, data in vectors.items():
            program = program.replace(label, repr(list(data)))
        source.write_text(program, encoding="utf-8")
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
