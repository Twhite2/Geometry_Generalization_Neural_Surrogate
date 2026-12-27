"""Per-simulation error metrics (thesis Sections 3.4.1 and 3.4.3).

All functions take physical fields (N, 4) = [ux, uy, p/rho, nu_t] in mesh-node order.

Field accuracy
  mse_vol_<f>     MSE of the *normalised* field over volume (non-surface) nodes, AirfRANS protocol
  mse_vol_all     mean of the four mse_vol_<f>  (primary metric)
  mse_surf_p      MSE of normalised pressure over surface nodes
  rel_l2_vol_<f>  ||pred - true|| / ||true|| over volume nodes, physical units

Regions (RQ2): mse_<region>_<f> at the main boundary-layer cut-off, and
  reg<delta>_<region>_<f> at every sensitivity cut-off (supporting results only).
"""
import numpy as np

from src.data import columns as C
from . import regions

FIELDS = C.TARGET_NAMES  # ux, uy, p, nut


def _norm(fields, normalizer):
    mean = normalizer.mean[C.TARGETS].numpy().astype(np.float64)
    std = normalizer.std[C.TARGETS].numpy().astype(np.float64)
    return (np.asarray(fields, dtype=np.float64) - mean) / std


def field_metrics(pred, true, surf, normalizer):
    pn, tn = _norm(pred, normalizer), _norm(true, normalizer)
    vol = ~surf
    out = {}
    se = (pn - tn) ** 2
    for k, f in enumerate(FIELDS):
        out[f"mse_vol_{f}"] = float(se[vol, k].mean())
        num = np.linalg.norm(pred[vol, k] - true[vol, k])
        den = np.linalg.norm(true[vol, k])
        out[f"rel_l2_vol_{f}"] = float(num / den) if den > 0 else np.nan
    out["mse_vol_all"] = float(np.mean([out[f"mse_vol_{f}"] for f in FIELDS]))
    out["mse_surf_p"] = float(se[surf, FIELDS.index("p")].mean())
    return out


def region_metrics(pred, true, arr, normalizer):
    """Normalised MSE per region and field, for the main cut-off and every sensitivity cut-off."""
    se = (_norm(pred, normalizer) - _norm(true, normalizer)) ** 2
    out = {}
    for delta in regions.BL_SENSITIVITY:
        r = regions.assign_from_array(arr, bl_delta=delta)
        for k, rname in enumerate(regions.REGION_NAMES):
            m = r == k
            for j, f in enumerate(FIELDS):
                val = float(se[m, j].mean()) if m.any() else np.nan
                out[f"reg{delta:g}_{rname}_{f}"] = val
                if delta == regions.BL_DELTA:
                    out[f"mse_{rname}_{f}"] = val
            if delta == regions.BL_DELTA:
                out[f"n_{rname}"] = int(m.sum())
    return out


def coefficient_errors(pred_c, ref_c):
    """Per-simulation lift/drag errors. Spearman correlation is computed across the test set
    in evaluate.summarize, not here."""
    out = {}
    for c in ("cd", "cl"):
        out[f"{c}_pred"], out[f"{c}_true"] = pred_c[c], ref_c[c]
        out[f"{c}_abs_err"] = abs(pred_c[c] - ref_c[c])
        out[f"{c}_rel_err"] = abs(pred_c[c] - ref_c[c]) / abs(ref_c[c]) if ref_c[c] != 0 else np.nan
    # supporting (added 2026-12-27, not primary): pressure and viscous (skin-friction) parts
    for k in ("cd_p", "cd_v", "cl_p", "cl_v"):
        if k in pred_c and k in ref_c:
            out[f"{k}_pred"], out[f"{k}_true"] = pred_c[k], ref_c[k]
            out[f"{k}_abs_err"] = abs(pred_c[k] - ref_c[k])
            out[f"{k}_rel_err"] = (abs(pred_c[k] - ref_c[k]) / abs(ref_c[k])
                                   if ref_c[k] != 0 else np.nan)
    return out
