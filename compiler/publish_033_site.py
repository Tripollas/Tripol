"""Promote the verified SYNTAX R4 distribution and its public documentation."""
import hashlib
import json
import re
import sys
from pathlib import Path

main, site, dist = map(Path, sys.argv[1:4])
version = "0.33.0"
previous = "0.32.1"

def change(root, name, transform):
    path = root / name
    old = path.read_text(encoding="utf-8")
    new = transform(old)
    if old != new:
        path.write_text(new, encoding="utf-8")

def json_change(path, transform):
    value = json.loads(path.read_text(encoding="utf-8"))
    transform(value)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def links(s):
    for old, new in [("/releases/tag/v0.32.1", "/releases/tag/v0.33.0"),
                     ("/releases/download/v0.32.1/", "/releases/download/v0.33.0/"),
                     ("/archive/refs/tags/v0.32.1.zip", "/archive/refs/tags/v0.33.0.zip"),
                     ("/blob/v0.32.1/docs/", "/blob/v0.33.0/docs/"),
                     ("TRIPOL-v0.32.1-", "TRIPOL-v0.33.0-"),
                     ("tripol-language-0.32.1.vsix", "tripol-language-0.33.0.vsix")]:
        s = s.replace(old, new)
    return s

def promote_manifest(data):
    assert data["candidate"] == version and data["published"] == previous
    data["published"] = data.pop("candidate")
    # The legacy Discord signatures are still audited against the previous tag;
    # the R4 reference is audited against the active compiler separately.

json_change(main / "docs/development-api.json", promote_manifest)
change(main, "README.md", lambda s: s.replace("version-0.32.1-", "version-0.33.0-")
       .replace("## v0.33 development", "## TRIPOL 0.33.0 — SYNTAX R4")
       .replace("The 0.32 distribution includes", "The 0.33 distribution includes")
       .replace("La distribución 0.32 incluye", "La distribución 0.33 incluye")
       .replace("Live Discord validation remains pending.", "Local REST/Gateway TLS tests cover Discord R4; live Discord validation remains pending."))
change(main, "CHANGELOG.md", lambda s: s.replace("# TRIPOL v0.32.1", "# TRIPOL v0.33.0", 1)
       .replace("## v0.33 development", "## 0.33.0 — SYNTAX R4", 1)
       .replace("retain the published v0.32.1 catalog", "retain the historical browser compatibility catalog"))
change(main, "docs/syntax-r4.md", lambda s: s.replace("TRIPOL v0.33 en desarrollo / TRIPOL v0.33 development", "TRIPOL v0.33.0")
       .replace("Prueba estos ejemplos con un compilador autoalojado construido desde "+chr(96)+"main"+chr(96)+". El paquete publicado v0.32.1 conserva su catálogo y su sintaxis. / Try these examples with a self-hosted compiler built from "+chr(96)+"main"+chr(96)+". The published v0.32.1 package retains its catalog and syntax.",
                "Prueba estos ejemplos con TRIPOL v0.33.0. La versión anterior v0.32.1 conserva su catálogo y su sintaxis. / Try these examples with TRIPOL v0.33.0. The previous v0.32.1 release retains its catalog and syntax."))
change(main, "docs/language.md", lambda s: s.replace("## SYNTAX R4 (v0.33 development / en desarrollo)", "## SYNTAX R4 (v0.33.0)")
       .replace("The new language syntax is available in the self-hosted v0.33 development compiler.", "The new language syntax is available in TRIPOL v0.33.0.")
       .replace("The public v0.32.1 release retains its earlier syntax.", "The previous v0.32.1 release retains its earlier syntax.")
       .replace("La sintaxis nueva está disponible en el compilador autoalojado v0.33 en desarrollo.", "La sintaxis nueva está disponible en TRIPOL v0.33.0.")
       .replace("La v0.32.1 publicada conserva la sintaxis anterior.", "La versión anterior v0.32.1 conserva la sintaxis anterior."))
change(main, "docs/discord-r4.md", lambda s: s.replace("Esta candidata del compilador autoalojado", "TRIPOL v0.33.0")
       .replace("This self-hosted compiler candidate", "TRIPOL v0.33.0"))
change(main, "TRIPOL-AI.md", lambda s: links(s)
       .replace("The current public release is **v0.32.1**.", "The current public release is **v0.33.0 (SYNTAX R4)**.")
       .replace("La versión pública es v0.32.1.", "La versión pública es v0.33.0 (SYNTAX R4).")
       .replace("## SYNTAX R4 en desarrollo / SYNTAX R4 development", "## SYNTAX R4 — v0.33.0")
       .replace("El compilador autoalojado de "+chr(96)+"main"+chr(96)+" incluye", "TRIPOL v0.33.0 incluye")
       .replace("Do not assume libraries, general generics,", "Do not assume undocumented libraries or generic capabilities beyond SYNTAX R4,"))
