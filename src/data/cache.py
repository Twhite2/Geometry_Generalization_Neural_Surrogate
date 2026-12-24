"""Convert AirfRANS VTU files to one float32 .npy array per simulation.

Reading a VTU takes ~0.3 s, far too slow to do every training step, and the whole dataset
(~8 GB in float32) does not fit comfortably in 14 GB of RAM. Per-simulation .npy files can
be memory-mapped, so a training step only touches the rows it samples.
"""
import os
import os.path as osp

import numpy as np

CACHE_DIR = "data/cache"


def cache_path(name, cache_dir=CACHE_DIR):
    return osp.join(cache_dir, name + ".npy")


def simulation_array(root, name):
    """(N, 12) array in the exact layout of ``airfrans.dataset.load``."""
    import airfrans as af
    sim = af.Simulation(root=root, name=name)
    return np.concatenate([
        sim.position, sim.input_velocity, sim.sdf, sim.normals,
        sim.velocity, sim.pressure, sim.nu_t, sim.surface.reshape(-1, 1),
    ], axis=-1)


def build_one(args):
    root, name, cache_dir = args
    out = cache_path(name, cache_dir)
    if osp.exists(out):
        arr = np.load(out, mmap_mode="r")
        return name, arr.shape[0], int(arr[:, 11].sum()), "kept"
    arr64 = simulation_array(root, name)
    arr = arr64.astype(np.float32)
    # float32 must not lose the boundary-layer geometry: check worst-case rounding
    err_pos = float(np.abs(arr[:, :2] - arr64[:, :2]).max())
    tmp = out + ".tmp.npy"
    np.save(tmp, arr)
    os.replace(tmp, out)
    return name, arr.shape[0], int(arr[:, 11].sum()), f"pos_err={err_pos:.1e}"


def load(name, cache_dir=CACHE_DIR, mmap=True):
    return np.load(cache_path(name, cache_dir), mmap_mode="r" if mmap else None)
