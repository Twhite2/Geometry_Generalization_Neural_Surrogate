"""Sanity checks for the data pipeline (run after make_split.py and prepare_data.py).

Writes reports/pipeline_check.md.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import numpy as np  # noqa: E402
import torch  # noqa: E402
from torch_geometric.loader import DataLoader  # noqa: E402

from src.data import cache, columns as C  # noqa: E402
from src.data.dataset import SampledAirfRANS, full_mesh_chunks, load_split  # noqa: E402
from src.data.normalization import Normalizer  # noqa: E402
from src.data.representations import ABLATION, MAIN, attach_graph, get  # noqa: E402

out = []
w = out.append
dev = "cuda"
TASK = "unseen_shape"
split = load_split(TASK)
normz = Normalizer.from_file("splits/normalization.json", TASK)
name = split["train"][0]

# 1. cache equals the airfrans layout -----------------------------------------
arr64 = cache.simulation_array("data/Dataset", name)
arr = cache.load(name)
w("# Pipeline check\n")
w(f"1. Cache matches `airfrans` layout for `{name}`: max |diff| = "
  f"{np.abs(arr - arr64).max():.2e} (float32 rounding only)")

# 2. normalised training data has mean ~0, std ~1 ------------------------------
xs = [torch.from_numpy(np.asarray(cache.load(n), dtype=np.float32)) for n in split["train"][:40]]
allx = torch.cat(xs)
cols = C.INPUTS + C.TARGETS
z = normz.norm(allx[:, cols], cols)
names = ["x", "y", "uin_x", "uin_y", "dist", "n_x", "n_y", "ux", "uy", "p", "nut"]
w("2. Normalised values over 40 training simulations (mean / std / max |z|):  ")
w("   " + ", ".join(f"{n} {m:+.2f}/{s:.2f}/{a:.0f}" for n, m, s, a in
                    zip(names, z.mean(0), z.std(0), z.abs().max(0).values)))
del xs, allx, z

# 3. every representation produces the right features --------------------------
w("\n3. One training sample per representation (32,000 nodes):\n")
w("| representation | encoder | node features | in_dim | edges | mean degree | isolated nodes | build ms |")
w("|---|---|---|---|---|---|---|---|")
for r in MAIN + ABLATION:
    rep = get(r)
    ds = SampledAirfRANS(split["train"], rep, normz, seed=0)
    d = ds[0].to(dev)
    torch.cuda.synchronize()
    t0 = time.perf_counter()
    d = attach_graph(d, rep)
    torch.cuda.synchronize()
    ms = (time.perf_counter() - t0) * 1e3
    assert d.x.shape == (32000, rep.in_dim) and d.y.shape == (32000, 4)
    if rep.graph:
        deg = torch.bincount(d.edge_index[1], minlength=d.num_nodes)
        e, md, iso = f"{d.edge_index.shape[1]:,}", f"{deg.float().mean():.1f}", int((deg == 0).sum())
        assert d.edge_attr.abs().max() <= 1.0 + 1e-5
    else:
        e, md, iso = "-", "-", "-"
    featn = ", ".join(["x", "y", "uin_x", "uin_y"] + [g for g in rep.geom])
    w(f"| {r} | {rep.encoder} | {featn} | {rep.in_dim} | {e} | {md} | {iso} | {ms:.1f} |")

# 4. samples differ across epochs and are reproducible ------------------------
ds = SampledAirfRANS(split["train"], "baseline", normz, seed=0)
a0 = ds[3].node_idx
ds.set_epoch(1)
a1 = ds[3].node_idx
ds.set_epoch(0)
a0b = ds[3].node_idx
w(f"\n4. Sampling: same (seed, epoch) reproducible: {torch.equal(a0, a0b)}; new epoch gives a "
  f"new sample: {not torch.equal(a0, a1)}; surface nodes in a sample: "
  f"{int(ds[3].surf.sum())} of {int(arr[:, C.SURF].sum())}")

# 5. full-mesh chunks cover every node exactly once ----------------------------
test_name = split["test"][0]
chunks = list(full_mesh_chunks(test_name, "mesh_graph", normz))
covered = torch.cat([c.node_idx for c in chunks])
n_full = len(cache.load(test_name))
w(f"5. Full-mesh evaluation of `{test_name}`: {len(chunks)} chunks, sizes "
  f"{min(len(c.node_idx) for c in chunks)}–{max(len(c.node_idx) for c in chunks)}, covers "
  f"{covered.unique().numel():,}/{n_full:,} nodes, duplicates: {len(covered) - covered.unique().numel()}")

# 6. loader throughput ---------------------------------------------------------
for workers in (0, 4):
    dl = DataLoader(SampledAirfRANS(split["train"], "mesh_graph", normz), batch_size=1,
                    shuffle=True, num_workers=workers)
    t0 = time.perf_counter()
    for k, b in enumerate(dl):
        b = attach_graph(b.to(dev, non_blocking=True), get("mesh_graph"))
        if k == 49:
            break
    torch.cuda.synchronize()
    w(f"6. Loader + GPU graph build, {workers} workers: {50 / (time.perf_counter() - t0):.1f} samples/s")

# 7. GPU memory of a graph batch -----------------------------------------------
torch.cuda.empty_cache()
torch.cuda.reset_peak_memory_stats()
b = attach_graph(ds[0].to(dev), get("mesh_graph"))
h = torch.randn(b.edge_index.shape[1], 128, device=dev)
w(f"7. Graph batch + one width-128 edge tensor: peak GPU {torch.cuda.max_memory_allocated() / 2**30:.2f} GB "
  f"of {torch.cuda.get_device_properties(0).total_memory / 2**30:.1f} GB")

with open("reports/pipeline_check.md", "w") as f:
    f.write("\n".join(out) + "\n")
print("\n".join(out))
