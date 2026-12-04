"""Create an offline installer bundle from a verified native distribution."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

def package(native, out, root, go_license, vsix=None):
    distribution = json.loads((native / "manifest.json").read_bytes())
    if (distribution.get("format"), distribution.get("platform"), distribution.get("arch")) != (1, "windows", "x86_64"):
        raise ValueError("Expected a Windows x86-64 native package")
    if distribution["version"] != "0.31.0":
        raise ValueError("Expected the TRIPOL 0.31.0 candidate")
    required = {"tripc.exe", "tripol-net-run.exe", "LICENSE", "THIRD_PARTY_NOTICES.md"}
    if not required.issubset(distribution["files"]):
        raise ValueError("Incomplete compiler or launcher")
    libraries = {name for name in distribution["files"] if name.startswith("stdlib/")}
    expected = {"stdlib/" + path.name for path in (root / "stdlib").glob("*.tri")}
    if libraries != expected or len(libraries) != 56:
        raise ValueError("Installer catalog does not match the official distribution")
    files = []
    for name, proof in distribution["files"].items():
        source = native / name
        if source.resolve() != source or not source.is_file():
            raise ValueError(f"Expected a regular native asset {name}")
        data = source.read_bytes()
        if len(data) != proof["size"] or hashlib.sha256(data).hexdigest() != proof["sha256"]:
            raise ValueError(f"Native manifest mismatch for {name}")
        files.append((source, name, "compiler"))
    files += [(go_license, "GO-LICENSE.txt", "compiler"),
              (root / "examples/hello.tri", "examples/hello.tri", "examples"),
              (root / "docs/genesis.md", "docs/compiler.md", "examples")]
    if vsix:
        files.append((vsix, "editor/tripol.vsix", "editor"))
    manifest = {"schema": 1, "product": "TRIPOL", "version": distribution["version"], "files": []}
    out.mkdir(parents=True, exist_ok=True)
    with ZipFile(out / "bundle.zip", "w", ZIP_DEFLATED) as archive:
        for source, name, component in sorted(files, key=lambda asset: asset[1]):
            data = source.read_bytes()
            archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)
            manifest["files"].append({
                "path": name, "size": len(data), "sha256": hashlib.sha256(data).hexdigest(), "component": component,
            })
        archive.writestr(ZipInfo("manifest.json"), json.dumps(manifest, indent=2), compress_type=ZIP_DEFLATED)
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
    parser.add_argument("--go-license", type=Path, required=True, help="LICENSE from the Setup build toolchain")
    parser.add_argument("--vsix", type=Path)
    args = parser.parse_args()
    base = Path(__file__).resolve().parent
    package(args.native.resolve(), base, base.parents[1], args.go_license, args.vsix)
