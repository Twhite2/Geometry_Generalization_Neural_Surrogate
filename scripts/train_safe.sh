#!/usr/bin/env bash
# Run one training job safely on the laptop:
#  - stops the laptop from sleeping, idling or suspending on lid close while it runs
#    (system sleep can break the CUDA context and crash the job);
#  - if the job crashes, waits and runs the same command again, which resumes from the last
#    finished epoch (src/train.py keeps ckpt.pt), up to MAX_RETRIES times;
#  - Ctrl+C stops it for good (resume later by running the same command again).
#
# Usage (from code/):
#   scripts/train_safe.sh --rep sdf --task unseen_shape --seed 0 --depth 4
# Everything after the script name goes to src.train unchanged.
set -u
cd "$(dirname "$0")/.."
MAX_RETRIES=${MAX_RETRIES:-5}
WAIT_S=${WAIT_S:-60}

try=0
while true; do
    systemd-inhibit --what=sleep:idle:handle-lid-switch --who="thesis training" \
        --why="training run: $*" .venv/bin/python -m src.train "$@"
    code=$?
    if [ $code -eq 0 ]; then exit 0; fi
    if [ $code -eq 130 ] || [ $code -eq 143 ]; then   # Ctrl+C / kill: stopped on purpose
        echo "stopped (exit $code); run the same command again to resume"; exit $code
    fi
    try=$((try + 1))
    if [ $try -gt "$MAX_RETRIES" ]; then
        echo "failed $MAX_RETRIES times in a row (last exit $code); giving up"; exit $code
    fi
    echo "crashed (exit $code); resuming in ${WAIT_S}s (retry $try/$MAX_RETRIES)"
    sleep "$WAIT_S"
done
