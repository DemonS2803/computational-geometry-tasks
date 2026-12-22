# Lecture 6: Spatial Indexing — Points, Segments, and Rectangles

## Overview
This lecture introduces spatial indexing structures for geometric queries in low dimensions. It covers range queries, nearest neighbor search, and segment/rectangle intersection — foundational topics for geometric databases, computer graphics, and computational physics.

## Key Topics
- **Why spatial indexes** — eliminate $O(n)$ per-query scans; trade-offs: build time, memory, query time, update cost
- **1D range queries** — sorted array + binary search; balanced BST with subtree pruning
- **Range search in BST** — two boundary paths + $O(\log n)$ full subtrees; subtree enumeration in $O(k)$
- **Memory vs. abstract operations** — pointer trees vs. B-trees; cache locality matters
- **2D Range trees** — primary BST on $x$, secondary sorted structures on $y$ at each node
- **Fractional cascading** — eliminate one log factor from query time via precomputed cross-links
- **Quadtrees** — recursive quadrant subdivision; depth unbounded by $n$; practical use with depth limits
- **kd-trees** — median-based balanced splits, alternating coordinate axes; $O(n)$ memory, $O(\sqrt{n})$ query
- **Nearest neighbor search** — priority queue over subtree bounding regions; branch-and-bound
- **Approximate nearest neighbor** — additive error $\varepsilon$; stop when $\delta(q,B) > D - \varepsilon$
- **k-nearest neighbors** — dual priority queues: best candidates (max-distance top) + regions to explore (min-distance top)
- **Interval trees** — vertical line intersection with horizontal segments; $O(\log n + k)$ query, linear memory
- **Rectangle intersection** — decompose into horizontal/vertical segment queries plus containment check

## Core Mathematics
| Concept | Formula / Definition |
|---|---|
| 1D range query | Find $p \in P$ with $l \le p \le r$; sorted array: $O(\log n + k)$ |
| 2D range tree query | $O(\log^2 n + k)$ or $O(\log n + k)$ with fractional cascading |
| Range tree memory | $O(n \log^{d-1} n)$ for dimension $d$ |
| kd-tree range query | $O(\sqrt{n} + k)$ at worst; $O(n)$ space |
| Recurrence for kd-tree | $T(n) \le 2T(n/4) + O(1) \Rightarrow O(\sqrt{n})$ boundary regions |
| NN branch-and-bound | Prune subtree $B$ if $\delta(q, B) > D$ |
| Approximate NN stop | Stop when min-key in PQ $> D - \varepsilon$ |
| Interval tree build | Split at median of endpoints; store intervals covering split in two sorted lists |
| Interval tree query | $O(\log n + k)$; one interval stored in one node, listed in two orders |

## Data Structures Summary
| Structure | Build | Query | Space | Updates |
|---|---|---|---|---|
| Sorted array | $O(n \log n)$ | $O(\log n + k)$ | $O(n)$ | $O(n)$ |
| Balanced BST | $O(n \log n)$ | $O(\log n + k)$ | $O(n)$ | $O(\log n)$ |
| 2D Range tree | $O(n \log n)$ | $O(\log^2 n + k)$ / $O(\log n + k)$ | $O(n \log n)$ | Complex |
| Quadtree | $O(n)$ (practical) | Depends on data | Potentially $O(n^2)$ | $O(\log L)$ |
| kd-tree | $O(n \log n)$ | $O(\sqrt{n} + k)$ | $O(n)$ | $O(\sqrt{n})$ |
| Interval tree | $O(n \log n)$ | $O(\log n + k)$ | $O(n)$ | $O(\log n)$ |

## Algorithms Discussed
1. **Range enumeration in BST** — split query range into two boundary paths and full subtrees; enumerate subtrees in subtree-size time
2. **Fractional cascading** — for each parent array position, store pointer to corresponding child position; cascades down in $O(1)$ per level
3. **kd-tree range search** — recursive traversal; prune disjoint subtrees; enumerate fully contained ones
4. **Priority-queue NN search** — extract minimum-distance region; expand children; update best-distance bound
5. **Interval tree construction** — build bottom-up or via median split; sort covering intervals by both endpoints
6. **Rectangle intersection** — query horizontal segments with vertical line segments; query vertical segments with horizontal line segments; handle full containment separately

## Implementation Notes
- **Range tree fractional cascading**: requires static arrays (not dynamic trees) for the cross-link technique to work simply
- **kd-tree boundary cases**: consistent treatment of points on splitting planes is essential to avoid double-counting or missing
- **NN search degeneracy**: points near a circle/ sphere can force $O(n)$ visits in worst case despite pruning
- **Interval tree**: the two sorted lists at each node store the same intervals — memory is $2 \times$ the number of stored intervals, but each interval is stored only once
- **Rectangle intersection**: decomposition into axis-aligned segment queries works because intersection requires at least one horizontal-by-vertical or vertical-by-horizontal pair crossing

## Editorial Notes
Full editorial notes are available in `lecture-6.editorial-notes.md`.

## Homework
- Count points in a range using sorted array (no enumeration)
- Count points in a range using balanced BST (what extra info per node?)
- Extend counting to 2D

## Prerequisites for Next Topics
- These indexing structures are building blocks for geometric database queries, collision detection, and spatial databases
- The divide-and-conquer and pruning ideas generalize to higher dimensions and other query types
- Fractional cascading appears in many multi-dimensional indexing contexts
