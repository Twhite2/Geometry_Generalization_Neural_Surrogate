"""Training and evaluation datasets.

Training (AirfRANS protocol): every time a simulation is drawn, 32,000 of its mesh nodes
are sampled uniformly at random, so each epoch sees a different subset.

Evaluation (thesis Section 3.4.4): predictions are needed for *every* node of a test mesh,
because the force coefficients are integrated over the full airfoil surface. All nodes are
randomly partitioned into chunks of ~32,000, so the node density (and, for the graph model,
the neighbourhood structure) matches what the model saw in training.

Graphs are *not* built here: CUDA does not belong in DataLoader workers. Move the batch to
the GPU and call ``representations.attach_graph(batch, rep)``.
"""
import json

import numpy as np
import torch
from torch_geometric.data import Data

from . import cache, columns as C
from .normalization import Normalizer
from .representations import get as get_rep

N_SAMPLE = 32_000


def load_split(task, path="splits/splits.json"):
    with open(path) as f:
        return json.load(f)["splits"][task]


def make_data(arr, idx, rep, normalizer, name=None):
    sub = torch.from_numpy(np.asarray(arr[np.sort(idx)], dtype=np.float32))
    return Data(
        x=normalizer.norm(sub[:, rep.node_columns], rep.node_columns),
        y=normalizer.norm(sub[:, C.TARGETS], C.TARGETS),
        pos=sub[:, C.POS].clone(),                 # metres, for graph building
        surf=sub[:, C.SURF].bool(),
        node_idx=torch.from_numpy(np.sort(idx)),   # rows in the full mesh
        name=name,
    )


class SampledAirfRANS(torch.utils.data.Dataset):
    """Training/validation dataset: one random 32k-node sample per access."""

    def __init__(self, names, rep, normalizer, n_sample=N_SAMPLE, seed=0,
                 cache_dir=cache.CACHE_DIR):
        self.names, self.rep, self.norm = list(names), get_rep(rep) if isinstance(rep, str) else rep, normalizer
        self.n_sample, self.seed, self.cache_dir = n_sample, seed, cache_dir
        self.epoch = 0

    def set_epoch(self, epoch):
        """Call once per epoch so every (epoch, simulation) gets its own sample."""
        self.epoch = epoch

    def __len__(self):
        return len(self.names)

    def __getitem__(self, key):
        # key is (epoch, i) when driven by EpochSampler (persistent workers), or a plain index
        epoch, i = key if isinstance(key, tuple) else (self.epoch, key)
        arr = cache.load(self.names[i], self.cache_dir)
        rng = np.random.default_rng((self.seed, epoch, i))
        idx = rng.choice(len(arr), size=min(self.n_sample, len(arr)), replace=False)
        return make_data(arr, idx, self.rep, self.norm, self.names[i])


class EpochSampler(torch.utils.data.Sampler):
    """Shuffles simulations each epoch and passes the epoch to the dataset with every index.

    Lives in the main process, so persistent DataLoader workers (which hold their own copy of
    the dataset) still draw a new node sample every epoch, reproducibly from (seed, epoch, i).
    """

    def __init__(self, n, seed=0):
        self.n, self.seed, self.epoch = n, seed, 0

    def set_epoch(self, epoch):
        self.epoch = epoch

    def __len__(self):
        return self.n

    def __iter__(self):
        perm = np.random.default_rng((self.seed, self.epoch, 7)).permutation(self.n)
        return iter([(self.epoch, int(i)) for i in perm])


def full_mesh_chunks(name, rep, normalizer, chunk=N_SAMPLE, seed=0, cache_dir=cache.CACHE_DIR):
    """Yield Data chunks that together cover every node of one simulation exactly once."""
    rep = get_rep(rep) if isinstance(rep, str) else rep
    arr = cache.load(name, cache_dir)
    perm = np.random.default_rng(seed).permutation(len(arr))
    n_chunks = int(np.ceil(len(arr) / chunk))
    for part in np.array_split(perm, n_chunks):
        yield make_data(arr, part, rep, normalizer, name)
