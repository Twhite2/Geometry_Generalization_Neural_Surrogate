"""Re-run the test evaluation of finished main runs to add the supporting force columns of
Amendment 5 (pressure / viscous parts of drag and lift; no-slip variant).

For each finished run: the original test_per_sim.csv and test_summary.json are kept as
*_v1 backups; the same checkpoint (best.pt) is evaluated again with the same chunking seed;
every column of the original file is compared with the new one (timing columns t_* excepted) and
the largest difference is written to reports/reevaluation.md. A run whose original columns
change by more than 1e-9 (relative) keeps the new file but is flagged in the report.

Usage (from code/):  .venv/bin/python scripts/reevaluate.py [--workers 3]
"""
import argparse
import glob
import json
import multiprocessing as mp
import os
import shutil
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def compare(run):
    """Largest relative change of any original non-timing column (v1 backup vs new file)."""
    old = pd.read_csv(os.path.join(run, "test_per_sim_v1.csv"), index_col="name")
    new = pd.read_csv(os.path.join(run, "test_per_sim.csv"), index_col="name")
    worst, worst_col = 0.0, ""
    for c in old.columns:
        if c.startswith("t_") or c not in new or not pd.api.types.is_numeric_dtype(old[c]):
            continue   # timing columns differ by nature
        a, b = old[c].to_numpy(float), new.loc[old.index, c].to_numpy(float)
        ok = np.isfinite(a) & np.isfinite(b)
        d = float(np.max(np.abs(a[ok] - b[ok]) / np.maximum(np.abs(a[ok]), 1e-12), initial=0))
        if d > worst:
            worst, worst_col = d, c
    return len(new), worst, worst_col


def needs(run):
    p = os.path.join(run, "test_per_sim.csv")
    if not (os.path.exists(p) and os.path.exists(os.path.join(run, "test_summary.json"))):
        return False
    with open(p) as f:
        if "cd_p_pred" not in f.readline():
            return True
    with open(os.path.join(run, "test_summary.json")) as f:   # both files written?
        return "mean_cd_p_rel_err" not in json.load(f)


def one(run):
    os.chdir(ROOT)
    sys.path.insert(0, ROOT)
    import torch
    from src.data.dataset import load_split
    from src.data.normalization import Normalizer
    from src.data.representations import get
    from src.eval import evaluate
    from src.models.surrogates import build
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    with open(os.path.join(run, "config.json")) as f:
        cfg = json.load(f)
    for name in ("test_per_sim.csv", "test_summary.json"):
        src, bak = os.path.join(run, name), os.path.join(run, name.replace(".", "_v1."))
        if not os.path.exists(bak):
            shutil.copy2(src, bak)
    rep = get(cfg["rep"])
    model = build(rep, cfg["depth"], cfg["target_params"], seed=cfg["seed"]).to("cuda")
    model.load_state_dict(torch.load(os.path.join(run, "best.pt"), map_location="cuda"))
    model.eval()
    normz = Normalizer.from_file("splits/normalization.json", cfg["task"])
    df = evaluate.evaluate_run(model, load_split(cfg["task"])["test"], rep, normz, "cuda")
    df.to_csv(os.path.join(run, "test_per_sim.csv"))
    evaluate.summarize(df).to_json(os.path.join(run, "test_summary.json"), indent=1)
    del model
    torch.cuda.empty_cache()
    return run


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    args = ap.parse_args()
    os.chdir(ROOT)
    runs = sorted(r for r in glob.glob("runs/main/*/*/*") if needs(r))
    print(f"{len(runs)} runs to re-evaluate", flush=True)
    with mp.get_context("spawn").Pool(args.workers) as pool:
        for i, run in enumerate(pool.imap_unordered(one, runs), 1):
            print(f"[{i}/{len(runs)}] re-evaluated {run}", flush=True)
    rows = []
    for run in sorted(os.path.dirname(p) for p in glob.glob("runs/main/*/*/*/test_per_sim_v1.csv")):
        n, worst, col = compare(run)
        flag = "" if worst <= 1e-9 else "  <-- CHANGED"
        print(f"{run}: {n} sims, largest relative change in original columns "
              f"{worst:.1e} ({col or '-'}){flag}", flush=True)
        rows.append(dict(run=run, n_sims=n, max_rel_change=worst, column=col))
    rep = pd.DataFrame(rows).sort_values("run")
    lines = ["# Re-evaluation for Amendment 5", "",
             "Same checkpoints, same evaluation seed; original files kept as *_v1. Largest "
             "relative change over all original per-simulation columns (timing excepted).", "",
             f"Runs: {len(rep)}; largest change overall: "
             f"{rep.max_rel_change.max() if len(rep) else 0:.1e}", "",
             "| run | sims | largest relative change | column |", "|---|---|---|---|"]
    lines += [f"| {r.run} | {r.n_sims} | {r.max_rel_change:.1e} | {r.column or '-'} |"
              for r in rep.itertuples()]
    with open("reports/reevaluation.md", "w") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote reports/reevaluation.md")


if __name__ == "__main__":
    main()
