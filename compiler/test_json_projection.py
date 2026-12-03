"""Verify JSON projection semantics through the standalone compiler."""

import argparse
from pathlib import Path
import json
import os
import random
import tempfile

from bootstrap import run


def run_test(compiler):
    cases = [
        ('{}', '', ''),
        (' { "a" : null, "b" : [1, {"escape":"\\uD83D\\uDE80"}] } ', 'null', '[1, {"escape":"\\uD83D\\uDE80"}]'),
        ('{"a":1,"a":2,"b":-9223372036854775808}', '1', '-9223372036854775808'),
        ('{"\\u0061":"escaped","a":"exact","b":1e+999}', '"exact"', '1e+999'),
        ('{"a":"日本🚀","b":0}', '"日本🚀"', '0'),
        ('{"a":1,"b":2} trailing', '', ''),
        ('{"a":1,"b":[true,]}', '', ''),
        ('{"a":1,"b":01}', '', ''),
        ('{"a":1,"b":1e+}', '', ''),
        ('{"a":1,"b":"\\q"}', '', ''),
        ('{"a":1,"b":"\\uD8x0"}', '', ''),
        ('{"a":1,"b":"' + chr(1) + '"}', '', ''),
        ('{"a":1,"b":' + '[' * 33 + '0' + ']' * 33 + '}', '', ''),
        ('{"a":1,"b":"' + 'a' * 5000 + '"}', '1', '"' + 'a' * 5000 + '"'),
    ]
    # Build the raw-control test with a runtime character. Some source lexers
    # deliberately restrict control characters in source text.
    def literal(value):
        if chr(1) in value:
            first, last = value.split(chr(1), 1)
            return f"{literal(first)}+utf8_char(1)+{literal(last)}"
        return json.dumps(value, ensure_ascii=False)

    lines = ['import tripol.json', '''
func verify(source:string,first:string,second:string)->bool {
    parts=json.fields(source,list(["a","missing","b","a"]))
    assert parts.raw(0)==first and parts.raw(3)==first
    assert parts.raw(1)=="" and parts.raw(2)==second
    assert parts.raw(-1)=="" and parts.raw(4)==""
    assert json.get_raw_large(source,"a")==first and json.get_raw_large(source,"b")==second
    return true
}
''']
    for index, case in enumerate(cases):
        lines.append(f"assert verify({','.join(map(literal, case))}), \"JSON case {index}\"")
    for raw, value, matches in [
        ('"plain ASCII"', 'plain ASCII', True), ('"bad"quote"', 'bad"quote', False),
        ('"日本🚀"', '日本🚀', True), ('"\\uD83D\\uDE80"', '🚀', True), ('"\\uD83D"', '�', False),
        ('"a\\tb"', 'a\tb', True), ('"\\n"', 'x', False),
    ]:
        match = 'true' if matches else 'false'
        lines.append(f"assert json.string_equals({literal(raw)},{literal(value)})=={match}")
    # Exercise structural bytes at every position around a 16-byte block.
    differential = []
    for offset in range(32):
        head = '"' + 'x' * offset
        differential.extend([head + '"', head + '\\n' + 'end"', head + 'é🚀"',
                             head + chr(1) + '"', head + '\\q"', head])
    generator = random.Random(0x31044)
    alphabet = 'ab123 \"\n\t日本🚀' + chr(1)
    for _ in range(256):
        value = ''.join(generator.choice(alphabet) for _ in range(generator.randrange(128)))
        raw = json.dumps(value, ensure_ascii=False)
        differential.append(raw if generator.randrange(2) else raw[:-1])
    for index, raw in enumerate(differential):
        try:
            json.loads(raw)
            valid = "true"
        except json.JSONDecodeError:
            valid = "false"
        lines.append(f'assert json.valid({literal(raw)})=={valid}, "JSON differential case {index}"')
    lines.append('assert json.quoted("\\"abc\\"",0,8)==5 and json.quoted("\\"abc",0,4)==-1')
    lines.extend((
        'assert json.__field_key("prefixhello",6,5,"hello")',
        'assert not json.__field_key("x",0,2,"y")',
        'assert json.__field_key("x",-1,0,"")',
        'try {show json.__field_key("x",0,2,"x");assert false} catch caught {assert caught==11}',
        'try {show json.__field_key("xx",0,2,"x");assert false} catch caught {assert caught==11}',
    ))
    lines.append('show "JSON projection verified"')
    with tempfile.TemporaryDirectory(prefix="tripol-json-projection-") as folder:
        directory = Path(folder)
        source = directory / "projection.tri"
        source.write_text("\n".join(lines) + "\n", encoding="utf-8")
        output = directory / ("projection.exe" if os.name == "nt" else "projection")
        library = Path(__file__).resolve().parents[1] / "stdlib"
        run([compiler, "build", source, "-o", output, "--stdlib", library], cwd=directory, isolated=True)
        assert run([output], cwd=directory, isolated=True) == "JSON projection verified\n"
    print(json.dumps({"path_empty": True, "projection_cases": len(cases), "string_comparison_cases": 7,
                      "differential_ascii_escape_cases": len(differential), "bounded_key_cases": 5}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=Path)
    run_test(parser.parse_args().compiler.resolve())
