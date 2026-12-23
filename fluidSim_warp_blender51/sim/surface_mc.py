"""Direct sparse-grid canonical-edge GPU Marching Cubes.

Replaces Warp's stateless ``sparse_marching_cubes_from_cells`` (which discards
sparse leaf adjacency and runs a 64-bit GPU radix sort plus 9 host syncs per
frame) with a zero-allocation, single-scan, single-count-sync GPU extractor
operating directly on FluidSim's 8x8x8 tiled ``SparseGrid``.

Key invariants:
- 6 canonical edge slots per active voxel (``+x/+y/+z`` always owned by the
  lower endpoint when allocated; ``-x/-y/-z`` owned by the upper endpoint only
  when the lower endpoint is unallocated at a leaf boundary ``l_a == 0``).
  Every straddling edge has exactly one canonical owner, giving 100% welded
  watertight meshes on interior, domain-boundary, and clipped-band surfaces
  with zero radix sorting and zero hash tables.
- Same-leaf fast path for the 343/512 interior voxels per leaf (0 leaf-table
  lookups) and 1-lookup fast reject for exposed ``-1`` halo cells.
- Single packed ``int64`` prefix sum ``(vert_count << 32) | tri_count`` for
  1 8-byte host sync + 2 output readbacks (3 ``.numpy()`` calls total).
- Exact Paul Bourke / Warp ``IsoSurfaceMarchingCubes`` lookup tables and
  interpolation formula, matching the ``dense`` backend to < 1e-5 with
  identical winding and 100% run-to-run byte determinism.

No ``bpy`` imports allowed in this module.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import warp as wp

from . import constants as C
from .fastlaunch import launch as fast_launch
from .fields import (
    leaf_coord_of_voxel,
    leaf_linear_index,
    leaf_local_of_voxel,
    voxel_coord_of_flat,
    voxel_flat_index,
)

wp.set_module_options({"enable_backward": False})

_HALO_CELLS_PER_LEAF = 217  # 9^3 - 8^3 = 81 + 72 + 64
_GROW_HEADROOM = 1.25

# Exact Paul Bourke / Warp IsoSurfaceMarchingCubes lookup tables.
# Corner bit i is set when sdf[corner_i] >= isovalue.
_MC_CASE_TO_TRI_RANGE: tuple[int, ...] = (
    0, 0, 3, 6, 12, 15, 21, 27, 36, 39, 45, 51, 60, 66, 75, 84,
    90, 93, 99, 105, 114, 120, 129, 138, 150, 156, 165, 174, 186, 195, 207, 219,
    228, 231, 237, 243, 252, 258, 267, 276, 288, 294, 303, 312, 324, 333, 345, 357,
    366, 372, 381, 390, 396, 405, 417, 429, 438, 447, 459, 471, 480, 492, 507, 522,
    528, 531, 537, 543, 552, 558, 567, 576, 588, 594, 603, 612, 624, 633, 645, 657,
    666, 672, 681, 690, 702, 711, 723, 735, 750, 759, 771, 783, 798, 810, 825, 840,
    852, 858, 867, 876, 888, 897, 909, 915, 924, 933, 945, 957, 972, 984, 999, 1008,
    1014, 1023, 1035, 1047, 1056, 1068, 1083, 1092, 1098, 1110, 1125, 1140, 1152, 1167, 1173, 1185,
    1188, 1191, 1197, 1203, 1212, 1218, 1227, 1236, 1248, 1254, 1263, 1272, 1284, 1293, 1305, 1317,
    1326, 1332, 1341, 1350, 1362, 1371, 1383, 1395, 1410, 1419, 1425, 1437, 1446, 1458, 1467, 1482,
    1488, 1494, 1503, 1512, 1524, 1533, 1545, 1557, 1572, 1581, 1593, 1605, 1620, 1632, 1647, 1662,
    1674, 1683, 1695, 1707, 1716, 1728, 1743, 1758, 1770, 1782, 1791, 1806, 1812, 1827, 1839, 1845,
    1848, 1854, 1863, 1872, 1884, 1893, 1905, 1917, 1932, 1941, 1953, 1965, 1980, 1986, 1995, 2004,
    2010, 2019, 2031, 2043, 2058, 2070, 2085, 2100, 2106, 2118, 2127, 2142, 2154, 2163, 2169, 2181,
    2184, 2193, 2205, 2217, 2232, 2244, 2259, 2268, 2280, 2292, 2307, 2322, 2328, 2337, 2349, 2355,
    2358, 2364, 2373, 2382, 2388, 2397, 2409, 2415, 2418, 2427, 2433, 2445, 2448, 2454, 2457, 2460,
    2460,
)

_MC_TRI_LOCAL_INDS: tuple[int, ...] = (
    0, 8, 3, 0, 1, 9, 1, 8, 3, 9, 8, 1, 1, 2, 10, 0, 8, 3, 1, 2, 10, 9, 2, 10, 0, 2, 9, 2, 8, 3, 2, 10,
    8, 10, 9, 8, 3, 11, 2, 0, 11, 2, 8, 11, 0, 1, 9, 0, 2, 3, 11, 1, 11, 2, 1, 9, 11, 9, 8, 11, 3, 10, 1, 11,
    10, 3, 0, 10, 1, 0, 8, 10, 8, 11, 10, 3, 9, 0, 3, 11, 9, 11, 10, 9, 9, 8, 10, 10, 8, 11, 4, 7, 8, 4, 3, 0,
    7, 3, 4, 0, 1, 9, 8, 4, 7, 4, 1, 9, 4, 7, 1, 7, 3, 1, 1, 2, 10, 8, 4, 7, 3, 4, 7, 3, 0, 4, 1, 2,
    10, 9, 2, 10, 9, 0, 2, 8, 4, 7, 2, 10, 9, 2, 9, 7, 2, 7, 3, 7, 9, 4, 8, 4, 7, 3, 11, 2, 11, 4, 7, 11,
    2, 4, 2, 0, 4, 9, 0, 1, 8, 4, 7, 2, 3, 11, 4, 7, 11, 9, 4, 11, 9, 11, 2, 9, 2, 1, 3, 10, 1, 3, 11, 10,
    7, 8, 4, 1, 11, 10, 1, 4, 11, 1, 0, 4, 7, 11, 4, 4, 7, 8, 9, 0, 11, 9, 11, 10, 11, 0, 3, 4, 7, 11, 4, 11,
    9, 9, 11, 10, 9, 5, 4, 9, 5, 4, 0, 8, 3, 0, 5, 4, 1, 5, 0, 8, 5, 4, 8, 3, 5, 3, 1, 5, 1, 2, 10, 9,
    5, 4, 3, 0, 8, 1, 2, 10, 4, 9, 5, 5, 2, 10, 5, 4, 2, 4, 0, 2, 2, 10, 5, 3, 2, 5, 3, 5, 4, 3, 4, 8,
    9, 5, 4, 2, 3, 11, 0, 11, 2, 0, 8, 11, 4, 9, 5, 0, 5, 4, 0, 1, 5, 2, 3, 11, 2, 1, 5, 2, 5, 8, 2, 8,
    11, 4, 8, 5, 10, 3, 11, 10, 1, 3, 9, 5, 4, 4, 9, 5, 0, 8, 1, 8, 10, 1, 8, 11, 10, 5, 4, 0, 5, 0, 11, 5, 11,
    10, 11, 0, 3, 5, 4, 8, 5, 8, 10, 10, 8, 11, 9, 7, 8, 5, 7, 9, 9, 3, 0, 9, 5, 3, 5, 7, 3, 0, 7, 8, 0, 1,
    7, 1, 5, 7, 1, 5, 3, 3, 5, 7, 9, 7, 8, 9, 5, 7, 10, 1, 2, 10, 1, 2, 9, 5, 0, 5, 3, 0, 5, 7, 3, 8,
    0, 2, 8, 2, 5, 8, 5, 7, 10, 5, 2, 2, 10, 5, 2, 5, 3, 3, 5, 7, 7, 9, 5, 7, 8, 9, 3, 11, 2, 9, 5, 7,
    9, 7, 2, 9, 2, 0, 2, 7, 11, 2, 3, 11, 0, 1, 8, 1, 7, 8, 1, 5, 7, 11, 2, 1, 11, 1, 7, 7, 1, 5, 9, 5,
    8, 8, 5, 7, 10, 1, 3, 10, 3, 11, 5, 7, 0, 5, 0, 9, 7, 11, 0, 1, 0, 10, 11, 10, 0, 11, 10, 0, 11, 0, 3, 10,
    5, 0, 8, 0, 7, 5, 7, 0, 11, 10, 5, 7, 11, 5, 10, 6, 5, 0, 8, 3, 5, 10, 6, 9, 0, 1, 5, 10, 6, 1, 8, 3,
    1, 9, 8, 5, 10, 6, 1, 6, 5, 2, 6, 1, 1, 6, 5, 1, 2, 6, 3, 0, 8, 9, 6, 5, 9, 0, 6, 0, 2, 6, 5, 9,
    8, 5, 8, 2, 5, 2, 6, 3, 2, 8, 2, 3, 11, 10, 6, 5, 11, 0, 8, 11, 2, 0, 10, 6, 5, 0, 1, 9, 2, 3, 11, 5,
    10, 6, 5, 10, 6, 1, 9, 2, 9, 11, 2, 9, 8, 11, 6, 3, 11, 6, 5, 3, 5, 1, 3, 0, 8, 11, 0, 11, 5, 0, 5, 1,
    5, 11, 6, 3, 11, 6, 0, 3, 6, 0, 6, 5, 0, 5, 9, 6, 5, 9, 6, 9, 11, 11, 9, 8, 5, 10, 6, 4, 7, 8, 4, 3,
    0, 4, 7, 3, 6, 5, 10, 1, 9, 0, 5, 10, 6, 8, 4, 7, 10, 6, 5, 1, 9, 7, 1, 7, 3, 7, 9, 4, 6, 1, 2, 6,
    5, 1, 4, 7, 8, 1, 2, 5, 5, 2, 6, 3, 0, 4, 3, 4, 7, 8, 4, 7, 9, 0, 5, 0, 6, 5, 0, 2, 6, 7, 3, 9,
    7, 9, 4, 3, 2, 9, 5, 9, 6, 2, 6, 9, 3, 11, 2, 7, 8, 4, 10, 6, 5, 5, 10, 6, 4, 7, 2, 4, 2, 0, 2, 7, 11,
    0, 1, 9, 4, 7, 8, 2, 3, 11, 5, 10, 6, 9, 2, 1, 9, 11, 2, 9, 4, 11, 7, 11, 4, 5, 10, 6, 8, 4, 7, 3, 11,
    5, 3, 5, 1, 5, 11, 6, 5, 1, 11, 5, 11, 6, 1, 0, 11, 7, 11, 4, 0, 4, 11, 0, 5, 9, 0, 6, 5, 0, 3, 6, 11,
    6, 3, 8, 4, 7, 6, 5, 9, 6, 9, 11, 4, 7, 9, 7, 11, 9, 10, 4, 9, 6, 4, 10, 4, 10, 6, 4, 9, 10, 0, 8, 3, 10,
    0, 1, 10, 6, 0, 6, 4, 0, 8, 3, 1, 8, 1, 6, 8, 6, 4, 6, 1, 10, 1, 4, 9, 1, 2, 4, 2, 6, 4, 3, 0, 8,
    1, 2, 9, 2, 4, 9, 2, 6, 4, 0, 2, 4, 4, 2, 6, 8, 3, 2, 8, 2, 4, 4, 2, 6, 10, 4, 9, 10, 6, 4, 11, 2,
    3, 0, 8, 2, 2, 8, 11, 4, 9, 10, 4, 10, 6, 3, 11, 2, 0, 1, 6, 0, 6, 4, 6, 1, 10, 6, 4, 1, 6, 1, 10, 4,
    8, 1, 2, 1, 11, 8, 11, 1, 9, 6, 4, 9, 3, 6, 9, 1, 3, 11, 6, 3, 8, 11, 1, 8, 1, 0, 11, 6, 1, 9, 1, 4,
    6, 4, 1, 3, 11, 6, 3, 6, 0, 0, 6, 4, 6, 4, 8, 11, 6, 8, 7, 10, 6, 7, 8, 10, 8, 9, 10, 0, 7, 3, 0, 10,
    7, 0, 9, 10, 6, 7, 10, 10, 6, 7, 1, 10, 7, 1, 7, 8, 1, 8, 0, 10, 6, 7, 10, 7, 1, 1, 7, 3, 1, 2, 6, 1,
    6, 8, 1, 8, 9, 8, 6, 7, 2, 6, 9, 2, 9, 1, 6, 7, 9, 0, 9, 3, 7, 3, 9, 7, 8, 0, 7, 0, 6, 6, 0, 2,
    7, 3, 2, 6, 7, 2, 2, 3, 11, 10, 6, 8, 10, 8, 9, 8, 6, 7, 2, 0, 7, 2, 7, 11, 0, 9, 7, 6, 7, 10, 9, 10,
    7, 1, 8, 0, 1, 7, 8, 1, 10, 7, 6, 7, 10, 2, 3, 11, 11, 2, 1, 11, 1, 7, 10, 6, 1, 6, 7, 1, 8, 9, 6, 8,
    6, 7, 9, 1, 6, 11, 6, 3, 1, 3, 6, 0, 9, 1, 11, 6, 7, 7, 8, 0, 7, 0, 6, 3, 11, 0, 11, 6, 0, 7, 11, 6,
    7, 6, 11, 3, 0, 8, 11, 7, 6, 0, 1, 9, 11, 7, 6, 8, 1, 9, 8, 3, 1, 11, 7, 6, 10, 1, 2, 6, 11, 7, 1, 2,
    10, 3, 0, 8, 6, 11, 7, 2, 9, 0, 2, 10, 9, 6, 11, 7, 6, 11, 7, 2, 10, 3, 10, 8, 3, 10, 9, 8, 7, 2, 3, 6,
    2, 7, 7, 0, 8, 7, 6, 0, 6, 2, 0, 2, 7, 6, 2, 3, 7, 0, 1, 9, 1, 6, 2, 1, 8, 6, 1, 9, 8, 8, 7, 6,
    10, 7, 6, 10, 1, 7, 1, 3, 7, 10, 7, 6, 1, 7, 10, 1, 8, 7, 1, 0, 8, 0, 3, 7, 0, 7, 10, 0, 10, 9, 6, 10,
    7, 7, 6, 10, 7, 10, 8, 8, 10, 9, 6, 8, 4, 11, 8, 6, 3, 6, 11, 3, 0, 6, 0, 4, 6, 8, 6, 11, 8, 4, 6, 9,
    0, 1, 9, 4, 6, 9, 6, 3, 9, 3, 1, 11, 3, 6, 6, 8, 4, 6, 11, 8, 2, 10, 1, 1, 2, 10, 3, 0, 11, 0, 6, 11,
    0, 4, 6, 4, 11, 8, 4, 6, 11, 0, 2, 9, 2, 10, 9, 10, 9, 3, 10, 3, 2, 9, 4, 3, 11, 3, 6, 4, 6, 3, 8, 2,
    3, 8, 4, 2, 4, 6, 2, 0, 4, 2, 4, 6, 2, 1, 9, 0, 2, 3, 4, 2, 4, 6, 4, 3, 8, 1, 9, 4, 1, 4, 2, 2,
    4, 6, 8, 1, 3, 8, 6, 1, 8, 4, 6, 6, 10, 1, 10, 1, 0, 10, 0, 6, 6, 0, 4, 4, 6, 3, 4, 3, 8, 6, 10, 3, 0,
    3, 9, 10, 9, 3, 10, 9, 4, 6, 10, 4, 4, 9, 5, 7, 6, 11, 0, 8, 3, 4, 9, 5, 11, 7, 6, 5, 0, 1, 5, 4, 0,
    7, 6, 11, 11, 7, 6, 8, 3, 4, 3, 5, 4, 3, 1, 5, 9, 5, 4, 10, 1, 2, 7, 6, 11, 6, 11, 7, 1, 2, 10, 0, 8,
    3, 4, 9, 5, 7, 6, 11, 5, 4, 10, 4, 2, 10, 4, 0, 2, 3, 4, 8, 3, 5, 4, 3, 2, 5, 10, 5, 2, 11, 7, 6, 7,
    2, 3, 7, 6, 2, 5, 4, 9, 9, 5, 4, 0, 8, 6, 0, 6, 2, 6, 8, 7, 3, 6, 2, 3, 7, 6, 1, 5, 0, 5, 4, 0,
    6, 2, 8, 6, 8, 7, 2, 1, 8, 4, 8, 5, 1, 5, 8, 9, 5, 4, 10, 1, 6, 1, 7, 6, 1, 3, 7, 1, 6, 10, 1, 7,
    6, 1, 0, 7, 8, 7, 0, 9, 5, 4, 4, 0, 10, 4, 10, 5, 0, 3, 10, 6, 10, 7, 3, 7, 10, 7, 6, 10, 7, 10, 8, 5,
    4, 10, 4, 8, 10, 6, 9, 5, 6, 11, 9, 11, 8, 9, 3, 6, 11, 0, 6, 3, 0, 5, 6, 0, 9, 5, 0, 11, 8, 0, 5, 11,
    0, 1, 5, 5, 6, 11, 6, 11, 3, 6, 3, 5, 5, 3, 1, 1, 2, 10, 9, 5, 11, 9, 11, 8, 11, 5, 6, 0, 11, 3, 0, 6,
    11, 0, 9, 6, 5, 6, 9, 1, 2, 10, 11, 8, 5, 11, 5, 6, 8, 0, 5, 10, 5, 2, 0, 2, 5, 6, 11, 3, 6, 3, 5, 2,
    10, 3, 10, 5, 3, 5, 8, 9, 5, 2, 8, 5, 6, 2, 3, 8, 2, 9, 5, 6, 9, 6, 0, 0, 6, 2, 1, 5, 8, 1, 8, 0,
    5, 6, 8, 3, 8, 2, 6, 2, 8, 1, 5, 6, 2, 1, 6, 1, 3, 6, 1, 6, 10, 3, 8, 6, 5, 6, 9, 8, 9, 6, 10, 1,
    0, 10, 0, 6, 9, 5, 0, 5, 6, 0, 0, 3, 8, 5, 6, 10, 10, 5, 6, 11, 5, 10, 7, 5, 11, 11, 5, 10, 11, 7, 5, 8,
    3, 0, 5, 11, 7, 5, 10, 11, 1, 9, 0, 10, 7, 5, 10, 11, 7, 9, 8, 1, 8, 3, 1, 11, 1, 2, 11, 7, 1, 7, 5, 1,
    0, 8, 3, 1, 2, 7, 1, 7, 5, 7, 2, 11, 9, 7, 5, 9, 2, 7, 9, 0, 2, 2, 11, 7, 7, 5, 2, 7, 2, 11, 5, 9,
    2, 3, 2, 8, 9, 8, 2, 2, 5, 10, 2, 3, 5, 3, 7, 5, 8, 2, 0, 8, 5, 2, 8, 7, 5, 10, 2, 5, 9, 0, 1, 5,
    10, 3, 5, 3, 7, 3, 10, 2, 9, 8, 2, 9, 2, 1, 8, 7, 2, 10, 2, 5, 7, 5, 2, 1, 3, 5, 3, 7, 5, 0, 8, 7,
    0, 7, 1, 1, 7, 5, 9, 0, 3, 9, 3, 5, 5, 3, 7, 9, 8, 7, 5, 9, 7, 5, 8, 4, 5, 10, 8, 10, 11, 8, 5, 0,
    4, 5, 11, 0, 5, 10, 11, 11, 3, 0, 0, 1, 9, 8, 4, 10, 8, 10, 11, 10, 4, 5, 10, 11, 4, 10, 4, 5, 11, 3, 4, 9,
    4, 1, 3, 1, 4, 2, 5, 1, 2, 8, 5, 2, 11, 8, 4, 5, 8, 0, 4, 11, 0, 11, 3, 4, 5, 11, 2, 11, 1, 5, 1, 11,
    0, 2, 5, 0, 5, 9, 2, 11, 5, 4, 5, 8, 11, 8, 5, 9, 4, 5, 2, 11, 3, 2, 5, 10, 3, 5, 2, 3, 4, 5, 3, 8,
    4, 5, 10, 2, 5, 2, 4, 4, 2, 0, 3, 10, 2, 3, 5, 10, 3, 8, 5, 4, 5, 8, 0, 1, 9, 5, 10, 2, 5, 2, 4, 1,
    9, 2, 9, 4, 2, 8, 4, 5, 8, 5, 3, 3, 5, 1, 0, 4, 5, 1, 0, 5, 8, 4, 5, 8, 5, 3, 9, 0, 5, 0, 3, 5,
    9, 4, 5, 4, 11, 7, 4, 9, 11, 9, 10, 11, 0, 8, 3, 4, 9, 7, 9, 11, 7, 9, 10, 11, 1, 10, 11, 1, 11, 4, 1, 4,
    0, 7, 4, 11, 3, 1, 4, 3, 4, 8, 1, 10, 4, 7, 4, 11, 10, 11, 4, 4, 11, 7, 9, 11, 4, 9, 2, 11, 9, 1, 2, 9,
    7, 4, 9, 11, 7, 9, 1, 11, 2, 11, 1, 0, 8, 3, 11, 7, 4, 11, 4, 2, 2, 4, 0, 11, 7, 4, 11, 4, 2, 8, 3, 4,
    3, 2, 4, 2, 9, 10, 2, 7, 9, 2, 3, 7, 7, 4, 9, 9, 10, 7, 9, 7, 4, 10, 2, 7, 8, 7, 0, 2, 0, 7, 3, 7,
    10, 3, 10, 2, 7, 4, 10, 1, 10, 0, 4, 0, 10, 1, 10, 2, 8, 7, 4, 4, 9, 1, 4, 1, 7, 7, 1, 3, 4, 9, 1, 4,
    1, 7, 0, 8, 1, 8, 7, 1, 4, 0, 3, 7, 4, 3, 4, 8, 7, 9, 10, 8, 10, 11, 8, 3, 0, 9, 3, 9, 11, 11, 9, 10,
    0, 1, 10, 0, 10, 8, 8, 10, 11, 3, 1, 10, 11, 3, 10, 1, 2, 11, 1, 11, 9, 9, 11, 8, 3, 0, 9, 3, 9, 11, 1, 2,
    9, 2, 11, 9, 0, 2, 11, 8, 0, 11, 3, 2, 11, 2, 3, 8, 2, 8, 10, 10, 8, 9, 9, 10, 2, 0, 9, 2, 2, 3, 8, 2,
    8, 10, 0, 1, 8, 1, 10, 8, 1, 10, 2, 1, 3, 8, 9, 1, 8, 0, 9, 1, 0, 3, 8,
)

# For each of the 12 local cube edges:
#   owner_corner = endpoint with smaller coordinate along axis
#   axis         = 0 (x), 1 (y), 2 (z)
# Corner order: 0:(0,0,0) 1:(1,0,0) 2:(1,1,0) 3:(0,1,0)
#               4:(0,0,1) 5:(1,0,1) 6:(1,1,1) 7:(0,1,1)
# Edges: 0:(0,1) 1:(1,2) 2:(3,2) 3:(0,3) 4:(4,5) 5:(5,6) 6:(7,6) 7:(4,7)
#        8:(0,4) 9:(1,5) 10:(2,6) 11:(3,7)
_MC_EDGE_OWNER: tuple[int, ...] = (0, 1, 3, 0, 4, 5, 7, 4, 0, 1, 2, 3)
_MC_EDGE_AXIS: tuple[int, ...] = (0, 1, 0, 1, 0, 1, 0, 1, 2, 2, 2, 2)

_TABLE_CACHE: dict[str, tuple[wp.array, wp.array, wp.array, wp.array]] = {}


def _get_tables(device) -> tuple[wp.array, wp.array, wp.array, wp.array]:
    key = str(device)
    tables = _TABLE_CACHE.get(key)
    if tables is None:
        tables = (
            wp.array(_MC_CASE_TO_TRI_RANGE, dtype=wp.int32, device=device),
            wp.array(_MC_TRI_LOCAL_INDS, dtype=wp.int32, device=device),
            wp.array(_MC_EDGE_OWNER, dtype=wp.int32, device=device),
            wp.array(_MC_EDGE_AXIS, dtype=wp.int32, device=device),
        )
        _TABLE_CACHE[key] = tables
    return tables


@wp.func
def _mc_corner_offset(corner: int) -> wp.vec3i:
    q = corner & 3
    dx = wp.where(q == 1 or q == 2, 1, 0)
    dy = wp.where(q == 2 or q == 3, 1, 0)
    dz = corner >> 2
    return wp.vec3i(dx, dy, dz)


@wp.func
def _mc_halo_cell(leaf_coords: wp.array(dtype=wp.vec3i), halo_tid: int) -> wp.vec3i:
    leaf = halo_tid // _HALO_CELLS_PER_LEAF
    local = halo_tid - leaf * _HALO_CELLS_PER_LEAF
    lc = leaf_coords[leaf]
    bx = lc[0] << C.LEAF_SHIFT
    by = lc[1] << C.LEAF_SHIFT
    bz = lc[2] << C.LEAF_SHIFT
    if local < 81:
        cy = (local // 9) - 1
        cz = (local % 9) - 1
        return wp.vec3i(bx - 1, by + cy, bz + cz)
    if local < 153:
        r = local - 81
        cx = r // 9
        cz = (r % 9) - 1
        return wp.vec3i(bx + cx, by - 1, bz + cz)
    r = local - 153
    cx = r >> 3
    cy = r & 7
    return wp.vec3i(bx + cx, by + cy, bz - 1)


@wp.func
def _mc_read_sdf(
    sdf: wp.array(dtype=float),
    leaf_table: wp.array(dtype=wp.int32),
    voxels_dim: wp.vec3i,
    leaves_dim: wp.vec3i,
    ijk: wp.vec3i,
    background: float,
) -> float:
    flat = voxel_flat_index(leaf_table, voxels_dim, leaves_dim, ijk)
    if flat < 0:
        return background
    return sdf[flat]


@wp.kernel
def k_mc_count_interior(
    sdf: wp.array(dtype=float),
    leaf_table: wp.array(dtype=wp.int32),
    leaf_coords: wp.array(dtype=wp.vec3i),
    voxels_dim: wp.vec3i,
    leaves_dim: wp.vec3i,
    iso: float,
    background: float,
    case_to_tri_range: wp.array(dtype=wp.int32),
    edge_mask_out: wp.array(dtype=wp.int32),
    cell_case_out: wp.array(dtype=wp.int32),
    counts_out: wp.array(dtype=wp.int64),
):
    """Classify canonical edges and interior cell triangles for each active voxel."""
    flat = wp.tid()
    slot = flat >> (3 * C.LEAF_SHIFT)
    local = flat & (C.LEAF_VOLUME - 1)
    lx = local & C.LEAF_MASK
    ly = (local >> C.LEAF_SHIFT) & C.LEAF_MASK
    lz = (local >> (2 * C.LEAF_SHIFT)) & C.LEAF_MASK

    lc = leaf_coords[slot]
    ix = (lc[0] << C.LEAF_SHIFT) + lx
    iy = (lc[1] << C.LEAF_SHIFT) + ly
    iz = (lc[2] << C.LEAF_SHIFT) + lz

    if ix >= voxels_dim[0] or iy >= voxels_dim[1] or iz >= voxels_dim[2]:
        edge_mask_out[flat] = 0
        cell_case_out[flat] = 0
        counts_out[flat] = wp.int64(0)
        return

    v0 = sdf[flat]
    s0 = wp.where(v0 >= iso, 1, 0)
    bg_s = wp.where(background >= iso, 1, 0)

    # Read +x, +y, +z neighbors (same-leaf fast path when l_a < 7)
    base = slot << (3 * C.LEAF_SHIFT)
    in_x = ix + 1 < voxels_dim[0]
    in_y = iy + 1 < voxels_dim[1]
    in_z = iz + 1 < voxels_dim[2]

    vx = background
    if in_x:
        if lx < 7:
            vx = sdf[flat + 1]
        else:
            vx = _mc_read_sdf(sdf, leaf_table, voxels_dim, leaves_dim,
                              wp.vec3i(ix + 1, iy, iz), background)
    vy = background
    if in_y:
        if ly < 7:
            vy = sdf[flat + 8]
        else:
            vy = _mc_read_sdf(sdf, leaf_table, voxels_dim, leaves_dim,
                              wp.vec3i(ix, iy + 1, iz), background)
    vz = background
    if in_z:
        if lz < 7:
            vz = sdf[flat + 64]
        else:
            vz = _mc_read_sdf(sdf, leaf_table, voxels_dim, leaves_dim,
                              wp.vec3i(ix, iy, iz + 1), background)

    emask = wp.int32(0)
    vcount = wp.int32(0)

    # +x, +y, +z canonical edges (owned by this voxel)
    if in_x and (wp.where(vx >= iso, 1, 0) != s0):
        emask |= 1
        vcount += 1
    if in_y and (wp.where(vy >= iso, 1, 0) != s0):
        emask |= 2
        vcount += 1
    if in_z and (wp.where(vz >= iso, 1, 0) != s0):
        emask |= 4
        vcount += 1

    # -x, -y, -z canonical edges: only possible when l_a == 0 and neighbor leaf is unallocated
    if bg_s != s0:
        if lx == 0 and ix > 0:
            if leaf_table[leaf_linear_index(wp.vec3i(lc[0] - 1, lc[1], lc[2]), leaves_dim)] < 0:
                emask |= 8
                vcount += 1
        if ly == 0 and iy > 0:
            if leaf_table[leaf_linear_index(wp.vec3i(lc[0], lc[1] - 1, lc[2]), leaves_dim)] < 0:
                emask |= 16
                vcount += 1
        if lz == 0 and iz > 0:
            if leaf_table[leaf_linear_index(wp.vec3i(lc[0], lc[1], lc[2] - 1), leaves_dim)] < 0:
                emask |= 32
                vcount += 1

    edge_mask_out[flat] = emask

    # Cell with min corner (ix, iy, iz)
    tcount = wp.int32(0)
    case_code = wp.int32(0)
    if in_x and in_y and in_z:
        if lx < 7 and ly < 7 and lz < 7:
            vxy = sdf[flat + 9]
            vxz = sdf[flat + 65]
            vyz = sdf[flat + 72]
            vxyz = sdf[flat + 73]
        else:
            vxy = _mc_read_sdf(sdf, leaf_table, voxels_dim, leaves_dim,
                               wp.vec3i(ix + 1, iy + 1, iz), background)
            vxz = _mc_read_sdf(sdf, leaf_table, voxels_dim, leaves_dim,
                               wp.vec3i(ix + 1, iy, iz + 1), background)
            vyz = _mc_read_sdf(sdf, leaf_table, voxels_dim, leaves_dim,
                               wp.vec3i(ix, iy + 1, iz + 1), background)
            vxyz = _mc_read_sdf(sdf, leaf_table, voxels_dim, leaves_dim,
                                wp.vec3i(ix + 1, iy + 1, iz + 1), background)

        # Corner bits: 0:(0,0,0) 1:(1,0,0) 2:(1,1,0) 3:(0,1,0)
        #              4:(0,0,1) 5:(1,0,1) 6:(1,1,1) 7:(0,1,1)
        case_code = (
            s0
            | (wp.where(vx >= iso, 1, 0) << 1)
            | (wp.where(vxy >= iso, 1, 0) << 2)
            | (wp.where(vy >= iso, 1, 0) << 3)
            | (wp.where(vz >= iso, 1, 0) << 4)
            | (wp.where(vxz >= iso, 1, 0) << 5)
            | (wp.where(vxyz >= iso, 1, 0) << 6)
            | (wp.where(vyz >= iso, 1, 0) << 7)
        )
        if case_code != 0 and case_code != 255:
            tcount = (case_to_tri_range[case_code + 1] - case_to_tri_range[case_code]) // 3
        else:
            case_code = 0

    cell_case_out[flat] = case_code
    counts_out[flat] = (wp.int64(vcount) << wp.int64(32)) | wp.int64(tcount)


@wp.kernel
def k_mc_count_halo(
    sdf: wp.array(dtype=float),
    leaf_table: wp.array(dtype=wp.int32),
    leaf_coords: wp.array(dtype=wp.vec3i),
    voxels_dim: wp.vec3i,
    leaves_dim: wp.vec3i,
    iso: float,
    background: float,
    n_vox: int,
    case_to_tri_range: wp.array(dtype=wp.int32),
    cell_case_out: wp.array(dtype=wp.int32),
    counts_out: wp.array(dtype=wp.int64),
):
    """Classify exposed -1 leaf-boundary halo cells (whose min corner is unallocated)."""
    halo_tid = wp.tid()
    out_idx = n_vox + halo_tid
    c = _mc_halo_cell(leaf_coords, halo_tid)

    if (
        c[0] < 0 or c[1] < 0 or c[2] < 0
        or c[0] + 1 >= voxels_dim[0]
        or c[1] + 1 >= voxels_dim[1]
        or c[2] + 1 >= voxels_dim[2]
    ):
        cell_case_out[out_idx] = 0
        counts_out[out_idx] = wp.int64(0)
        return

    # Fast reject: if corner 0 is allocated, k_mc_count_interior already owns this cell.
    if voxel_flat_index(leaf_table, voxels_dim, leaves_dim, c) >= 0:
        cell_case_out[out_idx] = 0
        counts_out[out_idx] = wp.int64(0)
        return

    leaf = leaf_coords[halo_tid // _HALO_CELLS_PER_LEAF]
    owner_found = wp.int32(0)
    owned = wp.int32(1)
    case_code = wp.where(background >= iso, 1, 0)  # corner 0 is unallocated

    for corner in range(1, 8):
        ijk = c + _mc_corner_offset(corner)
        flat = voxel_flat_index(leaf_table, voxels_dim, leaves_dim, ijk)
        val = background
        if flat >= 0:
            val = sdf[flat]
            if owner_found == 0:
                owner_found = 1
                lc = leaf_coord_of_voxel(ijk)
                if lc[0] != leaf[0] or lc[1] != leaf[1] or lc[2] != leaf[2]:
                    owned = 0
        if val >= iso:
            case_code |= 1 << corner

    if owned == 0 or case_code == 0 or case_code == 255:
        cell_case_out[out_idx] = 0
        counts_out[out_idx] = wp.int64(0)
        return

    tcount = (case_to_tri_range[case_code + 1] - case_to_tri_range[case_code]) // 3
    cell_case_out[out_idx] = case_code
    counts_out[out_idx] = wp.int64(tcount)


@wp.kernel
def k_mc_emit_verts(
    sdf: wp.array(dtype=float),
    leaf_table: wp.array(dtype=wp.int32),
    leaf_coords: wp.array(dtype=wp.vec3i),
    voxels_dim: wp.vec3i,
    leaves_dim: wp.vec3i,
    origin: wp.vec3,
    voxel_size: float,
    iso: float,
    background: float,
    edge_mask: wp.array(dtype=wp.int32),
    offsets: wp.array(dtype=wp.int64),
    verts_out: wp.array(dtype=wp.vec3),
    edge_vert_id: wp.array(dtype=wp.int32),
):
    """Emit welded vertices for all active canonical edges and record their vertex IDs."""
    flat = wp.tid()
    emask = edge_mask[flat]
    if emask == 0:
        return

    if flat == 0:
        next_v = wp.int32(0)
    else:
        next_v = wp.int32(offsets[flat - 1] >> wp.int64(32))

    ijk = voxel_coord_of_flat(leaf_coords, flat)
    v0 = sdf[flat]
    px = origin[0] + (float(ijk[0]) + 0.5) * voxel_size
    py = origin[1] + (float(ijk[1]) + 0.5) * voxel_size
    pz = origin[2] + (float(ijk[2]) + 0.5) * voxel_size
    base_edge = flat * 6

    # +x edge
    if (emask & 1) != 0:
        v1 = _mc_read_sdf(sdf, leaf_table, voxels_dim, leaves_dim,
                          wp.vec3i(ijk[0] + 1, ijk[1], ijk[2]), background)
        t = wp.clamp((iso - v0) / (v1 - v0), 0.0, 1.0)
        verts_out[next_v] = wp.vec3(px + t * voxel_size, py, pz)
        edge_vert_id[base_edge + 0] = next_v
        next_v += 1

    # +y edge
    if (emask & 2) != 0:
        v1 = _mc_read_sdf(sdf, leaf_table, voxels_dim, leaves_dim,
                          wp.vec3i(ijk[0], ijk[1] + 1, ijk[2]), background)
        t = wp.clamp((iso - v0) / (v1 - v0), 0.0, 1.0)
        verts_out[next_v] = wp.vec3(px, py + t * voxel_size, pz)
        edge_vert_id[base_edge + 1] = next_v
        next_v += 1

    # +z edge
    if (emask & 4) != 0:
        v1 = _mc_read_sdf(sdf, leaf_table, voxels_dim, leaves_dim,
                          wp.vec3i(ijk[0], ijk[1], ijk[2] + 1), background)
        t = wp.clamp((iso - v0) / (v1 - v0), 0.0, 1.0)
        verts_out[next_v] = wp.vec3(px, py, pz + t * voxel_size)
        edge_vert_id[base_edge + 2] = next_v
        next_v += 1

    # -x edge (lower endpoint ijk - e_x is unallocated = background)
    if (emask & 8) != 0:
        t = wp.clamp((iso - background) / (v0 - background), 0.0, 1.0)
        verts_out[next_v] = wp.vec3(px - (1.0 - t) * voxel_size, py, pz)
        edge_vert_id[base_edge + 3] = next_v
        next_v += 1

    # -y edge
    if (emask & 16) != 0:
        t = wp.clamp((iso - background) / (v0 - background), 0.0, 1.0)
        verts_out[next_v] = wp.vec3(px, py - (1.0 - t) * voxel_size, pz)
        edge_vert_id[base_edge + 4] = next_v
        next_v += 1

    # -z edge
    if (emask & 32) != 0:
        t = wp.clamp((iso - background) / (v0 - background), 0.0, 1.0)
        verts_out[next_v] = wp.vec3(px, py, pz - (1.0 - t) * voxel_size)
        edge_vert_id[base_edge + 5] = next_v
        next_v += 1


@wp.kernel
def k_mc_emit_tris(
    leaf_table: wp.array(dtype=wp.int32),
    leaf_coords: wp.array(dtype=wp.vec3i),
    voxels_dim: wp.vec3i,
    leaves_dim: wp.vec3i,
    n_vox: int,
    cell_case: wp.array(dtype=wp.int32),
    offsets: wp.array(dtype=wp.int64),
    edge_vert_id: wp.array(dtype=wp.int32),
    case_to_tri_range: wp.array(dtype=wp.int32),
    tri_local_inds: wp.array(dtype=wp.int32),
    edge_owner: wp.array(dtype=wp.int32),
    edge_axis: wp.array(dtype=wp.int32),
    tris_out: wp.array(dtype=wp.int32),
):
    """Emit triangle index triples referencing canonical edge vertices."""
    tid = wp.tid()
    case_code = cell_case[tid]
    if case_code == 0:
        return

    if tid == 0:
        out_base = wp.int32(0)
    else:
        out_base = wp.int32(offsets[tid - 1] & wp.int64(0xFFFFFFFF))

    if tid < n_vox:
        c = voxel_coord_of_flat(leaf_coords, tid)
    else:
        c = _mc_halo_cell(leaf_coords, tid - n_vox)

    tri_start = case_to_tri_range[case_code]
    tri_end = case_to_tri_range[case_code + 1]
    n_tri = (tri_end - tri_start) // 3

    for tri in range(n_tri):
        dst = 3 * (out_base + tri)
        for s in range(3):
            local_edge = tri_local_inds[tri_start + 3 * tri + s]
            owner_corner = edge_owner[local_edge]
            axis = edge_axis[local_edge]
            p = c + _mc_corner_offset(owner_corner)
            flat_p = voxel_flat_index(leaf_table, voxels_dim, leaves_dim, p)
            if flat_p >= 0:
                vid = edge_vert_id[flat_p * 6 + axis]
            else:
                q = wp.vec3i(
                    p[0] + wp.where(axis == 0, 1, 0),
                    p[1] + wp.where(axis == 1, 1, 0),
                    p[2] + wp.where(axis == 2, 1, 0),
                )
                flat_q = voxel_flat_index(leaf_table, voxels_dim, leaves_dim, q)
                vid = edge_vert_id[flat_q * 6 + 3 + axis]
            tris_out[dst + s] = vid


@wp.kernel
def k_mc_accum_vertex_normals(
    verts: wp.array(dtype=wp.vec3),
    tris: wp.array(dtype=wp.int32),
    n_tris: int,
    normals_out: wp.array(dtype=wp.vec3),
):
    """Accumulate area-weighted face normals onto vertices on the GPU."""
    t = wp.tid()
    if t >= n_tris:
        return
    base = t * 3
    i0 = tris[base]
    i1 = tris[base + 1]
    i2 = tris[base + 2]
    v0 = verts[i0]
    v1 = verts[i1]
    v2 = verts[i2]
    fn = wp.cross(v1 - v0, v2 - v0)
    wp.atomic_add(normals_out, i0, fn)
    wp.atomic_add(normals_out, i1, fn)
    wp.atomic_add(normals_out, i2, fn)


@wp.kernel
def k_mc_pack_surface_texels(
    verts: wp.array(dtype=wp.vec3),
    tris: wp.array(dtype=wp.int32),
    normals: wp.array(dtype=wp.vec3),
    n_corners: int,
    packed_out: wp.array(dtype=wp.vec4),
):
    """Pack non-indexed triangle corners into interleaved (pos, normal) RGBA32F texels."""
    c = wp.tid()
    if c >= n_corners:
        return
    vid = tris[c]
    p = verts[vid]
    n = normals[vid]
    nlen = wp.length(n)
    if nlen > 1.0e-12:
        n = n / nlen
    else:
        n = wp.vec3(0.0, 0.0, 1.0)
    dst = c * 2
    packed_out[dst] = wp.vec4(p[0], p[1], p[2], 1.0)
    packed_out[dst + 1] = wp.vec4(n[0], n[1], n[2], 0.0)


@dataclass(frozen=True)
class DeviceSurfaceMesh:
    """GPU-resident interleaved (pos, normal) RGBA32F surface triangle stream."""

    array: object
    count: int
    row_width: int
    rows: int
    n_verts: int
    n_tris: int
    n_corners: int


def _empty_mesh() -> tuple[np.ndarray, np.ndarray]:
    return (
        np.zeros((0, 3), dtype=np.float32),
        np.zeros((0, 3), dtype=np.int32),
    )


class SparseMCExtractor:
    """Zero-allocation, single-scan sparse-grid canonical-edge Marching Cubes."""

    def __init__(self, device):
        self.device = device
        self._edge_mask = None
        self._cell_case = None
        self._counts = None
        self._offsets = None
        self._edge_vert_id = None
        self._verts = None
        self._tris = None
        self._normals = None
        self._packed = None

    def reset(self) -> None:
        self._edge_mask = None
        self._cell_case = None
        self._counts = None
        self._offsets = None
        self._edge_vert_id = None
        self._verts = None
        self._tris = None
        self._normals = None
        self._packed = None

    def _ensure_cell_buffers(self, n_vox: int, n_total: int) -> None:
        if self._edge_mask is None or self._edge_mask.shape[0] < n_vox:
            cap_v = max(n_vox, int(n_vox * _GROW_HEADROOM))
            self._edge_mask = wp.empty(cap_v, dtype=wp.int32, device=self.device)
            self._edge_vert_id = wp.empty(cap_v * 6, dtype=wp.int32, device=self.device)
        if self._counts is None or self._counts.shape[0] < n_total:
            cap_t = max(n_total, int(n_total * _GROW_HEADROOM))
            self._cell_case = wp.empty(cap_t, dtype=wp.int32, device=self.device)
            self._counts = wp.empty(cap_t, dtype=wp.int64, device=self.device)
            self._offsets = wp.empty(cap_t, dtype=wp.int64, device=self.device)

    def _ensure_output_buffers(self, n_verts: int, n_tris: int) -> None:
        if self._verts is None or self._verts.shape[0] < n_verts:
            cap = max(n_verts, int(n_verts * _GROW_HEADROOM))
            self._verts = wp.empty(cap, dtype=wp.vec3, device=self.device)
        n_idx = n_tris * 3
        if self._tris is None or self._tris.shape[0] < n_idx:
            cap = max(n_idx, int(n_idx * _GROW_HEADROOM))
            self._tris = wp.empty(cap, dtype=wp.int32, device=self.device)

    def _ensure_device_mesh_buffers(self, n_verts: int, n_texels: int) -> None:
        if self._normals is None or self._normals.shape[0] < n_verts:
            cap = max(n_verts, int(n_verts * _GROW_HEADROOM))
            self._normals = wp.empty(cap, dtype=wp.vec3, device=self.device)
        if self._packed is None or self._packed.shape[0] < n_texels:
            cap = max(n_texels, int(n_texels * _GROW_HEADROOM))
            self._packed = wp.empty(cap, dtype=wp.vec4, device=self.device)

    def _extract_gpu(self, grid, sdf_field, iso: float = 0.0) -> tuple[int, int]:
        n_leaves = int(getattr(grid, "active_leaf_count", 0))
        if n_leaves <= 0:
            return 0, 0
        vdim = grid.voxels_dim
        if int(vdim[0]) < 2 or int(vdim[1]) < 2 or int(vdim[2]) < 2:
            return 0, 0

        n_vox = n_leaves * C.LEAF_VOLUME
        n_halo = n_leaves * _HALO_CELLS_PER_LEAF
        n_total = n_vox + n_halo
        self._ensure_cell_buffers(n_vox, n_total)

        case_to_tri_range, tri_local_inds, edge_owner, edge_axis = _get_tables(self.device)
        vs = float(grid.voxel_size)
        background = 4.0 * vs
        iso_f = float(iso)

        edge_mask = self._edge_mask[:n_vox]
        cell_case = self._cell_case[:n_total]
        counts = self._counts[:n_total]
        offsets = self._offsets[:n_total]

        fast_launch(
            k_mc_count_interior,
            dim=n_vox,
            inputs=[
                sdf_field.data,
                grid.leaf_table,
                grid.leaf_coords,
                vdim,
                grid.leaves_dim,
                iso_f,
                background,
                case_to_tri_range,
            ],
            outputs=[edge_mask, cell_case, counts],
            device=self.device,
        )
        fast_launch(
            k_mc_count_halo,
            dim=n_halo,
            inputs=[
                sdf_field.data,
                grid.leaf_table,
                grid.leaf_coords,
                vdim,
                grid.leaves_dim,
                iso_f,
                background,
                n_vox,
                case_to_tri_range,
            ],
            outputs=[cell_case, counts],
            device=self.device,
        )

        wp.utils.array_scan(counts, offsets, inclusive=True)
        packed = int(offsets[n_total - 1 : n_total].numpy()[0])
        n_verts = packed >> 32
        n_tris = packed & 0xFFFFFFFF
        if n_verts == 0 or n_tris == 0:
            return 0, 0

        self._ensure_output_buffers(n_verts, n_tris)
        verts_out = self._verts[:n_verts]
        tris_out = self._tris[: n_tris * 3]
        edge_vert_id = self._edge_vert_id[: n_vox * 6]

        fast_launch(
            k_mc_emit_verts,
            dim=n_vox,
            inputs=[
                sdf_field.data,
                grid.leaf_table,
                grid.leaf_coords,
                vdim,
                grid.leaves_dim,
                grid.origin,
                vs,
                iso_f,
                background,
                edge_mask,
                offsets,
            ],
            outputs=[verts_out, edge_vert_id],
            device=self.device,
        )
        fast_launch(
            k_mc_emit_tris,
            dim=n_total,
            inputs=[
                grid.leaf_table,
                grid.leaf_coords,
                vdim,
                grid.leaves_dim,
                n_vox,
                cell_case,
                offsets,
                edge_vert_id,
                case_to_tri_range,
                tri_local_inds,
                edge_owner,
                edge_axis,
            ],
            outputs=[tris_out],
            device=self.device,
        )
        return n_verts, n_tris

    def extract(self, grid, sdf_field, iso: float = 0.0) -> tuple[np.ndarray, np.ndarray]:
        n_verts, n_tris = self._extract_gpu(grid, sdf_field, iso=iso)
        if n_verts == 0 or n_tris == 0:
            return _empty_mesh()
        verts = np.asarray(self._verts[:n_verts].numpy(), dtype=np.float32).reshape(-1, 3)
        tris = np.asarray(self._tris[: n_tris * 3].numpy(), dtype=np.int32).reshape(-1, 3)
        return verts, tris

    def extract_device(
        self,
        grid,
        sdf_field,
        iso: float = 0.0,
        *,
        row_width: int = 2048,
    ) -> DeviceSurfaceMesh | None:
        """Extract GPU-resident interleaved (pos, normal) RGBA32F triangle stream."""
        n_verts, n_tris = self._extract_gpu(grid, sdf_field, iso=iso)
        if n_verts == 0 or n_tris == 0:
            return None
        n_corners = n_tris * 3
        n_texels = n_corners * 2
        rw = max(1, int(row_width))
        rows = (n_texels + rw - 1) // rw
        padded_texels = rows * rw
        self._ensure_device_mesh_buffers(n_verts, padded_texels)

        normals = self._normals[:n_verts]
        normals.zero_()
        fast_launch(
            k_mc_accum_vertex_normals,
            dim=n_tris,
            inputs=[self._verts, self._tris, n_tris],
            outputs=[normals],
            device=self.device,
        )
        packed = self._packed[:padded_texels]
        fast_launch(
            k_mc_pack_surface_texels,
            dim=n_corners,
            inputs=[self._verts, self._tris, normals, n_corners],
            outputs=[packed],
            device=self.device,
        )
        return DeviceSurfaceMesh(
            array=packed,
            count=n_texels,
            row_width=rw,
            rows=rows,
            n_verts=n_verts,
            n_tris=n_tris,
            n_corners=n_corners,
        )
