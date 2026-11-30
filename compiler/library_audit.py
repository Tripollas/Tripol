#!/usr/bin/env python3
"""Compile and run an import probe for each checked-in standard library."""

import argparse
import json
from pathlib import Path
import platform
import tempfile

from bootstrap import invoke


def audit(compiler, library):
    target = platform.system().lower()
    results = {}
    with tempfile.TemporaryDirectory(prefix="tripol-self-libraries-") as work:
        directory = Path(work)
        for module in sorted(library.glob("*.tri")):
            source = directory / f"{module.stem}.tri"
            output = directory / f"{module.stem}.exe"
            source.write_text(f'import tripol.{module.stem}\nshow "loaded"\n', encoding="utf-8")
            result = invoke([compiler], f"{target}\n{source}\n{output}\n{library}\n",
                            cwd=directory, isolated=True)
            if result.returncode:
                diagnostic = next((line for line in result.stdout.splitlines() if ".tri:" in line),
                                  result.stdout.strip())
                # Keep diagnostics reproducible without embedding checkout or temporary paths.
                diagnostic = diagnostic.replace(str(directory), "<probe>").replace(str(library), "stdlib")
                results[module.stem] = {"verified_import": False, "first_diagnostic": diagnostic}
                continue
            if target == "linux":
                output.chmod(0o755)
            executed = invoke([output], cwd=directory, isolated=True)
            passed = executed.returncode == 0 and executed.stdout.strip() == "loaded"
            results[module.stem] = {"verified_import": passed}
            if not passed:
                results[module.stem]["first_diagnostic"] = executed.stdout.strip()
    legacy = set("stack queue heap dictionary search sort http https bitset utf8 checksum vector matrix buffer datetime".split())
    canonical = {name: result for name, result in results.items() if name not in legacy}
    compatibility = {name: result for name, result in results.items() if name in legacy}
    return {"target": target, "verified": sum(x["verified_import"] for x in canonical.values()),
            "total": len(canonical), "libraries": canonical, "compatibility": compatibility}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", type=Path)
    parser.add_argument("--report", type=Path)
    options = parser.parse_args()
    library = Path(__file__).resolve().parent.parent / "stdlib"
    result = audit(options.stage.resolve(), library)
    report = json.dumps(result, indent=2) + "\n"
    if options.report:
        options.report.write_text(report, encoding="utf-8")
    else:
        print(report, end="")


if __name__ == "__main__":
    main()
