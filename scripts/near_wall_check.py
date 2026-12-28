"""Near-wall diagnostic for the drag results (Amendment 5, exploratory).

Friction drag comes from the velocity gradient at the wall, so it depends on how well a model
predicts velocity at the wall and in the first few layers of nodes off it. For 4 unseen-shape
test airfoils and the seed-0 model of each non-graph representation this writes:
  reports/near_wall_check.md   tables: velocity at the wall, velocity per wall-distance band,
                               integrated wall shear (predicted / true)
  reports/near_wall_check.png  velocity magnitude against wall distance (binned medians)

Usage: nice -n 10 .venv/bin/python scripts/near_wall_check.py
"""
import glob
import json
import os
import sys

import numpy as np

CODE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(CODE_DIR)
sys.path.insert(0, CODE_DIR)

import torch  # noqa: E402

from src.data import cache  # noqa: E402
from src.data import columns as C  # noqa: E402
from src.data.dataset import load_split  # noqa: E402
from src.data.normalization import Normalizer  # noqa: E402
from src.data.representations import get  # noqa: E402
from src.eval import forces  # noqa: E402
from src.eval.predict import predict_full_mesh  # noqa: E402
from src.models.surrogates import build  # noqa: E402

TASK = "unseen_shape"
MODELS = [("baseline", "No geometry"), ("sdf", "Distance field"), ("point_cloud", "Point cloud"),
          ("abl_none", "a: coords + inlet"), ("abl_dist", "c: + distance"),
          ("abl_both", "d: + normals + distance")]
PLOTTED = ["baseline", "sdf", "point_cloud"]          # small multiples: at most 3 series
COLORS = {"baseline": "#257de0", "sdf": "#f47230", "point_cloud": "#00b894"}
TRUE_COLOR = "#191919"
BANDS = [(0, 0), (0, 1e-5), (1e-5, 1e-4), (1e-4, 1e-3), (1e-3, 1e-2)]   # metres from the wall
EDGES = np.logspace(-7, -1, 31)


def pick_airfoils(names):
    """4 test airfoils spread over angle of attack (10th, 40th, 70th, 95th percentile)."""
    meta = {}
    for n in names:
        parts = n.split("_")          # airFoil2D_SST_<U>_<aoa>_<naca...>
        meta[n] = float(parts[3])
    order = sorted(names, key=lambda n: meta[n])
    return [order[int(q * (len(order) - 1))] for q in (0.10, 0.40, 0.70, 0.95)], meta


def load_model(rep_name):
    run = sorted(glob.glob(f"runs/main/{TASK}/{rep_name}/*_s0"))[0]
    with open(os.path.join(run, "config.json")) as f:
        cfg = json.load(f)
    rep = get(cfg["rep"])
    model = build(rep, cfg["depth"], cfg["target_params"], seed=cfg["seed"]).to("cuda")
    model.load_state_dict(torch.load(os.path.join(run, "best.pt"), map_location="cuda"))
    return model.eval(), rep


def wall_shear_total(sim, fields=None):
    """Integrated |wall shear| magnitude over the surface nodes (reference if fields is None)."""
    if fields is None:
        w = sim.wallshearstress(reference=True)
    else:
        w = forces.set_fields(sim, fields).wallshearstress(reference=False)
    return float(np.linalg.norm(w[sim.surface], axis=1).sum())


