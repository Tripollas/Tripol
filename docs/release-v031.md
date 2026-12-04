# TRIPOL v0.31.0 · Notas de lanzamiento / Release notes

**A programming language for building native applications, automation tools and modern software with clear syntax.**

`tripc` es el compilador y la CLI de la versión publicada. Genera ELF64 para Linux, PE32+ para Windows y WebAssembly para el Playground independiente. El paquete nativo incluye el launcher para transporte, Vault local y el servidor de lenguaje. / `tripc` is the release compiler and CLI. It emits ELF64 for Linux, PE32+ for Windows and WebAssembly for the independent Playground. The native distribution includes the transport launcher, local Vault and the language server.

- El catálogo contiene 56 bibliotecas, 733 funciones públicas, 307 métodos y 1.206 variantes de firmas. / The catalog contains 56 libraries, 733 public functions, 307 methods and 1,206 signature variants.
- `tripol.web` reúne HTTP y HTTPS, incluyendo sesiones, descargas y las continuaciones de Discord. / `tripol.web` unifies HTTP and HTTPS, including sessions, downloads and Discord continuations.
- El instalador de Windows integra el asistente bilingüe de `main-temporal` y empaqueta el compilador y los componentes nativos de la revisión candidata. Linux ofrece una instalación verificable desde terminal. / Windows Setup integrates the bilingual wizard from `main-temporal` and packages the verified release revision's compiler and native components. Linux supports verified terminal installation.
- La API pública previa sigue disponible como documentación de v0.30.0. Los ejemplos de la versión candidata se verifican con su propio inventario. / The previous public API remains documented under v0.30.0. Release examples are verified against their own catalog.

La firma Ed25519 de producción, la revisión visual interactiva en Windows y cualquier validación conectada a Discord tienen sus propias evidencias de aceptación. La v0.31.0 se publicó como versión preliminar. Las referencias cruzadas y el renombrado seguro avanzados del LSP quedan para una versión posterior. / Production Ed25519 signing, interactive Windows visual review and connected Discord validation have separate acceptance evidence. v0.31.0 is the published preview. Advanced LSP references and safe renaming are deferred.

[Informe técnico / Engineering report](phase6-stability.md) · [Instalación / Installation](native-distribution.md) · [Migración / Migration](migration-v031.md) · [Canal de actualizaciones / Update channel](update.md)

[Descargas oficiales / Official downloads](https://github.com/tripollang/Tripol/releases/tag/v0.31.0) · [Validación del instalador corregido / Corrected installer validation](https://github.com/tripollang/Tripol/actions/runs/47355624422)
