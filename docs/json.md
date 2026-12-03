# JSON

Usa `json.get_raw` para leer un campo de un documento de hasta 4.096 bytes, o `json.get_raw_large` para llegar a 65.535 bytes. Cuando necesites varios campos del mismo objeto, usa `json.fields`. Devuelve una proyección que conserva el documento original y guarda los rangos de los campos. Se copia el texto de un valor al llamar a `raw(index)`.

Use `json.get_raw` to read one field from a document up to 4,096 bytes, or `json.get_raw_large` for up to 65,535 bytes. Use `json.fields` to read multiple fields from the same object. The projection keeps the source and stores field ranges. Calling `raw(index)` copies the selected value.

```tripol
import tripol.json

packet = "{\"op\":0,\"s\":42,\"d\":{\"name\":\"TRIPOL\"}}"
fields = json.fields(packet, list(["op", "s", "d"]))
show fields.raw(1)
show json.unquote(json.get_raw_large(fields.raw(2), "name"))
```

Los índices empiezan en cero. Un campo ausente, un índice inválido o un documento malformado devuelve `""`. El valor JSON nulo devuelve `"null"`. Se admite un máximo de 64 selectores y una profundidad de 32. El primer valor con la ortografía exacta de la clave serializada prevalece cuando hay duplicados. La proyección valida el objeto completo, incluso las propiedades que no solicitaste.

Indexes start at zero. A missing field, invalid index or malformed document yields `""`. A JSON null yields `"null"`. The projection supports up to 64 selectors and depth 32. The first matching property wins, using the exact serialized key spelling. The entire object is validated, including omitted properties.

`json.string_equals(raw, text)` compara un valor JSON con texto UTF-8, incluidos escapes y pares sustitutos. `json.unquote` decodifica una cadena. Conserva los valores numéricos como texto si pueden exceder el rango de `int` o `float`. El compilador propio omite tramos ASCII seguros mediante SSE2, con una ruta escalar para escapes, Unicode y el tramo final. La implementación portable usa el escáner escalar. [Pruebas](../compiler/test_json_projection.py)

`json.string_equals(raw, text)` compares a JSON string with UTF-8 text, including escapes and surrogate pairs. `json.unquote` decodes a string. Keep numeric fields as raw text if they can exceed `int` or `float` ranges. The self-hosted native compiler skips safe ASCII runs with SSE2 and uses scalar checks for escapes, Unicode and the tail. Portable builds use the scalar scanner. [Tests](../compiler/test_json_projection.py)

Discord usa esquemas internos con las claves ya entrecomilladas. La comparación nativa comprueba ambos rangos antes de leer y conserva las comprobaciones de la versión escalar. / Discord uses internal pre-quoted key schemas. Native comparison validates both ranges before reading and preserves the scalar path's checks. [Pruebas / Tests](../compiler/test_json_projection.py)
