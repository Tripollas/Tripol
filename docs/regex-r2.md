# REGEX R2 · Referencia nativa / Native reference

Prepara el catálogo con `python compiler/development_stdlib.py /ruta/stdlib --modules regex`. Compila con `tripc build ejemplo.tri --stdlib /ruta/stdlib`. / Stage the native catalog with the development library script and pass it to the native compiler with `--stdlib`.

La biblioteca usa PCRE2 con UTF-8 y propiedades Unicode. Compila con `compiler/regex-r2/regex.tri` como reemplazo en un árbol temporal de bibliotecas y ejecuta con el lanzador de la misma revisión. v0.31 conserva el matcher publicado. / The module uses PCRE2 with UTF-8 and Unicode properties. Build with the native module overlaid onto a temporary library tree and run with the matching launcher. v0.31 retains its published matcher.

Incluido por defecto en el paquete nativo desde 0.32.0, también en 0.33.0. Solo necesitas preparar el catálogo aparte si compilas desde el código fuente. / Bundled by default since native 0.32.0, including 0.33.0. Stage a separate catalog only when building from source.

## Patrones y búsquedas / Patterns and search

```tripol
import tripol.regex

pattern = regex.compile("([a-z]+)=(\\d+)", ignore_case: true)
hit = pattern.find("Nivel=32")
if hit.found {
    show hit.group(1), hit.group(2)
}
```

`compile` acepta `ignore_case`, `multiline` y `dot_all`. `find` busca desde un desplazamiento de byte, `matches` exige coincidencia completa y `find_all` devuelve rangos de coincidencias sin solapamiento. `Match.group(0)` devuelve el texto completo. Usa `participated(index)` para distinguir una captura vacía de un grupo ausente. Los rangos son de bytes, con inicio incluido y fin excluido. / `compile` accepts `ignore_case`, `multiline`, and `dot_all`. `find` searches from a byte offset, `matches` requires a full match, and `find_all` returns nonoverlapping spans. `Match.group(0)` returns the entire match. Use `participated(index)` to tell an empty capture from an absent capture. Offsets are zero-based byte offsets with an exclusive end.

## Reemplazos y límites / Replacements and limits

`pattern.replace(value, replacement, all: true)` admite referencias como `$1` y devuelve texto, número de sustituciones y error. Los patrones compilados se reutilizan en una caché de 32 entradas. Se acotan tamaño de patrón (1.024 bytes), entrada y salida (8.192 bytes), profundidad, heap y pasos de retroceso. `find_all` devuelve hasta 256 rangos o `result_limit`. Los errores de sintaxis incluyen el desplazamiento cuando PCRE2 lo proporciona. / `pattern.replace(value, replacement, all: true)` supports references such as `$1` and returns text, replacement count, and an error. Compiled patterns are reused in a 32-entry cache. Pattern size, input and output size, depth, heap, and backtracking are bounded. `find_all` returns up to 256 ranges or `result_limit`. Syntax errors include the offset when provided by PCRE2.

## Constructor de patrones / Pattern builder

```tripol
import tripol.regex

pattern = regex.pattern()
pattern.digits(min: 3, max: 6)
show pattern.matches("12345")
```

Combina `digits`, `letters` y `literal`, o usa `compile()` para acceder a todos los métodos de un patrón. Los fragmentos de texto literal se escapan. `count`, `extract` y `split` recorren coincidencias sin solapamiento. `replace_literal` conserva los símbolos del reemplazo como texto. `replace` admite las referencias a grupos de PCRE2. / Compose digits, letters, and literals, or compile the builder to use the full pattern API. Count, extract, and split iterate over nonoverlapping matches. Use literal replacement for verbatim text and the existing replacement method for PCRE2 substitutions.

<!-- Generated development signatures -->

## Firmas públicas / Public signatures

- `func compile(pattern:string,ignore_case=false,multiline=false,dot_all=false) ->Pattern`
- `func Pattern.valid(self:Pattern) ->bool`
- `func valid(pattern:string) ->bool`
- `func Pattern.find(self:Pattern,value:string,start=0) ->Match`
- `func Pattern.matches(self:Pattern,value:string) ->bool`
- `func matches(pattern:string,value:string) ->bool`
- `func find(pattern:string,value:string,start=0) ->Match`
- `func Match.span(self:Match,index=0) ->Span`
- `func Match.participated(self:Match,index:int) ->bool`
- `func Match.group(self:Match,index=0) ->string`
- `func Pattern.find_all(self:Pattern,value:string,start=0) ->SearchResult`
- `func Pattern.replace(self:Pattern,value:string,replacement:string,all=false) ->Replacement`
- `func escape(value:string) ->string`
- `func pattern() ->PatternBuilder`
- `func PatternBuilder.literal(self:PatternBuilder,value:string) ->bool`
- `func PatternBuilder.digits(self:PatternBuilder,min=1,max=1) ->bool`
- `func PatternBuilder.letters(self:PatternBuilder,min=1,max=1) ->bool`
- `func PatternBuilder.compile(self:PatternBuilder,ignore_case=false,multiline=false,dot_all=false) ->Pattern`
- `func PatternBuilder.matches(self:PatternBuilder,value:string) ->bool`
- `func Pattern.count(self:Pattern,value:string) ->int`
- `func Pattern.extract(self:Pattern,value:string) ->TextResults`
- `func Pattern.split(self:Pattern,value:string) ->TextResults`
- `func Pattern.replace_literal(self:Pattern,value:string,replacement:string,all=false) ->Replacement`
