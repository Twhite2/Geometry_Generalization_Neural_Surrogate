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

## Evaluation pipeline (2026-12-24)

Built and validated on validation simulations only (reports/eval_check.md: all checks passed), before any model was trained.

| file | sha256 |
|---|---|
| `src/eval/metrics.py` | `8feb0a5ab39df0216adbcebb325c3e5968cd146a5e6eca22f8ba728ace236038` |
| `src/eval/forces.py` | `fdb2e57a1ce76c99d351c627447f8cb1e20264ffcaf490cffcb789a4d2940bb8` |
| `src/eval/predict.py` | `590b39d348a2175111c3e75516cfa4cf0358e3c52974b6ed98761c7152476b5d` |
| `src/eval/evaluate.py` | `a7d7a50a39a5faeee60bf4d283433aa002cbbc6ae519c745a802723c82b3a3c0` |
| `src/eval/stats.py` | `1c1396e995b09a9a61f53b5e134ab94796d55d1376df4e53fa97bd87a977e3e1` |
| `src/eval/profiles.py` | `c6cdd690e81bbce21c67a0184b6ef295070979fe238ad01661d6fe164ee22a58` |
| `reference/reference_coefficients.csv` | `ddecdaeeed618393fa262f82aff7e22340a0c187323a9239fed51208c29b7cc6` |

## Amendment 2 (2026-12-24): absolute error as the primary lift metric

Files changed by Amendment 2 (validation rerun: all 24 checks passed):

| file | sha256 after Amendment 2 |
|---|---|
| `src/eval/evaluate.py` | `ee942a855b02a70d5c2498d422c1b2f0fff3a2573671465981b543aba0450c6f` |
| `configs/protocol.md` | `54be5cddad60fa916cbd5f8bda2eef613b52c1547030a3a4904bf064f8786be6` |
