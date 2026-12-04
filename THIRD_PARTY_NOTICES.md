# Third-Party Notices

TRIPOL's original source code is licensed under the [Apache License 2.0](LICENSE). Third-party components retain their respective licenses, copyright notices and attribution requirements. Nothing in this document changes those terms or implies endorsement by third-party authors.

## Compiler and reference tooling dependencies

The following inventory is based on [go.mod](go.mod), [go.sum](go.sum) and the license texts retained in this repository, reviewed against revision `7f24615`.

| Component | Version | License | License text |
| --- | --- | --- | --- |
| [coder/websocket](https://github.com/coder/websocket) | 1.8.15 | ISC | [Local notice](core/discord-websocket-LICENSE.txt) |
| [andybalholm/brotli](https://github.com/andybalholm/brotli) | 1.1.1 | MIT | [Local notices](core/http-dependencies-LICENSE.txt) |
| [klauspost/compress](https://github.com/klauspost/compress) | 1.17.11 | BSD-3-Clause; additional MIT and Apache-2.0 notices for specified files | [Local notices](core/http-dependencies-LICENSE.txt) |
| [golang.org/x/net](https://github.com/golang/net) | 0.35.0 | BSD-3-Clause | [Local notices](core/http-dependencies-LICENSE.txt) |
| [xyproto/randomstring](https://github.com/xyproto/randomstring) | 1.0.5 | BSD-3-Clause | [Upstream license](https://github.com/xyproto/randomstring/blob/v1.0.5/LICENSE); reproduced below |

The license files linked above form part of these notices and must be retained where applicable. A module's inclusion in the dependency inventory does not establish that its code is included in every TRIPOL executable.

### Additional toolchain notices

Distributions containing binaries built with the Go toolchain may include Go runtime or standard-library code. Retain the [Go license](https://go.dev/LICENSE) and any applicable component notices from the exact toolchain version used.

## Native network transport

The optional `tripol-net-run` binary uses [libcurl](https://curl.se/libcurl/) and [zlib](https://zlib.net/) for HTTP, WebSocket and zlib-stream, together with the operating system C and C++ runtimes. CI statically incorporates the pinned libcurl source on Linux and includes its license. Linux records the dynamic dependency closure in `DEPENDENCIES.txt`. Windows packages the required MSYS2 UCRT64 DLLs, their package inventory and the licenses published by those packages. [Linux build and source checksum](native/transport/build_curl_linux.sh) · [curl license](https://curl.se/docs/copyright.html) · [zlib license](https://zlib.net/zlib_license.html)

[nlohmann JSON](https://github.com/nlohmann/json) is an MIT-licensed header-only build dependency for the transport. [License](native/transport/nlohmann-json-LICENSE.txt) · [curl license](https://curl.se/docs/copyright.html)

The development launcher links [OpenSSL](https://www.openssl.org/) for CRYPTO R2 and [PCRE2](https://www.pcre.org/) for REGEX R2. The launcher also links [Argon2](https://github.com/P-H-C/phc-winner-argon2) for Argon2id and [c-ares](https://c-ares.org/) for asynchronous DNS. In the Linux development package Argon2 and c-ares are linked statically and ship with their notices. OpenSSL and PCRE2 are provided by system packages. The Windows staging script includes the required DLLs and the applicable MSYS2 package notices.

## Development and benchmark dependencies

The repository also contains comparative benchmarks that use external ecosystems. Their dependencies are separate from the TRIPOL standard library and are not required for ordinary TRIPOL programs.

| Benchmark ecosystem | Selected dependencies | Dependency records |
| --- | --- | --- |
| JavaScript | discord.js | [Manifest](benchmarks/discord_sdks/package.json), [lockfile](benchmarks/discord_sdks/package-lock.json) |
| Python | discord.py, aiohttp, requests, httpx, psutil | [Discord requirements](benchmarks/discord_sdks/requirements.txt), [HTTP requirements](benchmarks/http_r2/requirements.txt) |
| Rust | serenity, serde_json, reqwest, tokio, futures-util | [Discord manifest](benchmarks/discord_sdks/serenity/Cargo.toml), [lockfile](benchmarks/discord_sdks/serenity/Cargo.lock), [HTTP manifest](benchmarks/http_r2/reqwest/Cargo.toml), [lockfile](benchmarks/http_r2/reqwest/Cargo.lock) |

Consult the exact versions' upstream licenses and transitive dependency notices before redistributing these tools. The benchmark list is not an exhaustive license inventory.

## Additional license text

### xyproto/randomstring v1.0.5 — BSD-3-Clause

```text
Copyright 2023 Alexander F. Rødseth

Redistribution and use in source and binary forms, with or without modification, are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this list of conditions and the following disclaimer.

2. Redistributions in binary form must reproduce the above copyright notice, this list of conditions and the following disclaimer in the documentation and/or other materials provided with the distribution.

3. Neither the name of the copyright holder nor the names of its contributors may be used to endorse or promote products derived from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```

## Redistribution and maintenance

- Preserve applicable copyright notices, license texts, attribution notices and disclaimers in source and binary distributions.
- Review the dependency graph and all bundled assets, tools and runtime components for each release, including installers, portable archives, editor extensions and web artifacts.
- Include the applicable full license texts and notices with distributed artifacts; a link to this repository alone may not satisfy redistribution requirements.
- Update this inventory when dependencies or distributed components change.

This document is an initial source-level inventory, not a complete software bill of materials (SBOM), artifact-level license audit or certification of legal compliance.

## Windows candidate installer build tools

The optional offline Windows Setup builds its icon resource with `github.com/akavel/rsrc` v0.10.2 (MIT) and prepares the official PNG/ICO artwork with Pillow 11.3.0 (HPND). These are build tools. The Setup uses Windows PowerShell 5.1 and WPF supplied by Windows.
