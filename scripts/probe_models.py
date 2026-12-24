"""Measure size, training-step time and GPU memory of every model at candidate sizes.

Uses one real 32k-node TRAINING sample per step (no validation/test data). Writes
reports/model_probe.md. Informs the choice of the common parameter target (protocol §4).
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import torch  # noqa: E402
from torch_geometric.loader import DataLoader  # noqa: E402

from src.data.dataset import EpochSampler, SampledAirfRANS, load_split  # noqa: E402
from src.data.normalization import Normalizer  # noqa: E402
from src.data.representations import MAIN, attach_graph, get  # noqa: E402
from src.models.surrogates import build, n_params  # noqa: E402

TARGETS = [75_000, 150_000, 300_000]
DEPTHS = [2, 4, 6]
EPOCH_STEPS, EPOCHS = 720, 398
dev = "cuda"
torch.backends.cuda.matmul.allow_tf32 = True
split = load_split("unseen_shape")
normz = Normalizer.from_file("splits/normalization.json", "unseen_shape")


def step_time(model, rep, n=12):
    """Median training-step time; graph models try the fast path, checkpoint only on OOM."""
    ds = SampledAirfRANS(split["train"][:n + 3], rep, normz)
    ckpt = False
    if rep.graph:
        for blk in model.core.blocks:
            blk.use_checkpoint = False
    opt = torch.optim.Adam(model.parameters(), 1e-3)
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    times = []
    for i in range(n + 3):
        b = attach_graph(ds[i].to(dev), rep)
        torch.cuda.synchronize()
        t0 = time.perf_counter()
        oom = False
        try:
            loss = ((model(b) - b.y) ** 2).mean()
            opt.zero_grad()
            loss.backward()
        except torch.cuda.OutOfMemoryError:
            if not rep.graph or ckpt:
                raise
            oom = True
        if oom:  # retry outside the except block so the failed attempt's memory is freed
            loss = None
            ckpt = True
            for blk in model.core.blocks:
                blk.use_checkpoint = True
            opt.zero_grad()
            torch.cuda.empty_cache()
            loss = ((model(b) - b.y) ** 2).mean()
            loss.backward()
        opt.step()
        torch.cuda.synchronize()
        if i >= 3:
            times.append(time.perf_counter() - t0)
    return sorted(times)[len(times) // 2], torch.cuda.max_memory_allocated() / 2**30, ckpt


def main():
    out = ["# Model probe (training step on one 32k-node sample, batch size 1)\n",
           f"GPU: {torch.cuda.get_device_name(0)}. Model compute only (no data loading). "
           f"Projected time = step time x {EPOCH_STEPS} steps x {EPOCHS} epochs.\n",
           "| model | target | depth | width h | params | core params | step ms | peak GPU GB | graph checkpointing | projected run h |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for r in MAIN:
        rep = get(r)
        for target in TARGETS:
            for depth in DEPTHS:
                try:
                    m = build(rep, depth, target).to(dev).train()
                except ValueError as ex:
                    out.append(f"| {r} | {target//1000}k | {depth} | - | - | - | {ex} | | | |")
                    continue
                try:
                    ms, gb, ck = step_time(m, rep)
                    hrs = ms * EPOCH_STEPS * EPOCHS / 3600
                    out.append(f"| {r} | {target//1000}k | {depth} | {m.h} | {n_params(m):,} | "
                               f"{n_params(m, 'core'):,} | {ms*1e3:.1f} | {gb:.2f} | "
                               f"{'yes' if ck else 'no' if rep.graph else '-'} | {hrs:.1f} |")
                except torch.cuda.OutOfMemoryError:
                    out.append(f"| {r} | {target//1000}k | {depth} | {m.h} | {n_params(m):,} | "
                               f"{n_params(m, 'core'):,} | OOM | >7.6 | - | - |")
                del m
                torch.cuda.empty_cache()
            print(out[-1], flush=True)

    # data loading throughput (no model), 4 workers
    out.append("\n## Data loading throughput (CPU workers, no model)\n")
    for r in ("baseline", "point_cloud", "mesh_graph"):
        rep = get(r)
        for nw in (2, 4, 8):
            ds = SampledAirfRANS(split["train"], rep, normz)
            dl = DataLoader(ds, batch_size=1, sampler=EpochSampler(len(ds)), num_workers=nw,
                            persistent_workers=True, multiprocessing_context="spawn",
                            prefetch_factor=4)
            for k, b in enumerate(dl):          # warm-up pass: worker start-up excluded
                if k == 40:
                    break
            t0 = time.perf_counter()
            for k, b in enumerate(dl):
                b = attach_graph(b.to(dev, non_blocking=True), rep)
                if k == 199:
                    break
            torch.cuda.synchronize()
            out.append(f"- {r}, {nw} persistent workers: {200 / (time.perf_counter() - t0):.0f} "
                       f"samples/s (incl. GPU graph build)")
            del dl
    open("reports/model_probe.md", "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
