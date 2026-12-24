"""Check the RQ2 region cut-offs against the CFD fields of TRAINING simulations only.

Boundary-layer thickness delta_99 is measured from airfrans' wall-normal (vertical) profiles:
the first distance from the wall at which total pressure recovers to 99% of its free-stream
value (robust to pressure gradients). Test simulations are never opened.

Writes reports/region_calibration.md and reports/region_calibration.png
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import airfrans as af  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src.data import cache  # noqa: E402
from src.eval import regions  # noqa: E402

LINE = 0.30
STATIONS = (0.3, 0.6, 0.9, 0.97)

split = json.load(open("splits/splits.json"))["splits"]["unseen_shape"]
meta = pd.read_csv("data/meta.csv").set_index("name").loc[split["train"]]
# 30 training simulations spread over the angle-of-attack range, incl. the 6 steepest
pick = list(meta.sort_values("aoa_deg").index[np.linspace(0, len(meta) - 1, 24).astype(int)])
pick += [n for n in meta.sort_values("aoa_deg").index[-6:] if n not in pick]

rows = []
for name in pick:
    sim = af.Simulation(root="data/Dataset", name=name)
    # free-stream static pressure (normalised by 0.5 U_inf^2), from the upstream inlet nodes
    up = sim.position[:, 0] < sim.position[:, 0].min() + 0.05
    p_inf = float(sim.pressure[up].mean() / (0.5 * sim.inlet_velocity**2))
    for x in STATIONS:
        for side, extrado in (("suction", True), ("pressure", False)):
            y, u, v, p, _ = sim.boundary_layer(x, y=LINE, extrado=extrado, direction="vertical",
                                               local_frame=True, reference=True, resolution=3000)
            y = np.abs(y)
            if not extrado:      # airfrans' local frame flips the tangent on the lower side
                u = -u
            # total pressure / (0.5 rho U_inf^2): constant outside the boundary layer
            cp0 = p + u**2 + v**2
            cp0_inf = 1.0 + p_inf
            delta = float(y[np.argmax(cp0 >= 0.99 * cp0_inf)]) if (cp0 >= 0.99 * cp0_inf).any() else np.inf
            reversed_flow = bool((u[1:30] < 0).any())
            rows.append(dict(name=name, aoa=meta.loc[name, "aoa_deg"], re=meta.loc[name, "reynolds"],
                             x=x, side=side, delta99=delta, near_separation=reversed_flow,
                             hits_line_end=delta > 0.95 * LINE))
bl = pd.DataFrame(rows)
bl["aoa_bin"] = pd.cut(bl.aoa, [-5, 0, 5, 10, 13, 15])

# region coverage on the same simulations
cov = []
for name in pick:
    arr = np.asarray(cache.load(name))
    for delta in regions.BL_SENSITIVITY:
        r = regions.assign_from_array(arr, bl_delta=delta)
        cov.append(dict(name=name, bl_delta=delta, **{
            n: float((r == k).mean() * 100) for k, n in enumerate(regions.REGION_NAMES)},
            **{f"n_{n}": int((r == k).sum()) for k, n in enumerate(regions.REGION_NAMES)}))
cov = pd.DataFrame(cov)

out = ["# Region calibration (training simulations only)\n",
       f"{len(pick)} training simulations, angle of attack {meta.loc[pick, 'aoa_deg'].min():.1f}° "
       f"to {meta.loc[pick, 'aoa_deg'].max():.1f}°. delta_99 from vertical wall profiles "
       f"(line length {LINE} m; edge = total pressure back to 99% of free stream).\n",
       "## Boundary-layer thickness delta_99 (m): median [max]\n"]
tab = bl.groupby(["side", "x"]).delta99.agg(["median", "max"]).unstack("side")
out.append(tab.to_markdown(floatfmt=".4f"))
out += ["", "### Suction side by angle of attack, x = 0.9 and 0.97 (m)\n"]
s = bl[(bl.side == "suction") & (bl.x >= 0.9)]
out.append(s.groupby(["aoa_bin", "x"], observed=True).delta99.agg(["median", "max", "count"])
           .unstack("x").to_markdown(floatfmt=".4f"))
out += ["",
        f"Profiles with reversed flow next to the wall (separation): "
        f"{int(bl.near_separation.sum())} of {len(bl)}; "
        f"profiles where delta_99 reached the end of the line: {int(bl.hits_line_end.sum())}\n",
        "Share of profiles whose delta_99 fits inside each cut-off:\n",
        "| cut-off | all profiles | suction side, x >= 0.9 |", "|---|---|---|"]
for d in regions.BL_SENSITIVITY:
    out.append(f"| {d} m | {(bl.delta99 <= d).mean()*100:.0f}% | {(s.delta99 <= d).mean()*100:.0f}% |")
out += ["", "## Region sizes (% of mesh nodes; mean over the same simulations)\n"]
out.append(cov.groupby("bl_delta")[list(regions.REGION_NAMES)].mean().to_markdown(floatfmt=".2f"))
out += ["", "Minimum node count per region in any one simulation (main cut-off 0.02 m):  ",
        ", ".join(f"{n} {cov[cov.bl_delta == 0.02][f'n_{n}'].min():,}" for n in regions.REGION_NAMES)]
open("reports/region_calibration.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))

# figure: nu_t near the airfoil for the steepest training case, with region boundaries
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

name = meta.loc[pick].aoa_deg.idxmax()
arr = np.asarray(cache.load(name))
r = regions.assign_from_array(arr)
fig, ax = plt.subplots(1, 2, figsize=(14, 4.6))
box = (arr[:, 0] > -0.2) & (arr[:, 0] < 2.0) & (np.abs(arr[:, 1]) < 0.5)
sc = ax[0].scatter(arr[box, 0], arr[box, 1], c=np.log10(arr[box, 10] + 1e-7), s=0.3, cmap="viridis")
fig.colorbar(sc, ax=ax[0], label="log10 nu_t")
ax[0].set(title=f"nu_t, training case at {meta.loc[name, 'aoa_deg']:.1f}°", aspect="equal")
cols = np.array(["#d1495b", "#edae49", "#2a6f97", "#d9dde2"])
ax[1].scatter(arr[box, 0], arr[box, 1], c=cols[r[box]], s=0.3)
for k, n in enumerate(regions.REGION_NAMES):
    ax[1].scatter([], [], c=cols[k], s=25, label=n)
ax[1].legend(frameon=False, loc="lower left", fontsize=8)
ax[1].set(title="Regions (priority TE > BL 0.02 m > wake > far field)", aspect="equal")
fig.tight_layout()
fig.savefig("reports/region_calibration.png", dpi=130)
