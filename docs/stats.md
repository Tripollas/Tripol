# STATS R2 — BIBLER 0.30 development

61 unique functions (54 planned additions plus accumulator), 10 StatsAccumulator methods and one LinearModel method. Integer arrays and scalar float_list overloads for numerical functions; classification accepts integer 0/1 arrays or bool_list. Population variance/deviation retain existing semantics; sample variants use n-1. Integer total retains checked int64 semantics; floating aggregates use Float64. Integer differences use same-sign checked-range subtraction before conversion, and opposite-sign operands are converted separately to avoid int64 overflow. Centered integer variance, covariance, correlation, relative quantiles, deviations, standardized moments, histograms, normalization and relative error calculations preserve small integer gaps above 2^53. Absolute Float64 results (mean, quantiles, model intercept and predictions, for example) still round to representable values; very wide data ranges can also lose small relative differences. Finite observations only, intermediate overflow can fail. Native max array length 4,194,304; browser resource budget is smaller.

Mean uses Neumaier compensated summation, variance and paired covariance use Welford online updates; accumulator stores seven scalar fields in constant space and supports add, count, mean, total, variance, sample_variance, deviation, minimum, maximum, reset. The accumulator is mutable, not thread-safe. No additional SIMD reduction or general overflow-proof arithmetic. Geometric mean uses math.ln/exp within its finite exponent domain. RMS scales by maximum absolute value. Quantile uses linear interpolation at q*(n-1) (type 7); mode ties choose smallest value. Histogram returns equal-width counts with maximum in last bin, constant data in first; outliers use Tukey fences. Spearman uses average tied ranks. Skewness is population standardized third moment; kurtosis is excess fourth moment. Coefficient variation uses absolute mean (ratio). Regression fits ordinary least squares with intercept; constant predictor rejected; exact constant target has R²=1. Classification undefined precision/recall/F1 denominators return zero; MAPE rejects zero actual values. Growth and MAPE output percentages; moving averages output complete windows only, linearly weighted average uses weights 1..window, exponential average starts at first observation. Constant normalization yields zeros; z-score for constant data fails. No general ML training or forecasting guarantees.

```tripol
import tripol.stats
a=[1,2,3,4,5]
show stats.mean(a),stats.median(a)
b=[10,20,30,40,50]
m=stats.linear_regression(a,b)
show m.predict(6)
s=stats.accumulator()
s.add(10)
s.add(20)
show s.mean()
```


## Precision and validation

The following example checks the difference between consecutive large integers without changing the public API:

```tripol
import tripol.stats
a=[9007199254740992,9007199254740993,9007199254740994]
show stats.range(a),stats.sample_variance(a)
show stats.difference(a),stats.normalize(a)
```

Expected output:

```text
2.000000 1.000000
[1.000000, 1.000000] [0.000000, 0.500000, 1.000000]
```

Run the dedicated regressions and the million-observation benchmark:

```sh
go test ./core -run '^TestStatsR2' -count=1 -v
go test ./core -run '^TestStatsR2BenchmarkMillion$' -count=1 -v
go test -count=1 ./core ./tests
```

The native tests exercise NANO, BALANCED, TURBO and DEBUG, including positive and negative large integers, opposite-sign int64 limits, translation-invariant statistics and independent numerical references. The browser regression suite in `cmd/tripol-web/test-r3.cjs` executes matching integer and decimal cases against the generated WebAssembly. See the Compiler CI and TRIPOL Web Engine workflows for actual platform results. Report timings only for completed runs, including platform, compiler profile and commit; do not reuse timings from older revisions as current performance.