(site / "TRIPOL-AI.md").write_bytes((main / "TRIPOL-AI.md").read_bytes())

def distribution(s):
    s = links(s)
    s = s.replace("Distribución nativa 0.32 / 0.32 native distribution", "Distribución nativa 0.33 / 0.33 native distribution")
    s = s.replace("Instalación del candidato / Candidate installation", "Instalación pública / Public installation")
    start = s.index("Descarga "+chr(96)+"native-development-Linux")
    end = s.index("En Linux x86-64", start)
    s = s[:start] + ("Descarga los paquetes oficiales de [v0.33.0](https://github.com/tripollang/Tripol/releases/tag/v0.33.0) y verifica SHA256SUMS.txt. Conserva stdlib y el lanzador junto a tripc. / Download the official v0.33.0 packages and verify SHA256SUMS.txt. Keep stdlib and the launcher beside tripc.\n\n") + s[end:]
    start = s.index("Descarga "+chr(96)+"release-candidate-setup-Windows")
    end = s.index("## Bootstrap", start)
    s = s[:start] + """Descarga TRIPOL-v0.33.0-Setup-x64.exe y SHA256SUMS.txt. Comprueba la huella; el instalador no tiene firma Authenticode. / Download the Setup and compare its SHA-256 with SHA256SUMS.txt. Setup is unsigned.

~~~powershell
Get-FileHash ./TRIPOL-v0.33.0-Setup-x64.exe -Algorithm SHA256
Start-Process ./TRIPOL-v0.33.0-Setup-x64.exe -Wait
tripc --version
~~~

ZIP portátil / Portable ZIP: TRIPOL-v0.33.0-Windows-x64.zip. Conserva el contenido junto / Keep the extracted files together.

### Linux x86-64

Descarga el TAR.GZ, install.sh y SHA256SUMS.txt desde la misma versión; verifica las huellas antes de ejecutar. / Download the archive, install.sh and SHA256SUMS.txt from the same release and verify the hashes before running the installer.

~~~sh
sha256sum -c --ignore-missing SHA256SUMS.txt
sh install.sh TRIPOL-v0.33.0-Linux-x64.tar.gz "$(awk '$2 == "TRIPOL-v0.33.0-Linux-x64.tar.gz" {print $1}' SHA256SUMS.txt)"
"$HOME/.local/bin/tripc" --version
~~~

El instalador acepta un prefijo alternativo como tercer argumento. / The installer accepts an alternate prefix as its third argument.

""" + s[end:]
    return s.replace("CLI de desarrollo usa", "CLI nativa usa").replace("development CLI requires", "native CLI requires").replace("lanzador del candidato", "lanzador nativo").replace("candidate launcher", "native launcher")
change(main, "docs/native-distribution.md", distribution)

def versions(data):
    data["published"] = data["development"] = version
json_change(site / "docs/version.json", versions)
# This inventory is the compatibility catalog plus the eight expanded native modules;
# Discord R4 has its own complete separately verified reference.
json_change(site / "docs/library-inventory-v032.json", lambda d: d.update(release=version))

def html(s):
    s = links(s)
    s = s.replace('data-tripol-reviewed-release="0.32.1"', 'data-tripol-reviewed-release="0.33.0"')
    s = s.replace('data-tripol-reviewed-development="0.32.1"', 'data-tripol-reviewed-development="0.33.0"')
    s = s.replace('data-tripol-version="sidebar">TRIPOL / 0.32.1<', 'data-tripol-version="sidebar">TRIPOL / 0.33.0<')
    s = re.sub(r'(data-tripol-version="(?:published|development)">)0\.32\.1<', r'\g<1>0.33.0<', s)
    s = s.replace('data-es="Versión preliminar">Pre-release', 'data-es="Versión pública">Public release')
    s = s.replace("TRIPOL se encuentra en fase preliminar.", "TRIPOL se encuentra en desarrollo activo antes de 1.0.")
    s = s.replace("TRIPOL is in pre-release.", "TRIPOL is under active pre-1.0 development.")
    s = s.replace("Free experimental preview.", "Free public release (pre-1.0).")
    s = s.replace("Versión experimental gratuita.", "Versión pública gratuita (pre-1.0).")
    s = s.replace("compilador independiente de desarrollo", "compilador independiente").replace("independent development compiler", "independent compiler")
    s = s.replace("API de desarrollo de TRIPOL v0.33.", "API nativa de TRIPOL v0.33.0.").replace("TRIPOL v0.33 development API.", "TRIPOL v0.33.0 native API.")
    s = s.replace("Available in the v0.33 development compiler and the independent Playground for portable features. The published v0.32.1 package retains its previous syntax.", "Available in TRIPOL v0.33.0 and the independent Playground for portable features. The previous v0.32.1 package retains its earlier syntax.")
    s = s.replace("Disponible en el compilador v0.33 en desarrollo y en el Playground independiente para las características portables. El paquete público v0.32.1 conserva su sintaxis anterior.", "Disponible en TRIPOL v0.33.0 y en el Playground independiente para las características portables. El paquete anterior v0.32.1 conserva su sintaxis anterior.")
    return s

