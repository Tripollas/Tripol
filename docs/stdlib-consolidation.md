# Standard library consolidation (development branch)

Canonical modules: 43. Retired standard modules: game, physics, particles, sprite, camera, animation, canvas. Their historical source is preserved only under tests/legacy-graphics for internal backend regression tests, and is not embedded or packaged as a standard library. image and events remain supported independently. Native graphics primitives remain internal.

## Migration

- `tripol.stack` → `tripol.collections` (functions prefixed `stack_`)
- `tripol.queue` → `tripol.collections` (functions prefixed `queue_`)
- `tripol.heap` → `tripol.collections` (functions prefixed `heap_`)
- `tripol.dictionary` → `tripol.collections` (functions prefixed `dictionary_`)
- `tripol.search` → `tripol.arrays` (functions prefixed `search_`)
- `tripol.sort` → `tripol.arrays` (functions prefixed `sort_`)
- `tripol.http` → `tripol.web`
- `tripol.https` → `tripol.web`
- `tripol.bitset` → `tripol.bits` (functions prefixed `bitset_`)
- `tripol.utf8` → `tripol.encoding` (functions prefixed `utf8_`)
- `tripol.checksum` → `tripol.crypto`
- `tripol.vector` → `tripol.math` (functions prefixed `vector_`)
- `tripol.matrix` → `tripol.math` (functions prefixed `matrix_`)
- `tripol.buffer` → `tripol.binary` (functions prefixed `buffer_`)
- `tripol.datetime` → `tripol.time`

Former merged module names remain accepted as deprecated compatibility imports during the transition. The scalar/array legacy namespaces forward to their new canonical implementations. HTTP, HTTPS and datetime retain their previous record-compatible APIs temporarily, since old programs explicitly refer to their record types. Old game examples and the released website are historical and need updating before the 0.31 release. No release or main/gh-pages update is made here.
