"""Figures for the results chapter (reports/figures/*.png, captions in reports/figures/README.md).

  fields_<case>_<field>.png  CFD, prediction and |error| of u_x and Cp around a typical and a
                             hard unseen-shape airfoil, every model (seed 0)
  surface_<case>.png         -Cp and Cf along the airfoil, prediction vs CFD (seed 0)
  bl_profiles_<case>.png     suction-side velocity profiles at x = 0.1, 0.3, 0.6, 0.9 (seed 0)
  forces_scatter.png         predicted vs true CL and CD, unseen-shape test set (seed mean)
  regions.png                RQ2 region errors (seed mean ± sd)
  regions_sensitivity.png    boundary-layer region error against the cut-off
  per_seed.png               field error of every seed on every split (mean and median)
  pareto.png                 unseen-shape field error against end-to-end prediction time

"Typical" and "hard" airfoils: test simulations ranked by the field error averaged over the
four models and three seeds; typical = median rank, hard = 90th percentile (not the single
worst, which would be an outlier).

Usage: nice -n 10 .venv/bin/python scripts/make_figures.py
"""
import glob
import json
import os
import sys

import numpy as np
import pandas as pd

CODE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(CODE_DIR)
sys.path.insert(0, CODE_DIR)

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.tri as mtri  # noqa: E402

from src.eval.metrics import FIELDS  # noqa: E402
from src.runplan import TASKS  # noqa: E402

OUT = "reports/figures"
RUNS = "runs/main"
MAIN = ["baseline", "sdf", "point_cloud", "mesh_graph"]
LABEL = {"baseline": "No geometry", "sdf": "Distance field", "point_cloud": "Point cloud",
         "mesh_graph": "Radius graph", "abl_none": "a: coords only", "abl_dist": "c: + distance",
         "abl_both": "d: + normals + distance"}
COLOR = {"baseline": "#257de0", "sdf": "#f47230", "point_cloud": "#00b894",
         "mesh_graph": "#f2a600"}
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
REGIONS = ["trailing_edge", "boundary_layer", "wake", "far_field"]
SPLIT_LABEL = {"unseen_shape": "Unseen shapes", "full": "Full data", "aoa": "Angle-of-attack extrap.",
               "reynolds": "Reynolds extrap.", "scarce": "Scarce data"}
captions = {}

plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.titlecolor": INK,
                     "axes.titlesize": 9, "legend.frameon": False, "savefig.dpi": 200,
                     "savefig.bbox": "tight"})


