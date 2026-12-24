"""Reference lift/drag coefficients from the CFD fields of all 1,000 simulations.

Writes reference/reference_coefficients.csv (one row per simulation). Computing these once
saves ~0.5 s per simulation in every evaluation.
Usage: .venv/bin/python scripts/reference_coefficients.py [--workers 8]
"""
import argparse
import os
import sys
import time
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import pandas as pd  # noqa: E402

from src.eval import forces  # noqa: E402


def one(name):
    return dict(name=name, **forces.reference_coefficients(forces.load_sim(name)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    os.chdir(ROOT)
    os.makedirs("reference", exist_ok=True)
    names = sorted(d for d in os.listdir(forces.DATA_ROOT) if d.startswith("airFoil2D"))
    t0 = time.time()
    with Pool(args.workers) as pool:
        rows = pool.map(one, names, chunksize=8)
    pd.DataFrame(rows).sort_values("name").to_csv(forces.REFERENCE_CSV, index=False,
                                                    float_format="%.10g")
    print(f"{len(rows)} simulations in {time.time() - t0:.0f} s -> {forces.REFERENCE_CSV}")


if __name__ == "__main__":
    main()
