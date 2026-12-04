<div align="center">

<img src="assets/tripol-emblem.png" alt="TRIPOL official logo" width="180" />

# TRIPOL — Official Website

**Simple by design. Native by nature.**

[Visit the website](https://tripollang.github.io/Tripol/) · [Documentation](https://tripollang.github.io/Tripol/docs/) · [Playground](https://tripollang.github.io/Tripol/playground/) · [Compiler source](https://github.com/tripollang/Tripol/tree/main)

</div>

## About this branch

The `gh-pages` branch hosts the official static website for TRIPOL, a free experimental programming language that compiles directly to native x86-64 executables.

The compiler and standard library source code live in [`main`](https://github.com/tripollang/Tripol/tree/main).

## TRIPOL v0.31.0 public preview

The published compiler is `tripc`, written in TRIPOL. It supports Windows and Linux x86-64 and independent browser compilation. The previous v0.30 reference is retained for historical compatibility.

- [Current library catalog](https://tripollang.github.io/Tripol/docs/libraries-v031.html): 56 libraries, 733 public functions and 307 methods.
- [Playground](https://tripollang.github.io/Tripol/playground/?engine=independent): 287 verified browser examples and 10 native-only examples.

## Downloads

| Platform | Distribution |
| --- | --- |
| Windows x64 | [Setup EXE](https://github.com/tripollang/Tripol/releases/download/v0.31.0/TRIPOL-v0.31-Setup-x64.exe) |
| Windows x64 | [Portable ZIP](https://github.com/tripollang/Tripol/releases/download/v0.31.0/TRIPOL-v0.31-Windows-x64.zip) |
| Linux x64 | [Tarball](https://github.com/tripollang/Tripol/releases/download/v0.31.0/TRIPOL-v0.31-Linux-x64.tar.gz) |
| VS Code | [VSIX](https://github.com/tripollang/Tripol/releases/download/v0.31.0/tripol-language-0.31.0.vsix) |
| Integrity | [SHA-256](https://github.com/tripollang/Tripol/releases/download/v0.31.0/SHA256SUMS.txt) |

Setup is unsigned; the production Ed25519 feed is pending. Install releases manually and verify checksums. Live Discord validation remains pending.

## Local development

Clone this branch and serve it locally:

```bash
git clone --branch gh-pages --single-branch https://github.com/tripollang/Tripol.git
cd Tripol
python -m http.server 8000
```

Open http://localhost:8000. No Node.js or build step is required.

## Deployment

GitHub Pages serves the root of `gh-pages`. Keep `index.html`, `.nojekyll`, `assets/`, `docs/` and `downloads/` in place. Website changes belong in this branch; compiler changes belong in `main`.

## Contributing

Report issues through the [official repository](https://github.com/tripollang/Tripol/issues). See the [contribution guide](https://github.com/tripollang/Tripol/blob/main/CONTRIBUTING.md), [security policy](https://github.com/tripollang/Tripol/blob/main/SECURITY.md) and [license](https://github.com/tripollang/Tripol/blob/main/LICENSE).

## Source architecture

The production Go compiler is now in [`core/`](https://github.com/tripollang/Tripol/tree/main/core); self is in `compiler/`. CLI integration tests and historical logs are in `tests/`. The root Go entry point remains compatible.


## AI-ready reference / Referencia para IA

[Download TRIPOL-AI.md](TRIPOL-AI.md) — reference for HTTP, syntax and async, including historical snapshots. Attach it to an AI assistant to ask questions or write TRIPOL code.

## Documentation versioning

The published and development versions are defined in `docs/version.json`. After changing the manifest, run `python tools/docs_version.py` to regenerate version labels and `python tools/docs_version.py --check` to validate them. Keep historical examples explicit; never change pinned release assets without verifying their checksums. The Documentation versions workflow checks all reference pages on every website push.

When a version changes, review the build, self, update and overview content before updating their `data-tripol-reviewed-*` markers. The checker deliberately rejects stale download tags in the homepage and installer scripts; update those assets and verify their hashes separately. Historical release examples are not automatically rewritten.
