"""Results analysis (protocol Sections 3.4.5 and 5): tables and statistics from finished runs.

Reads every finished main run (runs/main/<task>/<rep>/<tag>/test_per_sim.csv and
test_summary.json) and writes reports/results.md plus CSV tables in reports/results/.
Models with fewer than 3 finished seeds on a split are listed as pending and left out of the
statistics for that split. Re-run any time; it is final once every run has finished.

  RQ1  headline table on the unseen-shape test set (primary metrics, seed mean ± sd),
       all splits, generalization gap (unseen-shape / full-data), per-family errors,
       pairwise Wilcoxon tests with Holm correction within each metric and split
  RQ2  region errors at the main boundary-layer cut-off (0.02 m) on the unseen-shape test set,
       paired tests per region, and the boundary-layer sensitivity table (0.01-0.08 m)
  Ablation  fixed PointNet encoder, variants a-d, full-data and unseen-shape splits

Usage (from code/):  .venv/bin/python scripts/analyze.py
"""
import glob
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats as sp_stats

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.eval import stats  # noqa: E402
from src.eval.evaluate import PRIMARY, SECONDARY_FORCES  # noqa: E402
from src.eval.metrics import FIELDS  # noqa: E402
from src.runplan import ABLATION_TASKS, SEEDS, TASKS  # noqa: E402

RUNS = "runs/main"
OUT_MD = "reports/results.md"
OUT_DIR = "reports/results"
MAIN = ["baseline", "sdf", "point_cloud", "mesh_graph"]
ABL = {"abl_none": "a: coordinates + inlet only", "point_cloud": "b: + normals",
       "abl_dist": "c: + distance", "abl_both": "d: + normals + distance"}
LABEL = {"baseline": "No geometry (baseline)", "sdf": "Distance field (SDF)",
         "point_cloud": "Point cloud", "mesh_graph": "Radius graph"}
REGIONS = ["trailing_edge", "boundary_layer", "wake", "far_field"]
METRIC_LABEL = {"mse_vol_all": "Field MSE (vol.)", "cd_rel_err": "Drag rel. err.",
                "cl_abs_err": "Lift abs. err.", "cl_rel_err": "Lift rel. err.",
                "cd_abs_err": "Drag abs. err."}


def load(task, rep):
    """Finished seeds of one model on one split: ([per-sim DataFrames], [summary Series])."""
    sims, summ = [], []
    for seed in SEEDS:
        runs = glob.glob(os.path.join(RUNS, task, rep, f"*_s{seed}"))
        for r in runs:
            p, s = os.path.join(r, "test_per_sim.csv"), os.path.join(r, "test_summary.json")
            if os.path.exists(p) and os.path.exists(s):
                sims.append(pd.read_csv(p, index_col="name").sort_index())
                with open(s) as f:
                    summ.append(pd.Series(json.load(f)))
    return sims, summ


def fmt(x, digits=4):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "–"
    return f"{x:.{digits}f}" if abs(x) >= 1e-3 or x == 0 else f"{x:.2e}"


def pm(vals, digits=4):
    vals = [v for v in vals if np.isfinite(v)]
    if not vals:
        return "–"
    if len(vals) == 1:
        return fmt(vals[0], digits)
    return f"{fmt(np.mean(vals), digits)} ± {fmt(np.std(vals, ddof=1), digits)}"


def md_table(df, index=True):
    cols = ([df.index.name or ""] if index else []) + list(df.columns)
    lines = ["| " + " | ".join(str(c) for c in cols) + " |", "|" + "---|" * len(cols)]
    for i, row in df.iterrows():
        cells = ([str(i)] if index else []) + [str(v) for v in row.tolist()]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def hodges_lehmann(d, conf=0.95):
    """Hodges-Lehmann estimate (median of Walsh averages) with the distribution-free CI that
    inverts the Wilcoxon signed-rank test (normal approximation), so the interval and the test
    agree: an unadjusted p < 0.05 goes with a 95% interval that excludes zero."""
    d = np.asarray(d, dtype=float)
    d = d[np.isfinite(d)]
    n = len(d)
    i, j = np.triu_indices(n)
    w = np.sort((d[i] + d[j]) / 2)
    z = sp_stats.norm.ppf(0.5 + conf / 2)
    c = int(np.floor(n * (n + 1) / 4 - z * np.sqrt(n * (n + 1) * (2 * n + 1) / 24)))
    c = max(c, 0)
    return float(np.median(w)), float(w[c]), float(w[len(w) - 1 - c])


