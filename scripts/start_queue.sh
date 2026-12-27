#!/usr/bin/env bash
# Start the experiment queue in the background unless it is already running or finished.
# Run at login (~/.config/autostart/thesis-queue.desktop) and safe to run by hand any time:
# the queue's lock file prevents a second copy.
cd "$(dirname "$0")/.." || exit 1
mkdir -p runs
if [ -f runs/queue_state.json ] && grep -q '"stage": "finished"' runs/queue_state.json; then
    echo "experiment already finished; nothing to start"; exit 0
fi
sleep "${START_DELAY_S:-0}"
setsid nohup .venv/bin/python scripts/run_queue.py >> runs/queue.log 2>&1 < /dev/null &
echo "queue started (log: $(pwd)/runs/queue.log)"
