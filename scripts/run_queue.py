"""Run the whole experiment unattended, in protocol order (src/runplan.py).

  - non-graph models first (tuning, then main runs and ablation, 3 jobs at a time), then the
    graph model (alone), then the timing benchmark (alone, GPU idle);
  - tuning winners are picked automatically by the protocol rule (lowest validation loss);
  - the laptop is kept from sleeping while the queue runs;
  - a crashed job is restarted after a minute and resumes from its last finished epoch
    (up to 5 times); finished jobs are skipped, so the queue can be stopped and started again
    at any time and continues where it was.

Start (from code/), in the background, so closing the terminal doesn't stop it:
  nohup .venv/bin/python scripts/run_queue.py > runs/queue.log 2>&1 &
Watch progress:   .venv/bin/python scripts/progress.py --watch
Stop:             kill <pid shown by progress.py>   (running jobs keep their last epoch)
"""
import argparse
import datetime as dt
import json
import os
import signal
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import runplan as rp  # noqa: E402

POLL_S = 5
RETRY_WAIT_S = 60


def now():
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log(msg):
    print(f"[{now()}] {msg}", flush=True)


class Queue:
    def __init__(self, cfg, args):
        self.cfg, self.args = cfg, args
        self.running = {}     # job id -> (Popen, job, start time, log file)
        self.retries, self.failed = {}, []
        self.waiting = {}     # job id -> earliest restart time
        self.stage = None
        self.state_path = os.path.join(cfg.root, "queue_state.json")
        self.started = time.time()
        self.stopping = False

    # ---------------------------------------------------------------- state for progress.py
    def write_state(self):
        st = dict(pid=os.getpid(), started=self.started, updated=time.time(), stage=self.stage,
                  smoke=self.cfg.smoke, root=self.cfg.root,
                  running={jid: dict(start=t0, log=lf)
                           for jid, (_, _, t0, lf) in self.running.items()},
                  retries=self.retries, failed=self.failed, finished=False)
        if os.path.exists(self.state_path):
            try:
                with open(self.state_path) as f:
                    old = json.load(f)
                st["history"] = old.get("history", [])
            except Exception:   # noqa: BLE001
                st["history"] = []
        else:
            st["history"] = []
        self._dump(st)

    def _dump(self, st):
        tmp = self.state_path + ".tmp"
        with open(tmp, "w") as f:
            json.dump(st, f, indent=1)
        os.replace(tmp, self.state_path)

    def mark(self, key, value):
        with open(self.state_path) as f:
            st = json.load(f)
        st[key] = value
        self._dump(st)

    # ---------------------------------------------------------------- jobs
    def launch(self, job):
        slots = rp.SLOTS[job.stage]
        workers = self.args.workers_shared if slots > 1 else self.args.workers_alone
        os.makedirs(os.path.join(self.cfg.root, "logs"), exist_ok=True)
        lf = os.path.join(self.cfg.root, "logs", job.id.replace("/", "__") + ".log")
        f = open(lf, "a")
        f.write(f"\n===== {now()} start (attempt {self.retries.get(job.id, 0) + 1}) =====\n")
        f.flush()
        p = subprocess.Popen([sys.executable, "-m", "src.train", *job.train_args(workers)],
                             stdout=f, stderr=subprocess.STDOUT, start_new_session=True)
        self.running[job.id] = (p, job, time.time(), lf)
        log(f"start  {job.stage:10s} {job.id}")

    def poll(self):
        for jid, (p, job, t0, lf) in list(self.running.items()):
            code = p.poll()
            if code is None:
                continue
            del self.running[jid]
            if code == 0 and job.done():
                log(f"done   {job.stage:10s} {jid}  ({(time.time() - t0) / 3600:.2f} h)")
                continue
            if self.stopping:
                continue
            n = self.retries.get(jid, 0) + 1
            self.retries[jid] = n
            if n > self.args.retries:
                self.failed.append(jid)
                log(f"FAILED {jid} after {self.args.retries} retries (exit {code}); see {lf}")
            else:
                self.waiting[jid] = time.time() + RETRY_WAIT_S
                log(f"crash  {jid} (exit {code}); resuming in {RETRY_WAIT_S}s "
                    f"(retry {n}/{self.args.retries})")

    def run_stage(self, key):
        self.stage = key
        jobs = [j for j in rp.plan(self.cfg) if j.stage == key]
        if any(not j.ready for j in jobs):
            raise SystemExit(f"stage {key}: tuning result missing for some model")
        todo = [j for j in jobs if not j.done()]
        log(f"stage {key}: {len(jobs) - len(todo)}/{len(jobs)} already done, "
            f"{len(todo)} to run, {rp.SLOTS[key]} at a time")
        pending = list(todo)
        while (pending or self.running or self.waiting) and not self.stopping:
            self.poll()
            for jid, t in list(self.waiting.items()):
                if time.time() >= t and len(self.running) < rp.SLOTS[key]:
                    del self.waiting[jid]
                    self.launch(next(j for j in todo if j.id == jid))
            while pending and len(self.running) < rp.SLOTS[key]:
                self.launch(pending.pop(0))
            self.write_state()
            time.sleep(POLL_S)
        failed_here = [j.id for j in todo if j.id in self.failed]
        return not failed_here

    def stop(self, *_):
        if self.stopping:
            return
        self.stopping = True
        log("stopping: ending running jobs (each keeps its last finished epoch)")
        for p, _, _, _ in self.running.values():
            try:
                os.killpg(p.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        for p, _, _, _ in self.running.values():
            try:
                p.wait(timeout=60)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL)
        self.running.clear()
        self.waiting.clear()
        self.write_state()
        self.mark("stopped", time.time())
        log("stopped; start the queue again to continue")
        sys.exit(0)

    # ---------------------------------------------------------------- whole experiment
    def run(self):
        signal.signal(signal.SIGTERM, self.stop)
        signal.signal(signal.SIGINT, self.stop)
        self.write_state()
        self.mark("stopped", None)
        for key, title, _ in rp.STAGES:
            if key == "timing":
                self.stage = key
                self.write_state()
                if os.path.exists(self.cfg.timing_out):
                    log("timing: already done")
                    continue
                log("timing benchmark (GPU idle) ...")
                cmd = [sys.executable, "scripts/run_timing.py", "--runs", self.cfg.main_out,
                       "--out", self.cfg.timing_out]
                if self.cfg.smoke:
                    cmd += ["--names-from", "val", "--n-sims", "2"]
                with open(os.path.join(self.cfg.root, "logs", "timing.log"), "a") as f:
                    code = subprocess.call(cmd, stdout=f, stderr=subprocess.STDOUT)
                if code != 0:
                    self.failed.append("timing")
                    log(f"FAILED timing (exit {code})")
                continue
            log(f"===== {title} =====")
            ok = self.run_stage(key)
            if key.startswith("tune"):
                if not ok:
                    log(f"{title}: some trials failed; fix them and restart the queue "
                        "(the tuning choice needs all trials)")
                    break
                reps = rp.SMALL if key == "tune_small" else rp.GRAPH
                for rep in reps:
                    c = rp.select(self.cfg, rep)
                    log(f"chosen for {rep}: depth {c['depth']}, lr {c['lr']:g} "
                        f"(val loss {c['best_val_loss']:.4f}); see {self.cfg.tuning_report}")
            if key == "main_small":
                log("non-graph models finished: their results can be analysed now")
        self.stage = "finished"
        self.write_state()
        self.mark("finished", not self.failed)
        msg = "ALL DONE" if not self.failed else f"finished with failures: {self.failed}"
        log(f"{msg}  ({(time.time() - self.started) / 3600:.1f} h)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="runs")
    ap.add_argument("--smoke", action="store_true",
                    help="tiny end-to-end test of the queue (runs_smoke/queue, no test set)")
    ap.add_argument("--workers-shared", type=int, default=3,
                    help="loader workers per job when 3 jobs share the machine")
    ap.add_argument("--workers-alone", type=int, default=4)
    ap.add_argument("--retries", type=int, default=5)
    args = ap.parse_args()
    if args.smoke and args.root == "runs":
        args.root = "runs_smoke/queue"

    # keep the laptop awake for the whole queue: re-run this script under systemd-inhibit
    if os.environ.get("THESIS_QUEUE_INHIBITED") != "1":
        env = dict(os.environ, THESIS_QUEUE_INHIBITED="1")
        cmd = ["systemd-inhibit", "--what=sleep:idle:handle-lid-switch",
               "--who=thesis experiment", "--why=training queue running",
               sys.executable, *sys.argv]
        os.execvpe("systemd-inhibit", cmd, env)

    os.makedirs(args.root, exist_ok=True)
    cfg = rp.Config(root=args.root, smoke=args.smoke)
    Queue(cfg, args).run()


if __name__ == "__main__":
    main()
