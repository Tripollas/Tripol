# STATS R2 — BIBLER 0.30 development

61 unique functions (54 planned additions plus accumulator), 10 StatsAccumulator methods and one LinearModel method. Integer arrays and scalar float_list overloads for numerical functions; classification accepts integer 0/1 arrays or bool_list. Population variance/deviation retain existing semantics; sample variants use n-1. Integer total retains checked int64 semantics; floating aggregates use Float64 (integers above 2^53 may lose precision in floating results). Finite observations only, intermediate overflow can fail. Native max array length 4,194,304; browser resource budget is smaller.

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
