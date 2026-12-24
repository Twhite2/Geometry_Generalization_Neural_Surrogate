"""Normalisation statistics, computed from training simulations only (thesis Section 3.1).

Inputs and targets are standardised with the node-weighted mean and standard deviation over
all nodes of all training simulations, as in AirfRANS, with ONE deliberate exception:

  Surface normals are left unscaled (mean 0, std 1). They are zero on ~99.4% of nodes, so
  their node-wise standard deviation is ~0.05 and AirfRANS-style standardisation turns the
  unit normals on surface nodes into values up to about +-24. Only the models that receive
  normals (point_cloud, abl_normals, abl_both) would carry that distortion, which would bias
  the very comparison under study. Normals are already unit vectors, so no scaling is needed.
  (Decision 2026-12-24; to be stated in thesis Section 3.1.)

Accumulation is in float64 to avoid cancellation over ~130 million nodes.
"""
import json

import numpy as np
import torch

from . import cache, columns as C

UNSCALED = C.NORMALS  # columns kept as they are


def compute(names, cache_dir=cache.CACHE_DIR):
    cols = C.INPUTS + C.TARGETS
    n, s, ss = 0, np.zeros(len(cols)), np.zeros(len(cols))
    for name in names:
        a = np.asarray(cache.load(name, cache_dir)[:, cols], dtype=np.float64)
        n += len(a)
        s += a.sum(0)
        ss += (a * a).sum(0)
    mean = s / n
    std = np.sqrt(np.maximum(ss / n - mean**2, 0))
    std[std < 1e-8] = 1.0
    full_mean, full_std = np.zeros(12), np.ones(12)
    full_mean[cols], full_std[cols] = mean, std
    full_mean[UNSCALED], full_std[UNSCALED] = 0.0, 1.0
    return dict(mean=full_mean.tolist(), std=full_std.tolist(), n_nodes=int(n),
                n_simulations=len(names), unscaled_columns=list(UNSCALED))


class Normalizer:
    """Holds per-column mean/std for all 12 cache columns (surface flag left as is)."""

    def __init__(self, stats):
        self.mean = torch.tensor(stats["mean"], dtype=torch.float32)
        self.std = torch.tensor(stats["std"], dtype=torch.float32)

    @classmethod
    def from_file(cls, path, task):
        with open(path) as f:
            return cls(json.load(f)[task])

    def norm(self, x, cols):
        return (x - self.mean[cols].to(x.device)) / self.std[cols].to(x.device)

    def denorm(self, x, cols):
        return x * self.std[cols].to(x.device) + self.mean[cols].to(x.device)
