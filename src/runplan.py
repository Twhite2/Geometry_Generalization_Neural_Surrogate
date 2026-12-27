"""The full experiment as a list of training jobs, in run order (protocol Section 4).

Stages:
  1 tune_small  baseline, sdf, point_cloud: depth {2,4,6} x lr {3e-4,1e-3,3e-3}, 50 epochs
  2 main_small  those three on 5 splits x 3 seeds, plus ablation variants a, c, d on
                full + unseen_shape x 3 seeds (variant b = point_cloud); test evaluation
  3 tune_graph  mesh_graph, same grid
  4 main_graph  mesh_graph on 5 splits x 3 seeds; test evaluation
  5 timing      RQ3 benchmark, GPU idle

Shared by scripts/run_queue.py (runs it) and scripts/progress.py (shows how far it is).
"""
import glob
import json
import os
from dataclasses import dataclass, field

import numpy as np

TASKS = ["unseen_shape", "full", "aoa", "reynolds", "scarce"]   # headline splits first
SMALL = ["baseline", "sdf", "point_cloud"]
GRAPH = ["mesh_graph"]
ABLATION = ["abl_none", "abl_dist", "abl_both"]   # variant b is point_cloud itself
ABLATION_TASKS = ["unseen_shape", "full"]
SEEDS = [0, 1, 2]
DEPTHS = [2, 4, 6]
LRS = [3e-4, 1e-3, 3e-3]
TARGET = 75_000
TUNE_EPOCHS, MAIN_EPOCHS = 50, 398

# (key, title, parallel slots)
STAGES = [("tune_small", "Tune baseline, SDF, point cloud", 3),
          ("main_small", "Main runs + ablation (non-graph)", 3),
          ("tune_graph", "Tune graph model", 1),
          ("main_graph", "Main runs, graph model", 1),
          ("timing", "Timing benchmark (RQ3)", 1)]
SLOTS = {k: s for k, _, s in STAGES}

# model-only ms per training step at 75k parameters with torch.compile
# (reports/compile_check.md; depth 6 of the small models extrapolated); used for time
# estimates until real epochs have been measured
PROBE_MS = {"baseline": {2: 5.4, 4: 6.8, 6: 7.5}, "sdf": {2: 5.4, 4: 6.8, 6: 7.5},
            "point_cloud": {2: 5.6, 4: 6.8, 6: 7.5},
            "mesh_graph": {2: 71.3, 4: 101.7, 6: 119.9}}
for _a in ABLATION:
    PROBE_MS[_a] = PROBE_MS["point_cloud"]
OVERHEAD = 1.15          # data loading, validation: added to probe estimates
SHARED_SLOWDOWN = 3.2    # per-job slowdown with 3 jobs sharing the GPU (measured 2026-12-24:
                         # 20.1 s/epoch each vs 8.7 ms x 720 alone; the GPU is the limit)
EVAL_S_PER_SIM = 2.5     # full-mesh prediction + forces per test simulation (estimate)
TIMING_HOURS = 0.4


@dataclass
class Config:
    root: str = "runs"
    smoke: bool = False

    @property
    def tune_out(self):
        return os.path.join(self.root, "tune")

    @property
    def main_out(self):
        return os.path.join(self.root, "main")

    @property
    def chosen_path(self):
        return os.path.join(self.tune_out, "chosen.json")

    @property
    def tuning_report(self):
        return os.path.join(self.root, "tuning.md") if self.smoke else "reports/tuning.md"

    @property
    def timing_out(self):
        return os.path.join(self.root, "timing.csv") if self.smoke else "reports/timing.csv"

    def epochs(self, stage):
        if self.smoke:
            return 2 if stage.startswith("tune") else 3
        return TUNE_EPOCHS if stage.startswith("tune") else MAIN_EPOCHS

    @property
    def extra(self):   # smoke runs: tiny data, never the test set
        return (["--max-train-sims", "6", "--max-val-sims", "2",
                 "--mlflow-db", os.path.join(self.root, "mlruns.db")] if self.smoke else [])


