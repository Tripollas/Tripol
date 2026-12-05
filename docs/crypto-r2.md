# CRYPTO R2 · Referencia nativa / Native reference

Prepara el catálogo con `python compiler/development_stdlib.py /ruta/stdlib --modules crypto`. Compila con `tripc build ejemplo.tri --stdlib /ruta/stdlib`. / Stage the native catalog with the development library script and pass it to the native compiler with `--stdlib`.

Las tres funciones SHA-256 de v0.31 mantienen su implementación. La biblioteca añade OpenSSL en el lanzador para SHA-512, HMAC, AES-GCM, Ed25519 y bytes aleatorios criptográficos. Compila con `compiler/crypto-r2/extension.tri` como reemplazo en un árbol temporal de bibliotecas y ejecuta con el lanzador de la misma revisión. / The existing v0.31 SHA-256 functions retain their implementation. The module adds OpenSSL-backed SHA-512, HMAC, AES-GCM, Ed25519, and cryptographic random bytes to the launcher. Build with the native module overlaid onto a temporary library tree and run with the matching launcher.

Incluido por defecto en el paquete nativo desde 0.32.0, también en 0.33.0. Solo necesitas preparar el catálogo aparte si compilas desde el código fuente. / Bundled by default since native 0.32.0, including 0.33.0. Stage a separate catalog only when building from source.

## Digest y autenticación / Digests and authentication

`sha512` recibe bytes y `sha512_text` usa UTF-8. `hmac_sha256` y `hmac_sha512` reciben clave y mensaje como arreglos de bytes. `CryptoResult` ofrece `success`, `hex`, `error`, `ok()` y `bytes()`. / `sha512` takes bytes and `sha512_text` uses UTF-8. HMAC takes the key and message as byte arrays. `CryptoResult` provides `success`, `hex`, `error`, `ok()`, and `bytes()`.

## Cifrado autenticado / Authenticated encryption

```tripol
import tripol.crypto

key = crypto.random_bytes(32)
assert key.ok(), "Random generation failed"
data = [72, 111, 108, 97]
cipher = crypto.seal(key.bytes(), data)
assert cipher.ok(), "Encryption failed"
plain = crypto.open(key.bytes(), cipher)
assert plain.ok(), "Authentication failed"
show plain.hex
```

`seal` genera un nonce de 96 bits. `open` comprueba la etiqueta antes de devolver bytes. Ambas admiten datos asociados. `aes_gcm_encrypt` y `aes_gcm_decrypt` permiten un nonce explícito para interoperabilidad. El nonce debe ser único para cada operación con una misma clave. AES-GCM admite claves de 16, 24 o 32 bytes y etiquetas de 16 bytes. / `seal` generates a 96-bit nonce. `open` verifies the tag before returning bytes. Both accept associated data. The explicit-nonce operations support interoperability. A nonce must be unique for a given key. AES-GCM accepts 16-, 24-, or 32-byte keys and uses 16-byte tags.

## Firmas y aleatoriedad / Signatures and randomness

Usa `random_bytes(32)` para una semilla Ed25519 y `ed25519_public_key` para derivar la clave pública. `ed25519_sign` firma bytes y `ed25519_verify` devuelve un booleano. `random_bytes` admite 1 a 4.096 bytes. El transporte candidato admite 8.192 bytes por entrada. La API usa memoria ordinaria del proceso para los valores TRIPOL. / Use `random_bytes(32)` for an Ed25519 seed and `ed25519_public_key` to derive the public key. `ed25519_sign` signs bytes and `ed25519_verify` returns a Boolean. Random requests accept 1 to 4,096 bytes. The candidate transport accepts 8,192 bytes per input. TRIPOL values use ordinary process memory.

`compiler/test_crypto_r2.py` comprueba SHA-2, los vectores RFC 4231 y RFC 8032, AES-GCM de NIST y el rechazo de etiquetas, AAD y firmas alteradas. / The test covers SHA-2, RFC 4231 and RFC 8032 vectors, NIST AES-GCM, and rejection of altered tags, associated data, and signatures.

## Contraseñas, derivación e intercambio / Passwords, derivation, and key exchange

