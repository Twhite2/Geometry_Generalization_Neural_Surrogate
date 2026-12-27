"""Train one surrogate (thesis Section 3.2, AirfRANS training settings).

  Adam, lr 1e-3, OneCycleLR(max_lr = lr, total_steps = (n_train + 1) * epochs), 398 epochs,
  batch size 1, a fresh 32,000-node sample of every simulation each epoch,
  loss = volume MSE + 1 x surface MSE (each the mean over the four normalised fields).
These are the settings of the AirfRANS reference implementation (params.yaml, train.py).

Validation every ``val_every`` epochs (AirfRANS: 10) on a FIXED 32k-node sample of each
validation simulation; the checkpoint with the lowest validation loss is kept (best.pt) as well
as the final one (last.pt).

Interruptions (Ctrl+C, kill, crash, power cut, sleep): the full training state (model,
optimiser, scheduler, epoch, history, best-so-far, RNG states, OOM-fallback flag, MLflow run
id, elapsed time) is written to ckpt.pt at the end of every epoch, atomically and fsync'ed,
with the previous one kept as ckpt_prev.pt. Running the SAME command again resumes from the
last finished epoch; at most one epoch is lost. The node samples depend only on
(seed, epoch, simulation), so the resumed run sees exactly the data an uninterrupted run
would. A finished run is skipped; a run that finished training but not --eval-test only
evaluates. ``--restart`` discards the saved state and starts again.

The test set is never touched unless ``--eval-test`` is given (final runs only; never during
pilots or tuning).

Usage:
  .venv/bin/python -m src.train --rep sdf --task unseen_shape --seed 0 --depth 4
"""
import argparse
import copy
import json
import os
import random
import subprocess
import time

import numpy as np
import torch
from torch_geometric.loader import DataLoader

from src.data.dataset import EpochSampler, SampledAirfRANS, load_split
from src.data.normalization import Normalizer
from src.data.representations import attach_graph, get as get_rep
from src.models.surrogates import build, n_params

SURF_WEIGHT = 1.0
VAL_SAMPLE_SEED = 10_000
# arguments that define the run: a resumed run must have been started with the same values
RUN_KEYS = ("rep", "task", "seed", "depth", "target_params", "lr", "epochs", "val_every",
            "max_train_sims", "max_val_sims")


def airfrans_loss(out, y, surf):
    """AirfRANS 'MSE_weighted': mean-over-fields MSE on volume nodes + weight x same on surface."""
    se = (out - y) ** 2
    vol = se[~surf].mean(0)
    sur = se[surf].mean(0) if surf.any() else torch.zeros_like(vol)
    return vol.mean() + SURF_WEIGHT * sur.mean(), vol.detach(), sur.detach()


def git_commit():
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True,
                               text=True, check=True).stdout.strip()
    except Exception:
        return "unknown"


