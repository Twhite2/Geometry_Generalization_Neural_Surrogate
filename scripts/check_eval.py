"""Validate the evaluation pipeline on the reference CFD fields (work plan, week 3).

Uses VALIDATION simulations of the unseen-shape split only; no test simulation is opened.
Writes reports/eval_check.md. Exits non-zero if any check fails.

  1. oracle (truth as prediction): field/region errors 0, CD/CL equal the reference, Spearman 1
  2. truth + Gaussian noise sigma (normalised units): MSE ~ sigma^2 everywhere
  3. training-mean predictor: finite, large errors; summaries and gap run
  4. surface Cp/Cf and boundary-layer profiles: oracle equals reference
  5. statistics on synthetic data with a known effect / no effect
  6. timing components with a dummy network, for every representation
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import torch  # noqa: E402

from src.data.dataset import load_split  # noqa: E402
from src.data.normalization import Normalizer  # noqa: E402
from src.data.representations import MAIN, get  # noqa: E402
from src.eval import evaluate, forces, metrics, profiles, stats  # noqa: E402

TASK, N_SIMS, SIGMA = "unseen_shape", 10, 0.1
dev = "cuda" if torch.cuda.is_available() else "cpu"
split = load_split(TASK)
names = split["val"][:N_SIMS]
normz = Normalizer.from_file("splits/normalization.json", TASK)
out, failures = [], []
w = out.append


def check(cond, msg):
    w(f"- {'PASS' if cond else 'FAIL'}: {msg}")
    if not cond:
        failures.append(msg)


w(f"# Evaluation pipeline check\n\n{N_SIMS} validation simulations of the `{TASK}` split "
  f"(no test simulation opened). Device: {dev}.\n")

# 1. oracle -----------------------------------------------------------------
oracle = lambda d: d.y  # noqa: E731
df = evaluate.evaluate_run(oracle, names, "mesh_graph", normz, dev)
s = evaluate.summarize(df)
w("## 1. Oracle (true fields as prediction)\n")
check(df.mse_vol_all.max() < 1e-12, f"volume MSE = 0 (max {df.mse_vol_all.max():.1e})")
check(df.mse_surf_p.max() < 1e-12, f"surface-pressure MSE = 0 (max {df.mse_surf_p.max():.1e})")
rl2 = df[[f"rel_l2_vol_{f}" for f in metrics.FIELDS]].max().max()
check(rl2 < 1e-6, f"relative L2 = 0 up to float32 rounding (max {rl2:.1e})")
reg = df.filter(regex=r"^reg").max().max()
check(reg < 1e-12, f"every regional MSE at every cut-off = 0 (max {reg:.1e})")
for c in ("cd", "cl"):
    e = df[f"{c}_rel_err"].max()
    check(e < 1e-4, f"{c.upper()} from predicted-field path matches AirfRANS reference "
                    f"(max relative difference {e:.1e})")
check(s.spearman_cd > 0.999 and s.spearman_cl > 0.999,
      f"Spearman CD {s.spearman_cd:.4f}, CL {s.spearman_cl:.4f}")
n_nodes = df[[f"n_{r}" for r in ("trailing_edge", "boundary_layer", "wake", "far_field")]].sum(1)
check(bool((n_nodes > 160_000).all()), "regions cover every node (counts sum to the mesh size)")

# 2. noise -------------------------------------------------------------------
gen = torch.Generator(device=dev).manual_seed(0)
noisy = lambda d: d.y + SIGMA * torch.randn(d.y.shape, device=dev, generator=gen)  # noqa: E731
dn = evaluate.evaluate_run(noisy, names, "baseline", normz, dev)
w(f"\n## 2. Truth + Gaussian noise, sigma = {SIGMA} (normalised units)\n")
target = SIGMA**2
vol = dn[[f"mse_vol_{f}" for f in metrics.FIELDS]].mean()
check(bool(np.allclose(vol, target, rtol=0.02)),
      f"volume MSE per field = sigma^2 = {target}: " + ", ".join(f"{k[8:]} {v:.5f}" for k, v in vol.items()))
regm = dn.filter(regex=r"^mse_(trailing_edge|boundary_layer|wake|far_field)_").mean()
check(bool(np.allclose(regm, target, rtol=0.05)),
      f"regional MSE = sigma^2 in all 16 region/field cells (range {regm.min():.5f}–{regm.max():.5f})")
w(f"- info: noise of this size gives mean CD relative error {dn.cd_rel_err.mean():.3f}, "
  f"CL {dn.cl_rel_err.mean():.3f}; Spearman CD {evaluate.summarize(dn).spearman_cd:.3f}")

# 3. mean predictor ----------------------------------------------------------
zero = lambda d: torch.zeros_like(d.y)  # noqa: E731
dz = evaluate.evaluate_run(zero, names, "point_cloud", normz, dev)
sz = evaluate.summarize(dz)
w("\n## 3. Training-mean predictor (no information)\n")
check(np.isfinite(dz.select_dtypes("number")).all().all(), "all metrics finite")
check(sz.mean_mse_vol_all > 0.1, f"volume MSE large: {sz.mean_mse_vol_all:.3f}")
gap = evaluate.generalization_gap(sz, s.replace(0, 1e-30))
check(all(np.isfinite(v) for v in gap.values()), "generalization gap computes")
w(f"- info: by family: " + ", ".join(f"{k[5:]} {v:.3f}" for k, v in sz.items()
                                      if k.startswith("mean_mse_vol_all_")))

# 4. profiles ----------------------------------------------------------------
from src.data import cache, columns as C  # noqa: E402
w("\n## 4. Surface coefficients and boundary-layer profiles\n")
name = names[0]
truth = np.asarray(cache.load(name))[:, C.TARGETS].astype(np.float64)
sp_ref = profiles.surface_profile(forces.load_sim(name))
sp_or = profiles.surface_profile(forces.load_sim(name), truth)
check(np.abs(sp_ref.cp - sp_or.cp).max() < 1e-4 and np.abs(sp_ref.cf - sp_or.cf).max() < 1e-6,
      f"oracle Cp/Cf equal reference (max diff Cp {np.abs(sp_ref.cp - sp_or.cp).max():.1e}, "
      f"Cf {np.abs(sp_ref.cf - sp_or.cf).max():.1e})")
cpmax = sp_ref.loc[sp_ref.cp.idxmax()]
check(abs(cpmax.cp - 1) < 0.05 and cpmax.x < 0.1,
      f"maximum Cp ~ 1 (stagnation point) near the nose: Cp {cpmax.cp:.3f} at x = {cpmax.x:.3f}")
# skin friction: physical check on the least-loaded validation case (attached flow expected)
from src.eval.predict import airfoil_segments  # noqa: E402
meta = pd.read_csv("data/meta.csv").set_index("name")
calm = min(names, key=lambda n: abs(meta.loc[n, "aoa_deg"]))
sim_c = forces.load_sim(calm)
spc = profiles.surface_profile(sim_c)
mid = spc[(spc.x > 0.2) & (spc.x < 0.8)]
check(bool((mid.cf > 0).mean() > 0.95 and 1e-3 < mid.cf.median() < 1e-2),
      f"Cf positive ({(mid.cf > 0).mean()*100:.0f}% of points) and of turbulent magnitude "
      f"(median {mid.cf.median():.4f}) over 20–80% chord at AoA {meta.loc[calm, 'aoa_deg']:.1f}°")
s_, e_ = airfoil_segments(sim_c)
seg = np.linalg.norm(e_ - s_, axis=1)
check(seg.max() < 0.05, f"airfoil connectivity from line cells has no false chords "
                        f"(longest segment {seg.max():.4f} m)")
bl_ref = profiles.boundary_layers(forces.load_sim(name))
bl_or = profiles.boundary_layers(forces.load_sim(name), truth)
check(np.nanmax(np.abs(bl_ref.u_t - bl_or.u_t)) < 1e-3,
      f"oracle boundary-layer profiles equal reference "
      f"(max diff {np.nanmax(np.abs(bl_ref.u_t - bl_or.u_t)):.1e})")

# 5. statistics --------------------------------------------------------------
w("\n## 5. Statistics on synthetic paired errors (n = 200)\n")
rng = np.random.default_rng(1)
base = rng.lognormal(-3, 0.5, 200)
better = base * rng.uniform(0.6, 0.9, 200)
same = base * rng.uniform(0.9, 1.1, 200)
r1 = stats.paired_comparison(better, base)
check(r1["p_value"] < 1e-10 and r1["rank_biserial"] < -0.99 and r1["median_diff_ci_high"] < 0,
      f"clear improvement detected: p {r1['p_value']:.1e}, rank-biserial {r1['rank_biserial']:.2f}, "
      f"median diff CI [{r1['median_diff_ci_low']:.4f}, {r1['median_diff_ci_high']:.4f}]")
r2 = stats.paired_comparison(same, base)
check(r2["p_value"] > 0.05 and r2["rank_biserial_ci_low"] < 0 < r2["rank_biserial_ci_high"],
      f"no effect -> not significant: p {r2['p_value']:.2f}, rank-biserial CI "
      f"[{r2['rank_biserial_ci_low']:.2f}, {r2['rank_biserial_ci_high']:.2f}]")
r3 = stats.paired_comparison(base, base)
check(r3["p_value"] == 1.0 and r3["rank_biserial"] == 0.0, "identical errors -> p = 1, effect 0")
h = stats.holm([0.01, 0.04, 0.03, 0.5])
check(np.allclose(h, [0.04, 0.09, 0.09, 0.5]), f"Holm adjustment correct: {np.round(h, 3).tolist()}")
idx = [f"s{i}" for i in range(200)]
runs = {m: [pd.DataFrame({"mse_vol_all": v * rng.uniform(0.95, 1.05, 200)}, index=idx)
            for _ in range(3)] for m, v in (("A", better), ("B", base), ("C", same))}
cmp = stats.compare_models(stats.seed_average(runs), ["mse_vol_all"], n_boot=500)
sig = dict(zip(cmp.model_a + " vs " + cmp.model_b, cmp.significant))
check(sig["A vs B"] and sig["A vs C"] and not sig["B vs C"],
      f"model comparison with seed averaging + Holm: {sig}")
sp = stats.seed_spread(runs, ["mse_vol_all"])
check(bool((sp.std_across_seeds > 0).all()), "seed spread reported")

# 6. timing ------------------------------------------------------------------
w("\n## 6. Timing with a dummy network (pipeline overhead only, not a real model)\n")
w("| representation | geometry | data | graph | model | forces | end-to-end | speed-up vs OpenFOAM |")
w("|---|---|---|---|---|---|---|---|")
for r in MAIN:
    rep = get(r)
    net = torch.nn.Sequential(torch.nn.Linear(rep.in_dim, 256), torch.nn.GELU(),
                              torch.nn.Linear(256, 4)).to(dev).eval()
    t = evaluate.benchmark_timing(lambda d: net(d.x), names[:3], rep, normz, dev, warmup=1, repeats=3)
    w(f"| {r} | {t['t_geometry']*1e3:.0f} ms | {t['t_data']*1e3:.0f} ms | {t['t_graph']*1e3:.0f} ms | "
      f"{t['t_model']*1e3:.1f} ms | {t['t_forces']*1e3:.0f} ms | {t['t_end_to_end']:.2f} s | "
      f"{t['speedup_vs_openfoam']:.0f}x |")
w(f"\nHardware: {t['gpu']}; {t['cpu']}; torch {t['torch']}. Median of {t['repeats']} repeats "
  f"on {t['n_simulations']} simulations, batch size 1.")

w(f"\n**{'ALL CHECKS PASSED' if not failures else f'{len(failures)} CHECK(S) FAILED'}**")
open("reports/eval_check.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
sys.exit(1 if failures else 0)