@dataclass
class Job:
    stage: str
    rep: str
    task: str
    seed: int
    depth: int | None
    lr: float | None
    epochs: int
    out: str
    eval_test: bool
    extra: list = field(default_factory=list)

    @property
    def id(self):
        d = "?" if self.depth is None else self.depth
        lr = "?" if self.lr is None else f"{self.lr:g}"
        return f"{self.rep}/{self.task}/d{d}_lr{lr}_s{self.seed}"

    @property
    def ready(self):
        return self.depth is not None and self.lr is not None

    @property
    def run_dir(self):   # same rule as src.train.run_dir
        tag = f"d{self.depth}_p{TARGET // 1000}k_lr{self.lr:g}_e{self.epochs}_s{self.seed}"
        return os.path.join(self.out, self.task, self.rep, tag)

    def train_args(self, workers):
        a = ["--rep", self.rep, "--task", self.task, "--seed", str(self.seed),
             "--depth", str(self.depth), "--lr", f"{self.lr:g}", "--epochs", str(self.epochs),
             "--target-params", str(TARGET), "--out", self.out, "--workers", str(workers),
             "--mlflow"]
        return a + (["--eval-test"] if self.eval_test else []) + self.extra

    def done(self):
        if not self.ready:
            return False
        d = self.run_dir
        return os.path.exists(os.path.join(d, "config.json")) and (
            not self.eval_test or os.path.exists(os.path.join(d, "test_summary.json")))

    def epochs_done(self):
        if not self.ready:
            return 0
        if self.done():
            return self.epochs
        h = os.path.join(self.run_dir, "history.csv")
        if not os.path.exists(h):
            return 0
        with open(h) as f:
            return max(sum(1 for _ in f) - 1, 0)


_SPLITS = None


def split_sizes(task, smoke=False):
    global _SPLITS
    if _SPLITS is None:
        with open("splits/splits.json") as f:
            _SPLITS = json.load(f)["splits"]
    s = _SPLITS[task]
    n_train = min(len(s["train"]), 6) if smoke else len(s["train"])
    return n_train, len(s["test"])


def load_chosen(cfg):
    if os.path.exists(cfg.chosen_path):
        with open(cfg.chosen_path) as f:
            return json.load(f)
    return {}


def plan(cfg):
    """Every training job of the experiment, in run order. Main-run jobs whose tuning has not
    finished yet have depth/lr None."""
    chosen = load_chosen(cfg)
    jobs = []

    def tune(reps, stage):
        for rep in reps:
            for depth in DEPTHS:
                for lr in LRS:
                    jobs.append(Job(stage, rep, "unseen_shape", 0, depth, lr, cfg.epochs(stage),
                                    cfg.tune_out, False, cfg.extra))

    def main(rep, tasks, stage, settings_from=None):
        c = chosen.get(settings_from or rep, {})
        for task in tasks:
            for seed in SEEDS:
                jobs.append(Job(stage, rep, task, seed, c.get("depth"), c.get("lr"),
                                cfg.epochs(stage), cfg.main_out, not cfg.smoke, cfg.extra))

    tune(SMALL, "tune_small")
    for task in TASKS:   # interleave models within a split so each split completes in turn
        for rep in SMALL:
            main(rep, [task], "main_small")
    for rep in ABLATION:
        main(rep, ABLATION_TASKS, "main_small", settings_from="point_cloud")
    tune(GRAPH, "tune_graph")
    for task in TASKS:
        main("mesh_graph", [task], "main_graph")
    return jobs


def select(cfg, rep):
    """Protocol selection rule: lowest best validation loss over the 9 trials."""
    trials = []
    for depth in DEPTHS:
        for lr in LRS:
            j = Job("tune", rep, "unseen_shape", 0, depth, lr, cfg.epochs("tune_x"), cfg.tune_out,
                    False)
            with open(os.path.join(j.run_dir, "config.json")) as f:
                c = json.load(f)
            trials.append(dict(depth=depth, lr=lr, width=c["width"], n_params=c["n_params"],
                               best_val_loss=c["best_val_loss"], best_epoch=c["best_epoch"] + 1,
                               train_hours=c["train_hours"]))
    best = min(trials, key=lambda t: t["best_val_loss"])
    chosen = load_chosen(cfg)
    chosen[rep] = dict(depth=best["depth"], lr=best["lr"], best_val_loss=best["best_val_loss"],
                       trials=trials)
    tmp = cfg.chosen_path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(chosen, f, indent=1)
    os.replace(tmp, cfg.chosen_path)
    write_tuning_report(cfg, chosen)
    return chosen[rep]


