"""Lift and drag coefficients (thesis Section 3.4.1).

Both predicted and reference coefficients go through the same AirfRANS-library computation:
wall shear stress from the velocity gradient at the wall, pressure force from the surface
pressure, both integrated over the airfoil and projected onto the free-stream direction
(drag) and its normal (lift):  C = F / (0.5 rho U_inf^2 c).
"""
import os

import numpy as np
import pandas as pd

DATA_ROOT = "data/Dataset"
REFERENCE_CSV = "reference/reference_coefficients.csv"


def load_sim(name, root=DATA_ROOT):
    import airfrans as af
    return af.Simulation(root=root, name=name)


def _pack(res):
    (cd, cdp, cdv), (cl, clp, clv) = res
    return dict(cd=float(cd), cd_p=float(cdp), cd_v=float(cdv),
                cl=float(cl), cl_p=float(clp), cl_v=float(clv))


def reference_coefficients(sim):
    return _pack(sim.force_coefficient(reference=True))


def set_fields(sim, fields):
    """Put predicted physical fields (N, 4) = [ux, uy, p/rho, nu_t] into an airfrans Simulation."""
    fields = np.asarray(fields, dtype=np.float64)
    assert fields.shape == (len(sim.position), 4), fields.shape
    sim.velocity = fields[:, 0:2].copy()
    sim.pressure = fields[:, 2:3].copy()
    sim.nu_t = fields[:, 3:4].copy()
    return sim


def predicted_coefficients(sim, fields):
    return _pack(set_fields(sim, fields).force_coefficient(reference=False))


def predicted_coefficients_noslip(sim, fields):
    """Supporting variant (AirfRANS metrics.py convention): velocity and nu_t set to zero on
    the airfoil surface (no-slip) before the forces are computed."""
    f = np.array(fields, dtype=np.float64, copy=True)
    f[sim.surface, 0:2] = 0.0
    f[sim.surface, 3] = 0.0
    return _pack(set_fields(sim, f).force_coefficient(reference=False))


def load_reference(path=REFERENCE_CSV):
    if not os.path.exists(path):
        raise FileNotFoundError(f"{path} missing: run scripts/reference_coefficients.py")
    return pd.read_csv(path).set_index("name")
