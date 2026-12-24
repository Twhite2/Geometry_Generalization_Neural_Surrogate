"""Statistical comparison of models (thesis Section 3.4.5).

- Per-simulation errors are first averaged over training seeds; the spread across seeds is
  reported separately (seed_spread).
- Pairwise two-sided Wilcoxon signed-rank tests on the paired per-simulation errors
  (same test airfoils for every model), alpha = 0.05.
- Holm-Bonferroni adjustment over all pairwise comparisons within one metric.
- Effect sizes: median paired difference and matched-pairs rank-biserial correlation, each with
  a 95% percentile bootstrap CI from resampling test airfoils.
- Every comparison is reported, significant or not.
Sign convention: difference = error(model_a) - error(model_b); negative means a is better.
"""
from itertools import combinations

import numpy as np
import pandas as pd
from scipy import stats

ALPHA = 0.05


def holm(pvalues):
    p = np.asarray(pvalues, dtype=float)
    order = np.argsort(p)
    adj, running, m = np.empty_like(p), 0.0, len(p)
    for rank, k in enumerate(order):
        running = max(running, min(1.0, (m - rank) * p[k]))
        adj[k] = running
    return adj


def rank_biserial(d):
    """Matched-pairs rank-biserial correlation (Kerby, 2014); zero differences dropped."""
    d = np.asarray(d, dtype=float)
    d = d[d != 0]
    if len(d) == 0:
        return 0.0
    r = stats.rankdata(np.abs(d))
    return float((r[d > 0].sum() - r[d < 0].sum()) / r.sum())


def paired_comparison(a, b, n_boot=2000, seed=0):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    ok = np.isfinite(a) & np.isfinite(b)
    a, b = a[ok], b[ok]
    d = a - b
    if np.all(d == 0):
        w, p = np.nan, 1.0
    else:
        res = stats.wilcoxon(a, b, zero_method="wilcox", alternative="two-sided")
        w, p = float(res.statistic), float(res.pvalue)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(d), size=(n_boot, len(d)))
    boot_med = np.median(d[idx], axis=1)
    boot_rb = np.array([rank_biserial(d[i]) for i in idx])
    return dict(n=len(d), median_diff=float(np.median(d)),
                median_diff_ci_low=float(np.percentile(boot_med, 2.5)),
                median_diff_ci_high=float(np.percentile(boot_med, 97.5)),
                rank_biserial=rank_biserial(d),
                rank_biserial_ci_low=float(np.percentile(boot_rb, 2.5)),
                rank_biserial_ci_high=float(np.percentile(boot_rb, 97.5)),
                W=w, p_value=p)


def seed_average(runs):
    """runs: {model: [per-sim DataFrame for each seed]} -> {model: seed-averaged DataFrame}."""
    out = {}
    for model, dfs in runs.items():
        names = dfs[0].index
        assert all(df.index.equals(names) for df in dfs), f"{model}: seeds differ in test set"
        num = [df.select_dtypes("number") for df in dfs]
        out[model] = sum(num) / len(num)
    return out


def seed_spread(runs, metric_names):
    """Mean and std across seeds of the run-level mean of each metric."""
    rows = []
    for model, dfs in runs.items():
        for m in metric_names:
            vals = [df[m].mean() for df in dfs]
            rows.append(dict(model=model, metric=m, n_seeds=len(vals),
                             mean=float(np.mean(vals)), std_across_seeds=float(np.std(vals, ddof=1))
                             if len(vals) > 1 else np.nan))
    return pd.DataFrame(rows)


def compare_models(averaged, metric_names, n_boot=2000, seed=0):
    """All pairwise comparisons, Holm-adjusted within each metric."""
    models = list(averaged)
    names = averaged[models[0]].index
    rows = []
    for m in metric_names:
        block = []
        for a, b in combinations(models, 2):
            ea = averaged[a].loc[names, m].to_numpy()
            eb = averaged[b].loc[names, m].to_numpy()
            block.append(dict(metric=m, model_a=a, model_b=b,
                              **paired_comparison(ea, eb, n_boot=n_boot, seed=seed)))
        adj = holm([r["p_value"] for r in block])
        for r, pa in zip(block, adj):
            r["p_holm"] = float(pa)
            r["significant"] = bool(pa < ALPHA)
        rows += block
    return pd.DataFrame(rows)
