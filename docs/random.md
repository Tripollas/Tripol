# RANDOM R2 — BIBLER 0.30 development

41 public functions (38 new, including generator) and six Generator methods. Old next(seed), unit(seed) and bounded(seed,limit) retain Park–Miller compatibility. New global state uses Xoshiro256++ seeded with SplitMix64, with unbiased rejection sampling for inclusive integer ranges (span at most INT64_MAX). unit() uses the top 53 bits, [0,1). Float range endpoints are subject to binary64 rounding. seed(value) sets the process/run state; reset() repeats the last seed. Automatic seeds use the CPU timestamp counter on native targets and browser crypto randomness when available (clock/Math.random fallback). Not cryptographically secure; not thread safe. generator(value) creates an independent state, reset replays that generator. Aliasing a Generator shares its state. Selection supports typed lists (list, string_list, float_list, bool_list); shuffle/sample return new lists, sampling without replacement of positions, not necessarily unique values. weighted_choice uses finite nonnegative float weights, with positive total; one argument returns index. Normal uses Box–Muller, exponential inverse transform, binomial Bernoulli trials, Poisson Knuth (lambda <=30), triangular inverse CDF. Random strings require ASCII alphabet, length <=2048; not passwords. Points and directions return float_list; angle in radians, color packed RGB24. Native uses 48 bytes of lazy global state, independent state six int64 words plus array/record overhead. Web execution budget still applies. No measured speedup claim.

```tripol
import tripol.random
random.seed(2026)
show random.int(1,100)
show random.choice(list(["Carlos","Pedro","Alex"]))
g=random.generator(42)
show g.int(1,6)
g.reset()
show g.int(1,6)
```

Las 41 funciones incluyen generator para estados independientes; las seis funciones de objeto no se suman al contador. No apto para criptografía. Usa listas tipadas con list([...]); las operaciones no modifican la lista de entrada.