def compare(avg, metric_names):
    """stats.compare_models plus the Hodges-Lehmann estimate and its CI (supporting)."""
    cmp = stats.compare_models(avg, metric_names)
    names = avg[list(avg)[0]].index
    hl = [hodges_lehmann(avg[r.model_a].loc[names, r.metric].to_numpy()
                         - avg[r.model_b].loc[names, r.metric].to_numpy())
          for r in cmp.itertuples()]
    cmp["hl"], cmp["hl_ci_low"], cmp["hl_ci_high"] = map(list, zip(*hl))
    return cmp


def comparisons_md(cmp):
    if cmp is None or cmp.empty:
        return "_No comparisons (fewer than two complete models)._"
    rows = []
    for _, r in cmp.iterrows():
        sig = "**yes**" if r.significant else "no"
        if r.significant and r.median_diff_ci_low <= 0 <= r.median_diff_ci_high:
            sig += " †"
        rows.append(dict(metric=METRIC_LABEL.get(r.metric, r.metric),
                         comparison=f"{r.model_a} − {r.model_b}",
                         **{"median diff [95% CI]": f"{fmt(r.median_diff)} "
                            f"[{fmt(r.median_diff_ci_low)}, {fmt(r.median_diff_ci_high)}]",
                            "Hodges–Lehmann [95% CI]": f"{fmt(r.hl)} "
                            f"[{fmt(r.hl_ci_low)}, {fmt(r.hl_ci_high)}]",
                            "rank-biserial [95% CI]": f"{r.rank_biserial:.2f} "
                            f"[{r.rank_biserial_ci_low:.2f}, {r.rank_biserial_ci_high:.2f}]",
                            "p (Holm)": f"{r.p_holm:.2g}", "significant": sig}))
    out = md_table(pd.DataFrame(rows), index=False)
    if any(r.significant and r.median_diff_ci_low <= 0 <= r.median_diff_ci_high
           for r in cmp.itertuples()):
        out += ("\n\n† Significant, but the bootstrap interval of the median paired difference "
                "includes zero: the test and that interval measure different things. The "
                "Hodges–Lehmann estimate and its interval belong to the Wilcoxon test; read "
                "these differences as small.")
    return out


RE_BANDS = [2.0e6, 2.5e6, 3.0e6, 5.0e6, 5.5e6, 6.0e6 + 1]


