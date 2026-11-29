# CONVERT R2 — BIBLER 0.30

60 unique public functions. The eight legacy unit conversions remain unchanged. Scalar overloads cover int, float, bool, string; type_of additionally recognizes fixed/dynamic integer arrays and scalar lists. Type introspection is overload-based, not reflection over arbitrary records.

- to_int truncates float toward zero after checking finite int64 bounds. Decimal integer text permits ASCII outer whitespace and a sign; overflow and invalid text fail. try_int returns int?.
- to_float parses locale-independent decimal text, optional sign, leading zeros, decimal point and exponent; maximum 1024 input bytes after trimming. Finite binary64 conversion reuses the exact decimal-rational rounding engine from JSON; overflow/invalid text returns null in try_float. Underflow can round to signed zero. to_string(float) uses exact finite decimal expansion, not shortest formatting.
- to_bool recognizes case-insensitive true/false, yes/no, 1/0; finite numeric nonzero is true. try_bool returns bool?. Optional results use has(), unwrap(), or_else(default).
- Bases 2..36: signed int64, uppercase output, case-insensitive input, optional sign, no base prefixes. Includes INT64_MIN.
- Units are case-sensitive; floating outputs, no hidden rounding to integers. KB/MB/GB/TB are decimal; KiB/MiB/GiB/TiB binary. B bytes, bit bits. Gallons and related units are US liquid measures. Temperature C/F/K is arithmetic conversion, not physical-domain validation. Invalid names assert. Universal unit APIs accept int or float input. See source for supported symbols.
- Native x86-64 float-to-int uses a checked CVTTSD2SI conversion; WASM uses equivalent checked truncation. No new compile-time folding or speedup claims.

```tripol
import tripol.convert
show convert.to_int("150")
show convert.try_int("invalid").or_else(0)
show convert.to_float("3.14")
show convert.to_hex(255)
show convert.length(5,"km","m")
show convert.storage(5,"GiB","MiB")
```
