"""Evaluate one trained model on one test set (thesis Section 3.4).

evaluate_run      -> one row per test simulation (all per-simulation metrics + timings)
summarize         -> run-level numbers: means, Spearman of CD/CL, share of CD/CL within 5%
generalization_gap-> unseen-shape error / full-data (in-distribution) error, per metric
benchmark_timing  -> RQ3 timing: warm-up, then repeated end-to-end runs, medians reported

Primary metrics (Section 3.4.5, Amendment 2): mse_vol_all, cd_rel_err, cl_abs_err on the
unseen-shape test set. Lift uses ABSOLUTE error because relative CL error is dominated by
near-zero-lift airfoils; cl_rel_err is kept as a secondary metric for comparison with AirfRANS.
Everything else is secondary; regional sensitivity columns (reg<delta>_*) are supporting.
"""
import time

import numpy as np
import pandas as pd
from scipy import stats

from src.data import cache, columns as C
from src.data.representations import get as get_rep
from . import forces, metrics, predict

PRIMARY = ["mse_vol_all", "cd_rel_err", "cl_abs_err"]   # Amendment 2
SECONDARY_FORCES = ["cl_rel_err", "cd_abs_err"]


def evaluate_simulation(name, pred, normalizer, ref, meta=None, sim=None):
    """All per-simulation metrics for one prediction (physical units, mesh order)."""
    arr = np.asarray(cache.load(name))
    true = arr[:, C.TARGETS].astype(np.float64)
    surf = arr[:, C.SURF] > 0.5
    row = dict(name=name)
    if meta is not None:
        row.update(family=meta.loc[name, "family"], aoa_deg=meta.loc[name, "aoa_deg"],
                   reynolds=meta.loc[name, "reynolds"])
    row.update(metrics.field_metrics(pred, true, surf, normalizer))
    row.update(metrics.region_metrics(pred, true, arr, normalizer))
    sim = sim if sim is not None else forces.load_sim(name)
    t0 = time.perf_counter()
    pc = forces.predicted_coefficients(sim, pred)
    row["t_forces"] = time.perf_counter() - t0
    row.update(metrics.coefficient_errors(pc, ref.loc[name].to_dict()))
    # supporting: same with no-slip imposed (AirfRANS metrics.py); not a primary metric
    ns = metrics.coefficient_errors(forces.predicted_coefficients_noslip(sim, pred),
                                    ref.loc[name].to_dict())
    row.update({f"noslip_{k}": v for k, v in ns.items() if not k.endswith("_true")})
    return row


def evaluate_run(model, names, rep, normalizer, device="cuda", meta=None, seed=0,
                 progress=False):
    rep = get_rep(rep) if isinstance(rep, str) else rep
    ref = forces.load_reference()
    if meta is None:
        meta = pd.read_csv("data/meta.csv").set_index("name")
    rows = []
    for i, name in enumerate(names):
        sim = forces.load_sim(name)
        tg = predict.geometry_feature_time(sim, rep)
        pred, tm = predict.predict_full_mesh(model, name, rep, normalizer, device, seed=seed)
        row = evaluate_simulation(name, pred, normalizer, ref, meta, sim)
        row.update(tm, t_geometry=tg)
        row["t_end_to_end"] = tg + tm["t_data"] + tm["t_graph"] + tm["t_model"] + row["t_forces"]
        rows.append(row)
        if progress and (i + 1) % 20 == 0:
            print(f"  evaluated {i + 1}/{len(names)}", flush=True)
    return pd.DataFrame(rows).set_index("name")


def summarize(df):
    """Run-level summary of a per-simulation table."""
    num = df.select_dtypes("number")
    s = num.mean().add_prefix("mean_")
    for c in ("cd", "cl"):
        s[f"spearman_{c}"] = stats.spearmanr(df[f"{c}_pred"], df[f"{c}_true"]).statistic
        s[f"share_{c}_within_5pct"] = float((df[f"{c}_rel_err"] <= 0.05).mean())
        s[f"median_{c}_rel_err"] = float(df[f"{c}_rel_err"].median())
    s["n_simulations"] = len(df)
    if "family" in df:
        for fam, g in df.groupby("family"):
            tag = fam.replace("-", "")
            for m in PRIMARY + SECONDARY_FORCES:
                s[f"mean_{m}_{tag}"] = g[m].mean()
            for c in ("cd", "cl"):
                s[f"spearman_{c}_{tag}"] = stats.spearmanr(g[f"{c}_pred"], g[f"{c}_true"]).statistic
    return s


def generalization_gap(summary_unseen, summary_full, metric_names=None):
    """Ratio of unseen-shape to in-distribution error (closer to 1 = more robust)."""
    metric_names = metric_names or (PRIMARY + SECONDARY_FORCES
                                    + [f"mse_vol_{f}" for f in metrics.FIELDS])
    return {f"gap_{m}": summary_unseen[f"mean_{m}"] / summary_full[f"mean_{m}"]
            for m in metric_names}


def benchmark_timing(model, names, rep, normalizer, device="cuda", warmup=2, repeats=5):
    """RQ3 timing: median over repeats of each component, per simulation."""
    rep = get_rep(rep) if isinstance(rep, str) else rep
    for name in names[:warmup]:
        predict.predict_full_mesh(model, name, rep, normalizer, device)
    rows = []
    for name in names:
        sim = forces.load_sim(name)
        for r in range(repeats):
            tg = predict.geometry_feature_time(sim, rep)
            pred, tm = predict.predict_full_mesh(model, name, rep, normalizer, device, seed=r)
            t0 = time.perf_counter()
            forces.predicted_coefficients(sim, pred)
            tf = time.perf_counter() - t0
            rows.append(dict(name=name, repeat=r, t_geometry=tg, t_forces=tf, **tm))
    t = pd.DataFrame(rows)
    t["t_model_only"] = t.t_model
    t["t_end_to_end"] = t[["t_geometry", "t_data", "t_graph", "t_model", "t_forces"]].sum(1)
    med = t.groupby("name").median(numeric_only=True).median()
    out = med.drop("repeat").to_dict()
    out.update(speedup_vs_openfoam=predict.OPENFOAM_SECONDS / out["t_end_to_end"],
               n_simulations=len(names), repeats=repeats, batch_size=1, **predict.hardware())
    return out
