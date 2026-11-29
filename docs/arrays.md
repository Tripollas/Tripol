# ARRAYS R2 — BIBLER 0.30 development

50 unique functions, preserving the eight original functions. Integer arrays use signed checked int64 elements and a maximum of 4,194,304 elements per native allocation; the web engine has a smaller execution/allocation budget. Array length is fixed; use lists for growable collections.

- `range(start,end,step=1)` and `range(end)`: half-open interval; negative step supported. `repeat(array,times)` repeats the array, or `repeat(value,times)` creates a constant array.
- `slice`, `fill_range`: half-open indices. `binary_search` assumes ascending input and returns the first match or -1. `min`, `max`, `first`, `last` reject empty arrays.
- Mutating functions `fill`, `fill_range`, `sort`, `reverse_in_place`, `swap`, `replace`, `replace_all` require dynamic arrays (e.g. arrays.copy or arrays.make); no borrowed fixed literals/const arrays. Existing copy_into behavior retained. All other new functions returning arrays allocate independent storage. `rotate` returns a right-rotated copy, negative steps rotate left. `unique` keeps first occurrence.
- `sort` uses insertion sort for <=32 elements and in-place heapsort otherwise, O(n log n) worst case, not stable. `sorted` copies then sorts. `unique` sorts a copy and uses binary search to preserve first occurrence, O(n log n) time and O(n) scratch storage.
- `map`, `filter`, `reduce`, `any`, `all` use typed callbacks, visit elements in index order; filter calls predicate exactly once per element. any/all short-circuit; empty any=false, empty all=true. reduce takes explicit initial value.
- Native bulk fill/copy and existing SIMD equality/find helpers are reused. No new SIMD arithmetic path is claimed; overflow semantics are retained. Read-only fixed arrays may be borrowed without copying through the existing compiler ABI. No general zero-copy slice views.

```tripol
import tripol.arrays

numbers = [5, 2, 8, 1, 3]
show arrays.sorted(numbers)
show arrays.filter(numbers, func(n) {return n >= 3})
show arrays.map(numbers, func(n) {return n * 2})
show arrays.reduce(numbers, 0, func(a,b) {return a+b})
```
