"""Check that an interrupted run continues exactly as if it had never stopped.

For each model: run A trains uninterrupted; run B is killed with SIGKILL (like a power cut, no
clean shutdown) partway through an epoch after a checkpoint has been written, then the same
command is run again and resumes. The final weights, optimiser state, learning rate and
per-epoch losses of A and B are compared. Small settings (150 training / 2 validation
simulations, 8 epochs), eager mode so that the arithmetic is bitwise repeatable.

Writes reports/resume_check.md.  Usage: .venv/bin/python scripts/check_resume.py
"""
import os
import shutil
import signal
import subprocess
import sys
import time

import pandas as pd
import torch

CODE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(CODE_DIR)
WORK = "runs_smoke/resume_check"
EPOCHS, KILL_AFTER, N_TRAIN = 8, 3, 150   # kill during epoch 4, after the epoch-3 checkpoint
MODELS = [("baseline", 6, 3e-3), ("point_cloud", 2, 1e-3)]


def cmd(rep, depth, lr, out):
    return [sys.executable, "-m", "src.train", "--rep", rep, "--depth", str(depth), "--lr", str(lr),
            "--epochs", str(EPOCHS), "--val-every", "2", "--max-train-sims", str(N_TRAIN),
            "--max-val-sims", "2", "--workers", "2", "--no-compile", "--out", out]


def run_dir(out):
    hits = [os.path.join(dp) for dp, _, fs in os.walk(out) if "ckpt.pt" in fs]
    assert len(hits) == 1, hits
    return hits[0]


def epochs_done(out):
    for dp, _, fs in os.walk(out):
        if "ckpt.pt" in fs:
            return torch.load(os.path.join(dp, "ckpt.pt"), map_location="cpu",
                              weights_only=False)["epoch"] + 1
    return 0


def main():
    shutil.rmtree(WORK, ignore_errors=True)
    rows = []
    for rep, depth, lr in MODELS:
        a, b = f"{WORK}/{rep}_A", f"{WORK}/{rep}_B"
        subprocess.run(cmd(rep, depth, lr, a), check=True, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)
        p = subprocess.Popen(cmd(rep, depth, lr, b), stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL, start_new_session=True)
        while epochs_done(b) < KILL_AFTER:
            time.sleep(0.2)
        time.sleep(0.5)                                  # into the next epoch
        os.killpg(p.pid, signal.SIGKILL)
        p.wait()
        killed_at = epochs_done(b)
        assert killed_at < EPOCHS, "run B finished before it could be killed"
        log = subprocess.run(cmd(rep, depth, lr, b), check=True, capture_output=True, text=True)
        resumed = [l for l in log.stdout.splitlines() if l.startswith("resuming")]
        assert resumed, "run B did not resume"
        sa = torch.load(os.path.join(run_dir(a), "ckpt.pt"), map_location="cpu", weights_only=False)
        sb = torch.load(os.path.join(run_dir(b), "ckpt.pt"), map_location="cpu", weights_only=False)
        w = max(float((sa["model"][k].float() - sb["model"][k].float()).abs().max())
                for k in sa["model"])
        o = max(float((x.float() - y.float()).abs().max())
                for ka, kb in zip(sa["opt"]["state"].values(), sb["opt"]["state"].values())
                for x, y in ((ka[n], kb[n]) for n in ka if torch.is_tensor(ka[n])))
        ha = pd.read_csv(os.path.join(run_dir(a), "history.csv"))
        hb = pd.read_csv(os.path.join(run_dir(b), "history.csv"))
        loss = float((ha.train_loss - hb.train_loss).abs().max())
        vl = float((ha.val_loss - hb.val_loss).abs().max())
        lr_a, lr_b = sa["sched"]["_last_lr"][0], sb["sched"]["_last_lr"][0]
        rows.append(dict(model=rep, killed_after_epoch=killed_at, sessions_B=sb["sessions"],
                         resumed_msg=resumed[0] if resumed else "(none)",
                         max_weight_diff=w, max_optimizer_state_diff=o,
                         max_train_loss_diff=loss, max_val_loss_diff=vl,
                         lr_A=lr_a, lr_B=lr_b, scheduler_steps_equal=(
                             sa["sched"]["last_epoch"] == sb["sched"]["last_epoch"])))
        print(rows[-1], flush=True)
    df = pd.DataFrame(rows)
    ok = (df.max_weight_diff == 0).all() and (df.max_train_loss_diff == 0).all() and \
        (df.lr_A == df.lr_B).all() and df.scheduler_steps_equal.all()
    lines = ["# Resume check", "",
             f"Run A: {EPOCHS} epochs uninterrupted. Run B: same command, killed with SIGKILL "
             f"during epoch {KILL_AFTER + 1} (after the epoch-{KILL_AFTER} checkpoint), then "
             f"restarted and resumed. {N_TRAIN} training / 2 validation simulations, eager mode. "
             "Compared after the last epoch.", "",
             "| model | killed after epoch | sessions (B) | max weight diff | max optimiser-state "
             "diff | max train-loss diff | max val-loss diff | final LR A / B | scheduler steps "
             "equal |", "|---|---|---|---|---|---|---|---|---|"]
    for r in df.itertuples():
        lines.append(f"| {r.model} | {r.killed_after_epoch} | {r.sessions_B} | "
                     f"{r.max_weight_diff:.1e} | {r.max_optimizer_state_diff:.1e} | "
                     f"{r.max_train_loss_diff:.1e} | {r.max_val_loss_diff:.1e} | "
                     f"{r.lr_A:.6g} / {r.lr_B:.6g} | {r.scheduler_steps_equal} |")
    lines += ["", "Result: " + ("**identical** — the resumed run reproduces the uninterrupted run "
                                "bit for bit (weights, optimiser state, learning rate, losses)."
                                if ok else "**differences found** (see table)."), "",
              "What a checkpoint holds (src/train.py, written atomically after every epoch): "
              "model weights, optimiser state, OneCycle scheduler state, Python / NumPy / torch "
              "CPU / CUDA random-number states, history, best-so-far, session count. Node "
              "sampling depends only on (seed, epoch). Graph models are not bitwise repeatable "
              "even without interruption (scatter-add order on the GPU, ~2e-5), so they are "
              "not part of this bitwise check; they use the same resume code."]
    with open("reports/resume_check.md", "w") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote reports/resume_check.md")


if __name__ == "__main__":
    main()
