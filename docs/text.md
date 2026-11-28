# TEXT R2 — BIBLER v0.30 development

50 public functions. Original byte semantics of size, part, index_of, last_index_of and insert offsets are retained. length, reverse, truncate and padding use Unicode scalar values, not grapheme clusters. Case mapping uses a Unicode snapshot generated from the JavaScript runtime, per scalar, not locale/context-sensitive. is_numeric accepts Unicode decimal digits, is_alpha Unicode letters. equals_ignore_case compares scalar lowercase mappings, not full casefold. remove_accents covers decomposable Latin letters and U+0300–036F combining marks; slug emits ASCII lowercase letters, digits and single hyphens. Full NFC/NFKC normalization is not yet provided. Use repeat_text because repeat is a language keyword. Import tripol.text to use module functions or string methods (for functions whose first argument is a string). The compiler rewrites methods to ordinary calls.

50 funciones públicas. size, part e índices trabajan con bytes; length, reverse, truncate y relleno trabajan con valores escalares Unicode, no grafemas. Las conversiones de caso son por escalar, sin reglas regionales ni contextuales. remove_accents cubre letras latinas descomponibles y marcas U+0300–036F. slug devuelve ASCII. La normalización NFC/NFKC completa queda pendiente. repeat_text evita la palabra reservada repeat. Importa tripol.text y usa funciones de módulo o métodos directos en cadenas. El compilador los transforma en llamadas normales.

```tripol
import tripol.text
show text.upper(text.trim("  hola mundo  "))
show text.slug("Mi primer videojuego")
parts=text.split("Manzana,Pera,Mango",",")
show text.join(parts," | ")
show text.length("España 😀")
```

Transformations using repeated concatenation limit inputs to 2048 bytes and repeat/replace/join outputs to 4096 bytes where indicated in the source. Other operations inherit runtime string/arena limits. Split preserves empty fields; empty separator is invalid. count counts non-overlapping matches and returns 0 for an empty needle. replace ignores an empty needle. lines handles CR, LF and CRLF and omits a final empty line. before returns the entire input when delimiter is absent; after and between return empty. Pad must be exactly one Unicode scalar. See tripol docs text for exact signatures.

Source: stdlib/text.tri. Tests: core/text_r2_test.go.

```tripol
import tripol.text
message="  hola mundo  "
show message.trim().upper()
show "España".length()
```
