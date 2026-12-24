"""Geometry representations (thesis Section 3.1) and the ablation variants (Section 3.2).

Every representation receives the same per-node inputs: coordinates + inlet velocity.
They differ only in the extra geometric information below. The encoder name is a label
for the model code; the data pipeline only decides features and edges.

  representation   extra node features   edges                          encoder
  baseline         -                     -                              pointwise MLP
  sdf              distance to airfoil   -                              neural-field MLP
  point_cloud      surface normals       - (global pooling in model)    PointNet
  mesh_graph       -                     radius graph, r=5 cm, <=64 nbr  message passing
  abl_none         -                     -                              PointNet  (ablation a)
  abl_normals      surface normals       -                              PointNet  (ablation b = point_cloud)
  abl_dist         distance to airfoil   -                              PointNet  (ablation c)
  abl_both         distance + normals    -                              PointNet  (ablation d)
"""
from dataclasses import dataclass, field

import torch

from . import columns as C

GEOM_FEATURES = {"dist": [C.DIST], "normals": C.NORMALS}


@dataclass(frozen=True)
class Representation:
    name: str
    encoder: str
    geom: tuple = ()            # keys of GEOM_FEATURES, in order
    graph: bool = False
    radius: float = 0.05        # metres (AirfRANS setting)
    max_neighbors: int = 64

    @property
    def node_columns(self):
        cols = C.POS + C.INLET
        for g in self.geom:
            cols = cols + GEOM_FEATURES[g]
        return cols

    @property
    def in_dim(self):
        return len(self.node_columns)

    @property
    def edge_dim(self):
        return 3 if self.graph else 0   # dx, dy, |d|  (scaled by the radius)


REPRESENTATIONS = {r.name: r for r in [
    Representation("baseline", "pointwise_mlp"),
    Representation("sdf", "neural_field", geom=("dist",)),
    Representation("point_cloud", "pointnet", geom=("normals",)),
    Representation("mesh_graph", "graph", graph=True),
    Representation("abl_none", "pointnet"),
    Representation("abl_normals", "pointnet", geom=("normals",)),
    Representation("abl_dist", "pointnet", geom=("dist",)),
    Representation("abl_both", "pointnet", geom=("dist", "normals")),
]}

MAIN = ["baseline", "sdf", "point_cloud", "mesh_graph"]
ABLATION = ["abl_none", "abl_normals", "abl_dist", "abl_both"]


def get(name):
    return REPRESENTATIONS[name]


def attach_graph(batch, rep):
    """Build the radius graph on the batch's device (call after moving to GPU).

    Edge features are the relative displacement and distance, divided by the radius so
    they lie in [-1, 1]. Uses raw positions in metres (``batch.pos``), not normalised ones.
    Returns the batch; adds ``edge_index`` and ``edge_attr``.
    """
    if not rep.graph:
        return batch
    from torch_geometric.nn import radius_graph
    b = getattr(batch, "batch", None)
    ei = radius_graph(batch.pos, r=rep.radius, batch=b,
                      max_num_neighbors=rep.max_neighbors, loop=False)
    d = batch.pos[ei[0]] - batch.pos[ei[1]]          # source - target
    batch.edge_index = ei
    batch.edge_attr = torch.cat([d, d.norm(dim=1, keepdim=True)], dim=1) / rep.radius
    return batch
