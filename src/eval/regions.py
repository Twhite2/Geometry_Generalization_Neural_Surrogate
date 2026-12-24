"""Flow regions for the failure analysis (RQ2, thesis Section 3.4.3).

Fixed before any model is trained (decision 2026-12-24). Every AirfRANS airfoil has its
leading edge at (0, 0) and trailing edge at (1, 0) with a 1 m chord; the angle of attack is
applied by rotating the inflow, not the airfoil, and the cropped domain ends at x ~ 4.23 m.

Each node belongs to exactly ONE region, assigned in this priority order:
  0 trailing_edge  within TE_RADIUS of the trailing edge (1, 0)
  1 boundary_layer distance to the airfoil <= BL_DELTA                (main value 0.02 m)
  2 wake           downstream of the trailing edge, within WAKE_HALF_WIDTH of the line
                   from (1, 0) along the free-stream direction, up to the end of the
                   cropped domain
  3 far_field      everything else (control region)

Sensitivity: the boundary-layer cut-off is also evaluated at 0.01, 0.04 and 0.08 m
(0.08 m added by Amendment 1, configs/protocol.md). Sensitivity results are supporting
results only and are NOT part of the Holm-corrected main tests.

Interaction: because the trailing-edge region has priority, part of the thick suction-side
boundary layer at high angles of attack (delta_99 up to ~0.08 m near x = 1) is counted
under trailing_edge, not boundary_layer.

The wake band is an approximation: at high angles the real wake leaves the trailing edge
flatter than the free-stream line before turning towards it.
"""
import numpy as np

TE = np.array([1.0, 0.0])
TE_RADIUS = 0.05
BL_DELTA = 0.02
BL_SENSITIVITY = (0.01, 0.02, 0.04, 0.08)  # 0.08 m: Amendment 1
WAKE_HALF_WIDTH = 0.10
REGION_NAMES = ("trailing_edge", "boundary_layer", "wake", "far_field")


def assign(pos, dist, inlet, bl_delta=BL_DELTA, te_radius=TE_RADIUS,
           wake_half_width=WAKE_HALF_WIDTH):
    """Region code (0-3) for every node.

    pos:   (N, 2) node positions in metres
    dist:  (N,)   distance to the airfoil in metres
    inlet: (2,)   inlet velocity vector (any length; only its direction is used)
    """
    pos, dist = np.asarray(pos, dtype=np.float64), np.asarray(dist, dtype=np.float64).ravel()
    d = np.asarray(inlet, dtype=np.float64).ravel()[:2]
    d = d / np.linalg.norm(d)
    rel = pos - TE
    along = rel @ d                                   # distance downstream of the TE
    across = np.abs(rel[:, 0] * d[1] - rel[:, 1] * d[0])

    region = np.full(len(pos), 3, dtype=np.int8)
    region[(along > 0) & (across <= wake_half_width)] = 2
    region[dist <= bl_delta] = 1
    region[np.linalg.norm(rel, axis=1) <= te_radius] = 0
    return region


def assign_from_array(arr, **kw):
    """Same, from a cached (N, 12) simulation array."""
    from src.data import columns as C
    return assign(arr[:, C.POS], arr[:, C.DIST], arr[0, C.INLET], **kw)
