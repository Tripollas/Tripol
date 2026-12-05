# JSON R2 · Referencia nativa / Native reference

Genera el catálogo con `python compiler/development_stdlib.py /ruta/stdlib --modules json` y compila con `tripc build ejemplo.tri --stdlib /ruta/stdlib`. La biblioteca extiende las operaciones publicadas de v0.31. / Stage the catalog with the development library script and pass it to the native compiler with `--stdlib`. The module extends the published v0.31 API.

Incluido por defecto en el paquete nativo desde 0.32.0, también en 0.33.0. Solo necesitas preparar el catálogo aparte si compilas desde el código fuente. / Bundled by default since native 0.32.0, including 0.33.0. Stage a separate catalog only when building from source.

## Lectura y consultas / Reading and queries

```tripol
import tripol.json

doc = json.parse("{\"items\":[{\"name\":\"TRIPOL\",\"active\":true}]}")
if doc.ok() {
    show doc.pointer("/items/0/name").as_text()
}
```

`parse` valida la gramática y conserva la representación de los números. `Value` distingue valores ausentes, `null`, cadenas, números, booleanos, objetos y arreglos. `get`, `at` y `pointer` consultan objetos, índices y rutas RFC 6901. Las conversiones escalares admiten un valor de respaldo para tipos incompatibles y números fuera del rango nativo. / `parse` validates the grammar and preserves numeric spelling. `Value` distinguishes missing values, null, and JSON types. `get`, `at`, and `pointer` query keys, indices, and RFC 6901 paths. Scalar conversions accept a default for incompatible types and out-of-range numbers.

## Modificación y archivos / Editing and files

`doc.as_object()` devuelve un objeto editable o un error para claves duplicadas. `doc.as_array()` devuelve un arreglo editable. `object()` y `array()` crean contenedores vacíos. Los objetos admiten `set`, `set_null`, `get`, `has`, `keys`, `remove` y `encode`. Los arreglos admiten `add`, `add_null`, `set`, `get`, `remove` y `encode`. Usa `read_value(path)` y `write_value(path, value)` para archivos UTF-8. / Object conversion reports duplicate keys. Object and array builders provide typed mutations and serialization. Use `read_value(path)` and `write_value(path, value)` for UTF-8 documents. The native test covers mixed values, decimal and integer boundaries, duplicate keys, escaped Unicode keys, invalid documents, and a file round-trip with a Unicode path.

## Selección y transformación / Selection and transformation

`doc.select(string_list([...]))` resuelve varios punteros RFC 6901 en el mismo orden y conserva las posiciones ausentes. `Array.map(callback)` transforma los elementos mediante un callback tipado. `merge_patch(original, patch)` aplica RFC 7396, con actualización recursiva de objetos y eliminación de propiedades marcadas como `null`. `Value.compact()` elimina los espacios sintácticos y conserva la notación de números y cadenas. / Select several RFC 6901 pointers in order, including missing results. Transform array elements with a typed callback. Merge patches follow RFC 7396 with recursive object updates and null deleting members. Compact output drops structural whitespace and preserves the spelling of strings and numbers.

<!-- Generated development signatures -->

## Firmas públicas / Public signatures

- `func quote(s:string) -> string`
- `func integer(n:int) -> string`
- `func boolean(b:bool) -> string`
- `func pair(key:string,value:string) -> string`
- `func integers(a:ints) -> string`
- `func ws(s:string,i:int,n:int) ->int`
- `func hex(b:int) ->bool`
- `func digit(b:int) ->bool`
- `func quoted(s:string,i:int,n:int) ->int`
- `func string_equals(raw:string,value:string) ->bool`
- `func unquote(raw:string) ->string`
- `func literal(s:string,i:int,n:int,w:string) ->int`
- `func number(s:string,i:int,n:int) ->int`
- `func value(s:string,i:int,n:int,depth:int) ->int`
- `func valid(s:string) ->bool`
- `func get_raw(s:string,key:string) ->string`
- `func get_raw_large(s:string,key:string) ->string`
- `func Fields.raw(self:Fields,index:int) ->string`
- `func fields(s:string,keys:string_list) ->Fields`
- `func object() ->Object`
- `func Object.set(self:Object,key:string,value:string) ->bool`
- `func Object.set(self:Object,key:string,value:int) ->bool`
- `func Object.set(self:Object,key:string,value:bool) ->bool`
- `func Object.set(self:Object,key:string,value:Object) ->bool`
- `func Object.encode(self:Object) ->string`
- `func Object.with(self:Object,key:string,value:string) ->Object`
- `func Object.with(self:Object,key:string,value:int) ->Object`
- `func Object.with(self:Object,key:string,value:bool) ->Object`
- `func Object.with(self:Object,key:string,value:Object) ->Object`
- `func parse(source:string) ->Value`
- `func Value.ok(self:Value) ->bool`
- `func Value.encode(self:Value) ->string`
- `func Value.kind(self:Value) ->string`
- `func Value.is_null(self:Value) ->bool`
- `func Value.as_text(self:Value,fallback="") ->string`
- `func Value.as_int(self:Value,fallback=0) ->int`
- `func Value.as_float(self:Value,fallback=0.0) ->float`
- `func Value.as_bool(self:Value,fallback=false) ->bool`
- `func Value.get(self:Value,key:string) ->Value`
- `func Value.at(self:Value,index:int) ->Value`
- `func Value.pointer(self:Value,path:string) ->Value`
- `func array() ->Array`
- `func Value.as_array(self:Value) ->Array`
- `func Array.size(self:Array) ->int`
- `func Array.get(self:Array,index:int) ->Value`
- `func Array.add(self:Array,item:Value) ->bool`
- `func Array.add(self:Array,item:string) ->bool`
- `func Array.add(self:Array,item:int) ->bool`
- `func Array.add(self:Array,item:bool) ->bool`
- `func Array.add(self:Array,item:float) ->bool`
- `func Array.add(self:Array,item:Object) ->bool`
- `func Array.add(self:Array,item:Array) ->bool`
- `func Array.add_null(self:Array) ->bool`
- `func Array.set(self:Array,index:int,item:Value) ->bool`
- `func Array.remove(self:Array,index:int) ->bool`
- `func Array.encode(self:Array) ->string`
- `func Object.size(self:Object) ->int`
- `func Object.get(self:Object,key:string) ->Value`
- `func Object.has(self:Object,key:string) ->bool`
- `func Object.keys(self:Object) ->string_list`
- `func Object.set(self:Object,key:string,item:Value) ->bool`
- `func Object.set(self:Object,key:string,item:Array) ->bool`
- `func Object.set(self:Object,key:string,item:float) ->bool`
- `func Object.set_null(self:Object,key:string) ->bool`
- `func Object.remove(self:Object,key:string) ->bool`
- `func Value.as_object(self:Value) ->ObjectResult`
- `func read_value(path:string) ->Value`
- `func write_value(path:string,document:Value) ->bool`
- `func Value.select(self:Value,paths:string_list) ->list[Value]`
- `func Value.compact(self:Value) ->string`
- `func Array.map(self:Array,transform:func(Value)->Value) ->Array`
- `func merge_patch(target:Value,patch:Value) ->Value`
