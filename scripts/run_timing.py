"""RQ3 timing benchmark (protocol Section 5): run after ALL training, with the GPU idle.

For each representation, the seed-0 unseen-shape main run's best checkpoint is timed on the
first 20 unseen-shape test simulations (2 warm-up, median of 5 repeats, batch size 1).

Training cost is measured here too, under identical conditions for every model (Amendment 4):
the model alone on the idle GPU, compiled as in training, fast mode, on unseen-shape training
samples: median training-step time after warm-up, peak GPU memory of a training step, and the
projected run time = step time x 720 samples x 398 epochs. (The times in each run's
config.json are not comparable: non-graph runs shared the GPU 3 ways, and early runs' memory
peaks include the validation leak fixed in Amendment 4.)

Usage (from code/):
  .venv/bin/python scripts/run_timing.py [--runs runs/main] [--n-sims 20]
"""
import argparse
import glob
import json
import os
import sys

import pandas as pd
import torch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import copy  # noqa: E402
import statistics  # noqa: E402
import time  # noqa: E402

from src.data.dataset import SampledAirfRANS, load_split  # noqa: E402
from src.data.representations import attach_graph  # noqa: E402
from src.train import airfrans_loss  # noqa: E402
from src.data.normalization import Normalizer  # noqa: E402
from src.data.representations import get as get_rep  # noqa: E402
from src.eval import evaluate  # noqa: E402
from src.models.surrogates import build  # noqa: E402

TRAIN_STEPS, TRAIN_WARMUP = 40, 15


def training_cost(model, rep, normz, names):
    """Median compiled training-step time (s) and peak GPU memory (GB) of a training step."""
    m = copy.deepcopy(model).train()
    if rep.graph:
        for blk in m.core.blocks:
            blk.use_checkpoint = False
    f = torch.compile(m)
    opt = torch.optim.Adam(m.parameters(), lr=1e-3)
    ds = SampledAirfRANS(names, rep, normz, seed=0)
    times = []
    for s in range(TRAIN_STEPS):
        b = attach_graph(ds[(0, s % len(names))].to("cuda"), rep)
        if s == TRAIN_WARMUP:
            torch.cuda.reset_peak_memory_stats()
        torch.cuda.synchronize()
        t0 = time.perf_counter()
        loss, _, _ = airfrans_loss(f(b), b.y, b.surf)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        torch.cuda.synchronize()
        times.append(time.perf_counter() - t0)
    peak = torch.cuda.max_memory_allocated() / 2**30
    del m, f, opt
    torch._dynamo.reset()
    torch.cuda.empty_cache()
    return statistics.median(times[TRAIN_WARMUP:]), peak


REPS = ["baseline", "sdf", "point_cloud", "mesh_graph", "abl_none", "abl_dist", "abl_both"]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="runs/main")
    ap.add_argument("--task", default="unseen_shape")
    ap.add_argument("--n-sims", type=int, default=20)
    ap.add_argument("--names-from", default="test", help="smoke tests: 'val'")
    ap.add_argument("--out", default="reports/timing.csv")
    args = ap.parse_args(argv)

    dev = "cuda"
    torch.backends.cuda.matmul.allow_tf32 = True
    split = load_split(args.task)
    names = split[args.names_from][: args.n_sims]
    normz = Normalizer.from_file("splits/normalization.json", args.task)
    rows = []
    for rep_name in REPS:
        runs = sorted(glob.glob(os.path.join(args.runs, args.task, rep_name, "*_s0")))
        runs = [r for r in runs if os.path.exists(os.path.join(r, "config.json"))]
        if not runs:
            print(f"skip {rep_name}: no finished seed-0 run in {args.runs}")
            continue
        run = runs[0]
        with open(os.path.join(run, "config.json")) as f:
            cfg = json.load(f)
        rep = get_rep(rep_name)
        model = build(rep, cfg["depth"], cfg["target_params"], seed=cfg["seed"]).to(dev)
        model.load_state_dict(torch.load(os.path.join(run, "best.pt"), map_location=dev))
        model.eval()
        print(f"timing {rep_name} ({run}) on {len(names)} simulations ...", flush=True)
        step_s, train_peak = training_cost(model, rep, normz, split["train"][:20])
        torch.cuda.reset_peak_memory_stats()
        t = evaluate.benchmark_timing(model, names, rep, normz, dev)
        rows.append(dict(rep=rep_name, run=run, n_params=cfg["n_params"], depth=cfg["depth"],
                         width=cfg["width"], train_step_ms=1000 * step_s,
                         train_projected_hours=step_s * 720 * 398 / 3600,
                         train_peak_gpu_gb=train_peak,
                         predict_peak_gpu_gb=torch.cuda.max_memory_allocated() / 2**30,
                         run_train_hours_as_logged=cfg["train_hours"], **t))
        del model
        torch.cuda.empty_cache()
    df = pd.DataFrame(rows)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    df.to_csv(args.out, index=False)
    cols = [c for c in ["rep", "n_params", "train_step_ms", "train_projected_hours",
                        "train_peak_gpu_gb", "predict_peak_gpu_gb", "t_model_only",
                        "t_end_to_end", "speedup_vs_openfoam"] if c in df]
    print(df[cols].to_string(index=False))
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
