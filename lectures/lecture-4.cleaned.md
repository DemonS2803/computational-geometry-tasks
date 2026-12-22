# Lecture 4: Convex Hull on the Plane — Algorithms and Dynamic Structures

## Overview
This lecture covers multiple algorithms for computing the convex hull of a planar point set, establishing lower bounds, and extending to dynamic and streaming variants. The emphasis is on understanding algorithmic techniques: divide and conquer, amortized analysis, output sensitivity, and dynamic data structures.

## Key Topics
- **Convex set and convex hull definition** — intersection of all convex supersets; characterization via line segments
- **Boundedness proof** — finite point set hull fits in a parallelogram
- **Polyhedral characterization** — hull is a convex polygon with vertices from the input set
- **Supporting lines and edges** — lines through pairs of points with all points on one side
- **Direct $O(n^3)$ algorithm** — check all pairs for supporting-line property
- **Lower bound** — sorting reduces to convex hull ⇒ $\Omega(n \log n)$ worst case
- **MergeHull** — divide and conquer by median split, merge via upper/lower tangent (bridges)
- **Graham scan** — angular sort from extreme point, stack-based convexity maintenance, amortized $O(n)$ scan
- **Andrew's monotone chain** — lexicographic sort, build upper and lower chains separately, $O(n)$ orientation predicate calls
- **Jarvis march (gift wrapping)** — $O(nh)$ where $h$ = number of hull vertices
- **Chan's algorithm** — combine grouping with Jarvis march, super-increasing guess sequence, achieve $O(n \log h)$
- **Convex hull of a simple polyline** — $O(n)$ using deque, non-intersection invariant
- **Incremental dynamic hull** — maintain upper/lower chains in a balanced BST, handle conflicts

## Core Mathematics
| Concept | Formula / Definition |
|---|---|
| Convex set | $\forall A,B \in S, \; \forall t \in [0,1]: tA + (1-t)B \in S$ |
| Convex hull | $\operatorname{conv}(P) = \bigcap_{S \supseteq P, \text{convex}} S$ |
| MergeHull recurrence | $T(n) = 2T(n/2) + O(n) \Rightarrow O(n \log n)$ |
| Jarvis march cost | $O(nh)$ where $h$ = hull vertices |
| Chan's guess sequence | $m_i = \min\{n, 2^{2^i}\}$, sum of geometric series $\Rightarrow O(n \log h)$ |
| Monotone chain sort | $(x_1,y_1) < (x_2,y_2) \iff x_1 < x_2 \lor (x_1=x_2 \land y_1 < y_2)$ |

## Algorithms Compared
| Algorithm | Time | Key Technique |
|---|---|---|
| Brute force | $O(n^3)$ | Direct supporting-line check |
| MergeHull | $O(n \log n)$ | Divide & conquer, tangent bridges |
| Graham scan | $O(n \log n)$ | Angular sort, stack, amortized analysis |
| Andrew's monotone chain | $O(n \log n)$ | Lexicographic sort, monotone chains |
| Jarvis march | $O(nh)$ | Output sensitivity, gift wrapping |
| Chan's algorithm | $O(n \log h)$ | Grouping + iterative guessing |
| Simple polyline hull | $O(n)$ | Deque, topological invariant |

## Dynamic Hull Details
- **Conflict**: an edge is "in conflict" with point $Q$ if $Q$ lies on the outer side of the edge's supporting line
- **Update**: remove conflicting edges, connect new point to tangency points, reassign conflict lists
- **BST storage**: upper chain ordered by $x$, allows $O(\log n)$ neighbor search and local update

## Implementation Notes
- Graham scan stack can be implemented in-place within the input array
- Andrew's variant minimizes expensive orientation predicate calls (only $O(n)$)
- Chan's algorithm requires tangent finding to a convex polygon in $O(\log h)$ — implemented via nested polygon hierarchy
- Simple polyline hull requires the non-self-intersection property; arbitrary order does not work
- Dynamic hull: separate upper/lower chains; use balanced BST with in-order traversal for $x$-sorted storage

## Editorial Notes
Full editorial notes are available in `lecture-4.editorial-notes.md`.

## Prerequisites for Next Lecture
- Convex hull algorithms and their time/space characteristics
- The conflict-based incremental update pattern continues in Lecture 5's randomized approach
- Tangent-finding via nested polygons enables Chan's algorithm analysis
