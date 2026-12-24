"""Build the unseen-shape split (thesis Section 3.1) and validation lists for the standard tasks.

Unseen-shape split, as specified:
  1. max thickness and max camber of each airfoil (from its NACA parameters, data/meta.csv)
  2. standardise both to zero mean / unit variance over all 1,000 simulations
  3. Euclidean distance of each airfoil from the median airfoil in that 2-D space
  4. the 200 farthest airfoils -> test
  5. of the remaining 800: 80 random -> validation, 720 -> train  (fixed seed)
Standard tasks (full, scarce, reynolds, aoa): 10% of each training list -> validation, same seed.

Writes:
  splits/splits.json          {task: {train: [...], val: [...], test: [...]}} + provenance
  splits/split_report.md      composition and flow-condition balance checks
  reports/unseen_shape_split.png

Usage: .venv/bin/python scripts/make_split.py [--seed 0] [--n-test 200] [--n-val 80]
"""
import argparse
import hashlib
import json
import os

import numpy as np
import pandas as pd
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ks_table(meta, groups, cols=("reynolds", "aoa_deg")):
    """Two-sample KS test of each flow variable between every pair of subsets."""
    rows = []
    names = list(groups)
    for col in cols:
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a = meta.loc[meta.name.isin(groups[names[i]]), col]
                b = meta.loc[meta.name.isin(groups[names[j]]), col]
                ks = stats.ks_2samp(a, b)
                rows.append(dict(variable=col, pair=f"{names[i]} vs {names[j]}",
                                 KS=ks.statistic, p_value=ks.pvalue))
    df = pd.DataFrame(rows)
    # Holm step-down adjustment across all comparisons in the table
    order = np.argsort(df.p_value.to_numpy())
    m, running, adj = len(df), 0.0, np.empty(len(df))
    for rank, k in enumerate(order):
        running = max(running, min(1.0, (m - rank) * df.p_value.iloc[k]))
        adj[k] = running
    df["p_holm"] = adj
    return df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--n-test", type=int, default=200)
    ap.add_argument("--n-val", type=int, default=80)
    ap.add_argument("--val-frac", type=float, default=0.10)
    args = ap.parse_args()
    os.chdir(ROOT)
    os.makedirs("splits", exist_ok=True)

    meta = pd.read_csv("data/meta.csv").sort_values("name").reset_index(drop=True)
    with open("data/Dataset/manifest.json") as f:
        manifest = json.load(f)
    assert len(meta) == 1000 and meta.naca.is_unique, "expected 1,000 distinct airfoils"

    # --- unseen-shape split --------------------------------------------------
    # Decision 2026-12-24 (option B): test airfoils are the most extreme *within each NACA
    # family*, with test places allocated in proportion to family size, so the test set has
    # the same 4-/5-digit mix as the data and measures unseen shape rather than family.
    # Standardisation and the median airfoil are computed within each family.
    test, cutoff, centres = [], {}, {}
    fam_sizes = meta.family.value_counts().sort_index()
    quota = (fam_sizes / fam_sizes.sum() * args.n_test).round().astype(int)
    assert quota.sum() == args.n_test, quota
    meta["shape_dist"] = np.nan
    for fam, q in quota.items():
        m = meta.family == fam
        z = meta.loc[m, ["thickness", "camber"]].to_numpy()
        z = (z - z.mean(0)) / z.std(0)
        centre = np.median(z, axis=0)
        meta.loc[m, "shape_dist"] = np.linalg.norm(z - centre, axis=1)
        order = meta[m].sort_values(["shape_dist", "name"], ascending=[False, True])
        test += order.name.iloc[:q].tolist()
        cutoff[fam] = float(order.shape_dist.iloc[q - 1])
        centres[fam] = dict(thickness=float(meta.loc[m, "thickness"].median()),
                            camber=float(meta.loc[m, "camber"].median()), n_test=int(q))
    rest = sorted(set(meta.name) - set(test))
    rng = np.random.default_rng(args.seed)
    val = sorted(rng.choice(rest, size=args.n_val, replace=False).tolist())
    train = sorted(set(rest) - set(val))

    splits = {"unseen_shape": {"train": train, "val": val, "test": sorted(test)}}

    # --- standard tasks: carve validation from each training list ------------
    for task in ("full", "scarce", "reynolds", "aoa"):
        tr = sorted(manifest[f"{task}_train"])
        te = sorted(manifest["full_test" if task == "scarce" else f"{task}_test"])
        n_val = int(round(args.val_frac * len(tr)))
        v = sorted(np.random.default_rng(args.seed).choice(tr, size=n_val, replace=False).tolist())
        splits[task] = {"train": sorted(set(tr) - set(v)), "val": v, "test": te}

    # --- integrity checks ----------------------------------------------------
    for task, s in splits.items():
        a, b, c = map(set, (s["train"], s["val"], s["test"]))
        assert not (a & b or a & c or b & c), f"overlap in {task}"
        assert a | b | c <= set(meta.name), f"unknown names in {task}"
    u = splits["unseen_shape"]
    assert len(u["train"]) + len(u["val"]) + len(u["test"]) == 1000

    payload = dict(
        provenance=dict(
            seed=args.seed, n_test=args.n_test, n_val=args.n_val, val_frac=args.val_frac,
            standardisation="z-score of (thickness, camber) within each NACA family",
            centre="component-wise median of standardised values within each family",
            stratified_by_family=True,
            family_centres_raw=centres,
            test_cutoff_distance=cutoff,
            definition="thesis Section 3.1, unseen-shape split, family-stratified (option B)",
        ),
        splits=splits,
    )
    blob = json.dumps(payload, indent=1, sort_keys=True)
    with open("splits/splits.json", "w") as f:
        f.write(blob)
    sha = hashlib.sha256(blob.encode()).hexdigest()

    # --- report --------------------------------------------------------------
    sub = {"train": u["train"], "val": u["val"], "test": u["test"]}
    meta["subset"] = "train"
    for k, names in sub.items():
        meta.loc[meta.name.isin(names), "subset"] = k
    out = ["# Split report\n", f"`splits/splits.json` sha256: `{sha}`\n",
           "## Sizes\n", "| task | train | val | test |", "|---|---|---|---|"]
    for task, s in splits.items():
        out.append(f"| {task} | {len(s['train'])} | {len(s['val'])} | {len(s['test'])} |")
    out += ["", f"## Unseen-shape split\n",
            "Stratified by NACA family (test places in proportion to family size; "
            "standardisation and median airfoil computed within each family).\n",
            "| family | test places | median thickness | median camber | distance cut-off |",
            "|---|---|---|---|---|",
            *[f"| {f} | {c['n_test']} | {c['thickness']*100:.2f}% | {c['camber']*100:.2f}% | "
              f"{cutoff[f]:.3f} |" for f, c in centres.items()], "",
            "### Composition by subset\n"]
    comp = meta.groupby("subset").agg(
        n=("name", "size"),
        pct_4digit=("family", lambda f: 100 * (f == "4-digit").mean()),
        thick_min=("thickness", "min"), thick_max=("thickness", "max"),
        camber_min=("camber", "min"), camber_max=("camber", "max"),
        pct_symmetric=("camber", lambda c: 100 * (c < 1e-9).mean()),
    ).loc[["train", "val", "test"]]
    out.append(comp.to_markdown(floatfmt=".3g"))
    t = meta[meta.subset == "test"]
    hi_camber = t.camber > meta.loc[meta.subset != "test", "camber"].max()
    out += ["",
            f"Test airfoils with camber above anything in train/val: {int(hi_camber.sum())}  ",
            f"Test airfoils by family: {t.family.value_counts().to_dict()}  ",
            f"Airfoils with camber > 5% (all 4-digit): {int((meta.camber > 0.05).sum())}, "
            f"of which in test: {int((t.camber > 0.05).sum())}\n",
            "### Flow-condition balance (two-sample Kolmogorov–Smirnov)\n",
            "A small p-value would mean the subsets differ in Reynolds number or angle of "
            "attack, so an accuracy drop could not be blamed on shape alone.\n",
            ks_table(meta, sub).to_markdown(index=False, floatfmt=".3g"), "",
            "The generalization gap divides unseen-shape test error by full-data test error, "
            "so those two test sets must also match in flow conditions:\n",
            ks_table(meta, {"unseen_test": u["test"], "full_test": splits["full"]["test"]})
            .to_markdown(index=False, floatfmt=".3g"), "",
            meta.groupby("subset")[["reynolds", "aoa_deg"]].agg(["mean", "std"])
            .loc[["train", "val", "test"]].to_markdown(floatfmt=".4g")]
    with open("splits/split_report.md", "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))

    # --- figure --------------------------------------------------------------
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(15, 5))
    style = {"train": ("#9aa5b1", "o", 10), "val": ("#2a6f97", "o", 16), "test": ("#d1495b", "D", 16)}
    for k, (c, mk, s) in style.items():
        d = meta[meta.subset == k]
        for j, fam in enumerate(sorted(centres)):
            df = d[d.family == fam]
            ax[j].scatter(df.thickness * 100, df.camber * 100, c=c, marker=mk, s=s, alpha=.8,
                          label=f"{k} ({len(df)})", edgecolors="none")
        ax[2].scatter(d.reynolds / 1e6, d.aoa_deg, c=c, marker=mk, s=s, alpha=.8,
                      edgecolors="none", label=f"{k} ({len(d)})")
    for j, fam in enumerate(sorted(centres)):
        c = centres[fam]
        ax[j].scatter(c["thickness"] * 100, c["camber"] * 100, marker="+", c="k", s=120,
                      label="family median")
        ax[j].set(xlabel="max thickness (% chord)", ylabel="max camber (% chord)",
                  title=f"NACA {fam}: unseen-shape split", ylim=(-0.3, 7.3))
        ax[j].legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=4)
    ax[2].set(xlabel="Reynolds number (millions)", ylabel="angle of attack (°)",
              title="Flow conditions (both families)")
    for a in ax:
        a.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig("reports/unseen_shape_split.png", dpi=130)


if __name__ == "__main__":
    main()