def main():
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    normz = Normalizer.from_file("splits/normalization.json", TASK)
    names, aoa = pick_airfoils(load_split(TASK)["test"])
    data = {}
    for n in names:
        arr = np.asarray(cache.load(n))
        uin = np.linalg.norm(arr[0, C.INLET])
        dist = arr[:, C.DIST].astype(np.float64)
        surf = arr[:, C.SURF] > 0.5
        dist[surf] = 0.0
        data[n] = dict(uin=uin, dist=dist, surf=surf,
                       true=np.linalg.norm(arr[:, [C.UX, C.UY]], axis=1) / uin, pred={}, tau={})
        sim = forces.load_sim(n)
        data[n]["tau_true"] = wall_shear_total(sim)
    for rep_name, _ in MODELS:
        model, rep = load_model(rep_name)
        with torch.no_grad():
            for n in names:
                pred, _ = predict_full_mesh(model, n, rep, normz, "cuda")
                data[n]["pred"][rep_name] = np.linalg.norm(pred[:, 0:2], axis=1) / data[n]["uin"]
                data[n]["tau"][rep_name] = wall_shear_total(forces.load_sim(n), pred)
        del model
        torch.cuda.empty_cache()
        print("done", rep_name, flush=True)

    lines = ["# Near-wall check (Amendment 5, exploratory)", "",
             f"Seed-0 models, {TASK} test set, 4 airfoils spread over angle of attack. "
             "Velocity magnitude as a fraction of the inlet speed; median over the nodes in each "
             "band of distance from the wall (`|U|/U∞`, true value is 0 at the wall). Wall shear: "
             "integrated |τ_w| over the surface nodes, predicted ÷ true, computed with the "
             "AirfRANS library routine that gives the primary drag metric.", ""]
    for n in names:
        d = data[n]
        lines += [f"## {n} (angle of attack {aoa[n]:.2f}°)", ""]
        head = ["model"] + [("wall (d = 0)" if hi == 0 else f"{lo:.0e}–{hi:.0e} m")
                            for lo, hi in BANDS] + ["wall shear pred ÷ true"]
        lines += ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]

        def band_vals(u):
            out = []
            for lo, hi in BANDS:
                m = d["surf"] if hi == 0 else (~d["surf"]) & (d["dist"] > lo) & (d["dist"] <= hi)
                out.append(f"{np.median(u[m]):.3f} (n={m.sum()})" if m.any() else "–")
            return out
        lines.append("| true | " + " | ".join(band_vals(d["true"])) + " | 1 |")
        for rep_name, label in MODELS:
            lines.append(f"| {label} | " + " | ".join(band_vals(d["pred"][rep_name]))
                         + f" | {d['tau'][rep_name] / d['tau_true']:.3g} |")
        lines.append("")
    with open("reports/near_wall_check.md", "w") as f:
        f.write("\n".join(lines) + "\n")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": "#666666", "axes.labelcolor": "#191919",
                         "xtick.color": "#666666", "ytick.color": "#666666"})
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.6), sharey=True)
    mids = np.sqrt(EDGES[:-1] * EDGES[1:])
    for ax, n in zip(axes, names):
        d = data[n]
        idx = np.digitize(d["dist"], EDGES) - 1
        off = ~d["surf"]

        def curve(u):
            return np.array([np.median(u[off & (idx == i)]) if (off & (idx == i)).any() else np.nan
                             for i in range(len(mids))])
        ax.plot(mids, curve(d["true"]), color=TRUE_COLOR, lw=2, label="CFD (true)")
        for rep_name in PLOTTED:
            label = dict(MODELS)[rep_name]
            ax.plot(mids, curve(d["pred"][rep_name]), color=COLORS[rep_name], lw=2, label=label)
            ax.plot([EDGES[0]], [np.median(d["pred"][rep_name][d["surf"]])], marker="o", ms=8,
                    color=COLORS[rep_name], mec="white", mew=2, clip_on=False)
        ax.plot([EDGES[0]], [0], marker="o", ms=8, color=TRUE_COLOR, mec="white", mew=2,
                clip_on=False)
        ax.set_xscale("log")
        ax.set_xlim(EDGES[0], EDGES[-1])
        ax.set_title(f"AoA {aoa[n]:.1f}°", color="#191919")
        ax.set_xlabel("distance from wall (m)")
        ax.grid(True, color="#e6e6e6", lw=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axes[0].set_ylabel("|U| / U∞  (median per band)")
    axes[0].legend(frameon=False, loc="upper left")
    fig.suptitle("Velocity near the wall, unseen-shape test airfoils, seed-0 models "
                 "(dots at left edge: value on the wall itself)", color="#191919", fontsize=10)
    fig.tight_layout()
    fig.savefig("reports/near_wall_check.png", dpi=160)
    print("wrote reports/near_wall_check.md and reports/near_wall_check.png")


if __name__ == "__main__":
    main()
