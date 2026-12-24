"""Full-mesh prediction with timing (thesis Section 3.4.4).

A model is any callable taking a torch_geometric ``Data`` chunk (normalised inputs ``x``,
positions ``pos``, plus ``edge_index``/``edge_attr`` for graph representations) and returning
normalised predictions of shape (n, 4). Predictions cover every mesh node: the mesh is split
into random chunks of ~30k nodes, each predicted separately, and scattered back.

Timing components (seconds, per simulation):
  t_geometry   building geometric features from the airfoil shape and the node positions:
               distance to the airfoil (KD-tree over the airfoil surface) and/or surface
               normals (from the airfoil polyline). The models are fed AirfRANS' precomputed
               values; these timings measure what the features would cost to build.
  t_data       chunking, normalisation and host-to-device transfer
  t_graph      radius-graph construction on the GPU (graph representation only)
  t_model      forward passes only                       -> "model-only time"
  t_forces     lift/drag from the predicted fields (added in evaluate.py)
  end-to-end = t_geometry + t_data + t_graph + t_model + t_forces
Not included for either side: mesh generation. The OpenFOAM reference (~25 min on 16 CPU
cores, Bonnet et al. 2022) is a complete simulation on an existing mesh pipeline.
"""
import platform
import time

import numpy as np
import torch

from src.data import cache, columns as C
from src.data.dataset import full_mesh_chunks
from src.data.representations import attach_graph, get as get_rep

OPENFOAM_SECONDS = 25 * 60  # one AirfRANS simulation, 16 CPU cores (Bonnet et al., 2022)


def _sync(device):
    if str(device).startswith("cuda"):
        torch.cuda.synchronize()


def airfoil_segments(sim):
    """(start, end) points of the airfoil polyline from its line cells. The .vtp point order
    is not contour order, so connectivity must come from the cells."""
    lines = np.asarray(sim.airfoil.lines).reshape(-1, 3)[:, 1:]
    a = sim.airfoil_position
    return a[lines[:, 0]], a[lines[:, 1]]


def geometry_feature_time(sim, rep):
    """Time to build the representation's geometric features from the airfoil geometry."""
    from scipy.spatial import cKDTree
    t = 0.0
    if "dist" in rep.geom:
        t0 = time.perf_counter()
        # densify each segment so point-to-point distance approximates point-to-curve
        s, e = airfoil_segments(sim)
        frac = np.linspace(0, 1, 8, endpoint=False)[:, None, None]
        dense = (s[None] + frac * (e - s)[None]).reshape(-1, 2)
        cKDTree(dense).query(sim.position, k=1)
        t += time.perf_counter() - t0
    if "normals" in rep.geom:
        t0 = time.perf_counter()
        s, e = airfoil_segments(sim)
        d = e - s
        n = np.stack([d[:, 1], -d[:, 0]], 1) / np.linalg.norm(d, axis=1, keepdims=True)
        mid = 0.5 * (s + e)
        _, idx = cKDTree(mid).query(sim.position[sim.surface], k=1)  # onto surface nodes
        n[idx]
        t += time.perf_counter() - t0
    return t


@torch.no_grad()
def predict_full_mesh(model, name, rep, normalizer, device="cuda", chunk=32_000, seed=0):
    """Returns (pred (N,4) float64 physical units, timings dict)."""
    rep = get_rep(rep) if isinstance(rep, str) else rep
    n = len(cache.load(name))
    out = torch.empty(n, 4)
    tm = dict(t_data=0.0, t_graph=0.0, t_model=0.0)
    t0 = time.perf_counter()
    for d in full_mesh_chunks(name, rep, normalizer, chunk=chunk, seed=seed):
        d = d.to(device)
        _sync(device)
        t1 = time.perf_counter()
        tm["t_data"] += t1 - t0
        d = attach_graph(d, rep)
        _sync(device)
        t2 = time.perf_counter()
        tm["t_graph"] += t2 - t1
        y = model(d)
        _sync(device)
        t3 = time.perf_counter()
        tm["t_model"] += t3 - t2
        out[d.node_idx.cpu()] = y.float().cpu()
        t0 = time.perf_counter()
    pred = normalizer.denorm(out, C.TARGETS).double().numpy()
    return pred, tm


def hardware():
    gpu = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "none"
    cpu = platform.processor() or platform.machine()
    try:
        with open("/proc/cpuinfo") as f:
            cpu = next(l.split(":", 1)[1].strip() for l in f if l.startswith("model name"))
    except (OSError, StopIteration):
        pass
    return dict(gpu=gpu, cpu=cpu, torch=torch.__version__)
