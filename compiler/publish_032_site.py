"""Update public release links, preserving the historical browser catalog."""
from pathlib import Path
import sys

root = Path(sys.argv[1])
def change(name, transform):
    file = root / name
    before = file.read_text(encoding="utf-8")
    file.write_text(transform(before), encoding="utf-8")

def home(s):
    s = s.replace("v0.31.0", "v0.32.0").replace("TRIPOL-v0.31-", "TRIPOL-v0.32-")
    s = s.replace("tripol-language-0.31.0.vsix", "tripol-language-0.32.0.vsix")
    s = s.replace('>0.31.0<', '>0.32.0<').replace('data-tripol-reviewed-release="0.31.0"', 'data-tripol-reviewed-release="0.32.0"')
    s = s.replace('href="docs/libraries-v031.html"', 'href="docs/libraries-v032.html"')
    return s

change("index.html", home)
for name in ("install.sh", "install.ps1"):
    change(name, lambda s: s.replace("v0.31.0", "v0.32.0").replace("TRIPOL-v0.31-", "TRIPOL-v0.32-"))
def note(s):
    return (s.replace("TRIPOL 0.32 — bibliotecas en desarrollo", "TRIPOL 0.32 — bibliotecas nativas")
             .replace("TRIPOL 0.32 — development library previews", "TRIPOL 0.32 — native library reference")
             .replace("Estas referencias describen API sin publicar, no el paquete 0.31.0.", "Estas referencias describen las API nativas incluidas por defecto en el paquete 0.32. El catálogo del navegador conserva su compatibilidad histórica.")
             .replace("These references describe unreleased APIs, not the published 0.31.0 package.", "These references describe the native APIs included by default in the 0.32 package. The browser catalog retains historical compatibility."))
change("docs/index.html", lambda s: note(s).replace('>0.31.0<', '>0.32.0<').replace('TRIPOL / 0.31.0','TRIPOL / 0.32.0').replace('href="libraries-v031.html"', 'href="libraries-v032.html"'))
change("docs/libraries-v031.html", note)
modules = (("files",80),("process",47),("system",27),("crypto",32),("regex",23),("json",57),("network",50),("web",99))
cards = "".join(f'<li><a href="../preview/{name}-r{3 if name == "web" else 2}.html">tripol.{name}</a> · {count}</li>' for name,count in modules)
html = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>TRIPOL 0.32 — Standard library</title><link rel="stylesheet" href="../style.css"><link rel="stylesheet" href="docs.css"></head>'
        '<body class="docs-page"><main class="docs-article" style="max-width:850px;margin:auto;padding:32px">'
        '<p><a href="../index.html">TRIPOL</a> / <a href="index.html">Documentation</a></p><h1>TRIPOL 0.32</h1>'
        '<p>Native standard library / Biblioteca estándar nativa · 415 expanded API entries</p>'
        '<p>These eight expanded modules are included by default in the installed native package. / Los ocho módulos ampliados se incluyen por defecto en el paquete nativo.</p>'
        '<ul>' + cards + '</ul><p><a href="libraries-v031.html">Other modules and browser compatibility catalog / Otros módulos y catálogo compatible con el navegador</a></p>'
        '<p><a href="https://github.com/tripollang/Tripol/releases/tag/v0.32.0">Download / Descargar 0.32</a></p></main></body></html>')
(root / "docs/libraries-v032.html").write_text(html, encoding="utf-8")
for name, _ in modules:
    page = "preview/" + name + "-r" + ("3" if name == "web" else "2") + ".html"
    change(page, lambda s: s.replace("TRIPOL v0.32 development API.", "TRIPOL 0.32 native API.").replace("API de desarrollo de TRIPOL v0.32.", "API nativa de TRIPOL 0.32.").replace(" — TRIPOL development preview", " — TRIPOL 0.32").replace("<small>PREVIEW</small>","<small>0.32</small>"))
