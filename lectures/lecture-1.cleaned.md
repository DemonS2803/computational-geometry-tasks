# Lecture 1: From Point Cloud to Surface Reconstruction

## Overview
This is an introductory lecture that uses surface reconstruction from a point cloud as a running example to connect several core concepts of computational geometry: triangulations, convex hulls, Voronoi diagrams, and numerical precision. The approach is exploratory rather than rigorous — the goal is to build intuition about how geometric ideas interrelate.

## Key Topics
- **Surface reconstruction** from unordered point clouds — motivation from photogrammetry, 3D scanning, and mesh processing
- **Sampling requirements** — density conditions for provable correctness
- **Delaunay triangulation** — empty circumcircle criterion and its geometric meaning
- **Spherical lifting** — Delaunay on a sphere via convex hull in 3D
- **Paraboloid lifting** — transforming the non-linear empty-circle test into a linear half-space test in one higher dimension: $(x,y) \mapsto (x,y,x^2+y^2)$
- **Determinant orientation predicate** — computing the sign of a 4×4 determinant to test point-in-circle
- **Medial axis** — geometric intuition for skeletonization; why it cannot be computed directly from samples
- **Crust family of algorithms** — adding circumcenters to the point set, rebuilding Delaunay, filtering edges whose endpoints are both original points

## Core Mathematics
| Concept | Formula / Definition |
|---|---|
| Point-in-circle test | $\|Q-c\|^2 < r^2$ |
| Paraboloid lift | $(x,y) \mapsto (x, y, x^2+y^2)$ |
| Empty-circle ⇔ half-space | Linear inequality $ax+by+z+d < 0$ in lifted space |
| 4×4 circumcircle determinant | $\det\begin{pmatrix}x&y&z&1\\A_x&A_y&A_z&1\\B_x&B_y&B_z&1\\C_x&C_y&C_z&1\end{pmatrix}$ |
| Local edge flip criterion | Compare orientations of edge $AB$ vs. circumcenter edge $UV$ |

## Algorithms Discussed
1. **Brute-force triangulation** — connect points greedily; identify failure modes (bad sampling, ambiguous nearest neighbors)
2. **Delaunay triangulation via convex hull** — lift to paraboloid, compute 3D convex hull, project lower faces back to the plane
3. **Crust (two-triangulation variant)** — compute circumcenters of Delaunay triangles, add them to the point set, rebuild Delaunay, keep only edges between original points
4. **Crust (single-triangulation variant)** — for each Delaunay edge, use circumcenter pair to decide whether to keep or discard via local empty-circle check

## Implementation Notes
- Convex hull libraries (e.g., `scipy.spatial.ConvexHull`) can be used directly for the paraboloid lifting approach
- Edge filtering by index range separates original points from circumcenters
- Orientation sign depends on vertex ordering convention; always verify library conventions
- The local edge-flip check requires careful handling of the determinant sign convention

## Editorial Notes
Full editorial notes are available in `lecture-1.editorial-notes.md`.

## Prerequisites for Next Lecture
- Understanding of the orientation predicate (determinant sign)
- Familiarity with the idea that geometric predicates drive algorithm structure
- The determinant sign discussion is continued rigorously in Lecture 2
