"""Inspect the AirfRANS dataset before any modelling.

Writes:
  data/meta.csv              one row per simulation: flow conditions + NACA geometry
  reports/inspection.md      human-readable summary of everything checked below

Usage:
  .venv/bin/python scripts/inspect_airfrans.py --root data/Dataset [--n-mesh 25]
"""
import argparse
import json
import os
import os.path as osp
import time
from collections import Counter

import numpy as np
import pandas as pd

import airfrans as af
from airfrans.naca_generator import camber_line

T = 298.15  # temperature used by airfrans.Simulation
NU = -3.400747e-6 + 3.452139e-8 * T + 1.00881778e-10 * T**2 - 1.363528e-14 * T**3
CHORD = 1.0  # metres; AirfRANS airfoils have unit chord
COLS = ["x", "y", "u_in_x", "u_in_y", "dist", "n_x", "n_y",
        "ux", "uy", "p", "nut", "surface"]


def parse_name(name):
    """airFoil2D_SST_{U}_{AoA}_{naca...} -> dict of flow and geometry parameters."""
    parts = name.split("_")
    u, aoa = float(parts[2]), float(parts[3])
    naca = [float(v) for v in parts[4:]]
    family = {3: "4-digit", 4: "5-digit"}.get(len(naca), f"?{len(naca)}")
    x = np.linspace(0, 1, 2001)
    y_c, _ = camber_line(np.array(naca[:-1]), x)
    return dict(
        name=name, u_inf=u, aoa_deg=aoa, reynolds=u * CHORD / NU,
        family=family, naca=" ".join(f"{v:g}" for v in naca),
        thickness=naca[-1] / 100.0,           # max thickness, fraction of chord
        camber=float(np.max(np.abs(y_c))),     # max |camber|, fraction of chord
        camber_signed=float(y_c[np.argmax(np.abs(y_c))]),
    )


