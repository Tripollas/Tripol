"""Create an offline installer bundle from a verified native distribution."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

def package(native, out, root, vsix=None):
    files = [(native / "tripc.exe", "tripc.exe", "compiler")]
    files += [(p, "stdlib/" + p.name, "compiler") for p in sorted((native / "stdlib").glob("*.tri"))]
    files += [(root / "LICENSE", "LICENSE", "compiler"),
              (root / "examples/hello.tri", "examples/hello.tri", "examples"),
              (root / "docs/genesis.md", "docs/compiler.md", "examples")]
    if vsix:
        files.append((vsix, "editor/tripol.vsix", "editor"))
    if not (native / "tripc.exe").is_file() or not any(x[1].startswith("stdlib/") for x in files):
        raise ValueError("Verified native compiler and standard library required")
    manifest = {"schema": 1, "product": "TRIPOL", "files": []}
    out.mkdir(parents=True, exist_ok=True)
    with ZipFile(out / "bundle.zip", "w", ZIP_DEFLATED) as z:
        for src, name, component in files:
            data = src.read_bytes()
            z.writestr(name, data)
            manifest["files"].append({"path": name, "sha256": hashlib.sha256(data).hexdigest(), "component": component})
        z.writestr("manifest.json", json.dumps(manifest, indent=2))
    from PIL import Image, ImageOps
    with Image.open(root / "assets/pol-feather-vortex.webp") as im:
        im.convert("RGBA").save(out / "pol.png")
    with Image.open(root / "assets/tripol-emblem.png") as source:
        rgba = source.convert("RGBA")
        gray = ImageOps.grayscale(rgba)
        logo = Image.merge("RGBA", (gray, gray, gray, rgba.getchannel("A")))
        logo.thumbnail((512, 512), Image.Resampling.LANCZOS)
        logo.save(out / "logo.png")
        icon = Image.new("RGBA", (256, 256))
        logo.thumbnail((232, 232), Image.Resampling.LANCZOS)
        icon.alpha_composite(logo, ((256-logo.width)//2, (256-logo.height)//2))
        icon.save(out / "tripol.ico", sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("native", type=Path)
    parser.add_argument("--vsix", type=Path)
    args = parser.parse_args()
    base = Path(__file__).resolve().parent
    package(args.native.resolve(), base, base.parents[1], args.vsix)
