"""Stage a native standard-library catalog for development."""
import argparse
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "docs/development-api.json"


def manifest():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))["modules"]


def candidate_source(name, entry):
    source = (ROOT / entry["source"]).read_text(encoding="utf-8")
    if not entry.get("extends_published"):
        return source
    published = (ROOT / "stdlib" / (name + ".tri")).read_text(encoding="utf-8")
    imports = "".join(f"import {module}\n" for module in entry.get("imports", ()))
    return imports + published + "\n" + source


def stage(destination, names=None):
    modules = manifest()
    if names is None:
        names = tuple(modules)
    unknown = set(names) - modules.keys()
    if unknown:
        raise ValueError("Unknown development library: " + ", ".join(sorted(unknown)))
    selected = dict.fromkeys(names)
    for name in names:
        selected.update(dict.fromkeys(modules[name].get("requires", ())))
    shutil.copytree(ROOT / "stdlib", destination)
    for name in selected:
        entry = modules[name]
        if entry.get("source"):
            (destination / (name + ".tri")).write_text(candidate_source(name, entry), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--modules", nargs="+", choices=sorted(manifest()))
    args = parser.parse_args()
    stage(args.destination, args.modules)


if __name__ == "__main__":
    main()