`password_hash` genera un registro PHC Argon2id con sal aleatoria. Guarda el campo `encoded` y comprueba contraseñas con `password_verify`. Los valores iniciales son 65.536 KiB, tres pasadas y un carril. El verificador valida los parámetros del registro antes de reservar memoria. `token(size: 32)` genera un identificador aleatorio en hex. / `password_hash` generates a salted Argon2id PHC record. Store its `encoded` field and use `password_verify`. Defaults are 65,536 KiB, three passes, and one lane. Verification bounds the record parameters before allocating memory. `token(size: 32)` generates a random hex identifier.

`sha3_256` y `sha3_512` calculan digest. `hkdf_sha256` deriva material de clave. `x25519_shared_secret` calcula un secreto compartido, que se debe derivar con HKDF dentro de un protocolo que autentique a los participantes. `chacha_seal` genera un nonce aleatorio. `chacha_encrypt` exige que el llamador proporcione un nonce nuevo por clave y `chacha_open` comprueba la etiqueta antes de entregar bytes. / SHA-3 provides digests. HKDF derives key material. X25519 produces a shared secret for derivation within a protocol that authenticates its peers. `chacha_seal` generates a random nonce. Explicit encryption needs a fresh nonce per key and decryption verifies the authentication tag before returning bytes.

<!-- Generated development signatures -->

## Firmas públicas / Public signatures

- `func sha256_bytes(data:ints) ->ints`
- `func sha256(data:ints) ->string`
- `func sha256_text(value:string) ->string`
- `func CryptoResult.ok(self:CryptoResult) ->bool`
- `func CryptoResult.bytes(self:CryptoResult) ->ints`
- `func Ciphertext.ok(self:Ciphertext) ->bool`
- `func Ciphertext.bytes(self:Ciphertext) ->ints`
- `func sha512(data:ints) ->CryptoResult`
- `func sha512_text(value:string) ->CryptoResult`
- `func hmac_sha256(key:ints,data:ints) ->CryptoResult`
- `func hmac_sha512(key:ints,data:ints) ->CryptoResult`
- `func random_bytes(count:int) ->CryptoResult`
- `func seal(key:ints,data:ints,aad:ints) ->Ciphertext`
- `func seal(key:ints,data:ints) ->Ciphertext`
- `func aes_gcm_encrypt(key:ints,nonce:ints,data:ints,aad:ints) ->Ciphertext`
- `func aes_gcm_encrypt(key:ints,nonce:ints,data:ints) ->Ciphertext`
- `func open(key:ints,message:Ciphertext,aad:ints) ->CryptoResult`
- `func open(key:ints,message:Ciphertext) ->CryptoResult`
- `func aes_gcm_decrypt(key:ints,nonce:ints,cipher:ints,tag:ints,aad:ints) ->CryptoResult`
- `func ed25519_public_key(seed:ints) ->CryptoResult`
- `func ed25519_sign(seed:ints,data:ints) ->CryptoResult`
- `func ed25519_verify(public_key:ints,data:ints,signature:ints) ->bool`
- `func sha3_256(data:ints) ->CryptoResult`
- `func sha3_512(data:ints) ->CryptoResult`
- `func sha3_256_text(value:string) ->CryptoResult`
- `func hkdf_sha256(key:ints,salt:ints,info:ints,count=32) ->CryptoResult`
- `func chacha_seal(key:ints,data:ints,aad:ints) ->Ciphertext`
- `func chacha_encrypt(key:ints,nonce:ints,data:ints,aad:ints) ->Ciphertext`
- `func chacha_open(key:ints,message:Ciphertext,aad:ints) ->CryptoResult`
- `func x25519_public_key(key:ints) ->CryptoResult`
- `func x25519_shared_secret(key:ints,peer:ints) ->CryptoResult`
- `func PasswordHash.ok(self:PasswordHash) ->bool`
- `func password_hash(password:string,memory_kib=65536,passes=3,lanes=1) ->PasswordHash`
- `func password_verify(password:string,encoded:string) ->bool`
- `func token(size=32) ->CryptoResult`
