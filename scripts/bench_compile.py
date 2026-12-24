"""Does torch.compile speed up training, and does it give the same results?

For each model: the same initial weights and the same sequence of training samples, trained
eagerly and compiled (float32 + TF32, as in training). Reports the median step time, the
forward-output difference and the loss traces' difference. Writes reports/compile_check.md.

Run with the GPU otherwise idle:  .venv/bin/python scripts/bench_compile.py
"""
import copy
import os
import statistics
import sys
import time

import torch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.data.dataset import SampledAirfRANS, load_split  # noqa: E402
from src.data.normalization import Normalizer  # noqa: E402
from src.data.representations import attach_graph, get  # noqa: E402
from src.models.surrogates import build  # noqa: E402
from src.train import airfrans_loss  # noqa: E402

CASES = [("baseline", 4), ("sdf", 4), ("point_cloud", 4), ("mesh_graph", 2), ("mesh_graph", 4),
         ("mesh_graph", 6), ("baseline", 2), ("point_cloud", 2)]
N_SAMPLES, N_STEPS, N_WARM = 8, 40, 12


def batches(rep, normz, names):
    ds = SampledAirfRANS(names, rep, normz, seed=0)
    return [attach_graph(ds[(0, i)].to("cuda"), rep) for i in range(len(names))]


def train_trace(model, bs, n_steps, lr=1e-3):
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    losses, times = [], []
    for s in range(n_steps):
        b = bs[s % len(bs)]
        torch.cuda.synchronize()
        t0 = time.perf_counter()
        loss, _, _ = airfrans_loss(model(b), b.y, b.surf)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        torch.cuda.synchronize()
        times.append(time.perf_counter() - t0)
        losses.append(loss.item())
    return losses, times


def main():
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    split = load_split("unseen_shape")
    normz = Normalizer.from_file("splits/normalization.json", "unseen_shape")
    names = split["train"][:N_SAMPLES]
    rows = []
    for rep_name, depth in CASES:
        rep = get(rep_name)
        bs = batches(rep, normz, names)
        base = build(rep, depth, 75_000, seed=0).cuda().train()
        if rep.graph:
            for blk in base.core.blocks:
                blk.use_checkpoint = False
        eager = copy.deepcopy(base)
        comp_model = copy.deepcopy(base)
        compiled = torch.compile(comp_model)

        with torch.no_grad():
            diff = (eager(bs[0]) - compiled(bs[0])).abs().max().item()
        t0 = time.perf_counter()
        # warm-up on all samples (compiles for every edge count the graph model sees)
        _ = train_trace(copy.deepcopy(base), bs, N_WARM)
        _ = train_trace(torch.compile(copy.deepcopy(base)), bs, N_WARM)
        compile_s = time.perf_counter() - t0

        l_e, t_e = train_trace(eager, bs, N_STEPS)
        l_c, t_c = train_trace(compiled, bs, N_STEPS)
        me, mc = statistics.median(t_e[N_WARM:]), statistics.median(t_c[N_WARM:])
        rel = max(abs(a - b) / abs(a) for a, b in zip(l_e, l_c))
        rows.append(dict(model=rep_name, depth=depth, eager_ms=1000 * me, compiled_ms=1000 * mc,
                         speedup=me / mc, fwd_maxdiff=diff, loss_reldiff=rel,
                         first_loss=l_e[0], last_loss_e=l_e[-1], last_loss_c=l_c[-1],
                         warmup_s=compile_s))
        r = rows[-1]
        print(f"{rep_name:12s} d{depth}: eager {r['eager_ms']:7.1f} ms  compiled "
              f"{r['compiled_ms']:7.1f} ms  x{r['speedup']:.2f}  fwd diff {diff:.1e}  "
              f"loss rel diff over {N_STEPS} steps {rel:.1e}", flush=True)
        del eager, compiled, comp_model, base, bs
        torch.cuda.empty_cache()
        torch._dynamo.reset()

    lines = ["# torch.compile check", "",
             f"GPU: {torch.cuda.get_device_name(0)}, torch {torch.__version__}, float32 + TF32. "
             f"Same initial weights and the same {N_SAMPLES} training samples (32k nodes) for "
             f"both; {N_STEPS} Adam steps (lr 1e-3); step time = median after {N_WARM} "
             "warm-up steps, GPU otherwise idle.", "",
             "| model | depth | eager ms/step | compiled ms/step | speed-up | max forward diff "
             "| max loss rel. diff | loss after 40 steps (eager / compiled) |",
             "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['model']} | {r['depth']} | {r['eager_ms']:.1f} | "
                     f"{r['compiled_ms']:.1f} | {r['speedup']:.2f}x | {r['fwd_maxdiff']:.1e} | "
                     f"{r['loss_reldiff']:.1e} | {r['last_loss_e']:.4f} / "
                     f"{r['last_loss_c']:.4f} |")
    os.makedirs("reports", exist_ok=True)
    with open("reports/compile_check.md", "w") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote reports/compile_check.md")


if __name__ == "__main__":
    main()
