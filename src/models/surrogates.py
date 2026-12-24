"""Neural surrogates (thesis Section 3.2).

Every model = shared encoder -> representation-specific core -> shared decoder.

  encoder  per-node MLP [in_dim, 64, 64]    identical in every model except its input width,
                                            which is set by the representation's node features
  decoder  per-node MLP [64, 64, 4]         identical in every model
  core     64 -> 64, internal width h, depth L, one of:
    neural_field   pointwise residual MLP on [z, Fourier features of the coordinates]
                   (used by sdf; the baseline uses the same core without the distance input)
    pointnet       shared per-point MLP -> max-pool -> global feature concatenated to every
                   point -> per-point MLP   (point_cloud and the ablation variants)
    graph          MeshGraphNets-style encode-process: L message-passing blocks over the radius
                   graph; messages from both nodes' features and the edge geometry (displacement,
                   distance), mean-aggregated, residual node update (mesh_graph)

Size matching: the encoder/decoder are fixed (~8.8k parameters); the core width h is solved
so the total parameter count is within +-10% of a common target (protocol section 4).
LayerNorm, not BatchNorm, is used so predictions do not depend on how a mesh is chunked.
"""
import math

import torch
import torch.nn as nn
import torch.utils.checkpoint

from src.data.representations import get as get_rep

LATENT = 64
FF_FREQS = 32        # Fourier features: 32 random frequencies -> 64 features
FF_SIGMA = 2.0       # std of the frequencies, in normalised-coordinate units (fixed, not tuned)


def mlp(dims, act=nn.GELU, norm_last=False):
    layers = []
    for i, (a, b) in enumerate(zip(dims[:-1], dims[1:])):
        layers.append(nn.Linear(a, b))
        if i < len(dims) - 2:
            layers.append(act())
    if norm_last:
        layers.append(nn.LayerNorm(dims[-1]))
    return nn.Sequential(*layers)


class ResBlock(nn.Module):
    def __init__(self, h):
        super().__init__()
        self.norm = nn.LayerNorm(h)
        self.f = mlp([h, h, h])

    def forward(self, x):
        return x + self.f(self.norm(x))


# ---------------------------------------------------------------- cores ----
class NeuralFieldCore(nn.Module):
    def __init__(self, h, depth, seed=0):
        super().__init__()
        g = torch.Generator().manual_seed(seed)
        self.register_buffer("B", torch.randn(2, FF_FREQS, generator=g) * FF_SIGMA)
        self.inp = nn.Linear(LATENT + 2 * FF_FREQS, h)
        self.blocks = nn.Sequential(*[ResBlock(h) for _ in range(depth)])
        self.out = nn.Sequential(nn.LayerNorm(h), nn.Linear(h, LATENT))

    def forward(self, z, data):
        proj = 2 * math.pi * data.x[:, :2] @ self.B            # normalised x, y
        ff = torch.cat([proj.sin(), proj.cos()], dim=1)
        return self.out(self.blocks(self.inp(torch.cat([z, ff], dim=1))))


class PointNetCore(nn.Module):
    """depth L: L layers before pooling (per point) and L layers after concatenation."""

    def __init__(self, h, depth):
        super().__init__()
        self.local = mlp([LATENT] + [h] * depth)
        self.glob = mlp([h, 2 * h])
        self.after = mlp([3 * h] + [h] * depth)
        self.out = nn.Sequential(nn.GELU(), nn.Linear(h, LATENT))

    def forward(self, z, data):
        from torch_geometric.nn import global_max_pool
        loc = self.local(z)
        batch = getattr(data, "batch", None)
        if batch is None:
            batch = torch.zeros(len(z), dtype=torch.long, device=z.device)
        g = global_max_pool(self.glob(nn.functional.gelu(loc)), batch)   # one vector per shape
        return self.out(self.after(torch.cat([loc, g[batch]], dim=1)))


