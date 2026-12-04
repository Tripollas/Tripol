"""Exercise JSON value navigation, mutation, and file round-trips in the candidate."""
import os
from pathlib import Path
import sys
import tempfile

from bootstrap import run
from development_stdlib import stage

SOURCE = r'''
import tripol.json
raw=" {\"rows\":[{\"name\":\"東京\",\"value\":1.25},null,false],\"a/b\":{\"~\":33},\"\":true}\n"
doc=json.parse(raw)
assert doc.ok() and doc.kind()=="object"
assert doc.pointer("/rows/0/name").as_text()=="東京"
assert doc.pointer("/rows/0/value").as_float()==1.25
assert doc.pointer("/rows/1").is_null()
assert doc.pointer("/rows/2").ok() and not doc.pointer("/rows/2").as_bool(true)
assert doc.pointer("/a~1b/~0").as_int()==33
assert doc.pointer("/").as_bool()
assert not doc.pointer("/rows/00").ok() and not doc.pointer("rows/0").ok()
assert not doc.pointer("/bad~2").ok() and not doc.get("absent").ok()
assert not json.parse("[1,]").ok() and not json.parse("true false").ok()
assert json.parse("1e999").as_float(2.0)==2.0
assert json.parse("9223372036854775808").as_int(17)==17
assert json.parse("{\"caf\\u00e9\":4}").get("café").as_int()==4
assert json.parse("{\"a\":1,\"\\u0061\":2}").as_object().error=="duplicate_key"
loaded=doc.as_object()
assert loaded.error==""
obj=loaded.object
assert obj.has("rows") and obj.keys().size()==3 and obj.size()==3
assert obj.remove("a/b") and not obj.remove("missing")
assert obj.set_null("extra") and obj.get("extra").is_null()
arr=json.array()
assert arr.add("hello") and arr.add(99) and arr.add(true) and arr.add(1.5)
assert arr.add_null()
assert arr.set(1,json.parse("2"))
assert arr.remove(4) and not arr.remove(4) and arr.size()==4
assert arr.get(1).as_int()==2 and arr.get(3).as_float()==1.5
assert obj.set("rows",arr)
again=json.parse(obj.encode())
assert again.get("rows").as_array().size()==4
assert again.pointer("/rows/0").as_text()=="hello"
assert json.write_value("résultat.json",again)
assert json.read_value("résultat.json").encode()==again.encode()
assert not json.write_value("invalid",json.parse("["))
initial=json.parse("{\"r\":{\"keep\":1,\"remove\":2},\"set\":[1]}")
changes=json.parse("{\"r\":{\"remove\":null,\"insert\":3},\"set\":[2]}")
patched=json.merge_patch(initial,changes)
assert patched.pointer("/r/keep").as_int()==1
assert not patched.pointer("/r/remove").ok()
assert patched.pointer("/r/insert").as_int()==3 and patched.pointer("/set/0").as_int()==2
assert initial.pointer("/r/remove").as_int()==2
selected=patched.select(list(["/r/insert","/missing"]))
assert selected[0].as_int()==3 and not selected[1].ok()
packed=json.parse(" { \"key\": \"a b \\\" c\", \"n\": 2 } ").compact()
assert packed=="{\"key\":\"a b \\\" c\",\"n\":2}"
func double(value:json.Value)->json.Value {return json.parse(text(value.as_int()*2))}
source_array=json.parse("[1,2,3]").as_array()
assert source_array.map(double).encode()=="[2,4,6]"
show "JSON R2 verified"
'''


def main():
    compiler = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory(prefix="tripol-json-r2-") as temporary:
        directory = Path(temporary)
        libraries = directory / "stdlib"
        stage(libraries, ("json",))
        source = directory / "document.tri"
        source.write_text("\n".join(f'{line}, "JSON assertion on line {i}"' if line.startswith("assert ") else line
                                    for i, line in enumerate(SOURCE.splitlines(), 1)), encoding="utf-8")
        for profile in ("compact", "balanced", "fast", "debug"):
            binary = directory / (profile + (".exe" if os.name == "nt" else ""))
            run([compiler, "build", source, "--stdlib", libraries, "--profile", profile, "-o", binary], cwd=directory)
            text = run([binary], cwd=directory, isolated=True).strip()
            assert text == "JSON R2 verified", (profile, text)
            print(profile + ": " + text)


if __name__ == "__main__":
    main()
