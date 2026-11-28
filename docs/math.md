# MATH R2 — BIBLER v0.30 development

70 unique public functions (overloads count once). Integer operations retain checked int64 semantics. Floating-point routines use binary64 and portable TRIPOL code. sqrt uses the existing compiler intrinsic. No claim of correctly rounded libm, SIMD speedups or new constant folding. Transcendental accuracy is assessed with tolerance tests; sin/cos/tan accept angles up to 1e6 radians, tan rejects near poles, exp accepts -708..709, pow uses exp/ln within that range for floats. round is half away from zero; rounding functions return float. mod uses positive modulus. fraction retains sign. infinity/nan are for bit-level classification; the runtime rejects non-finite arithmetic/display. approximately uses absolute tolerance. Integer factorial 0..20, Fibonacci 0..92; divisors 1..1e12. Prime search uses trial division and may be slow on large integers. Combinations/permutations require n<=1e6 and checked results. Existing functions retained; absolute, minimum, maximum, clamp, sign and pow offer overloads.

70 funciones públicas únicas. Operaciones enteras verificadas y float64. Trigonometría en radianes, con funciones radians/degrees. Los límites anteriores son deliberados; no se promete redondeo correcto en todos los casos ni velocidad SIMD. infinity/nan sirven para clasificación, no para aritmética no finita. Documentación de firmas y ejemplos en el sitio oficial.

```tripol
import tripol.math
show math.factorial(5)
show math.pow(2,10)
show math.approximately(math.sin(math.pi()/6.0),0.5)
show math.lerp(0.0,100.0,0.5)
```