def seed_everything(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


@torch.no_grad()
def validate(model, batches, rep, dev):
    model.eval()
    tot, vol, sur = 0.0, torch.zeros(4), torch.zeros(4)
    for b in batches:
        # copy first: PyG's Data.to() moves the stored batch IN PLACE, which would leave every
        # validation sample and its radius graph (~1.66M edges) on the GPU after the first
        # validation (~4 GB for 80 samples; made the depth-6 graph model run out of memory)
        b = attach_graph(copy.copy(b).to(dev), rep)
        loss, v, s = airfrans_loss(model(b), b.y, b.surf)
        tot += loss.item()
        vol += v.cpu()
        sur += s.cpu()
    model.train()
    n = len(batches)
    return tot / n, (vol / n).tolist(), (sur / n).tolist()


def atomic_save(obj, path):
    """Write to a temporary file, fsync, then rename: a crash or power cut mid-write leaves the
    previous file intact instead of a truncated one."""
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        torch.save(obj, f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def save_state(out, state):
    ck = os.path.join(out, "ckpt.pt")
    if os.path.exists(ck):
        os.replace(ck, os.path.join(out, "ckpt_prev.pt"))
    atomic_save(state, ck)


def load_state(out):
    """Latest readable training state, or None. Falls back to ckpt_prev.pt if ckpt.pt is
    unreadable."""
    for name in ("ckpt.pt", "ckpt_prev.pt"):
        path = os.path.join(out, name)
        if os.path.exists(path):
            try:
                return torch.load(path, map_location="cpu", weights_only=False)
            except Exception as e:   # noqa: BLE001 - any unreadable file: try the older one
                print(f"warning: could not read {path} ({e}); trying the previous one")
    return None


def rng_state():
    return dict(python=random.getstate(), numpy=np.random.get_state(),
                torch=torch.get_rng_state(), cuda=torch.cuda.get_rng_state_all())


def set_rng_state(st):
    random.setstate(st["python"])
    np.random.set_state(st["numpy"])
    torch.set_rng_state(st["torch"])
    torch.cuda.set_rng_state_all(st["cuda"])


class Tracker:
    """MLflow logging that can never stop training: several jobs share one SQLite store, so a
    locked database or any other tracking error is reported and skipped."""

    def __init__(self, enabled, db):
        self.on, self.db, self.run_id = enabled, db, None

    def _call(self, what, fn):
        if not self.on:
            return
        try:
            fn()
        except Exception as e:   # noqa: BLE001
            print(f"warning: MLflow {what} failed ({type(e).__name__}: {e}); training goes on",
                  flush=True)

    def start(self, task, name, params, run_id=None):
        def go():
            import mlflow
            mlflow.set_tracking_uri(f"sqlite:///{self.db}")
            mlflow.set_experiment(task)
            if run_id is not None:
                mlflow.start_run(run_id=run_id)
            else:
                mlflow.start_run(run_name=name)
                mlflow.log_params(params)
            self.run_id = mlflow.active_run().info.run_id
        self.run_id = run_id
        self._call("start", go)

    def metrics(self, values, step=None):
        self._call("log", lambda: __import__("mlflow").log_metrics(values, step=step))

    def end(self):
        self._call("end", lambda: __import__("mlflow").end_run())


def run_dir(args):
    tag = f"d{args.depth}_p{args.target_params // 1000}k_lr{args.lr:g}_e{args.epochs}_s{args.seed}"
    return os.path.join(args.out, args.task, args.rep, tag)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--rep", required=True)
    ap.add_argument("--task", default="unseen_shape")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--depth", type=int, default=4)
    ap.add_argument("--target-params", type=int, default=75_000)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--epochs", type=int, default=398)
    ap.add_argument("--val-every", type=int, default=10)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--max-train-sims", type=int, default=None, help="smoke tests only")
    ap.add_argument("--max-val-sims", type=int, default=None, help="smoke tests only")
    ap.add_argument("--out", default="runs")
    ap.add_argument("--mlflow", action="store_true", help="log to the local MLflow store")
    ap.add_argument("--mlflow-db", default="mlruns.db")
    ap.add_argument("--eval-test", action="store_true", help="FINAL RUNS ONLY: evaluate on test")
    ap.add_argument("--no-compile", action="store_true",
                    help="train without torch.compile (default: compiled, same maths)")
    ap.add_argument("--restart", action="store_true",
                    help="discard any saved state of this run and train from scratch")
    args = ap.parse_args(argv)

    dev = "cuda"
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    seed_everything(args.seed)
    rep = get_rep(args.rep)
    split = load_split(args.task)
    train_names = split["train"][: args.max_train_sims]
    val_names = split["val"][: args.max_val_sims]
    normz = Normalizer.from_file("splits/normalization.json", args.task)
    out = run_dir(args)
    os.makedirs(out, exist_ok=True)

    state = None
    if args.restart:
        for name in ("ckpt.pt", "ckpt_prev.pt", "config.json", "history.csv", "best.pt",
                     "last.pt", "test_per_sim.csv", "test_summary.json"):
            if os.path.exists(os.path.join(out, name)):
                os.remove(os.path.join(out, name))
    else:
        state = load_state(out)
    if state is not None:
        saved = {k: state["args"].get(k) for k in RUN_KEYS}
        now = {k: vars(args)[k] for k in RUN_KEYS}
        if saved != now:
            diff = {k: (saved[k], now[k]) for k in RUN_KEYS if saved[k] != now[k]}
            raise SystemExit(f"{out} holds a run started with different settings {diff} "
                             "(saved, now); use the original command, or --restart")
        done_training = state["epoch"] + 1 >= args.epochs
        if done_training and (not args.eval_test
                              or os.path.exists(os.path.join(out, "test_summary.json"))):
            print(f"already finished: {out}")
            return out

    model = build(rep, args.depth, args.target_params, seed=args.seed).to(dev).train()
    if rep.graph:   # try the faster path first; switch to checkpointing only on OOM
        for blk in model.core.blocks:
            blk.use_checkpoint = False
    opt = torch.optim.Adam(model.parameters(), lr=args.lr)
    total_steps = (len(train_names) + 1) * args.epochs
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=args.lr, total_steps=total_steps)

    train_ds = SampledAirfRANS(train_names, rep, normz, seed=args.seed)
    val_batches = [SampledAirfRANS(val_names, rep, normz, seed=VAL_SAMPLE_SEED)[i]
                   for i in range(len(val_names))]
    # spawn (not fork): forking a process that already holds CUDA and MLflow threads can
    # deadlock; persistent workers + EpochSampler keep a fresh node sample every epoch
    sampler = EpochSampler(len(train_ds), seed=args.seed)
    loader = DataLoader(train_ds, batch_size=1, sampler=sampler, num_workers=args.workers,
                        pin_memory=True, persistent_workers=args.workers > 0,
                        multiprocessing_context="spawn" if args.workers > 0 else None,
                        prefetch_factor=4 if args.workers > 0 else None)

    config = dict(vars(args), width=model.h, n_params=n_params(model),
                  n_params_core=n_params(model, "core"), encoder=rep.encoder,
                  in_dim=rep.in_dim, n_train=len(train_names), n_val=len(val_names),
                  total_steps=total_steps, surf_weight=SURF_WEIGHT, git_commit=git_commit(),
                  gpu=torch.cuda.get_device_name(0), torch=torch.__version__, graph_checkpoint=False)

    history, best, start_epoch, hours_before, peak_before, sessions = (
        [], (float("inf"), -1), 0, 0.0, 0.0, 1)
    mlflow_run_id = None
    if state is not None:
        model.load_state_dict(state["model"])
        opt.load_state_dict(state["opt"])
        sched.load_state_dict(state["sched"])
        set_rng_state(state["rng"])
        history, best = state["history"], tuple(state["best"])
        start_epoch = state["epoch"] + 1
        hours_before, peak_before = state["train_hours"], state["peak_gpu_gb"]
        sessions = state["sessions"] + 1
        mlflow_run_id = state.get("mlflow_run_id")
        # memory-saving mode is NOT carried over: each session starts in the fast mode and
        # switches only if it runs out of memory again (same result either way)
        if state["config"].get("graph_checkpoint"):
            print("note: an earlier session used memory-saving mode; trying the fast mode "
                  "again", flush=True)
        print(f"resuming {out} after epoch {start_epoch}/{args.epochs} "
              f"(session {sessions}, {hours_before:.2f} h so far)", flush=True)
    config["sessions"] = sessions
    # torch.compile fuses the many small GPU operations of these small models (1.5-3.9x
    # faster); same float32/TF32 maths: compiled vs eager agree to 1e-7 in full float32,
    # differences under TF32 are TF32 rounding (reports/compile_check.md). The weights stay in
    # `model`, so checkpoints and evaluation (eager, every model) are unaffected.
    fwd = model if args.no_compile else torch.compile(model)
    config["compiled"] = not args.no_compile

    tracker = Tracker(args.mlflow, args.mlflow_db)
    tracker.start(args.task, os.path.relpath(out, args.out),
                  {k: v for k, v in config.items() if k not in ("out", "restart", "sessions")},
                  run_id=mlflow_run_id)
    mlflow_run_id = tracker.run_id

    def write_history():
        import pandas as pd
        pd.DataFrame(history).to_csv(os.path.join(out, "history.csv"), index=False)

    t_start = time.time()
    torch.cuda.reset_peak_memory_stats()
    for epoch in range(start_epoch, args.epochs):
        sampler.set_epoch(epoch)
        t_ep, tot, n = time.time(), 0.0, 0
        for b in loader:
            b = attach_graph(b.to(dev, non_blocking=True), rep)
            oom = False
            try:
                loss, _, _ = airfrans_loss(fwd(b), b.y, b.surf)
                opt.zero_grad(set_to_none=True)
                loss.backward()
            except torch.cuda.OutOfMemoryError:
                if not rep.graph or config["graph_checkpoint"]:
                    raise
                oom = True
            if oom:
                # Retry OUTSIDE the except block: inside it, the failed attempt's tensors are
                # still referenced by the traceback. Same result, less memory: per-edge
                # activations are recomputed in the backward pass from now on.
                loss = None
                opt.zero_grad(set_to_none=True)
                torch.cuda.empty_cache()
                for blk in model.core.blocks:
                    blk.use_checkpoint = True
                config["graph_checkpoint"] = True
                print("graph: out of memory without checkpointing; switched it on", flush=True)
                loss, _, _ = airfrans_loss(fwd(b), b.y, b.surf)
                loss.backward()
            opt.step()
            sched.step()
            tot += loss.item()
            n += 1
        row = dict(epoch=epoch, train_loss=tot / n, lr=sched.get_last_lr()[0],
                   epoch_s=time.time() - t_ep)
        if (epoch + 1) % args.val_every == 0 or epoch == args.epochs - 1:
            vl, vvol, vsur = validate(fwd, val_batches, rep, dev)
            row.update(val_loss=vl, **{f"val_vol_{f}": v for f, v in zip("uvpn", vvol)},
                       **{f"val_surf_{f}": v for f, v in zip("uvpn", vsur)})
            if vl < best[0]:
                best = (vl, epoch)
                atomic_save(model.state_dict(), os.path.join(out, "best.pt"))
        history.append(row)
        tracker.metrics({k: v for k, v in row.items() if k != "epoch"}, step=epoch)
        msg = f"epoch {epoch + 1}/{args.epochs} train {row['train_loss']:.4f}"
        if "val_loss" in row:
            msg += f" val {row['val_loss']:.4f}"
        print(msg + f" ({row['epoch_s']:.0f} s)", flush=True)
        # end-of-epoch state: everything needed to continue exactly from the next epoch
        save_state(out, dict(
            epoch=epoch, args=vars(args), config=config, model=model.state_dict(),
            opt=opt.state_dict(), sched=sched.state_dict(), rng=rng_state(),
            history=history, best=best, sessions=sessions, mlflow_run_id=mlflow_run_id,
            train_hours=hours_before + (time.time() - t_start) / 3600,
            peak_gpu_gb=max(peak_before, torch.cuda.max_memory_allocated() / 2**30)))
        write_history()

    config_path = os.path.join(out, "config.json")
    finished_before = state is not None and start_epoch >= args.epochs
    reuse_config = finished_before and os.path.exists(config_path)
    if reuse_config:   # trained in an earlier session; only evaluate
        with open(config_path) as f:
            config = json.load(f)
    else:   # (also when a crash came between the last checkpoint and config.json)
        atomic_save(model.state_dict(), os.path.join(out, "last.pt"))
        config.update(train_hours=(state["train_hours"] if finished_before else
                                   hours_before + (time.time() - t_start) / 3600),
                      best_val_loss=best[0], best_epoch=best[1],
                      peak_gpu_gb=max(peak_before, torch.cuda.max_memory_allocated() / 2**30))
        write_history()
        with open(config_path + ".tmp", "w") as f:
            json.dump(config, f, indent=1)
        os.replace(config_path + ".tmp", config_path)
    if not reuse_config:
        tracker.metrics(dict(train_hours=config["train_hours"], best_val_loss=best[0],
                                peak_gpu_gb=config["peak_gpu_gb"]))

    if args.eval_test:
        from src.eval import evaluate
        model.load_state_dict(torch.load(os.path.join(out, "best.pt"), map_location=dev))
        model.eval()
        df = evaluate.evaluate_run(model, split["test"], rep, normz, dev, progress=True)
        df.to_csv(os.path.join(out, "test_per_sim.csv"))
        summ = evaluate.summarize(df)
        summ.to_json(os.path.join(out, "test_summary.json"), indent=1)
        tracker.metrics({k: float(v) for k, v in summ.items() if np.isfinite(v)})
    tracker.end()
    print(f"done: {out}  params {config['n_params']:,}  best val {best[0]:.4f} at epoch "
          f"{best[1] + 1}  {config['train_hours']:.2f} h")
    return out


if __name__ == "__main__":
    main()