def write_tuning_report(cfg, chosen):
    lines = ["# Tuning results", "",
             "Unseen-shape split, train/val only, seed 0, "
             f"{cfg.epochs('tune_x')} epochs per trial. Selection rule (protocol Section 4): "
             "lowest best validation loss. Ablation variants a, c, d use point_cloud's choice.",
             ""]
    for rep, c in chosen.items():
        lines += [f"## {rep}: depth {c['depth']}, learning rate {c['lr']:g}", "",
                  "| depth | lr | width | params | best val loss | at epoch | hours |",
                  "|---|---|---|---|---|---|---|"]
        for t in c["trials"]:
            mark = " **(chosen)**" if (t["depth"], t["lr"]) == (c["depth"], c["lr"]) else ""
            lines.append(f"| {t['depth']} | {t['lr']:g} | {t['width']} | {t['n_params']:,} | "
                         f"{t['best_val_loss']:.4f}{mark} | {t['best_epoch']} | "
                         f"{t['train_hours']:.2f} |")
        lines.append("")
    os.makedirs(os.path.dirname(cfg.tuning_report) or ".", exist_ok=True)
    with open(cfg.tuning_report, "w") as f:
        f.write("\n".join(lines))


# ---------------------------------------------------------------- time estimates

def measured_rates(jobs):
    """Seconds per (simulation x epoch) actually measured, per (rep, depth, stage kind),
    from history.csv (median of the latest epochs, first epoch skipped)."""
    import pandas as pd
    rates = {}
    for j in jobs:
        if not j.ready:
            continue
        h = os.path.join(j.run_dir, "history.csv")
        if not os.path.exists(h):
            continue
        try:
            df = pd.read_csv(h)
        except Exception:   # noqa: BLE001 - file being rewritten
            continue
        if len(df) < 2:
            continue
        n_train, _ = split_sizes(j.task, "--max-train-sims" in j.extra)
        r = float(np.median(df.epoch_s.iloc[1:].tail(10))) / n_train   # latest epochs
        kind = "tune" if j.stage.startswith("tune") else "main"
        rates.setdefault((j.rep, j.depth, kind), []).append(r)
    return {k: float(np.median(v)) for k, v in rates.items()}


def sec_per_sim_epoch(job, rates):
    depth = job.depth if job.depth is not None else 4
    kind = "tune" if job.stage.startswith("tune") else "main"
    for k in (kind, "main", "tune"):   # same stage first (tuning trials of the graph model
        if (job.rep, depth, k) in rates:   # ran partly in the slow memory mode, Amendment 4)
            return rates[(job.rep, depth, k)]
    same_rep = [(d, r) for (rep, d, _), r in rates.items() if rep == job.rep]
    if same_rep:   # scale a measured depth by the probe's depth ratio
        d, r = same_rep[0]
        return r * PROBE_MS[job.rep][depth] / PROBE_MS[job.rep][d]
    slow = SHARED_SLOWDOWN if SLOTS[job.stage] > 1 else 1.0
    return PROBE_MS[job.rep][depth] / 1000 * OVERHEAD * slow


def job_seconds(job, rates, remaining=True):
    """Wall seconds this job needs (in its stage's sharing conditions)."""
    n_train, n_test = split_sizes(job.task, "--max-train-sims" in job.extra)
    ep = job.epochs - (job.epochs_done() if remaining else 0)
    t = ep * n_train * sec_per_sim_epoch(job, rates) * 1.03   # + validation
    if job.eval_test and not (remaining and job.done()):
        t += n_test * EVAL_S_PER_SIM
    return t
