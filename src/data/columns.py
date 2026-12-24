"""Column layout of a cached simulation array, identical to ``airfrans.dataset.load``.

Each simulation is an (N, 12) float32 array, one row per mesh node.
"""
X, Y, UIN_X, UIN_Y, DIST, NX, NY, UX, UY, P, NUT, SURF = range(12)

POS = [X, Y]
INLET = [UIN_X, UIN_Y]
NORMALS = [NX, NY]
INPUTS = [X, Y, UIN_X, UIN_Y, DIST, NX, NY]   # the 7 AirfRANS input features
TARGETS = [UX, UY, P, NUT]                    # ux, uy, p / rho, nu_t
TARGET_NAMES = ["ux", "uy", "p", "nut"]
