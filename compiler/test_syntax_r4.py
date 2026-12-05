"""Exercise self-hosted SYNTAX R4 with all native profiles and WebAssembly."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from bootstrap import invoke, run


ROOT = Path(__file__).resolve().parents[1]
STDLIB = ROOT / "stdlib"
EXAMPLES = ROOT / "examples"
PROFILES = ("compact", "balanced", "fast", "debug")
EXTENSION = ".exe" if os.name == "nt" else ""

EXTENDED = r'''
func same[T](value:T)->T => value
func use_or[T](value:T?,fallback:T)->T => value ?? fallback
func recur[T](value:T,ready:bool)->T {
    if ready {return value}
    return recur(value,true)
}
func apply[T,U](action:func(T)->U,value:T)->U => action(value)
func format_count(n) => "Count "+text(n)
func cascade[T,U,V](finish:func(U)->V,start:func(T)->U,value:T)->V => finish(start(value))
func first_item[T](items:list[T])->T => items[0]
func empty_list[T]()->list[T] => []
func missing[T]()->T? => null
func totals(base:int,...values:int)->int {
    sum=base
    for n in values {sum+=n}
    return sum
}
func choose(flag:bool)->string {
    if not flag {throw 141}
    return "success"
}
struct Item {name:string;note:string?=null}
func make()->Item {show "one evaluation";return Item("chosen")}
let {name:label,note}=make()
assert label=="chosen" and not note.has()
prefix="label:"
let entries:list[int]=[1,2,3]
mapped=entries.map(n => prefix+text(n))
assert mapped[2]=="label:3" and len(entries)==3
fixed=[9,8]
let [a,b]=fixed
fixed[0]=7
assert a==9 and b==8 and fixed[0]==7
assert same(4)==4 and same("text")=="text"
assert use_or(fallback:"bad",value:some("ok"))=="ok"
assert recur(7,false)==7
assert recur("again",false)=="again"
assert use_or(null,"default")=="default"
assert apply(n => text(n),42)=="42"
assert apply(format_count,42)=="Count 42"
assert apply(&format_count,7)=="Count 7"
assert cascade(s => len(s),n => text(n),42)==2
assert apply(value:"text",action:s => len(s))==4
assert first_item(["one","two"])=="one"
assert first_item([[],[2]]).size()==0
assert first_item([[1,2]]).map(n => n*2)[1]==4
nested=list([[],[2,3]])
assert len(nested[0])==0 and nested[1][1]==3
let from_context:list[string]=empty_list()
let absent:string?=missing()
assert len(from_context)==0 and not absent.has()
let flags:list[string?]=list([1]).map(n => null)
assert len(flags)==1 and not flags[0].has()
assert totals(8)==8 and totals(1,2,3)==6
assert (try choose(false) catch code => text(code))=="141"
assert (try choose(true) catch code => "unexpected")=="success"
assert (some(false) ?? true)==false
assert (some(0) ?? 9)==0
assert (null ?? 4)==4
let empty:Item?=null
assert empty?.note.has()==false
assert (empty?.name ?? null ?? "fallback")=="fallback"
assert (some(Item("x",some("y")))?.note ?? "fallback")=="y"
assert f"{empty?.name ?? "a\\b"}"=="a\\b"
let map:dict[int]=dict()
for n in range(140) {map.set(text(n),n)}
for n in range(70) {assert map.remove(text(n))}
for n in range(70,140) {assert (map[text(n)] ?? -1)==n}
for n in range(70) {map.set("new"+text(n),n)}
assert map.size()==140 and not map.has("0")
keys=map.keys()
keys.clear()
assert map.size()==140
func fetch[T](dict_value:dict[T],key:string)->T? => dict_value[key]
assert (fetch(map,"139") ?? 0)==139
assert (fetch({"a":9},"a") ?? 0)==9
let records:dict[Item]={"x":Item("item")}
assert (fetch(records,"x")?.name ?? "")=="item"
assert (fetch(records,"absent")?.name ?? "")==""
let collided:dict[list[int]]=dict()
collision_keys=string_list(["a","q","A","Q","1"])
for key in collision_keys {collided.set(key,list([byte_at(key,0)]))}
assert collided.remove("a") and collided.remove("A")
assert not collided.remove("a")
for n in range(140) {collided.set(text(n+100),list([n]))}
for n in range(140) {assert (collided[text(n+100)] ?? list())[0]==n}
assert (collided["q"] ?? list())[0]==113
assert (collided["Q"] ?? list())[0]==81
assert (collided["1"] ?? list())[0]==49
for n in range(140) {assert collided.remove(text(n+100))}
assert collided.size()==3 and not collided.has("a")
transformed=apply(d => fetch(d,"q") ?? list(),collided).map(n => n*2)
assert transformed[0]==226
show "extended R4"
'''

PIPELINES = r'''
func values_once(log:list[int])->list[int] {
    log.add(1)
    return [0,1,2,3,4,5,6,7,8]
}
func greater(n:int)->bool => n>1
func times_two(n:int)->int => n*2
let events:list[int]=[]
limit=3
factor=10
fused_values=values_once(events).filter(n => n>limit and n%2==0).map(n => n*factor)
assert len(events)==1 and fused_values.capacity()==3
assert fused_values[0]==40 and fused_values[1]==60 and fused_values[2]==80
fused_values.add(100)
assert fused_values[3]==100 and fused_values.size()==4
selected=list([0,1,2,3,4]).filter(greater).map(times_two)
assert selected.capacity()==3 and selected[0]==4 and selected[2]==8
other=list([0,1,2,3,4]).filter(item => item>2).map(item => item*5)
assert other.capacity()==2 and other[0]==15 and other[1]==20
let data:list[int]=[1,2,3,4,5]
one=data.filter(n => n%2==0).map(n => n*3+10)
two=data.filter(n => n%3==0).map(n => n*4+20)
assert one[0]==16 and one[1]==22 and two.capacity()==1 and two[0]==32
none=list([1,2]).filter(n => n<0).map(n => n*2)
assert none.capacity()==0 and len(none)==0
none.add(12)
assert none[0]==12
let source:list[float]=[0.5,1.5,2.5]
scale=2.0
scaled=source.filter(n => n/scale>0.5).map(n => n*scale)
assert scaled.capacity()==2 and scaled[0]==3.0 and scaled[1]==5.0
assert source[1]==1.5
bools=list([1,2,3]).filter(n => n>1).map(n => n==3)
assert not bools[0] and bools[1]
floats=list([1,2,3]).filter(n => float(n)>1.0).map(n => float(n)/2.0)
assert floats[0]==1.0 and floats[1]==1.5
events.clear()
ordered=list([1,2,3]).filter(func(n) {
    events.add(n)
    return n>1
}).map(func(n) {
    events.add(n+10)
    return n*2
})
assert events[0]==1 and events[1]==2 and events[2]==3
assert events[3]==12 and events[4]==13 and len(events)==5
assert ordered[0]==4 and ordered[1]==6
func record(n:int)->int {show "map entered";return n}
fault=try list([1,2,3]).filter(func(n) {
    if n==3 {throw 162}
    return true
}).map(record)[0] catch code => code
assert fault==162
'''


FALLIBLE_PREDICATE = r'''
func record(n:int)->int {show "map entered";return n}
overflow=list([1,9223372036854775807]).filter(n => n+1>0).map(record)
show overflow[0]
'''


ARENA = r'''
let values:list[int]=[]
for n in range(1000) {values.add(n)}
first=arena_used()
fused=values.filter(n => n%2==0).map(n => n*2)
fused_bytes=arena_used()-first
second=arena_used()
filtered=values.filter(n => n%2==0)
staged=filtered.map(n => n*2)
staged_bytes=arena_used()-second
assert len(fused)==len(staged) and fused.capacity()==staged.capacity()
assert fused[499]==staged[499]
assert fused_bytes+4000<=staged_bytes
'''


ERRORS = (
    ('show 1 ?? 0\n', '?? needs an optional value on its left'),
    ('struct A {name:string}\na=A("x")\nshow a?.name\n', '?. needs an optional record'),
    ('func same[T](a:T,b:T)->T => a\nshow same(1,"x")\n', 'does not match the inferred types'),
    ('func factory[T]()->int => 1\nshow factory()\n', 'Cannot infer type parameter T'),
    ('func apply[T,U](f:func(T)->U)->U {throw 1}\nshow apply(n => n)\n', 'Cannot infer the type of argument f'),
    ('func first[T](items:list[T])->T => items[0]\nshow first([])\n', 'Cannot infer the type of argument items'),
    ('func fetch[T](items:dict[T])->T? => items["x"]\nshow fetch({"x":1,"y":"wrong"})\n', 'Expected int, found string'),
    ('let result:list[string]=list([1]).map(n => n*2)\n', 'Expected string, found int'),
    ('value=list([[],[]])\n', 'Cannot infer list element type'),
    ('func wrong(...items:int,tail:int)->int => 0\n', 'Expected )'),
    ('let x:dict[int]={"z":1}\nx["z"]=2\n', 'Use dict.set'),
    ('let x:list[int]=["bad"]\n', 'Expected int, found string'),
    ('name="Ana"\nshow nmae\n', 'Did you mean name?'),
    ('struct A {name:string}\na=A("x")\nshow a.nmae\n', 'Did you mean name?'),
    ('func output(n:int) => n\nshow try output(1) catch e => "bad"\n', 'Expected int, found string'),
)


def discord_fixture(directory):
    author = {"id": "175928847299117063", "username": "Ana", "avatar": None}
    selected = {"id": "123456789123456789", "username": "Luz", "avatar": "a_" + "a" * 32}
    member = {"user": author, "joined_at": "2020-01-02T01:04:05.000000+00:00"}
    base = {"type": 2, "channel_id": "124", "guild_id": "125", "guild": {"name": "Demo"},
            "channel": {"id": "124", "name": "General", "type": 0}, "member": member}
    command = {"name": "userinfo", "type": 1,
               "options": [{"name": "usuario", "type": 6, "value": selected["id"]}],
               "resolved": {"users": {selected["id"]: selected}}}
    def literal(value):
        return json.dumps(json.dumps(value, separators=(",", ":"), ensure_ascii=False), ensure_ascii=False)
    code = (EXAMPLES / "discord_userinfo_r4.tri").read_text(encoding="utf-8")
    assert code.rstrip().endswith("bot.start()")
    source = directory / "discord-syntax-r4.tri"
    source.write_text(code[:code.rindex("bot.start()")] + f'''
specs=bot.slash_definitions
assert specs.size()==1
specification=specs[0]
assert find_bytes(specification,"\\"name\\":\\"usuario\\"")>=0
assert find_bytes(specification,"\\"type\\":6")>=0
event={literal(dict(base, data=command))}
context=discord.interaction_context(event,"suserinfo/")
guild=context.guild()
assert (guild?.name ?? "")=="Demo"
channel=context.channel()
assert (channel?.name ?? "")=="General"
current=context.member()
assert (current?.joined_at ?? "")=="2020-01-02T01:04:05.000000+00:00"
show bot.preview_interaction({literal({"op":0,"t":"INTERACTION_CREATE","d":dict(base,data=command)})})
show bot.preview_interaction({literal({"op":0,"t":"INTERACTION_CREATE","d":dict(base,data={"name":"userinfo","type":1})})})
''', encoding="utf-8")
    return source


def verify_discord(output):
    chosen, author = [json.loads(line) for line in output.splitlines()]
    for payload, name in ((chosen, "Luz"), (author, "Ana")):
        assert payload["type"] == 4
        data = payload["data"]
        assert data["flags"] == 32768
        root, = data["components"]
        assert root["type"] == 17 and root["accent_color"] == 0x5865F2
        assert any(row.get("content") == f"**Usuario:** {name}" for row in root["components"])
        section, = [row for row in root["components"] if row["type"] == 9]
        assert section["accessory"]["type"] == 11
        if name == "Luz":
            assert section["components"][0]["content"].endswith("Desconocido")
            assert section["accessory"]["media"]["url"].endswith(".gif")
        else:
            assert section["components"][0]["content"].endswith("2020-01-02T01:04:05.000000+00:00")
            assert "/embed/avatars/" in section["accessory"]["media"]["url"]


def main():
    compiler = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory(prefix="tripol-syntax-r4-") as tmp:
        work = Path(tmp)
        source = work / "syntax.tri"
        portable = (EXAMPLES / "syntax_r4.tri").read_text(encoding="utf-8") + EXTENDED + PIPELINES
        source.write_text(portable + ARENA + """