class GraphBlock(nn.Module):
    """One message-passing step: messages from [x_src, x_dst, edge geometry], mean-aggregated
    at the receiving node, residual node update.

    Memory: a 32k-node sample has ~1.66M edges, so per-edge activations dominate. Edges are
    processed in ``edge_chunks`` slices, each checkpointed (recomputed in the backward pass),
    when training runs out of memory, so peak memory scales with E / edge_chunks; otherwise
    all edges go in one pass. This changes only speed
    and memory, never the result. No persistent edge latent is carried between blocks (the
    simplification of MeshGraphNets that makes the model fit an 8 GB GPU).

    Speed: the message MLP's first layer, Linear([x_src, x_dst, e]), is computed as
    W_src x_src + W_dst x_dst + W_e e, with W_src x and W_dst x evaluated once per NODE and
    then gathered. Same parameters and the same function as the concatenated form, but it
    avoids building a (E, 2h + 3) tensor. Normalisation is applied at the nodes (32k rows,
    in the node update), not to the ~1.66M edge messages: per-edge LayerNorm took ~60% of GPU
    time, with a slow kernel at widths that are not multiples of 8.
    """

    def __init__(self, h, edge_dim=3, edge_chunks=8):
        super().__init__()
        self.w_src = nn.Linear(h, h, bias=False)
        self.w_dst = nn.Linear(h, h)
        self.w_edge = nn.Linear(edge_dim, h, bias=False)
        self.msg_rest = nn.Sequential(nn.GELU(), nn.Linear(h, h))  # no per-edge LayerNorm
        self.node = mlp([2 * h, h, h], norm_last=True)
        self.edge_chunks = edge_chunks
        self.use_checkpoint = True   # False is faster when memory allows; same result

    def _messages(self, a_src, a_dst, ea, src, dst):
        m = self.msg_rest(a_src[src] + a_dst[dst] + self.w_edge(ea))
        return torch.zeros_like(a_src).index_add_(0, dst, m)

    def forward(self, x, edge_attr, src, dst, inv_deg):
        a_src, a_dst = self.w_src(x), self.w_dst(x)          # node-level, then gathered
        if self.training and self.use_checkpoint:
            # memory-saving mode: slices recomputed in the backward pass
            agg = torch.zeros_like(x)
            for sl in torch.arange(len(src), device=src.device).tensor_split(self.edge_chunks):
                agg = agg + torch.utils.checkpoint.checkpoint(
                    self._messages, a_src, a_dst, edge_attr[sl], src[sl], dst[sl],
                    use_reentrant=False)
        else:
            # one pass over all edges: slicing without checkpointing saves no memory (every
            # slice's activations are kept for the backward pass anyway), and the
            # edge-count-dependent slicing makes torch.compile recompile for each sample
            agg = self._messages(a_src, a_dst, edge_attr, src, dst)
        agg = agg * inv_deg                                   # mean over incoming messages
        return x + self.node(torch.cat([x, agg], dim=1))


class GraphCore(nn.Module):
    def __init__(self, h, depth, edge_dim=3, edge_chunks=8):
        super().__init__()
        self.inp = nn.Linear(LATENT, h)
        self.blocks = nn.ModuleList([GraphBlock(h, edge_dim, edge_chunks) for _ in range(depth)])
        self.out = nn.Sequential(nn.LayerNorm(h), nn.Linear(h, LATENT))

    def forward(self, z, data):
        src, dst = data.edge_index
        deg = torch.bincount(dst, minlength=len(z)).clamp(min=1).to(z.dtype)
        inv_deg = (1.0 / deg).unsqueeze(1)                    # isolated nodes: no messages
        x = self.inp(z)
        for blk in self.blocks:
            x = blk(x, data.edge_attr, src, dst, inv_deg)
        return self.out(x)


# ---------------------------------------------------------------- model ----
class Surrogate(nn.Module):
    def __init__(self, rep, h, depth, seed=0):
        super().__init__()
        self.rep = get_rep(rep) if isinstance(rep, str) else rep
        self.h, self.depth = h, depth
        self.encoder = mlp([self.rep.in_dim, LATENT, LATENT])
        if self.rep.encoder in ("neural_field", "pointwise_mlp"):
            self.core = NeuralFieldCore(h, depth, seed=seed)
        elif self.rep.encoder == "pointnet":
            self.core = PointNetCore(h, depth)
        elif self.rep.encoder == "graph":
            self.core = GraphCore(h, depth, edge_dim=self.rep.edge_dim)
        else:
            raise ValueError(self.rep.encoder)
        self.decoder = mlp([LATENT, LATENT, 4])

    def forward(self, data):
        z = nn.functional.gelu(self.encoder(data.x))
        return self.decoder(nn.functional.gelu(self.core(z, data)))


def n_params(model, part=None):
    m = getattr(model, part) if part else model
    return sum(p.numel() for p in m.parameters() if p.requires_grad)


def build(rep, depth, target_params, tol=0.10, seed=0):
    """Smallest-error core width h for the target parameter count; asserts the +-tol band."""
    best = None
    for h in range(4, 1025):
        n = n_params(Surrogate(rep, h, depth))
        err = abs(n - target_params) / target_params
        if best is None or err < best[0]:
            best = (err, h, n)
        if n > target_params * (1 + tol):
            break
    err, h, n = best
    if err > tol:
        raise ValueError(f"{rep}: depth {depth} cannot reach {target_params:,} within {tol:.0%} "
                         f"(closest {n:,} at h={h})")
    torch.manual_seed(seed)
    return Surrogate(rep, h, depth, seed=seed)
