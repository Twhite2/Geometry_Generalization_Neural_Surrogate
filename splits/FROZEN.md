# Frozen before training

Frozen on 2026-12-24, before any model was trained. Any later change must appear under Amendments in configs/protocol.md.

| file | sha256 |
|---|---|
| `splits/splits.json` | `6119bf14f84d82c53b43b086f534ff7da5a1feb604656d6920dfc747493f302e` |
| `splits/normalization.json` | `26084da4dba82c3880553fb812c74b5d5a1d8213781a4772bed106a031be9b56` |
| `src/eval/regions.py` | `cc5f252be4715ee2f0a8297259354a2007eb1465da41f099f3f6b8de8d21cba7` |
| `configs/protocol.md` | `5d088a6d12ac1691f3725755b3cc858202eb54b5eb27eb6025d54bd28ebf0c5c` |
| `data/Dataset/manifest.json` | `3d1320005bcf3d94df80df2bf8338dd6ce6d394c6beafa14849b4ce1de7def13` |

AirfRANS archive `Dataset.zip`: 10,029,067,577 bytes, Last-Modified 2022-08-11.

## Amendment 1 (2026-12-24): 0.08 m boundary-layer sensitivity value

The hashes above are those of the original freeze (commit 727f8ab). Files changed by Amendment 1:

| file | sha256 after Amendment 1 |
|---|---|
| `src/eval/regions.py` | `58f92ad63cd6a0bed87add8bddef970ceb7e502cfa3c3abf9fac75dad52de36d` |
| `configs/protocol.md` | `4045d3ff403b16ad01fc2b7b86c2592f0f5ca0221327d29297c3beec26d1d8e3` |

`splits/splits.json` and `splits/normalization.json` are unchanged.

## Commit IDs after message rewrite (2026-12-24)

Commit messages were rewritten on 2026-12-24 to remove a co-author line. File contents
are byte-identical (same git trees), so all hashes above still hold; only commit IDs changed.
References to `727f8ab` in `configs/protocol.md` mean the freeze commit now listed as `311b26c`.

| original | after rewrite | commit |
|---|---|---|
| `727f8ab` | `311b26c` | Freeze unseen-shape split, normalisation and RQ2 regions |
| `4f04bbe` | `057e56e` | Track src/data |
| `5ceb13d` | `c24d230` | Amendment 1: 0.08 m sensitivity cut-off |
