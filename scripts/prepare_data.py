"""Build the per-simulation float32 cache and the per-task normalisation statistics.

Writes:
  data/cache/<name>.npy            (N, 12) float32 per simulation
  data/cache/index.csv             node and surface-node counts
  splits/normalization.json        {task: {mean, std, n_nodes, n_simulations}} from train only

Usage: .venv/bin/python scripts/prepare_data.py [--workers 8]
"""
import argparse
import json
import os
import sys
import time
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import pandas as pd  # noqa: E402

from src.data import cache, normalization  # noqa: E402
from src.data.dataset import load_split  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="data/Dataset")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    os.chdir(ROOT)
    os.makedirs(cache.CACHE_DIR, exist_ok=True)

    names = sorted(d for d in os.listdir(args.root) if d.startswith("airFoil2D"))
    t0 = time.time()
    rows = []
    with Pool(args.workers) as pool:
        for k, r in enumerate(pool.imap_unordered(
                cache.build_one, [(args.root, n, cache.CACHE_DIR) for n in names], chunksize=4)):
            rows.append(r)
            if (k + 1) % 100 == 0:
                print(f"  cached {k + 1}/{len(names)}  ({time.time() - t0:.0f} s)", flush=True)
    idx = pd.DataFrame(rows, columns=["name", "n_nodes", "n_surface", "note"]).sort_values("name")
    idx.to_csv(os.path.join(cache.CACHE_DIR, "index.csv"), index=False)
    print(f"cache: {len(idx)} simulations, {idx.n_nodes.sum():,} nodes, "
          f"{time.time() - t0:.0f} s; float32 notes: {idx.note.value_counts().head(3).to_dict()}")

    stats = {}
    for task in ("unseen_shape", "full", "scarce", "reynolds", "aoa"):
        tr = load_split(task)["train"]
        stats[task] = normalization.compute(tr)
        print(f"normalisation[{task}]: {len(tr)} train simulations, "
              f"{stats[task]['n_nodes']:,} nodes")
    with open("splits/normalization.json", "w") as f:
        json.dump(stats, f, indent=1)


if __name__ == "__main__":
    main()
