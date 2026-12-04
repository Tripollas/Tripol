# JSON R2 · Candidata / Development candidate

Genera el catálogo con `python compiler/development_stdlib.py /ruta/stdlib --modules json` y compila con `tripc build ejemplo.tri --stdlib /ruta/stdlib`. La candidata extiende las operaciones publicadas de v0.31. / Stage the catalog with the development library script and pass it to the native compiler with `--stdlib`. The candidate extends the published v0.31 API.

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
