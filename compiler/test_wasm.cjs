'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawnSync } = require('node:child_process');
const { runTripolWasm } = require('./wasm-host.js');

const compiler = path.resolve(process.argv[2]);
const library = path.resolve(__dirname, '..', 'stdlib');
const executableSuffix = process.platform === 'win32' ? '.exe' : '';
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'tripol-self-wasm-'));
const env = { ...process.env, PATH: '', TRIPOL_STDLIB: library, TRIPOL_NO_UPDATE: '1' };

function run(program, args, input) {
  return spawnSync(program, args, { cwd: dir, env, input, encoding: 'utf8', timeout: 10000 });
}

function compile(file, target) {
  const output = file + (target === 'wasm' ? '.wasm' : executableSuffix || '.elf');
  const args = ['build', file, '-o', output];
  if (target === 'wasm') args.push('--target', target);
  const result = run(compiler, args);
  assert.equal(result.status, 0, result.stderr + result.stdout);
  return output;
}

async function verify() {
  const file = path.join(dir, 'program.tri');
  fs.writeFileSync(file, `import tripol.arrays
func side(n:int)->int {show n;return n}
func difference(a:int,b=2)->int {return a-b}
func factorial(n:int)->int {if n<=1 {return 1};return n*factorial(n-1)}
struct Counter {value:int}
func Counter.increase(self:Counter,by:int)->int {self.value+=by;return self.value}
value=Counter(2)
alias=value
show alias.increase(3),value.value,factorial(6),difference(8)
show difference(b:side(2),a:side(10))
fixed=[10,20,30]
copy=arrays.copy(fixed)
copy[1]+=5
fixed[2]=99
show fixed,copy,arrays.total(copy)
large=ints(12000)
large[11999]=123
show large[11999],large[2000],len(large)
n=0
while n<2 {n+=1}
for i in range(6) {
    if i==2 {continue}
    if i==4 {break}
    show i+n
}
show "hur"+"lé",len("♪"),"same"=="same","α"!="β",""=="",2.5*-2.0,float(5)/4.0
show false and 1/0==0,true or 1/0==0,not false
show -9223372036854775807-1,9223372036854775807,-7/3,-7%3
show byte_at("é🎶",0),byte_at("é🎶",1),slice("é🎶",2,6),slice("é🎶",6,6)
show min(side(3),side(-9)),max(side(-5),side(4)),abs(-19),abs(0),abs(8)
func inc(n:int)->int {return n+1}
func make(counter:Counter,offset:int)->func(int)->int {
    outer=func()->func(int)->int {
        return func(n:int)->int {return counter.increase(n)+offset}
    }
    return outer()
}
func invoke(callback:func(int)->int,n:int)->int {return callback(n)}
first=make(value,17)
second=make(value,17)
plain=&inc
show invoke(plain,4),invoke(first,3),first!=second,plain==&inc
show invoke(second,4),value.value
func report()->void {show "indirect void"}
out=&report
out()
let boxed:Counter?=some(value)
let missing:int?=null
show boxed.has(),boxed.unwrap().value,missing.has(),missing.or_else(31)
let present:int?=some(14)
show present.or_else(1/0)
`);
  const wasm = fs.readFileSync(compile(file, 'wasm'));
  assert.ok(WebAssembly.validate(wasm));
  assert.deepEqual(WebAssembly.Module.imports(new WebAssembly.Module(wasm)).map(item => item.name), ['print']);
  const oracle = run(compile(file, 'host'), []);
  assert.equal(oracle.status, 0, oracle.stderr + oracle.stdout);
  assert.equal(await runTripolWasm(wasm), oracle.stdout.replace(/\r\n/g, '\n'));
  const portable = path.join(dir, 'portable.tri');
  const rawReading = JSON.stringify(JSON.stringify({ title: 'Niño', values: [-7, 0, 42] }));
  fs.writeFileSync(portable, `import tripol.json
func twice(n) => n*2
func factorial(n) {if n<=1 {return 1};return n*factorial(n-1)}
func tick(n) {show n;return n}
show f"{{é}} {twice(tick(21))}: {true}, {factorial(5)}"
show f"{\\\"escaped literal\\\"}",json.quote("hello\\t🌍")
show text(-9223372036854775807-1),parse_int("+42"),find_bytes("é🚀!","!"),has_suffix("é🚀!","🚀!")
values=list(0)
alias=values
show values.add(9),alias.add(3),values.capacity(),alias.get(0)
show values.sort(),values,alias.set(0,-7),values[0]
show alias.remove_at(1),values.contains(-7),values.remove(-7),values.size(),values.clear()
names=string_list(["é","β","🚀","a","é"])
show names.sort(),names,names.remove("é"),names
let nested:list[list[int]]=list()
nested.add(values)
values.add(7)
show nested[0].get(0)
data=ints(4)
show array_fill_range(data,1,2,42),array_find(data,42),data
struct Reading {title:string;values:list[int];scale:float=2.5;note:string?=null}
let input:string=${rawReading}
reading=json.decode(Reading,input)
show reading.title,reading.values,reading.scale,reading.note.has()
show json.encode(Reading,reading)
`);
  const portableModule = fs.readFileSync(compile(portable, 'wasm'));
  const nativePortable = run(compile(portable, 'host'), []);
  assert.equal(nativePortable.status, 0, nativePortable.stderr + nativePortable.stdout);
  assert.equal(await runTripolWasm(portableModule), nativePortable.stdout.replace(/\r\n/g, '\n'));
  const injected = path.join(dir, 'malformed-format.tri');
  fs.writeFileSync(injected, 'show f"{1); show 42; (0}"\n');
  const malformed = run(compiler, ['check', injected]);
  assert.equal(malformed.status, 101);
  assert.match(malformed.stdout, /Expected one expression inside interpolation braces/);
  const reader = path.join(dir, 'reader.tri');
  fs.writeFileSync(reader, 'func read(){input("¿Texto?")}\nfunc invoke(callback:func()->string){callback()}\nshow invoke(&read)\nshow len(input())\nshow input()\n');
  const input = fs.readFileSync(compile(reader, 'wasm'));
  const lines = ['\uFEFFNiño 你好 e\u0301 👩🏽‍💻', 'a'.repeat(4092) + '🚀'];
  const nativeInput = run(compile(reader, 'host'), [], lines.join('\r\n') + '\r\n');
  assert.equal(nativeInput.status, 0, nativeInput.stderr);
  assert.equal(await runTripolWasm(input, null, { readLine: () => lines.shift() }), nativeInput.stdout);
  assert.equal(await runTripolWasm(input), '¿Texto?\n\n0\n\n');
  for (const invalidLine of ['a'.repeat(4093) + '🚀', '\uD800', 'another\nline', 'a\0b', 7]) {
    await assert.rejects(runTripolWasm(input, null, { readLine: () => invalidLine }));
  }
  for (const read_line of [() => -1, () => 4097, (dest) => dest === 0 ? 1 : 0]) {
    const badHost = await WebAssembly.instantiate(input, { tripol: { print() {}, read_line } });
    assert.throws(() => badHost.instance.exports._start(), WebAssembly.RuntimeError);
  }
  for (const [index, statement] of [
    'show 9223372036854775807+1', 'show (-9223372036854775807-1)-1',
    'show 3037000500*3037000500', 'show (-9223372036854775807-1)/-1',
    'show (-9223372036854775807-1)%-1', 'show 1/0', 'show 1%0',
    'a=ints(2)\nshow a[-1]', 'a=[1]\na[1]=7', 'a=ints(-1)', 'assert false',
    'let value:int?=null\nshow value.unwrap()',
    'show byte_at("é", -1)', 'show byte_at("é", 2)', 'show slice("x", 1, 0)',
    'show slice("x", 0, 2)', 'show slice("x", -1, 0)', 'show abs(-9223372036854775807-1)',
  ].entries()) {
    const invalid = path.join(dir, `trap-${index}.tri`);
    fs.writeFileSync(invalid, statement + '\n');
    const bad = fs.readFileSync(compile(invalid, 'wasm'));
    assert.ok(WebAssembly.validate(bad));
    await assert.rejects(runTripolWasm(bad), WebAssembly.RuntimeError);
    assert.notEqual(run(compile(invalid, 'host'), []).status, 0);
  }
  const unsupported = path.join(dir, 'unsupported.tri');
  fs.writeFileSync(unsupported, 'show input_int()\n');
  const rejected = run(compiler, ['check', unsupported, '--target', 'wasm']);
  assert.equal(rejected.status, 101);
  assert.match(rejected.stdout, /unsupported\.tri:1:.*WebAssembly backend does not support/);
  console.log('Standalone WebAssembly matched native output for interpolation, recursion, text, collections, closures, optionals, Unicode input and 18 runtime traps.');
}

verify().catch(error => {
  console.error(error);
  process.exitCode = 1;
}).finally(() => fs.rmSync(dir, { recursive: true, force: true }));
