# Vault local

En un proyecto con `tripol.lock`, `tripc pkg install` verifica la caché existente. Cuando faltan archivos, `tripc pkg install --from DIR` busca cada paquete como `DIR/NOMBRE.tri`. Comprueba el SHA-256 indicado por el lock y prepara la caché. El lock sigue fijando los mismos bytes. Puedes volver a ejecutar una instalación interrumpida y reutilizar los blobs válidos ya publicados.

In a project with `tripol.lock`, `tripc pkg install` verifies the existing cache. To restore missing files, `tripc pkg install --from DIR` looks up each package as `DIR/NAME.tri`. It checks the lock's SHA-256 and prepares the cache. The lock continues to pin the same bytes. Restart an interrupted installation to reuse any valid blobs already published.

```sh
tripc pkg add geometry_extra ./geometry_extra.tri --version 1.0.0
tripc pkg update geometry_extra ./geometry_extra_1_1.tri --version 1.1.0
tripc pkg list
tripc pkg verify
tripc pkg install --from ./offline
tripc pkg remove geometry_extra
```

`pkg update` requiere un nombre fijado y una versión explícita superior. Cada modificación toma el bloqueo exclusivo, valida dependencias y ciclos y publica el lock de forma transaccional. La publicación de un blob inmutable en la caché y la publicación del lock son operaciones separadas. Vault analiza el código importado y ejecuta el programa únicamente cuando el usuario lo solicita.

`pkg update` requires a locked name and an explicit newer version. Each change takes the exclusive lock, checks dependencies and cycles and publishes the lock transactionally. Publishing an immutable cache blob and committing the lock are separate operations. Vault analyzes imported code and runs the program only on the user's request. [Pruebas / Tests](../compiler/test_vault.py)
