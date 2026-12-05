"""Synchronize current-release documentation only after v0.32.1 is public."""
from pathlib import Path
import json
import re
import sys

main, site = map(Path, sys.argv[1:3])

def change(root, name, transform):
    path = root / name
    old = path.read_text(encoding="utf-8")
    new = transform(old)
    if new != old:
        path.write_text(new, encoding="utf-8")

def current_links(s):
    s = s.replace("/releases/tag/v0.32.0", "/releases/tag/v0.32.1")
    s = s.replace("/releases/download/v0.32.0/", "/releases/download/v0.32.1/")
    s = s.replace("/archive/refs/tags/v0.32.0.zip", "/archive/refs/tags/v0.32.1.zip")
    s = s.replace("/blob/v0.32.0/docs/", "/blob/v0.32.1/docs/")
    for name in ("Setup-x64.exe", "Windows-x64.zip", "Linux-x64.tar.gz"):
        s = s.replace("TRIPOL-v0.32-" + name, "TRIPOL-v0.32.1-" + name)
    return s.replace("tripol-language-0.32.0.vsix", "tripol-language-0.32.1.vsix")

def ai(s):
    s = current_links(s)
    s = s.replace("The current public release is **v0.32.0**.", "The current public release is **v0.32.1**.")
    s = s.replace("La versión pública es v0.32.0.", "La versión pública es v0.32.1.")
    s = s.replace("The separately labeled v0.32.1 CLI section describes a development candidate, not the public release.", "The v0.32.1 CLI section describes the published terminal customization options.")
    s = s.replace("La sección de CLI v0.32.1 identifica funciones de desarrollo, no publicadas.", "La sección de CLI v0.32.1 documenta las opciones publicadas de personalización.")
    s = s.replace("(v0.32.1 development)", "(v0.32.1)")
    s = s.replace("The native CLI candidate adds", "The native CLI adds")
    s = s.replace("These options are **not available in the published v0.32.0 package**. Use them only with a verified v0.32.1 development build or release that explicitly supports them.", "These options are available in v0.32.1 and not in the older v0.32.0 package.")
    s = s.replace("La CLI nativa candidata incorpora", "La CLI nativa incorpora")
    s = s.replace("Las siguientes opciones requieren una compilación verificada de v0.32.1; no están disponibles en la versión pública v0.32.0.", "Las siguientes opciones están disponibles en v0.32.1, no en el paquete anterior v0.32.0.")
    s = s.replace("## API de desarrollo v0.32 / v0.32 development API", "## API nativa v0.32 / v0.32 native API")
    s = s.replace("Usa las referencias de v0.31 de este archivo para generar programas destinados a la versión publicada. Las APIs nativas de desarrollo se habilitan con <code>tripol-net-run --tripc-dev build archivo.tri</code>. Para compilar desde el repositorio, genera un árbol aparte con <code>python compiler/development_stdlib.py DIR</code> y usa <code>--stdlib DIR</code>. / Enable the native development APIs with <code>tripol-net-run --tripc-dev build file.tri</code>. Source builds can stage this catalog separately. The browser Playground uses the published catalog.", "Las ocho bibliotecas nativas ampliadas se incluyen por defecto en la distribución desde v0.32.0. Usa <code>tripc build archivo.tri</code>; ejecuta programas con servicios nativos mediante <code>tripol-net-run</code>. Para compilar desde el repositorio, genera un árbol aparte con <code>python compiler/development_stdlib.py DIR</code> y usa <code>--stdlib DIR</code>. / The eight expanded native libraries are included by default since v0.32.0. Use the native launcher for programs requiring native services. Source builds can stage this catalog separately. The browser retains the v0.31 compatibility catalog.")
    return s.replace("cada módulo candidato. / The bilingual guides document signatures, examples, and limits for each development module.", "cada módulo ampliado. / The bilingual guides document signatures, examples, and limits for each expanded module.")

change(main, "TRIPOL-AI.md", ai)
(site / "TRIPOL-AI.md").write_bytes((main / "TRIPOL-AI.md").read_bytes())
change(main, "README.md", lambda s: s.replace("version-0.32.0-", "version-0.32.1-").replace("## TRIPOL 0.32\n", "## TRIPOL 0.32.1\n\nCLI Experience R1 adds animated build, check and test progress, source diagnostics and terminal customization. [CLI reference](docs/build.md#customization--personalización).\n"))
change(main, "CHANGELOG.md", lambda s: s.replace("## 0.32.1 — CLI Experience R1 (development)", "## 0.32.1 — CLI Experience R1"))
change(main, "docs/build.md", lambda s: s.replace("(v0.32.1 development)", "(v0.32.1)").replace("These are 0.32.1 development options; the published 0.32.0 package does not include the new renderer.", "These options are available in v0.32.1; the older v0.32.0 package does not include the new renderer.").replace("Estas opciones pertenecen a la versión 0.32.1 en desarrollo; el paquete publicado 0.32.0 no incluye el nuevo motor visual.", "Estas opciones están disponibles en v0.32.1; el paquete anterior 0.32.0 no incluye el nuevo motor visual."))
change(main, "docs/native-distribution.md", current_links)
manifest = main / "docs/development-api.json"
data = json.loads(manifest.read_text(encoding="utf-8"))
data["published"] = "0.32.1"
data.pop("candidate", None)
manifest.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def html(s):
    s = current_links(s)
    # Only update current-release metadata, not historical API examples.
    s = s.replace('data-tripol-reviewed-release="0.32.0"', 'data-tripol-reviewed-release="0.32.1"')
    s = s.replace('data-tripol-reviewed-development="0.32.0"', 'data-tripol-reviewed-development="0.32.1"')
    s = s.replace('data-tripol-version="sidebar">TRIPOL / 0.32.0<', 'data-tripol-version="sidebar">TRIPOL / 0.32.1<')
    s = re.sub(r'(data-tripol-version="(?:published|development)">)0\.32\.0<', r'\g<1>0.32.1<', s)
    s = re.sub(r'(data-tripol-release-tag="true"[^>]*>)0\.32\.0<', r'\g<1>0.32.1<', s)
    s = s.replace("Disponible en TRIPOL 0.32.1 en desarrollo. El paquete público 0.32.0 todavía no incluye este motor visual.", "Disponible en TRIPOL 0.32.1. El paquete anterior 0.32.0 no incluye este motor visual.")
    return s.replace("Available in TRIPOL 0.32.1 development. The published 0.32.0 package does not yet include this renderer.", "Available in TRIPOL 0.32.1. The older 0.32.0 package does not include this renderer.")

site_manifest = site / "docs/version.json"
site_versions = json.loads(site_manifest.read_text(encoding="utf-8"))
site_versions["published"] = "0.32.1"
site_versions["development"] = "0.32.1"
site_manifest.write_text(json.dumps(site_versions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

for name in ("index.html", "install.sh", "install.ps1"):
    change(site, name, html)
for p in (site / "docs").rglob("*.html"):
    change(site, p.relative_to(site), html)
for p in (site / "preview").glob("*.html"):
    change(site, p.relative_to(site), html)
assert (main / "TRIPOL-AI.md").read_bytes() == (site / "TRIPOL-AI.md").read_bytes()
