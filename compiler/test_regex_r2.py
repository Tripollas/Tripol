"""Regression tests for reusable, resource-bounded PCRE2 regular expressions."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from bootstrap import run

SOURCE = r'''
import tripol.regex
assert regex.valid("[a-z]+") and not regex.valid("(")
pat=regex.compile("([a-z]+)(?:=(\\d+))?",ignore_case:true)
assert pat.valid() and pat.captures==2
hit=pat.find("! AbC=42 !")
assert hit.found and hit.group()=="AbC=42" and hit.group(1)=="AbC" and hit.group(2)=="42"
assert hit.span().start==2 and hit.span().end==8 and hit.participated(2)
partial=pat.find("item")
assert partial.found and not partial.participated(2) and partial.group(2)==""
assert pat.matches("AbC=42") and not pat.matches("xx AbC=42")
assert not pat.find("123").found and pat.find("123").error==""
letters=regex.compile("\\p{L}+")
assert letters.find("!東京").group()=="東京"
assert letters.find("東京",1).error=="invalid_offset"
words=pat.find_all("a=4 B=2 z")
assert words.error=="" and words.matches.size()==3
empty=regex.compile("(?=.)").find_all("東京")
assert empty.error=="" and empty.matches.size()==2
spans=empty.matches
assert spans[0].start==0 and spans[1].start==3
changed=pat.replace("a=4 b=2","$2:$1",all:true)
assert changed.count==2 and changed.text=="4:a 2:b"
assert pat.replace("a=4","$8").error!=""
assert regex.compile("[",multiline:true).error_offset>=0
stress=""
repeat 100 {stress+="a"}
stress+="!"
assert regex.compile("(a+)+$").find(stress).error=="match_limit"
show "REGEX R2 verified"
'''


def main():
    compiler, launcher = (Path(arg).resolve() for arg in sys.argv[1:])
    root = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(prefix="tripol-regex-") as temporary:
        directory = Path(temporary)
        library = directory / "stdlib"
        shutil.copytree(root / "stdlib", library)
        shutil.copy2(root / "compiler/regex-r2/regex.tri", library / "regex.tri")
        source = directory / "regex.tri"
        source.write_text("\n".join(f'{line}, "regex line {i}"' if line.startswith("assert ") else line
                                    for i, line in enumerate(SOURCE.splitlines(), 1)), encoding="utf-8")
        for profile in ("compact", "balanced", "fast", "debug"):
            binary = directory / (profile + (".exe" if os.name == "nt" else ""))
            run([compiler, "build", source, "--stdlib", library, "--profile", profile, "-o", binary], cwd=directory)
            result = subprocess.run([launcher, binary], cwd=directory, env=dict(os.environ, PATH=""),
                                    encoding="utf-8", capture_output=True, timeout=30)
            assert result.returncode == 0 and result.stdout.strip() == "REGEX R2 verified", (
                profile, result.stdout, result.stderr)
            print(profile + ": " + result.stdout.strip())


if __name__ == "__main__":
    main()