job=async => 6*7
assert (await job)==42
let pending:task[string?]=async => null
let missing_value:string?=await pending
assert not missing_value.has()
let empty_result:list[int]=await (async => [])
assert len(empty_result)==0
""", encoding="utf-8")
        discord = discord_fixture(work)
        fallible = work / "fallible.tri"
        fallible.write_text(FALLIBLE_PREDICATE, encoding="utf-8")
        expected = ["[60, 80]", "Ana Ana Luz", "Ana", "Email: Not set", "96 88",
                    "one evaluation", "extended R4"]
        for profile in PROFILES:
            target = work / (profile + EXTENSION)
            flags = ["--stdlib", STDLIB, "--profile", profile]
            run([compiler, "build", source, *flags, "-o", target], isolated=True)
            assert run([target], isolated=True).splitlines() == expected
            trap = work / ("fallible-" + profile + EXTENSION)
            run([compiler, "build", fallible, *flags, "-o", trap], isolated=True)
            failed = invoke([trap], isolated=True)
            assert failed.returncode != 0 and "map entered" not in failed.stdout, failed.stdout
            discord_target = work / ("discord-" + profile + EXTENSION)
            run([compiler, "build", discord, *flags, "-o", discord_target], isolated=True)
            verify_discord(run([discord_target], isolated=True))
            print(profile + ": native SYNTAX R4 and Discord fixture verified")
        run([compiler, "check", EXAMPLES / "discord_userinfo_r4.tri", "--stdlib", STDLIB], isolated=True)
        combined = work / ("libraries" + EXTENSION)
        run([compiler, "build", EXAMPLES / "syntax_r4_libraries.tri", "--stdlib", STDLIB, "-o", combined], isolated=True)
        assert run([combined], cwd=work, isolated=True).splitlines() == ["Ada Luz", "[30, 80]", "200 2"]
        target = work / "syntax.wasm"
        source.write_text(portable, encoding="utf-8")
        run([compiler, "build", source, "--stdlib", STDLIB, "--target", "wasm", "-o", target], isolated=True)
        javascript = """
const fs = require('node:fs');
const assert = require('node:assert/strict');
const {runTripolWasm} = require(process.argv[1]);
runTripolWasm(fs.readFileSync(process.argv[2])).then(run => {
    assert.deepEqual(run.trimEnd().split('\\n'), JSON.parse(process.argv[3]));
    console.log('WebAssembly SYNTAX R4 verified');
}).catch(error => {console.error(error);process.exitCode=1;});
"""
        print(subprocess.check_output(["node", "-e", javascript, ROOT / "compiler/wasm-host.js",
                                       target, json.dumps(expected)], text=True, timeout=30).strip())
        for number, (program, reason) in enumerate(ERRORS):
            invalid = work / f"invalid-{number}.tri"
            invalid.write_text(program, encoding="utf-8")
            result = invoke([compiler, "check", invalid, "--stdlib", STDLIB], isolated=True)
            assert result.returncode != 0 and reason in result.stdout, (reason, result.stdout)
        print(f"{len(ERRORS)} negative SYNTAX R4 diagnostics verified")


if __name__ == "__main__":
    main()