def inspect_mesh(root, name, report):
    t0 = time.perf_counter()
    sim = af.Simulation(root=root, name=name)
    t_read = time.perf_counter() - t0
    arr = np.concatenate([
        sim.position, sim.input_velocity, sim.sdf, sim.normals,
        sim.velocity, sim.pressure, sim.nu_t, sim.surface.reshape(-1, 1),
    ], axis=-1)
    surf = sim.surface
    info = dict(
        name=name, n_nodes=len(arr), n_surface=int(surf.sum()),
        n_airfoil_vtp=len(sim.airfoil_position), read_s=t_read,
        mb_float64=arr.nbytes / 2**20, mb_float32=arr.nbytes / 2**21,
        min_dist=float(sim.sdf.min()),
        normals_off_surface=int((np.abs(sim.normals[~surf]).sum(1) > 0).sum()),
        x_range=(float(sim.position[:, 0].min()), float(sim.position[:, 0].max())),
        y_range=(float(sim.position[:, 1].min()), float(sim.position[:, 1].max())),
    )
    return sim, arr, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="data/Dataset")
    ap.add_argument("--n-mesh", type=int, default=25, help="meshes to open for size stats")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    os.makedirs("reports", exist_ok=True)
    out = []
    w = out.append

    # 1. Manifest -------------------------------------------------------------
    with open(osp.join(args.root, "manifest.json")) as f:
        manifest = json.load(f)
    sims = sorted(d for d in os.listdir(args.root) if d.startswith("airFoil2D"))
    w("# AirfRANS inspection\n")
    w(f"Root: `{args.root}`  \nSimulation folders on disk: **{len(sims)}**\n")
    w("## Manifest splits\n\n| split | count |\n|---|---|")
    for k, v in manifest.items():
        w(f"| {k} | {len(v)} |")
    in_manifest = set().union(*manifest.values())
    w(f"\nFolders not in any split: {len(set(sims) - in_manifest)}; "
      f"split names without folder: {len(in_manifest - set(sims))}\n")

    # 2. Metadata from names ----------------------------------------------------
    meta = pd.DataFrame([parse_name(s) for s in sims])
    for k, v in manifest.items():
        meta[k] = meta["name"].isin(set(v))
    meta.to_csv("data/meta.csv", index=False)
    w("## Flow conditions and geometry (parsed from names, all simulations)\n")
    w(meta[["u_inf", "aoa_deg", "reynolds", "thickness", "camber"]]
      .describe().T.to_markdown(floatfmt=".4g"))
    w(f"\nNACA families: {dict(Counter(meta.family))}  ")
    dup = meta.groupby("naca").size()
    w(f"Distinct NACA parameter sets: {len(dup)}; sets used by >1 simulation: "
      f"{int((dup > 1).sum())} (covering {int(dup[dup > 1].sum())} simulations)  ")
    w(f"Kinematic viscosity used for Re: {NU:.4e} m²/s, chord {CHORD} m\n")

    # 3. One simulation in detail ----------------------------------------------
    rng = np.random.default_rng(args.seed)
    first = manifest["full_train"][0]
    sim, arr, info = inspect_mesh(args.root, first, out)
    w(f"## One simulation in detail: `{first}`\n")
    w(f"- nodes: {info['n_nodes']:,} (surface nodes: {info['n_surface']:,}; "
      f"airfoil .vtp points: {info['n_airfoil_vtp']:,})")
    w(f"- read time: {info['read_s']:.2f} s; in memory {info['mb_float64']:.1f} MB "
      f"(float64) / {info['mb_float32']:.1f} MB (float32)")
    w(f"- domain x {info['x_range']}, y {info['y_range']}")
    w(f"- minimum distance-to-airfoil value: {info['min_dist']:.3e} "
      f"(should be >= 0: all nodes are in the fluid)")
    w(f"- non-zero normals on non-surface nodes: {info['normals_off_surface']} (should be 0)\n")
    w("Column ranges (layout used by `af.dataset.load`):\n")
    w(pd.DataFrame(arr, columns=COLS).describe().T[["mean", "std", "min", "max"]]
      .to_markdown(floatfmt=".4g"))

    t0 = time.perf_counter()
    (cd, cdp, cdv), (cl, clp, clv) = sim.force_coefficient(reference=True)
    t_force = time.perf_counter() - t0
    w(f"\nReference force coefficients (from true CFD fields): "
      f"CD = {cd:.5f} (pressure {cdp:.5f}, viscous {cdv:.5f}), "
      f"CL = {cl:.4f} (pressure {clp:.4f}, viscous {clv:.5f}); "
      f"computed in {t_force:.2f} s\n")

    # 4. Mesh-size statistics over a random sample ------------------------------
    pick = rng.choice(sims, size=min(args.n_mesh, len(sims)), replace=False)
    rows = [inspect_mesh(args.root, s, out)[2] for s in pick]
    ms = pd.DataFrame(rows)
    w(f"## Mesh size over {len(ms)} random simulations\n")
    w(ms[["n_nodes", "n_surface", "read_s", "mb_float64"]].describe().T
      .to_markdown(floatfmt=".4g"))
    est = ms.mb_float64.mean() * len(sims) / 1024
    w(f"\nEstimated whole dataset in RAM: {est:.1f} GB float64 / {est/2:.1f} GB float32\n")

    # 5. Radius graph on a 32k-node sample (GPU memory check) -------------------
    try:
        import torch
        from torch_geometric.nn import radius_graph
        dev = "cuda" if torch.cuda.is_available() else "cpu"
        idx = rng.choice(len(arr), size=min(32000, len(arr)), replace=False)
        pos = torch.tensor(arr[idx, :2], dtype=torch.float32, device=dev)
        if dev == "cuda":
            torch.cuda.synchronize()
        t0 = time.perf_counter()
        ei = radius_graph(pos, r=0.05, max_num_neighbors=64)
        if dev == "cuda":
            torch.cuda.synchronize()
        t_graph = time.perf_counter() - t0
        deg = torch.bincount(ei[1], minlength=len(pos)).float()
        w(f"## Radius graph on a 32,000-node sample (r = 0.05 m, max 64 neighbours, {dev})\n")
        w(f"- edges: {ei.shape[1]:,}; mean degree {deg.mean():.1f}, "
          f"nodes at the 64 cap: {(deg >= 64).float().mean()*100:.1f}%, "
          f"isolated nodes: {int((deg == 0).sum())}")
        w(f"- build time: {t_graph*1e3:.1f} ms (first call includes warm-up)")
        for h in (64, 128):
            gb = ei.shape[1] * h * 4 / 2**30
            w(f"- one edge-feature tensor at width {h}: {gb:.2f} GB "
              f"(training stores several per message-passing layer)")
    except Exception as ex:  # keep the rest of the report even if PyG is broken
        w(f"## Radius graph check skipped: {type(ex).__name__}: {ex}")

    with open("reports/inspection.md", "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