for path in [site / "index.html", * (site / "docs").rglob("*.html"), * (site / "preview").glob("*.html"), site / "playground/index.html"]:
    change(site, path.relative_to(site), html)
change(site, "docs/index.html", lambda s: s.replace("TRIPOL 0.32 — bibliotecas nativas", "TRIPOL 0.33 — bibliotecas nativas").replace("TRIPOL 0.32 — native library reference", "TRIPOL 0.33 — native library reference").replace("paquete 0.32.", "paquete 0.33.").replace("0.32 package.", "0.33 package."))
for name in ("docs/index.html", "docs/libraries-v032.html"):
    change(site, name, lambda s: s.replace("Los totales cuentan cada función y método público una sola vez. Las variantes de firmas incluyen las sobrecargas. Se excluyen las API históricas que solo están disponibles en el catálogo anterior.", "Los totales corresponden al catálogo base y a las ocho bibliotecas ampliadas en 0.32; las nuevas firmas de Discord R4 se documentan por separado.").replace("Totals count each public function and method once. Signature variants include overloads. Historical APIs available only in the earlier catalog are excluded.", "Totals cover the base catalog and eight expanded 0.32 libraries; new Discord R4 signatures are documented separately.").replace("</article>", '<p><a href="../preview/discord-r4.html"><span data-es="Referencia completa de Discord R4">Complete Discord R4 reference</span></a></p></article>'))
change(site, "docs/discord.html", lambda s: s.replace("</article>", '<p><a href="../preview/discord-r4.html"><span data-es="API de Discord con SYNTAX R4">Discord API with SYNTAX R4</span></a> · <a href="https://github.com/tripollang/Tripol/blob/main/examples/discord_userinfo_r4.tri"><code>userinfo.tri</code></a></p></article>'))
change(site, "docs/docs.js", lambda s: s.replace("SYNTAX R4 preview", "SYNTAX R4").replace("Vista previa de SYNTAX R4", "SYNTAX R4"))
change(site, "playground/playground-r6.js", lambda s: s.replace("SYNTAX R4 (development)", "SYNTAX R4 (0.33.0)").replace("SYNTAX R4 (desarrollo)", "SYNTAX R4 (0.33.0)").replace("TRIPOL v0.32.1", "TRIPOL v0.33.0"))
# Invalidate the public Playground JS cache without changing its API.
change(site, "playground/index.html", lambda s: re.sub(r'(playground-r6\.js)(?:\?[^"]*)?"', r'\1?v=syntax-r4-0330"', s))

def digest(name):
    return hashlib.sha256((dist / name).read_bytes()).hexdigest()

def shell(s):
    s = links(s)
    s = re.sub(r"(?m)^expected='[a-f0-9]{64}'$", "expected='" + digest("TRIPOL-v0.33.0-Linux-x64.tar.gz") + "'", s)
    return re.sub(r"(?m)^installer_hash='[a-f0-9]{64}'$", "installer_hash='" + digest("install.sh") + "'", s)

def powershell(s):
    return re.sub(r"(?m)^\$expected = '[a-f0-9]{64}'$", "$expected = '" + digest("TRIPOL-v0.33.0-Setup-x64.exe") + "'", links(s))

change(site, "install.sh", shell)
change(site, "install.ps1", powershell)
assert (main / "TRIPOL-AI.md").read_bytes() == (site / "TRIPOL-AI.md").read_bytes()
assert digest("TRIPOL-v0.33.0-Linux-x64.tar.gz") in (site / "install.sh").read_text()
assert digest("install.sh") in (site / "install.sh").read_text()
assert digest("TRIPOL-v0.33.0-Setup-x64.exe") in (site / "install.ps1").read_text()