def tidy(ax, grid="y"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if grid:
        ax.grid(True, axis=grid, color=GRID, lw=0.6)
        ax.set_axisbelow(True)


def per_sim(task, rep):
    return [pd.read_csv(p, index_col="name").sort_index()
            for p in sorted(glob.glob(f"{RUNS}/{task}/{rep}/*/test_per_sim.csv"))]


def seed_mean(task, rep):
    dfs = per_sim(task, rep)
    num = [d.select_dtypes("number") for d in dfs]
    return sum(num) / len(num)


def save(fig, name, caption):
    fig.savefig(os.path.join(OUT, name))
    plt.close(fig)
    captions[name] = caption
    print("wrote", name, flush=True)


# ------------------------------------------------------------------ cases and predictions
def pick_cases():
    err = pd.concat([seed_mean("unseen_shape", r)["mse_vol_all"] for r in MAIN], axis=1).mean(1)
    order = err.sort_values()
    return {"typical": order.index[len(order) // 2], "hard": order.index[int(0.9 * (len(order) - 1))]}


def predictions(names):
    import torch
    from src.data.normalization import Normalizer
    from src.data.representations import get
    from src.eval.predict import predict_full_mesh
    from src.models.surrogates import build
    torch.backends.cuda.matmul.allow_tf32 = True
    normz = Normalizer.from_file("splits/normalization.json", "unseen_shape")
    out = {n: {} for n in names}
    for r in MAIN:
        run = sorted(glob.glob(f"{RUNS}/unseen_shape/{r}/*_s0"))[0]
        cfg = json.load(open(os.path.join(run, "config.json")))
        rep = get(cfg["rep"])
        model = build(rep, cfg["depth"], cfg["target_params"], seed=0).to("cuda")
        model.load_state_dict(torch.load(os.path.join(run, "best.pt"), map_location="cuda"))
        model.eval()
        with torch.no_grad():
            for n in names:
                out[n][r] = predict_full_mesh(model, n, rep, normz, "cuda")[0]
        del model
        torch.cuda.empty_cache()
    return out


def case_title(name):
    p = name.split("_")
    return f"U∞ = {float(p[2]):.1f} m/s, AoA = {float(p[3]):.1f}°, NACA {' '.join(p[4:])}"


# ------------------------------------------------------------------ figures
def fig_fields(case, name, preds):
    from src.data import cache
    from src.data import columns as C
    from src.eval import forces
    arr = np.asarray(cache.load(name))
    sim = forces.load_sim(name)
    uin = float(np.linalg.norm(arr[0, C.INLET]))
    q = 0.5 * uin ** 2
    x, y = arr[:, C.X], arr[:, C.Y]
    faces = sim.internal.triangulate().cells_dict[5]
    box = (x > -0.3) & (x < 1.8) & (y > -0.55) & (y < 0.55)
    faces = faces[box[faces].all(1)]
    tri = mtri.Triangulation(x, y, faces)
    for field, idx, scale, cmap, lab in (("ux", C.UX, uin, "Blues", "u_x / U∞"),
                                         ("cp", C.P, q, "RdBu_r", "Cp")):
        true = arr[:, idx] / scale
        j = C.TARGETS.index(idx)
        pred = {r: preds[r][:, j] / scale for r in MAIN}
        if field == "cp":
            lim = np.nanpercentile(np.abs(true[box]), 99.5)
            lo, hi = -lim, lim
        else:
            lo, hi = np.nanpercentile(true[box], [0.5, 99.5])
        elim = np.nanpercentile(np.concatenate([np.abs(pred[r] - true)[box] for r in MAIN]), 99)
        fig, axes = plt.subplots(2, 5, figsize=(15, 4.6), sharex=True, sharey=True)
        lv = np.linspace(lo, hi, 41)
        cs = axes[0, 0].tricontourf(tri, np.clip(true, lo, hi), lv, cmap=cmap)
        axes[0, 0].set_title("CFD (true)")
        for k, r in enumerate(MAIN, 1):
            axes[0, k].tricontourf(tri, np.clip(pred[r], lo, hi), lv, cmap=cmap)
            axes[0, k].set_title(f"{LABEL[r]}: prediction")
            ce = axes[1, k].tricontourf(tri, np.clip(np.abs(pred[r] - true), 0, elim),
                                        np.linspace(0, elim, 41), cmap="Oranges")
            axes[1, k].set_title(f"{LABEL[r]}: |error|")
        axes[1, 0].axis("off")
        for ax in axes.flat:
            ax.set_aspect("equal")
            ax.set_xlim(-0.3, 1.8)
            ax.set_ylim(-0.55, 0.55)
            ax.tick_params(labelsize=7)
        fig.colorbar(cs, ax=axes[0, :].tolist(), shrink=0.9, pad=0.01, label=lab)
        fig.colorbar(ce, ax=axes[1, :].tolist(), shrink=0.9, pad=0.01, label=f"|error| in {lab}")
        fig.suptitle(f"{case.capitalize()} unseen-shape airfoil ({case_title(name)}): {lab}",
                     color=INK, fontsize=10)
        save(fig, f"fields_{case}_{field}.png",
             f"{lab} around the {case} unseen-shape test airfoil ({case_title(name)}): CFD, the "
             "seed-0 prediction of each model (top) and the absolute error (bottom, shared "
             "scale). Colour range clipped at the 0.5th–99.5th percentile of the CFD field.")


def fig_surface(case, name, preds):
    from src.eval import forces, profiles
    ref = profiles.surface_profile(forces.load_sim(name))
    fig, axes = plt.subplots(2, 4, figsize=(14, 5.6), sharex=True, sharey="row")
    for k, r in enumerate(MAIN):
        pr = profiles.surface_profile(forces.load_sim(name), preds[r])
        for row, col, lab in ((0, "cp", "−Cp"), (1, "cf", "Cf")):
            ax = axes[row, k]
            for side, ls in (("upper", "-"), ("lower", "--")):
                a = ref[ref.side == side].sort_values("x")
                b = pr[pr.side == side].sort_values("x")
                sgn = -1 if col == "cp" else 1
                ax.plot(a.x, sgn * a[col], color=INK, lw=2, ls=ls,
                        label=f"CFD, {side}" if k == 0 else None)
                ax.plot(b.x, sgn * b[col], color=COLOR[r], lw=2, ls=ls,
                        label=f"{LABEL[r]}, {side}")
            if col == "cf":
                ax.set_yscale("symlog", linthresh=1e-3)
            else:   # axis from the CFD range; a prediction outside it is flagged, not plotted
                lo, hi = (-ref.cp).min(), (-ref.cp).max()
                pad = 0.25 * (hi - lo)
                ax.set_ylim(lo - pad, hi + pad)
                plo, phi = (-pr.cp).min(), (-pr.cp).max()
                if plo < lo - pad or phi > hi + pad:
                    ax.text(0.98, 0.04, f"off scale: prediction spans −Cp {plo:.1f} to {phi:.1f}",
                            transform=ax.transAxes, ha="right", fontsize=7, color=INK)
            ax.set_ylabel(lab if k == 0 else "")
            tidy(ax, "both")
        axes[0, k].set_title(LABEL[r])
        axes[1, k].set_xlabel("x / c")
        axes[0, k].legend(fontsize=7, loc="upper right")
    fig.suptitle(f"Surface pressure and skin friction, {case} unseen-shape airfoil "
                 f"({case_title(name)})", color=INK, fontsize=10)
    fig.tight_layout()
    save(fig, f"surface_{case}.png",
         f"Pressure coefficient (−Cp, top) and skin-friction coefficient (Cf, bottom, symmetric "
         f"log scale) along the {case} unseen-shape airfoil ({case_title(name)}); CFD in black, "
         "seed-0 prediction in colour; solid = upper (suction) side, dashed = lower side. The "
         "pressure axis follows the CFD range; a prediction beyond it is noted in the panel. "
         "Noisy Cf comes from the velocity gradient at the wall of the predicted field (see "
         "reports/near_wall_check.md).")


def fig_bl(case, name, preds):
    from src.eval import forces, profiles
    ref = profiles.boundary_layers(forces.load_sim(name))
    st = profiles.STATIONS
    fig, axes = plt.subplots(1, len(st), figsize=(14, 3.8), sharey=True)
    for r in MAIN:
        pr = profiles.boundary_layers(forces.load_sim(name), preds[r])
        for ax, s in zip(axes, st):
            b = pr[(pr.station == s) & (pr.side == "upper")]
            ax.plot(b.u_t, b.wall_dist, color=COLOR[r], lw=2, label=LABEL[r])
    for ax, s in zip(axes, st):
        a = ref[(ref.station == s) & (ref.side == "upper")]
        ax.plot(a.u_t, a.wall_dist, color=INK, lw=2, label="CFD")
        ax.set_ylim(0, 0.05)
        ax.set_title(f"x / c = {s}")
        ax.set_xlabel("u_t / U∞")
        tidy(ax, "both")
    axes[0].set_ylabel("distance from wall (m)")
    axes[0].legend(fontsize=7, loc="upper left")
    fig.suptitle(f"Suction-side boundary-layer profiles, {case} unseen-shape airfoil "
                 f"({case_title(name)})", color=INK, fontsize=10)
    fig.tight_layout()
    save(fig, f"bl_profiles_{case}.png",
         f"Tangential velocity (airfrans `boundary_layer`, already divided by U∞) against "
         f"vertical distance from the wall (sampled every 0.1 mm) on the suction side at four "
         f"chordwise stations, {case} unseen-shape airfoil ({case_title(name)}); CFD in black, "
         "seed-0 predictions in colour.")


def fig_forces():
    fig, axes = plt.subplots(2, 4, figsize=(14, 6.6))
    from scipy.stats import spearmanr
    for k, r in enumerate(MAIN):
        d = seed_mean("unseen_shape", r)
        for row, c, log in ((0, "cl", False), (1, "cd", True)):
            ax = axes[row, k]
            ax.scatter(d[f"{c}_true"], d[f"{c}_pred"], s=14, color=COLOR[r], alpha=0.8,
                       edgecolor="white", lw=0.4)
            lo = min(d[f"{c}_true"].min(), d[f"{c}_pred"].min())
            hi = max(d[f"{c}_true"].max(), d[f"{c}_pred"].max())
            if log:
                lo = max(lo, 1e-4)
                ax.set_xscale("log")
                ax.set_yscale("log")
            ax.plot([lo, hi], [lo, hi], color=INK2, lw=1, ls="--")
            rho = spearmanr(d[f"{c}_true"], d[f"{c}_pred"]).correlation
            ax.set_title(f"{LABEL[r]}: {c.upper()}, Spearman ρ = {rho:.2f}")
            ax.set_xlabel(f"true {c.upper()}")
            ax.set_ylabel(f"predicted {c.upper()}" if k == 0 else "")
            tidy(ax, "both")
    fig.tight_layout()
    save(fig, "forces_scatter.png",
         "Predicted against true lift (top) and drag (bottom, log–log) coefficients on the 200 "
         "unseen-shape test airfoils; predictions averaged over the three seeds; dashed line = "
         "perfect prediction. Spearman ρ of the seed-averaged predictions (the results table "
         "reports the mean of the per-seed ρ).")


def region_values(delta=None):
    rows = []
    for r in MAIN:
        for df in per_sim("unseen_shape", r):
            for reg in REGIONS:
                cols = [f"mse_{reg}_{f}" if delta is None else f"reg{delta:g}_{reg}_{f}"
                        for f in FIELDS]
                rows.append(dict(model=r, region=reg, value=df[cols].mean(1).mean()))
    return pd.DataFrame(rows).groupby(["model", "region"]).value.agg(["mean", "std"])


def fig_regions():
    v = region_values()
    fig, ax = plt.subplots(figsize=(8, 3.8))
    w = 0.2
    for k, r in enumerate(MAIN):
        m = [v.loc[(r, g), "mean"] for g in REGIONS]
        s = [v.loc[(r, g), "std"] for g in REGIONS]
        ax.bar(np.arange(4) + (k - 1.5) * w, m, w * 0.9, yerr=s, color=COLOR[r], label=LABEL[r],
               error_kw=dict(ecolor=INK2, lw=1, capsize=2), edgecolor="white", lw=1)
    ax.set_xticks(range(4), [g.replace("_", " ") for g in REGIONS])
    ax.set_ylabel("normalised MSE (mean of 4 fields)")
    ax.legend(ncol=4, loc="upper left", bbox_to_anchor=(0, 1.12))
    tidy(ax)
    save(fig, "regions.png",
         "Field error by flow region on the unseen-shape test set (boundary layer = within "
         "0.02 m of the wall); bars = mean over three seeds, whiskers = ± one standard deviation "
         "across seeds. Paired tests: reports/results.md, RQ2.")


def fig_sensitivity():
    ds = (0.01, 0.02, 0.04, 0.08)
    vals = {d: region_values(d) for d in ds}
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
    for ax, reg in zip(axes, ("boundary_layer", "wake")):
        ends = {}
        for r in MAIN:
            m = [vals[d].loc[(r, reg), "mean"] for d in ds]
            ax.plot(ds, m, color=COLOR[r], lw=2, marker="o", ms=6, mec="white", mew=1.5)
            ends[r] = m[-1]
        # end labels, pushed apart so that none overlap (minimum gap: 6% of the axis span)
        span = max(ends.values()) - min(ends.values())
        gap, placed = 0.06 * max(span, 1e-9), []
        for r in sorted(ends, key=ends.get):
            yl = ends[r] if not placed or ends[r] - placed[-1] >= gap else placed[-1] + gap
            placed.append(yl)
            ax.annotate(LABEL[r], (ds[-1], ends[r]), xytext=(ds[-1] * 1.08, yl),
                        textcoords="data", va="center", fontsize=8, color=INK)
        ax.set_xscale("log")
        ax.set_xticks(ds, [f"{d:g}" for d in ds])
        ax.axvline(0.02, color=INK2, lw=0.8, ls=":")
        ax.set_xlabel("boundary-layer cut-off (m); dotted = main value")
        ax.set_title(f"{reg.replace('_', ' ').capitalize()} region")
        ax.set_xlim(0.008, 0.2)
        tidy(ax)
    axes[0].set_ylabel("normalised MSE (mean of 4 fields)")
    fig.tight_layout()
    save(fig, "regions_sensitivity.png",
         "Sensitivity of the region errors to the boundary-layer cut-off (unseen-shape test "
         "set, seed mean). The ranking in each region is the same at every cut-off. Supporting, "
         "descriptive only.")


def fig_per_seed():
    fig, axes = plt.subplots(1, len(TASKS), figsize=(15, 3.6), sharey=True)
    for ax, t in zip(axes, TASKS):
        for k, r in enumerate(MAIN):
            dfs = per_sim(t, r)
            mean = [d.mse_vol_all.mean() for d in dfs]
            med = [d.mse_vol_all.median() for d in dfs]
            off = np.linspace(-0.15, 0.15, len(dfs))
            ax.scatter(k + off, mean, s=40, color=COLOR[r], edgecolor="white", lw=1.5, zorder=3,
                       label="mean, one dot per seed" if k == 0 else None)
            ax.scatter(k + off, med, s=28, facecolor="white", edgecolor=COLOR[r], lw=1.5,
                       marker="D", zorder=3, label="median, per seed" if k == 0 else None)
        ax.set_xticks(range(4), [LABEL[r].replace(" ", "\n") for r in MAIN], fontsize=7)
        ax.set_yscale("log")
        ax.set_title(SPLIT_LABEL[t])
        tidy(ax)
    axes[0].set_ylabel("field MSE (vol.), per seed")
    axes[0].legend(fontsize=7, loc="lower left")
    fig.tight_layout()
    save(fig, "per_seed.png",
         "Field error of each training seed on every split (log scale): filled dots = mean over "
         "test simulations, open diamonds = median. A seed whose mean departs from the others "
         "while its median does not is driven by a few test simulations (e.g. point cloud, "
         "unseen shapes, seed 0); a shifted median means broader degradation (radius graph, "
         "Reynolds split, seed 1).")


def fig_pareto():
    tm = pd.read_csv("reports/timing.csv").set_index("rep")
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    pts = []
    for r in tm.index:
        e = np.mean([d.mse_vol_all.mean() for d in per_sim("unseen_shape", r)])
        t = tm.loc[r, "t_end_to_end"]
        pts.append((t, e, r))
        main = r in COLOR
        ax.scatter(t, e, s=70 if main else 45, color=COLOR.get(r, "#9c9c9c"), edgecolor="white",
                   lw=1.5, zorder=3, marker="o" if main else "s")
        dy = {"abl_dist": 6, "abl_both": -9}.get(r, 3)
        ax.annotate(LABEL[r], (t, e), xytext=(7, dy), textcoords="offset points", fontsize=8,
                    color=INK if main else INK2, va="center")
    front, best = [], np.inf
    for t, e, r in sorted(pts):
        if e < best:
            front.append((t, e))
            best = e
    fx, fy = zip(*front)
    ax.step(list(fx) + [max(p[0] for p in pts) * 1.05], list(fy) + [fy[-1]], where="post",
            color=INK2, lw=1, ls="--", zorder=2)
    ax.set_xlabel("end-to-end prediction time per simulation (s)")
    ax.set_ylabel("unseen-shape field MSE (vol.)")
    ax.set_yscale("log")
    tidy(ax, "both")
    save(fig, "pareto.png",
         "Accuracy against cost: unseen-shape field error (seed mean) against end-to-end "
         "prediction time (geometry features + data preparation + graph + model + forces; RTX "
         "4060 Laptop, batch 1). Circles = the four representations, grey squares = ablation "
         "variants; dashed = Pareto front (no other model is both faster and more accurate).")


def main():
    os.makedirs(OUT, exist_ok=True)
    cases = pick_cases()
    print("cases:", cases, flush=True)
    preds = predictions(list(cases.values()))
    for case, name in cases.items():
        fig_fields(case, name, preds[name])
        fig_surface(case, name, preds[name])
        fig_bl(case, name, preds[name])
    fig_forces()
    fig_regions()
    fig_sensitivity()
    fig_per_seed()
    fig_pareto()
    lines = ["# Figures", "", "Made by `scripts/make_figures.py` from the saved models and "
             "results. Typical / hard airfoils: " + ", ".join(f"{k} = `{v}`" for k, v in
                                                            cases.items()) + ".", ""]
    lines += [f"- **{k}**: {v}" for k, v in captions.items()]
    with open(os.path.join(OUT, "README.md"), "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
