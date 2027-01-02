# Resume check

Run A: 8 epochs uninterrupted. Run B: same command, killed with SIGKILL during epoch 4 (after the epoch-3 checkpoint), then restarted and resumed. 150 training / 2 validation simulations, eager mode. Compared after the last epoch.

| model | killed after epoch | sessions (B) | max weight diff | max optimiser-state diff | max train-loss diff | max val-loss diff | final LR A / B | scheduler steps equal |
|---|---|---|---|---|---|---|---|---|
| baseline | 3 | 2 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 5.19225e-07 / 5.19225e-07 | True |
| point_cloud | 3 | 2 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 1.73075e-07 / 1.73075e-07 | True |

Result: **identical** — the resumed run reproduces the uninterrupted run bit for bit (weights, optimiser state, learning rate, losses).

What a checkpoint holds (src/train.py, written atomically after every epoch): model weights, optimiser state, OneCycle scheduler state, Python / NumPy / torch CPU / CUDA random-number states, history, best-so-far, session count. Node sampling depends only on (seed, epoch). Graph models are not bitwise repeatable even without interruption (scatter-add order on the GPU, ~2e-5), so they are not part of this bitwise check; they use the same resume code.
