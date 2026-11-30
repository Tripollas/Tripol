<div align="center">

<img src="assets/tripol-emblem.png" alt="TRIPOL logo" width="240" />

# TRIPOL

**Simple by design. Native by nature.**

A free, open-source programming language designed to make native programming easy.

![Release](https://img.shields.io/badge/version-0.30.0-111827) ![License](https://img.shields.io/badge/license-Apache%202.0-2563eb) ![Targets](https://img.shields.io/badge/targets-Windows%20%7C%20Linux-64748b)

[Website](https://tripollas.github.io/Tripol/) · [Documentation](https://tripollas.github.io/Tripol/docs/) · [Playground](https://tripollas.github.io/Tripol/playground/) · [Download](https://github.com/Tripollas/Tripol/releases)

</div>

## Hello, TRIPOL

```tripol
name = input("What is your name?")
show "Hello", name

numbers = [10, 20, 30]
show "Total:", sum(numbers)
```

TRIPOL combines readable syntax, static type checking and direct native x86-64 compilation. Generated executables do not require a virtual machine or the Go runtime.

## TRIPOL v0.31.0 development

Development continues on `main`. The compiler written in TRIPOL rebuilds its own sources on Windows and Linux, with byte-identical Stage 2 and Stage 3 images on each platform. Compiler CI builds a standalone native CLI with four native code-generation profiles. The development compiler passes the 64 standard-library import probes, runs cooperative native tasks and verifies locked Vault packages. It can also emit experimental WebAssembly modules and print its bound AST with `tripc ir`. The Go reference still powers the Playground and the remaining production tools. [Native CLI, bootstrap and compatibility](docs/genesis.md)

## Get started

The official compiler is **`tripc`**. Build it from source with `go build -o tripc ./cmd/tripc` (use `tripc.exe` on Windows). Previously published installers are unchanged; current source uses the new command names. See [component naming](docs/naming.md).

Download the [experimental releases](https://github.com/Tripollas/Tripol/releases) or [build from source](docs/build.md).

```sh
tripc --version
tripc new Hello
cd Hello
tripc run
tripc build
```

Learn in Spanish with `tripc learn es`, or in English with `tripc learn en`.

## Standard library

The standard library contains **64 built-in libraries and 775 public functions**, excluding methods and duplicate overloads.

| Updated library | Functions |
| --- | ---: |
| [time](docs/time.md) | 17 |
| [datetime](https://tripollas.github.io/Tripol/docs/libraries/datetime.html) | 18 |
| [text](docs/text.md) | 50 |
| [math](docs/math.md) | 70 |
| [random](docs/random.md) | 41 |
| [arrays](docs/arrays.md) | 50 |
| [convert](docs/convert.md) | 60 |
| [stats](docs/stats.md) | 61 |

```tripol
import tripol.text
import tripol.math
import tripol.random

message = "  Hello, TRIPOL  "
show message.trim().upper()
show math.factorial(5)
show random.int(1, 100)
```

These APIs are on `main`; see GitHub Releases for verified experimental downloads. TRIPOL is pre-1.0, with platform-specific features and documented runtime limits.

## Explore

| Resource | Link |
| --- | --- |
| Language and standard library | [Language](docs/language.md) · [Libraries](docs/libraries.md) |
| Discord bots and HTTP | [Discord](docs/discord.md) · [HTTP](docs/http.md) |
| Examples and editor | [Examples](examples/) · [VS Code](vscode/) |
| Compiler and performance | [Build](docs/build.md) · [Benchmarks](BENCHMARKS.md) |
| AI-ready reference | [TRIPOL-AI.md](TRIPOL-AI.md) |
| Project | [Changelog](CHANGELOG.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md) |

## License

Free and open source under [Apache 2.0](LICENSE).

## Mascot

<div align="center">
  <img src="assets/pol.png" alt="Pol, the abstract feathered mascot of TRIPOL" width="260" />

  **Meet Pol, the mascot of TRIPOL.**

  Pol is a curious, abstract character with a black plush body and a swirl of white feathers surrounding a dark core. Its monochrome design reflects the identity of TRIPOL and symbolizes creativity, precision and the freedom to build.

  Like TRIPOL, Pol embodies a simple idea: learning to program should be approachable, while the tools behind it should be powerful.
</div>

