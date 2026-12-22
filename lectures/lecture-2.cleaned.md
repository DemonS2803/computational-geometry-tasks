# Lecture 2: Foundations of Computational Geometry and the Orientation Predicate

## Overview
This lecture establishes the mathematical foundations of computational geometry. It begins with a philosophical discussion about choosing mathematical models for practical problems, then derives the orientation predicate from first principles using affine space theory, and finally introduces homogeneous coordinates.

## Key Topics
- **Mathematical modeling** — choosing axiomatic frameworks (affine vs. coordinate geometry), understanding model boundaries
- **Physical analogies** — classical mechanics, GPS relativity, time synchronization as examples of model-applicability trade-offs
- **Affine space** — points vs. vectors, translation as vector addition, no distinguished origin
- **Linear independence and bases** — dimension, basis change, coordinate transformation matrices
- **Orientation predicate** — sign of determinant to determine which side of a directed line a point lies on
- **Symmetric determinant form** — 3×3 determinant with row of 1s
- **Topology in geometry** — continuity, intermediate value theorem, why the proof requires topology
- **Homogeneous coordinates** — scaling invariance, point-line duality, points at infinity
- **Parallel lines and infinity** — geometric model in one higher dimension

## Core Mathematics
| Concept | Formula / Definition |
|---|---|
| Affine point difference | $\overrightarrow{QQ'} = Q' - Q$ |
| Basis change | $\beta = M\alpha$ where column $i$ of $M$ = coords of $a_i$ in new basis |
| 3-point orientation determinant | $D(A,B,Q) = \det\begin{pmatrix}a_x&b_x&q_x\\a_y&b_y&q_y\\1&1&1\end{pmatrix}$ |
| Affine combination on segment | $P(t) = tQ + (1-t)Q', \; 0 \le t \le 1$ |
| Linearity along segment | $D(A,B,P(t)) = t\,D(A,B,Q) + (1-t)\,D(A,B,Q')$ |
| Half-plane test | $D(A,B,Q) \gtrless 0$ |
| Homogeneous point | $(x,y,1)$; inverse: $(X,Y,W) \mapsto (X/W,\; Y/W)$ |

## Key Proofs
1. **Sign ↔ side of line** — $D$ is affine in the third argument; same sign ⇒ no intersection with line; opposite signs ⇒ intersection by IVT
2. **Continuity argument** — any continuous curve from positive to negative side must cross the line (uses topology, not just linear algebra)
3. **Symmetric form equivalence** — column subtraction and cofactor expansion show the 3×3 form equals the 2×2 expanded form
4. **n-dimensional generalization** — orientation of $n$ points defining a hyperplane, tested with $(n+1)$-point determinant

## Implementation Notes
- `orient(A, B, Q) = sign(D(A,B,Q))` — positive = left, negative = right, zero = collinear (for standard right-handed Cartesian coordinates)
- Cyclic permutation preserves sign; swapping two arguments flips sign
- Homogeneous coordinates: multiplying all components by a positive scalar preserves sign; negative scalar flips it
- The 3×3 form makes permutation behavior transparent

## Editorial Notes
Full editorial notes are available in `lecture-2.editorial-notes.md`.

## Homework
- Prove $\dim(\mathcal{A} \times \mathcal{B}) = n + m$ for affine spaces of dimensions $n$ and $m$

## Prerequisites for Next Lecture
- The orientation predicate formula is used throughout
- Lecture 3 extends this to reliable floating-point computation
- The determinant sign convention must be established before numerical robustness can be discussed