def seed_diagnostics(md):
    """Numbers behind the per-seed explanations, saved as CSV (all splits and models):
    seed_diagnostics.csv   per run: mean / median field error, share of the 5 worst
                           simulations, worst simulation, best validation loss, sessions
    reynolds_by_band.csv   Reynolds split: mean / median field error per Reynolds band
    reynolds_graph_worst.csv  radius graph, Reynolds split: the 10 worst simulations of
                           seed 1 with their Reynolds number, angle and every seed's error"""
    rows, bands = [], []
    for task in TASKS:
        for r in MAIN + [a for a in ABL if a not in MAIN]:
            for run in sorted(glob.glob(os.path.join(RUNS, task, r, "*"))):
                ps = os.path.join(run, "test_per_sim.csv")
                if not os.path.exists(ps):
                    continue
                df = pd.read_csv(ps, index_col="name")
                h = pd.read_csv(os.path.join(run, "history.csv"))
                with open(os.path.join(run, "config.json")) as f:
                    cfg = json.load(f)
                v = h.dropna(subset=["val_loss"])
                e = df["mse_vol_all"].sort_values(ascending=False)
                rows.append(dict(split=task, model=r, seed=cfg["seed"], mean=e.mean(),
                                 median=e.median(), top5_share=e.head(5).sum() / e.sum(),
                                 mean_without_top5=e.iloc[5:].mean(), worst_sim=e.index[0],
                                 worst_error=e.iloc[0],
                                 best_val_loss=v.val_loss.min(),
                                 best_val_epoch=int(v.loc[v.val_loss.idxmin(), "epoch"]) + 1,
                                 final_train_loss=h.train_loss.iloc[-1],
                                 sessions=cfg.get("sessions", 1)))
                if task == "reynolds" and r in MAIN:
                    b = pd.cut(df["reynolds"], RE_BANDS, right=False)
                    g = df.groupby(b, observed=True)["mse_vol_all"]
                    for band, s in g:
                        bands.append(dict(model=r, seed=cfg["seed"],
                                          re_band=f"{band.left / 1e6:.1f}–{min(band.right, 6e6) / 1e6:.1f} M",
                                          n=len(s), mean=s.mean(), median=s.median()))
    diag = pd.DataFrame(rows)
    diag.to_csv(os.path.join(OUT_DIR, "seed_diagnostics.csv"), index=False)
    bands = pd.DataFrame(bands)
    bands.to_csv(os.path.join(OUT_DIR, "reynolds_by_band.csv"), index=False)
    g = [pd.read_csv(p, index_col="name")["mse_vol_all"].rename(f"seed {i}") for i, p in
         enumerate(sorted(glob.glob(os.path.join(RUNS, "reynolds", "mesh_graph", "*",
                                                 "test_per_sim.csv"))))]
    if len(g) == 3:
        meta = pd.read_csv(glob.glob(os.path.join(RUNS, "reynolds", "mesh_graph", "*",
                                                  "test_per_sim.csv"))[0], index_col="name")
        worst = pd.concat(g, axis=1).join(meta[["reynolds", "aoa_deg"]])
        worst = worst.sort_values("seed 1", ascending=False).head(10)
        worst.to_csv(os.path.join(OUT_DIR, "reynolds_graph_worst.csv"))
    gb = bands[bands.model == "mesh_graph"]
    if not gb.empty:
        t = gb.assign(cell=[f"{fmt(a)} / {fmt(b)}" for a, b in zip(gb["mean"], gb["median"])]) \
            .pivot(index="re_band", columns="seed", values="cell")
        t.columns = [f"seed {c}" for c in t.columns]
        t.insert(0, "test sims", gb.groupby("re_band")["n"].first())
        t.index.name = "Reynolds band"
        dg = diag[(diag.split == "reynolds") & (diag.model == "mesh_graph")]
        md += ["Radius graph on the Reynolds split, field MSE (vol.) mean / median by Reynolds "
               "band (training range 3–5 M). Best validation loss per seed: "
               + ", ".join(f"seed {s.seed} {s.best_val_loss:.4f} (epoch {s.best_val_epoch}, "
                           f"{s.sessions} session{'s' if s.sessions > 1 else ''})"
                           for s in dg.itertuples())
               + ". Validation simulations come from the training range, so validation cannot "
               "show extrapolation quality. Full numbers: `reports/results/seed_diagnostics.csv`, "
               "`reynolds_by_band.csv`, `reynolds_graph_worst.csv`.", "", md_table(t), ""]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    data = {(t, r): load(t, r) for t in TASKS for r in set(MAIN) | set(ABL)}
    complete = {k: len(v[0]) == len(SEEDS) for k, v in data.items()}
    pending = sorted({f"{r} ({t}: {len(data[(t, r)][0])}/{len(SEEDS)} seeds)"
                      for (t, r) in data if not complete[(t, r)]
                      and (r in MAIN or t in ABLATION_TASKS)})
    def mark(r, *tasks):
        """Label suffix for a model that has not finished all seeds on these splits."""
        if all(complete[(t, r)] for t in tasks):
            return ""
        k = min(len(data[(t, r)][0]) for t in tasks)
        return f" — preliminary ({k}/{len(SEEDS)} seeds)"

    def cell(vals, task, r, digits=4):
        v = pm(vals, digits)
        if v != "–" and not complete[(task, r)]:
            v += f" (prelim., {len(data[(task, r)][0])}/{len(SEEDS)} seeds)"
        return v

    md = ["# Results", ""]
    if pending:
        md += ["> **Preliminary.** Not finished yet: " + "; ".join(pending)
               + ". These models are left out of the tables' statistics until all 3 seeds "
               "are done; their rows are marked *preliminary* wherever they appear (a standard "
               "deviation over 2 seeds means little). Re-run `scripts/analyze.py` when the "
               "experiment has finished.", ""]
    md += ["Test sets as frozen in `splits/splits.json`. Each cell: mean over test simulations, "
           "then mean ± standard deviation over the 3 training seeds. Primary metrics "
           "(protocol Section 5): field MSE = normalised volume MSE averaged over u_x, u_y, p, "
           "ν_t; drag relative error; lift absolute error. Statistics: per-simulation errors "
           "averaged over seeds, paired two-sided Wilcoxon signed-rank tests, Holm correction "
           "over all pairwise comparisons within one metric and split; difference = "
           "error(first) − error(second), negative = first model better.", ""]

    # ------------------------------------------------------------- RQ1 headline
    def headline(task, models, labels):
        rows = []
        for r in models:
            sims, summ = data[(task, r)]
            if not sims:
                continue
            row = {"model": labels.get(r, r) + mark(r, task), "seeds": len(sims)}
            for m in PRIMARY + SECONDARY_FORCES:
                row[METRIC_LABEL[m]] = pm([s[f"mean_{m}"] for s in summ])
            for c in ("cd", "cl"):
                row[f"Spearman {c.upper()}"] = pm([s[f"spearman_{c}"] for s in summ], 3)
            row["CL within 5%"] = pm([s["share_cl_within_5pct"] for s in summ], 3)
            rows.append(row)
        return pd.DataFrame(rows).set_index("model") if rows else None

    t = headline("unseen_shape", MAIN, LABEL)
    md += ["## RQ1: unseen-shape test set (200 airfoils farthest from their NACA family's median "
           "shape, stratified by family: 98 four-digit, 102 five-digit; protocol Section 1)", "",
           md_table(t) if t is not None else "_none finished_", ""]
    t.to_csv(os.path.join(OUT_DIR, "rq1_unseen_shape.csv"))

    # all splits, primary metrics
    md += ["## All splits: primary metrics", ""]
    for m in PRIMARY:
        rows = {}
        for r in MAIN:
            rows[LABEL[r]] = {task: cell([s[f"mean_{m}"] for s in data[(task, r)][1]], task, r)
                              for task in TASKS}
        tab = pd.DataFrame(rows).T
        tab.index.name = METRIC_LABEL[m]
        md += [md_table(tab), ""]
        tab.to_csv(os.path.join(OUT_DIR, f"all_splits_{m}.csv"))
    md += ["Supporting: **median** over test simulations (then mean ± sd over seeds). Where "
           "mean and median rank two models differently, a few simulations with very large "
           "errors drive the mean; the paired tests below follow the typical simulation.", ""]
    for m in PRIMARY:
        rows = {}
        for r in MAIN:
            rows[LABEL[r]] = {task: cell([df[m].median() for df in data[(task, r)][0]], task, r)
                              for task in TASKS}
        tab = pd.DataFrame(rows).T
        tab.index.name = METRIC_LABEL[m] + " (median)"
        md += [md_table(tab), ""]
        tab.to_csv(os.path.join(OUT_DIR, f"all_splits_{m}_median.csv"))

    # generalization gap
    md += ["## Generalization gap (unseen-shape / full-data test error)", "",
           "Ratio of run-level mean errors, computed per seed, then mean ± sd over seeds. "
           "1 = no loss on unseen shapes; larger = more degradation.", ""]
    rows = {}
    for r in MAIN:
        su, sf = data[("unseen_shape", r)][1], data[("full", r)][1]
        if not su or not sf:
            continue
        rows[LABEL[r] + mark(r, "unseen_shape", "full")] = {
                          METRIC_LABEL[m]: pm([a[f"mean_{m}"] / b[f"mean_{m}"]
                                               for a, b in zip(su, sf)], 2)
                          for m in PRIMARY + SECONDARY_FORCES}
    gap = pd.DataFrame(rows).T
    gap.index.name = "model"
    md += [md_table(gap), ""]
    gap.to_csv(os.path.join(OUT_DIR, "generalization_gap.csv"))
    md += ["Supporting: absolute increase (unseen-shape − full-data error), per seed, then mean "
           "± sd. A ratio can be large only because the full-data error is small.", ""]
    rows = {}
    for r in MAIN:
        su, sf = data[("unseen_shape", r)][1], data[("full", r)][1]
        if not su or not sf:
            continue
        rows[LABEL[r] + mark(r, "unseen_shape", "full")] = {
                          METRIC_LABEL[m]: pm([a[f"mean_{m}"] - b[f"mean_{m}"]
                                               for a, b in zip(su, sf)])
                          for m in PRIMARY}
    inc = pd.DataFrame(rows).T
    inc.index.name = "model"
    md += [md_table(inc), ""]
    inc.to_csv(os.path.join(OUT_DIR, "generalization_gap_absolute.csv"))
    md += ["Per seed, field MSE (vol.): unseen-shape / full-data (ratio).", ""]
    rows = {}
    for r in MAIN + [a for a in ABL if a not in MAIN]:
        su, sf = data[("unseen_shape", r)][1], data[("full", r)][1]
        if not su or not sf:
            continue
        rows[LABEL.get(r, ABL.get(r, r)) + mark(r, "unseen_shape", "full")] = {
            f"seed {i}": f"{fmt(a['mean_mse_vol_all'])} / {fmt(b['mean_mse_vol_all'])} "
                         f"({a['mean_mse_vol_all'] / b['mean_mse_vol_all']:.2f})"
            for i, (a, b) in enumerate(zip(su, sf))}
    seeds = pd.DataFrame(rows).T
    seeds.index.name = "model"
    md += [md_table(seeds), ""]
    seeds.to_csv(os.path.join(OUT_DIR, "per_seed_field_mse.csv"))
    md += ["Per seed, field MSE (vol.) on every split: mean / median over test simulations. A "
           "seed whose mean departs from the others while its median does not is driven by a "
           "few test simulations.", ""]
    rows = []
    for task in TASKS:
        for r in MAIN:
            sims = data[(task, r)][0]
            if not sims:
                continue
            row = {"split": task, "model": LABEL[r] + mark(r, task)}
            for i, df in enumerate(sims):
                row[f"seed {i}"] = f"{fmt(df['mse_vol_all'].mean())} / {fmt(df['mse_vol_all'].median())}"
            rows.append(row)
    ps = pd.DataFrame(rows)
    md += [md_table(ps, index=False), ""]
    ps.to_csv(os.path.join(OUT_DIR, "per_seed_field_mse_all_splits.csv"), index=False)
    seed_diagnostics(md)

    # per family (unseen shape)
    md += ["## Unseen-shape test set by NACA family", ""]
    rows = []
    for r in MAIN:
        sims, summ = data[("unseen_shape", r)]
        for fam, tag in (("4-digit", "4digit"), ("5-digit", "5digit")):
            if not summ:
                continue
            row = {"model": LABEL[r] + mark(r, "unseen_shape"), "family": fam}
            for m in PRIMARY:
                row[METRIC_LABEL[m]] = pm([s.get(f"mean_{m}_{tag}", np.nan) for s in summ])
            rows.append(row)
    fam = pd.DataFrame(rows)
    md += [md_table(fam, index=False), ""]
    fam.to_csv(os.path.join(OUT_DIR, "unseen_shape_by_family.csv"), index=False)

    # statistics per split
    all_cmp = []
    md += ["## Pairwise comparisons (Wilcoxon, Holm within metric and split)", ""]
    for task in TASKS:
        models = [r for r in MAIN if complete[(task, r)]]
        if len(models) < 2:
            continue
        avg = stats.seed_average({r: data[(task, r)][0] for r in models})
        cmp = compare(avg, PRIMARY)
        cmp.insert(0, "task", task)
        all_cmp.append(cmp)
        miss = [r for r in MAIN if r not in models]
        note = f" (pending, not compared: {', '.join(miss)})" if miss else ""
        md += [f"### {task}{note}", "", comparisons_md(cmp), ""]
    if all_cmp:
        pd.concat(all_cmp).to_csv(os.path.join(OUT_DIR, "comparisons_main.csv"), index=False)

    # ------------------------------------------------------------- RQ2 regions
    md += ["## RQ2: error by flow region (unseen-shape test set, 0.02 m boundary layer)", "",
           "Normalised MSE per region, mean over the four fields (per-field values in "
           "`reports/results/regions_unseen_shape.csv`). Region priority: trailing edge > "
           "boundary layer > wake > far field.", ""]
    rows, per_field = {}, []
    for r in MAIN:
        sims, _ = data[("unseen_shape", r)]
        if not sims:
            continue
        row = {}
        for reg in REGIONS:
            cols = [f"mse_{reg}_{f}" for f in FIELDS]
            row[reg.replace("_", " ")] = pm([df[cols].mean(axis=1).mean() for df in sims])
            for f in FIELDS:
                per_field.append(dict(model=r, region=reg, field=f,
                                      mean=np.mean([df[f"mse_{reg}_{f}"].mean() for df in sims]),
                                      sd=np.std([df[f"mse_{reg}_{f}"].mean() for df in sims],
                                                ddof=1) if len(sims) > 1 else np.nan))
        rows[LABEL[r] + mark(r, "unseen_shape")] = row
    reg = pd.DataFrame(rows).T
    reg.index.name = "model"
    md += [md_table(reg), ""]
    pd.DataFrame(per_field).to_csv(os.path.join(OUT_DIR, "regions_unseen_shape.csv"),
                                   index=False)

    # RQ2 tests (Section 3.4.3: a representation "fails in a region if its error there is
    # significantly higher"): per-simulation region error = mean over the four fields at the
    # main cut-off; Wilcoxon, Holm within each region (same rules as Section 3.4.5).
    reg_label = {f"reg_{r}": r.replace("_", " ").capitalize() + " MSE" for r in REGIONS}
    done = [r for r in MAIN if complete[("unseen_shape", r)]]
    if len(done) >= 2:
        frames = {}
        for r in done:
            frames[r] = []
            for df in data[("unseen_shape", r)][0]:
                df = df.copy()
                for reg_name in REGIONS:
                    df[f"reg_{reg_name}"] = df[[f"mse_{reg_name}_{f}" for f in FIELDS]].mean(axis=1)
                frames[r].append(df)
        avg = stats.seed_average(frames)
        cmp = compare(avg, list(reg_label))
        cmp.insert(0, "task", "unseen_shape")
        cmp.to_csv(os.path.join(OUT_DIR, "comparisons_regions.csv"), index=False)
        md += ["Pairwise comparisons by region (unseen_shape, 0.02 m; Holm within each region):",
               "", comparisons_md(cmp.assign(metric=cmp.metric.map(reg_label))), ""]

    # boundary-layer sensitivity (protocol Section 3, Amendment 1): descriptive only
    md += ["### Sensitivity: boundary-layer cut-off (supporting, descriptive only)", "",
           "Same table at every pre-registered cut-off (0.02 m is the main value). The cut-off "
           "moves nodes between the boundary layer and the wake / far field; the trailing-edge "
           "region (first in priority) does not change. Not part of the Holm-corrected tests "
           "(protocol Section 3).", ""]
    rows = []
    for delta in (0.01, 0.02, 0.04, 0.08):
        for r in MAIN:
            sims = data[("unseen_shape", r)][0]
            if not sims or f"reg{delta:g}_wake_ux" not in sims[0]:
                continue
            row = {"cut-off (m)": f"{delta:g}", "model": LABEL[r] + mark(r, "unseen_shape")}
            for reg_name in REGIONS:
                cols = [f"reg{delta:g}_{reg_name}_{f}" for f in FIELDS]
                row[reg_name.replace("_", " ")] = pm([df[cols].mean(axis=1).mean() for df in sims])
            rows.append(row)
    sens = pd.DataFrame(rows)
    md += [md_table(sens, index=False), ""]
    sens.to_csv(os.path.join(OUT_DIR, "regions_sensitivity_unseen_shape.csv"), index=False)

    # ------------------------------------------------------------- ablation
    md += ["## Ablation: fixed PointNet encoder, geometric inputs varied", ""]
    abl_cmp = []
    for task in ABLATION_TASKS:
        t = headline(task, list(ABL), ABL)
        md += [f"### {task}", "", md_table(t) if t is not None else "_none finished_", ""]
        if t is not None:
            t.to_csv(os.path.join(OUT_DIR, f"ablation_{task}.csv"))
        models = [r for r in ABL if complete[(task, r)]]
        if len(models) >= 2:
            avg = stats.seed_average({r: data[(task, r)][0] for r in models})
            cmp = compare(avg, PRIMARY)
            cmp.insert(0, "task", task)
            abl_cmp.append(cmp)
            md += [f"Pairwise comparisons, {task}:", "", comparisons_md(cmp), ""]
    if abl_cmp:
        pd.concat(abl_cmp).to_csv(os.path.join(OUT_DIR, "comparisons_ablation.csv"),
                                  index=False)

    # ------------------------------------------------------------- Amendment 5 (post hoc)
    md += ["## Supporting, post hoc (Amendment 5): drag split into pressure and friction", "",
           "_Exploratory; added after the non-graph test results were seen. Primary results "
           "above are unchanged._ Relative errors of total drag, its pressure part and its "
           "viscous (skin-friction) part; mean predicted vs true friction drag; total drag "
           "error with no-slip imposed on the surface (AirfRANS `metrics.py` convention).", ""]
    sup_cols = ["cd_rel_err", "cd_p_rel_err", "cd_p_rel_err_median", "cd_p_abs_err",
                "cd_v_rel_err", "cd_v_pred", "cd_v_true", "noslip_cd_rel_err", "cl_p_abs_err",
                "cl_v_abs_err"]
    sup_label = {"cd_rel_err": "CD rel.", "cd_p_rel_err": "CD pressure rel.",
                 "cd_p_rel_err_median": "CD pressure rel. (median)",
                 "cd_p_abs_err": "CD pressure abs.",
                 "cd_v_rel_err": "CD friction rel.", "cd_v_pred": "CD friction pred.",
                 "cd_v_true": "CD friction true", "noslip_cd_rel_err": "CD rel., no-slip",
                 "cl_p_abs_err": "CL pressure abs.", "cl_v_abs_err": "CL friction abs."}
    sup_cmp = []
    for task in ABLATION_TASKS:
        rows = []
        models = MAIN + [r for r in ABL if r not in MAIN]
        for r in models:
            sims, _ = data[(task, r)]
            if not sims or "cd_p_rel_err" not in sims[0]:
                continue
            row = {"model": LABEL.get(r, ABL.get(r, r)) + mark(r, task)}
            for c in sup_cols:
                if c.endswith("_median"):
                    row[sup_label[c]] = pm([df[c[:-7]].median() for df in sims])
                else:
                    row[sup_label[c]] = pm([df[c].mean() for df in sims])
            rows.append(row)
        if not rows:
            md += [f"### {task}", "", "_Not yet re-evaluated (scripts/reevaluate.py)._", ""]
            continue
        tab = pd.DataFrame(rows).set_index("model")
        cdp = data[(task, models[0])][0][0]["cd_p_true"]
        md += [f"### {task}", "", md_table(tab), "",
               f"True pressure drag on this test set: median {cdp.median():.4f}, smallest "
               f"|CD_p| {cdp.abs().min():.2e}; {int((cdp.abs() < 0.002).sum())} of {len(cdp)} "
               "simulations have |CD_p| < 0.002, where a relative error is inflated by the "
               "small denominator. Read the pressure part through its absolute and median "
               "errors.", ""]
        tab.to_csv(os.path.join(OUT_DIR, f"supporting_drag_split_{task}.csv"))
        done = [r for r in MAIN if complete[(task, r)] and "cd_p_rel_err" in data[(task, r)][0][0]]
        if len(done) >= 2:
            avg = stats.seed_average({r: data[(task, r)][0] for r in done})
            cmp = compare(avg, ["cd_p_abs_err", "cd_p_rel_err", "cd_v_rel_err"])
            cmp.insert(0, "task", task)
            sup_cmp.append(cmp)
            md += [f"Exploratory comparisons ({task}; own Holm family per metric):", "",
                   comparisons_md(cmp.assign(metric=cmp.metric.map(sup_label))), ""]
    if sup_cmp:
        pd.concat(sup_cmp).to_csv(os.path.join(OUT_DIR, "supporting_comparisons_drag.csv"),
                                  index=False)

    # ------------------------------------------------------------- RQ3 timing
    tpath = "reports/timing.csv"
    if os.path.exists(tpath):
        tm = pd.read_csv(tpath)
        names = {**LABEL, **{k: v for k, v in ABL.items() if k not in LABEL}}
        rows = []
        for r in tm.itertuples():
            rows.append({"model": names.get(r.rep, r.rep), "parameters": f"{r.n_params:,}",
                         "geometry (s)": f"{r.t_geometry:.3f}", "data prep. (s)": f"{r.t_data:.3f}",
                         "graph (s)": f"{r.t_graph:.3f}", "model (s)": f"{r.t_model_only:.3f}",
                         "forces (s)": f"{r.t_forces:.3f}",
                         "end-to-end (s)": f"{r.t_end_to_end:.3f}",
                         "speed-up vs OpenFOAM": f"{r.speedup_vs_openfoam:,.0f}×",
                         "train step (ms)": f"{r.train_step_ms:.1f}",
                         "training, projected (h)": f"{r.train_projected_hours:.2f}",
                         "peak GPU train / predict (GB)":
                             f"{r.train_peak_gpu_gb:.2f} / {r.predict_peak_gpu_gb:.2f}"})
        rt = pd.DataFrame(rows).set_index("model")
        md += ["## RQ3: cost (protocol Section 6 and Amendment 4)", "",
               f"Seed-0 unseen-shape model of each representation, first 20 unseen-shape test "
               f"simulations, batch size 1, 2 warm-up runs then median of 5 repeats, GPU otherwise "
               f"idle ({tm.gpu.iloc[0]}, {tm.cpu.iloc[0]}, torch {tm.torch.iloc[0]}). Times per "
               "simulation on the full mesh; end-to-end = sum of the parts; speed-up = 1,500 s "
               "(OpenFOAM, 25 min on 16 cores) ÷ end-to-end. Training: compiled step time in fast "
               "mode, projected to 720 simulations × 398 epochs. Training hours logged in each "
               "run are not comparable between models (shared GPU, power cuts; Amendment 4) and "
               "are not reported here.", "", md_table(rt), ""]
        rt.to_csv(os.path.join(OUT_DIR, "rq3_timing.csv"))

    with open(OUT_MD, "w") as f:
        f.write("\n".join(md) + "\n")
    print(f"wrote {OUT_MD} and {OUT_DIR}/")
    if pending:
        print("pending:", "; ".join(pending))


if __name__ == "__main__":
    main()
