<div align="center">

<img src="assets/tripol-emblem.png" alt="TRIPOL logo" width="240" />

# TRIPOL

**Simple by design. Native by nature.**

A programming language for building native applications, automation tools and modern software with clear syntax.

![Release](https://img.shields.io/badge/version-0.33.0-111827) ![License](https://img.shields.io/badge/license-Apache%202.0-2563eb) ![Targets](https://img.shields.io/badge/targets-Windows%20%7C%20Linux-64748b)

[Website](https://tripollang.github.io/Tripol/) · [Documentation](https://tripollang.github.io/Tripol/docs/) · [Playground](https://tripollang.github.io/Tripol/playground/?engine=independent) · [Download](https://github.com/tripollang/Tripol/releases)

</div>

## TRIPOL 0.33.0 — SYNTAX R4

SYNTAX R4 adds statically specialized generic functions, lambdas, typed dictionaries, destructuring, and optional access to the self-hosted compiler. The independent Playground supports the portable examples. [SYNTAX R4 guide](docs/syntax-r4.md) · [Discord example](examples/discord_userinfo_r4.tri)

## TRIPOL 0.32.1

CLI Experience R1 adds animated build, check and test progress, source diagnostics and terminal customization. [CLI reference](docs/build.md#customization--personalización).

The 0.32 native distribution includes the expanded standard library by default. Use `tripc build app.tri` and run programs using native services with `tripol-net-run`. The VS Code extension selects the native catalog by default. [0.32 library guide](docs/standard-library-v032.md) · [Historical v0.31 browser API](https://tripollang.github.io/Tripol/docs/libraries-v031.html)

## What is TRIPOL?

TRIPOL is a free and open-source, general-purpose programming language designed for professional software development. It combines expressive syntax, static type checking and native compilation, with an emphasis on readable, maintainable code and efficient use of system resources.

TRIPOL is designed for a broad range of applications, including command-line tools, automation, bots, networked applications, data processing and native software. Its goal is to make programming approachable without limiting what individual developers and engineering teams can build.

## Why use TRIPOL?

- **Readable and expressive:** a concise syntax, type inference and structured programming make code easier to write, review and maintain.
- **Native compilation:** generates machine code for Windows and Linux on x86-64. Native executables do not require a virtual machine.
- **Static safety checks:** catches type errors at compile time and provides checked array access and integer arithmetic.
- **Comprehensive standard library:** built-in modules for common programming tasks reduce the need for third-party dependencies.
- **Compiler and tooling:** includes a command-line toolchain, editor support, documentation and a browser-based playground. The v0.31 self-hosting compiler is written in TRIPOL.
- **Open source:** distributed under the Apache 2.0 license, allowing personal and commercial use under its terms. All language features are free.

## A first look

```tripol
name = input("What is your name?")
show "Hello", name

numbers = [10, 20, 30]
show "Total:", sum(numbers)
```

## Get started

Download a [release](https://github.com/tripollang/Tripol/releases) or follow the [build instructions](docs/build.md) to install the compiler, `tripc`.

```sh
tripc --version
tripc new Hello
cd Hello
tripc run
tripc build
```

Explore the [language documentation](https://tripollang.github.io/Tripol/docs/) or try TRIPOL in the [Playground](https://tripollang.github.io/Tripol/playground/?engine=independent).

The 0.33 distribution includes the self-hosted `tripc`, its language server, Vault, the Windows Setup and Linux installer. [Releases](https://github.com/tripollang/Tripol/releases) · [Installation](docs/native-distribution.md)

La distribución 0.33 incluye `tripc`, el servidor de lenguaje, Vault sin conexión, el instalador de Windows y la instalación por terminal en Linux.

The independent [Playground](https://tripollang.github.io/Tripol/playground/?engine=independent) compiles and executes TRIPOL in the browser using the compiler written in TRIPOL. The v0.30 engine remains available for historical compatibility.

Verify the release checksums before installing. Windows Setup is unsigned; the official Ed25519 update feed is not active yet. Local REST/Gateway TLS tests cover Discord R4; live Discord validation remains pending.

## Standard library

TRIPOL 0.32 includes **56 standard libraries**. Eight expanded native modules provide **415 unique functions and methods** (442 signature variants). The historical browser catalog remains available. [v0.31 catalog](https://tripollang.github.io/Tripol/docs/libraries-v031.html)

| Area | Selected modules |
| --- | --- |
| Core utilities | `text`, `convert`, `random` |
| Data and collections | `arrays`, `json`, `collections` |
| Mathematics and statistics | `math`, `stats` |
| Networking | `network`, `web` |
| Files and system utilities | `files`, `system`, `memory` |
| Time and scheduling utilities | `time`, `datetime` |

```tripol
import tripol.text
import tripol.math
import tripol.random

message = "  Hello, TRIPOL  "
show message.trim().upper()
show math.factorial(5)
show random.int(1, 100)
```

Specialized integrations are available as dedicated modules. For example, [`tripol.discord`](docs/discord.md) provides APIs for developing applications that interact with the Discord platform. It is an optional library, not a requirement for using TRIPOL.

See the [complete library reference](docs/libraries.md) for available APIs, examples and platform requirements.

## Migrating from v0.30

Use `tripol.web` for HTTP and HTTPS in new projects. The release keeps compatibility with old HTTP spellings and uses the same transport for both protocols. The seven graphics and game modules are documented in the historical v0.30 catalog. [Migration guide](docs/migration-v031.md) · [Release notes](docs/release-v031.md)

## Project status

TRIPOL is under active development and is currently pre-1.0. API stability, compiler compatibility and platform support continue to evolve. Teams evaluating TRIPOL for production should review the [compiler status and compatibility notes](docs/genesis.md) and test their workloads against the documented capabilities.

## Resources

| Resource | Link |
| --- | --- |
| Language reference | [Language](docs/language.md) |
| Standard library | [Libraries](docs/libraries.md) |
| Networking and integrations | [Web](docs/web.md) · [Discord](docs/discord.md) |
| Examples and editor tooling | [Examples](examples/) · [VS Code](vscode/) |
| Compiler and performance | [Build](docs/build.md) · [Compiler](docs/genesis.md) · [Benchmarks](BENCHMARKS.md) |
| AI-ready reference | [TRIPOL-AI.md](TRIPOL-AI.md) |
| Project development | [Changelog](CHANGELOG.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md) |

## License

TRIPOL is free and open source under the [Apache License 2.0](LICENSE).

## Mascot

<div align="center">
  <img src="assets/pol.png" alt="Pol, the abstract feathered mascot of TRIPOL" width="260" />

  **Meet Pol, the mascot of TRIPOL.**

  Pol represents the principles behind TRIPOL: simplicity, precision and the freedom to build.
</div>

