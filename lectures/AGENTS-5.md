# Lecture 5: Randomized Incremental Convex Hull, Change Histories, and 3D Geometry

## Overview
This lecture introduces randomized incremental construction of convex hulls, backward analysis for expected-time proofs, memory-aware implementation patterns using change histories, and extends convex hull concepts to three dimensions.

## Key Topics
- **Randomized incremental construction** — random permutation of input points, one-at-a-time expansion
- **Conflict edges** — an edge conflicts with point $Q$ if $Q$ is on the outer side of the edge's supporting line
- **Visible chain** — visible edges from an external point form a contiguous chain; find via bidirectional sweep from known conflict edge
- **Backward analysis** — fix the set of first $i+1$ points, any point is equally likely to be last; switch perspective from forward to reverse
- **Expected-time analysis** — harmonic sum $\sum 1/i = O(\log n)$ for reassignment cost
- **Change history (history of edge replacements)** — store replacement links for destroyed edges; search from root at query time
- **Memory locality** — linked lists vs. arrays; trade-offs between indirection and compact storage
- **Live vs. destroyed edge states** — pack semantics into signed integer fields
- **3D convex hull** — definition, triangular faces in general position
- **Jarvis march in 3D** — rotate supporting plane around an edge; breadth-first face traversal with visited tracking
- **Euler's formula** — $V - E + F = 2$; for triangulated hull: $E = 3V-6$, $F = 2V-4$
- **3D incremental construction** — tetrahedron start, visible faces, horizon cycle
- **DCEL (doubly connected edge list)** — half-edges, twin pointers, face-vertex-edge connectivity

## Core Mathematics
| Concept | Formula / Definition |
|---|---|
| Conflict reassignment cost bound | $\mathbb{E}[\text{reassignments}] \le \frac{2(n-i-1)}{i+1}$ |
| Harmonic sum | $\sum_{i=1}^{n} \frac{1}{i} = O(\log n)$ |
| Total expected time | $O(n \log n)$ |
| Euler's formula (3D) | $V - E + F = 2$ |
| Triangulated hull relations | $E = 3V-6$, $F = 2V-4$ |
| Mixed product (3D orientation) | $D(A,B,C,Q) = \det(B-A,\; C-A,\; Q-A)$ |
| History size bound | $3 + 2(n-3) = 2n - 3$ edge records |

## Algorithms Discussed
1. **Randomized incremental hull (explicit conflict lists)** — assign one conflict edge per external point; maintain reverse lists per edge
2. **Randomized incremental hull (history-based)** — store edge replacement history in array; search from root when processing each point
3. **3D Jarvis march (gift wrapping)** — find initial edge via 2D projection, rotate plane around edge, BFS over faces
4. **3D incremental hull** — visible face chain bounded by horizon cycle; new faces connect horizon edges to new vertex

## DCEL Structure
- Each geometric edge ↔ two oppositely directed half-edges
- `twin(h)` → opposite half-edge across the edge
- `next(h)` → next half-edge around the same face (face is always on the left)
- `twin(twin(h)) = h`; `next` cycles around each face
- Supports: face traversal, edge neighbor search, incident vertex/edge enumeration

## Implementation Notes
- **History array**: pre-allocate $2n-3$ slots; live edges store `next`/`prev`; destroyed edges store replacement pair index
- **Memory layout**: store both endpoints per edge record for locality during conflict tests
- **Signed int packing**: can encode either live `prev` index or history replacement link; handle zero, special markers, and range carefully
- **3D orientation**: right-hand rule — positive mixed product means $Q$ is on the outer side when $A,B,C$ are ordered with outward normal
- **Visited tracking**: store processed oriented edges as index pairs; linear scan per step is acceptable since each step already costs $O(n)$

## Editorial Notes
Full editorial notes are available in `lecture-5.editorial-notes.md`.

## Research Questions Raised
- Compare data layout variants: compact current boundary + separate history vs. unified records
- Measure cache miss rates for different implementations
- Investigate novel organization of historical edge data (verify against literature)

## Prerequisites for Next Lecture
- Convex hull as a sequence of face/edge additions
- DCEL connectivity pattern generalizes to spatial indexing structures
- Understanding of how to maintain geometric invariants under updates
