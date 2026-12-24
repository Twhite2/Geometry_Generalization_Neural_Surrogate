"""Surface coefficients and boundary-layer profiles for the failure analysis (Section 3.4.3).

surface_profile   -> pressure coefficient Cp and skin-friction coefficient Cf along the airfoil
boundary_layers   -> wall-normal (vertical) velocity and nu_t profiles at chordwise stations

Pass ``fields`` (physical, mesh order) for a prediction, or None for the CFD reference.
"""
import numpy as np
import pandas as pd

from airfrans.naca_generator import camber_line

from . import forces

STATIONS = (0.1, 0.3, 0.6, 0.9)


def _upper_mask(sim):
    naca = np.array([float(v) for v in sim.name.split("_")[4:-1]])
    return sim.airfoil_position[:, 1] > camber_line(naca, sim.airfoil_position[:, 0])[0]


def surface_profile(sim, fields=None):
    from airfrans.reorganize import reorganize
    ref = fields is None
    if not ref:
        forces.set_fields(sim, fields)
        p = sim.pressure
    else:
        p = np.asarray(sim.internal.point_data["p"], dtype=np.float64)[:, None]
    p_af = reorganize(sim.position[sim.surface], sim.airfoil_position, p[sim.surface]).ravel()
    wss = sim.wallshearstress(over_airfoil=True, reference=ref)
    q = 0.5 * float(sim.inlet_velocity) ** 2
    # Tangent from the airfoil's point normals (the .vtp point order is NOT contour order: it
    # has jumps, so neighbouring indices cannot be used). Oriented downstream (t_x >= 0); the
    # sign of Cf is therefore ambiguous only at the very nose, where t_x ~ 0.
    n = np.asarray(sim.airfoil_normals, dtype=np.float64)
    tang = np.stack([n[:, 1], -n[:, 0]], axis=1)
    tang /= np.linalg.norm(tang, axis=1, keepdims=True)
    tang *= np.where(tang[:, :1] < 0, -1.0, 1.0)
    return pd.DataFrame(dict(
        x=sim.airfoil_position[:, 0], y=sim.airfoil_position[:, 1],
        side=np.where(_upper_mask(sim), "upper", "lower"),
        cp=p_af / q, cf=(wss[:, :2] * tang).sum(1) / q))


def boundary_layers(sim, fields=None, stations=STATIONS, height=0.1, resolution=1000):
    ref = fields is None
    if not ref:
        forces.set_fields(sim, fields)
    rows = []
    for x in stations:
        for side, extrado in (("upper", True), ("lower", False)):
            y, u, v, p, nut = sim.boundary_layer(x, y=height, extrado=extrado,
                                                 direction="vertical", local_frame=True,
                                                 reference=ref, resolution=resolution)
            if not extrado:  # airfrans' local frame flips the tangent on the lower side
                u = -u
            rows.append(pd.DataFrame(dict(station=x, side=side, wall_dist=np.abs(y),
                                          u_t=u, u_n=v, nut_over_nu=nut)))
    return pd.concat(rows, ignore_index=True)
