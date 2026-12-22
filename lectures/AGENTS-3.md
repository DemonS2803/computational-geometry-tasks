# Lecture 3: Reliable Computation of Geometric Predicates

## Overview
This lecture addresses the practical problem of computing geometric predicates (like the orientation test) correctly when using floating-point arithmetic. It covers error analysis, filtering strategies, and exact arithmetic techniques to ensure algorithmic correctness.

## Key Topics
- **Why epsilon comparisons fail** — fixed thresholds don't scale with input; "don't know" is not "on the line"
- **Consistency requirement** — predicate answers must satisfy mathematical properties (cyclic symmetry, sign flip on swap)
- **Floating-point error model** — $\operatorname{fl}(a \circ b) = (a \circ b)(1+\delta)$, $|\delta| \le u$
- **Machine epsilon and ULP** — binary64 has 53-bit significand; $u = 2^{-53}$
- **Error filter (fast path)** — compute bound $D$; if $|\widehat{E}| > D$, return confirmed sign; otherwise fall back
- **Interval arithmetic** — store guaranteed bounds $[l, r]$; round down for lower, round up for upper
- **Shewchuk's expansion arithmetic** — represent numbers as ordered sums of floating-point values with non-overlapping significant bits
- **FastTwoSum / TwoSum** — exact decomposition of addition into rounded result + remainder
- **Sterbenz lemma** — subtraction of close numbers is exact under IEEE 754
- **Split operation** — decomposing a number into high and low parts for exact multiplication

## Core Mathematics
| Concept | Formula / Definition |
|---|---|
| FP error model | $\operatorname{fl}(a \circ b) = (a \circ b)(1+\delta)$, $|\delta| \le u$ |
| Orientation expression | $E = (a_x-c_x)(b_y-c_y) - (a_y-c_y)(b_x-c_x)$ |
| Error bound (7 ops) | $|\widehat{E}-E| \le (|P|+|Q|)((1+u)^4-1)$ |
| Practical filter | $D = 8u\,\widehat{S}$ where $\widehat{S} = \operatorname{fl}(|\widehat{P}|+|\widehat{Q}|)$ |
| Decision rule | If $|\widehat{E}| > D$ return $\operatorname{sign}(\widehat{E})$; else exact arithmetic |
| Interval addition | $A+B = [\operatorname{rd}(a_0+b_0),\; \operatorname{ru}(a_1+b_1)]$ |
| Interval subtraction | $A-B = [\operatorname{rd}(a_0-b_1),\; \operatorname{ru}(a_1-b_0)]$ |
| FastTwoSum (|a| ≥ |b|) | $x = \operatorname{fl}(a+b), \; b_v = \operatorname{fl}(x-a), \; y = \operatorname{fl}(b-b_v)$ |
| Sterbenz lemma | If $a/2 \le b \le 2a$, then $\operatorname{fl}(a-b) = a-b$ exactly |
| TwoSum (no order assumption) | $x=\operatorname{fl}(a+b)$, recover $a_r, b_r$, then $y=\operatorname{fl}(a_r+b_r)$ |

## Algorithms Discussed
1. **Error bound filter** — estimate worst-case error from computed values; return sign only if interval excludes zero
2. **Interval arithmetic filter** — compute guaranteed bounding interval; return sign if interval does not contain zero
3. **Exact rational arithmetic** — convert float to rational (integer significand / power-of-2 denominator), compute with arbitrary-precision integers (e.g., GMP)
4. **Shewchuk's expansion arithmetic** — represent exact values as sums of floating-point components; build up products and sums exactly

## Implementation Notes
- The error filter requires computing $|\widehat{P}| + |\widehat{Q}|$ separately from $\widehat{E}$ — cannot reuse the same operations
- Constant $8u$ is a power of two for binary64; multiplication is just exponent adjustment (no extra rounding if within range)
- Interval arithmetic requires changing FPU rounding mode (`rd`/`ru`) — compiler must not reorder operations
- Expansion arithmetic preserves ordering of components and non-overlapping significant bits — arbitrary error accumulation does not work
- Exact arithmetic is only needed for degenerate/near-degenerate cases; most calls are answered by the fast filter

## Editorial Notes
Full editorial notes are available in `lecture-3.editorial-notes.md`.

## Recommended Reading
- David Goldberg, "What Every Computer Scientist Should Know About Floating-Point Arithmetic"
- J.R. Shewchuk's papers on adaptive precision arithmetic for geometric predicates

## Prerequisites for Next Lecture
- Reliable orientation predicate is the building block for all subsequent geometric algorithms
- Understanding of error bounds enables analysis of convex hull algorithms that rely heavily on orientation tests
