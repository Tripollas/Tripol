# Component naming

TRIPOL is the language; **tripc** is its production compiler. Use short, descriptive names in new documentation and plain version numbers for future releases. Historical release names, tags, public library APIs, source paths and internal identifiers remain intact.

| Component | Name |
| --- | --- |
| Native compiler | tripc |
| Experimental self-hosting compiler | self |
| Intermediate representation | TIR |
| Native runtime helpers | native |
| WebAssembly backend | web |
| Graphics | gfx |
| Cooperative tasks | async |
| Register optimization | reg |
| Division optimization | div |
| Array optimization | array |
| SIMD routines | simd |
| Vectorization | vec |
| Memory reuse | mem |
| Allocation | alloc |
| Input and output | io |
| Static single assignment | SSA |
| Control flow graph | CFG |
| Parallel analysis | parallel |
| Native linking | link |
| Build caching | cache |
| Profile-guided optimization | PGO |
| Language syntax | syntax |
| Diagnostics | diag |
| Local packages | pkg |
| Benchmarks | bench |
| Editor integration | editor |
| Updates | update |
| HTTP transport | http |
| Learning resources | learn |

## Commands

```sh
go build -o tripc ./cmd/tripc
./tripc --version
./tripc build main.tri --profile fast
./tripc build main.tri --profile compact
./tripc pkg list
./tripc bench --compare --tripol-only
```

On Windows use `go build -o tripc.exe ./cmd/tripc`. The current CLI accepts only `self`, `pkg` and `bench --compare` for these operations. The former commands `genesis`, `arena`, `add`, `remove`, `packages` and `verify` are rejected. Select `compact`, `balanced`, `fast` or `debug`; the former public profile names `nano` and `turbo` are rejected. Internal report and cache IDs remain stable. The root build and existing installer executable filename are unchanged until new packaging is released. The self-hosting compiler is experimental; the name change does not expand its supported language subset.

Published release assets and their historical names are not rewritten. New distribution packaging can adopt the compiler name without breaking existing updates.
