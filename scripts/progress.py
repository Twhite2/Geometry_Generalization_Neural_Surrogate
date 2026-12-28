"""How far the experiment is, and how long it still needs.

  .venv/bin/python scripts/progress.py            # once
  .venv/bin/python scripts/progress.py --watch    # refresh every 30 s (Ctrl+C to leave;
                                                  # the experiment keeps running)

Time estimates use the measured speed of finished epochs (per model and depth); before any
epoch of a model has finished they use the probe timings in reports/model_probe.md.
"""
import argparse
import datetime as dt
import json
import os
import sys
import time

CODE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(CODE_DIR)  # paths in runplan are relative to code/, so it works from any folder
sys.path.insert(0, CODE_DIR)
from src import runplan as rp  # noqa: E402

WIDTH = 40


def bar(frac, width=WIDTH):
    frac = min(max(frac, 0.0), 1.0)
    full = int(frac * width)
    part = " ▏▎▍▌▋▊▉"[int((frac * width - full) * 8)] if full < width else ""
    return "█" * full + part + " " * (width - full - len(part))


def dur(s):
    s = max(int(s), 0)
    d, s = divmod(s, 86400)
    h, s = divmod(s, 3600)
    m = s // 60
    return f"{d}d {h:02d}h {m:02d}m" if d else f"{h}h {m:02d}m"


def when(seconds_from_now):
    t = dt.datetime.now() + dt.timedelta(seconds=seconds_from_now)
    return t.strftime("%a %d %b, %H:%M")


def alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except (OSError, TypeError):
        return False


def report(root, smoke):
    cfg = rp.Config(root=root, smoke=smoke)
    jobs = rp.plan(cfg)
    rates = rp.measured_rates(jobs)
    state = {}
    sp = os.path.join(root, "queue_state.json")
    if os.path.exists(sp):
        with open(sp) as f:
            state = json.load(f)
    running = state.get("running", {})
    pid = state.get("pid")
    up = bool(pid) and alive(pid)

    lines = []
    total_all = done_all = 0.0
    remaining_by_stage = {}
    stage_rows = []
    for key, title, slots in rp.STAGES:
        if key == "timing":
            done = os.path.exists(cfg.timing_out)
            t_total = rp.TIMING_HOURS * 3600
            rem = 0.0 if done else t_total
            stage_rows.append((title, 1 if done else 0, 1, 1.0 if done else 0.0, rem, slots))
            total_all += t_total
            done_all += t_total - rem
            remaining_by_stage[key] = rem
            continue
        sj = [j for j in jobs if j.stage == key]
        full = sum(rp.job_seconds(j, rates, remaining=False) for j in sj)
        rem = sum(rp.job_seconds(j, rates, remaining=True) for j in sj)
        n_done = sum(j.done() for j in sj)
        frac = 1 - rem / full if full else 1.0
        stage_rows.append((title, n_done, len(sj), frac, rem / slots, slots))
        total_all += full / slots
        done_all += (full - rem) / slots
        remaining_by_stage[key] = rem / slots

    remaining = total_all - done_all
    frac_all = done_all / total_all if total_all else 1.0
    started = state.get("started")
    status = ("PAUSED: on battery, resumes by itself when mains power returns"
              if up and state.get("paused_on_battery") else
              "RUNNING" if up else
              "FINISHED" if state.get("finished") is not None and state.get("stage") == "finished"
              else "NOT RUNNING" + (" (stopped)" if state.get("stopped") else ""))
    lines.append(f"Experiment: {status}" + (f"   queue pid {pid}" if up else "") +
                 ("   [SMOKE TEST]" if smoke else ""))
    lines.append("")
    lines.append(f"Overall  {bar(frac_all)} {100 * frac_all:5.1f}%")
    el = f"elapsed {dur(time.time() - started)}   " if started and up else ""
    lines.append(f"         {el}remaining ~{dur(remaining)}"
                 + (f"   finish ~{when(remaining)}" if remaining > 0 else ""))
    lines.append("")
    for (title, n_done, n, frac, rem, slots), (key, _, _) in zip(stage_rows, rp.STAGES):
        cur = "▶" if state.get("stage") == key and up else " "
        tail = "done" if n_done == n else f"~{dur(rem)} left"
        lines.append(f" {cur} {title:34s} {bar(frac, 20)} {n_done:3d}/{n:<3d} {tail}")

    small_left = remaining_by_stage["tune_small"] + remaining_by_stage["main_small"]
    lines.append("")
    if small_left > 0:
        lines.append(f"Non-graph results ready to analyse in ~{dur(small_left)} "
                     f"(~{when(small_left)})")
    else:
        lines.append("Non-graph results are ready to analyse (runs/main, reports/tuning.md)")

    if running:
        lines.append("")
        lines.append("Running now:")
        by_id = {j.id: j for j in jobs}
        for jid, info in running.items():
            j = by_id.get(jid)
            if j is None:
                continue
            e = j.epochs_done()
            left = rp.job_seconds(j, rates, remaining=True)
            lines.append(f"   {jid:40s} {bar(e / j.epochs, 15)} epoch {e:3d}/{j.epochs}  "
                         f"~{dur(left)} left")
    if state.get("failed"):
        lines.append("")
        lines.append(f"FAILED (see {root}/logs): {', '.join(state['failed'])}")
    chosen = rp.load_chosen(cfg)
    if chosen:
        lines.append("")
        lines.append("Tuning choices: " + ", ".join(
            f"{r} d{c['depth']} lr{c['lr']:g}" for r, c in chosen.items()))
    if not rates:
        lines.append("")
        lines.append("(times are estimates from the probe until the first epochs finish)")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="runs")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--watch", action="store_true")
    ap.add_argument("--every", type=int, default=30)
    args = ap.parse_args()
    if args.smoke and args.root == "runs":
        args.root = "runs_smoke/queue"
    if not args.watch:
        print(report(args.root, args.smoke))
        return
    try:
        while True:
            out = report(args.root, args.smoke)
            sys.stdout.write("\033[2J\033[H" + out + f"\n\n(updated {time.strftime('%H:%M:%S')}"
                             f", every {args.every}s; Ctrl+C leaves this view only)\n")
            sys.stdout.flush()
            time.sleep(args.every)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
