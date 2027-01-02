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

## Model size, tuning grid and run order (2026-12-24, before any tuning run)

Parameter target 75,000 (±10%); tuning grid depth {2, 4, 6} × learning rate {3e-4, 1e-3, 3e-3}, 50 epochs, seed 0, unseen-shape train/val; selection by lowest validation loss, applied by script; run order and timing protocol (configs/protocol.md Sections 4–5). Recorded before any tuning or main run; the queue was checked end to end on a smoke test only (6 training simulations, 2–3 epochs, no test simulations).

| file | sha256 |
|---|---|
| `configs/protocol.md` | `36dcaaaa8ab2308ffad51cda42640ddaa4ac2017eabcee077711178bf141e541` |
| `src/runplan.py` | `2eb39c01bf2b63a35101f75d898d0c7597baa59cd57bfe9cc720d66a22cac829` |
| `src/train.py` | `398e1f5626f88d35e988a396d0aa4de8fc339336c1b96580346b7328fd51caa5` |
| `scripts/run_queue.py` | `95b7f1e4bfd6b6bcaaec6e96e0c27b4805200ba3104120eef7410ddfad22f315` |
| `scripts/run_timing.py` | `a20ff61bf29890c429a2506e073c23fc7bf0860a61150f29cd446dfe655e85eb` |

## Amendment 3 (2026-12-24): compiled training

Files after Amendment 3 (evidence: reports/compile_check.md):

| file | sha256 |
|---|---|
| `configs/protocol.md` | `4266c5786fe17d6cb75a53e0af25dbfecbed96f31d7ba245ecee6665a42ae93f` |
| `src/train.py` | `89b8db7e43ccd597b02321def36fc4d328263b11cc081bf4dd724093866b4049` |
| `src/models/surrogates.py` | `dbf679efce2076e780a33c8b5d9e7ce924ffe641c45b1a08282857d278cb544d` |
| `src/runplan.py` | `36079b3bf315fb41b12b208725975657c29ee9260b1e15dccb8617fe58797ff0` |
| `reports/compile_check.md` | `82015ea3ec49ffeae256bd9accbc92a9aca9750ea5227f4d056550fef8351a3a` |

## Amendment 4 (2026-12-27): validation memory leak; RQ3 training cost

| file | sha256 |
|---|---|
| `configs/protocol.md` | `ef283278bac93a2913ebe13bda5a51411449e955ba968409bcdddbff5cf22258` |
| `src/train.py` | `03b3c951b02ad4498815890b6e3fcd989def7112ab1ddc173e2e9783aadbc6df` |
| `scripts/run_timing.py` | `0a4719545025830a6c979ab7bee457814e206ec1963c4a694ca2d25e5797a3a3` |
| `scripts/run_queue.py` | `486a8109bc8d0afdc2c5c5b1e8299f73821e68b01d77fa2f8cab6f0c94551f83` |
| `reports/tuning.md` | `a1f53b2c40ffcd85c8d1ad306ef2c17c25dfbf6e6d9c6b416a8704caec378be2` |

## Amendment 5 (2026-12-27): post-hoc drag split (supporting only)

Primary metrics unchanged; re-evaluation of the 63 finished non-graph runs reproduced every original column exactly (evidence: reports/reevaluation.md).

| file | sha256 |
|---|---|
| `configs/protocol.md` | `c07c06cb5efaa41971641b593868fc5a68f8e78594d3c82497f1aad9e45e44d2` |
| `src/eval/metrics.py` | `a98598ee0102f3094d8ed94b86c258ab4ca2c869d4fda7b9c35851903dcbf027` |
| `src/eval/forces.py` | `331d97ab3731bae677c222a04015f169b07da8156382997ea89593dc8bb28271` |
| `src/eval/evaluate.py` | `737c631a833f6896b80eb1af8f8bf561a34c4259f81510e267ac8da5243d9743` |
| `scripts/reevaluate.py` | `843de6236b3e958f2fdb12532e00ec78d839f064e17fa7db78f17b8fb4a25b6c` |
| `scripts/analyze.py` | `8634f1f3ea56086900ed7c80abf20775cbebb248485e39d270ca43df0222db8e` |
| `reports/reevaluation.md` | `5beabfc31bca3df20c0c564b8a927bf3e4f745dbf3921cb47b3b2c34a455fdf5` |
| `scripts/near_wall_check.py` | `f67d43d5a29a203d3be1f526823a67e0c61d34735cfc344d8b6d715731ca00f5` |
| `reports/near_wall_check.md` | `4c9533c03a7d4793749baad14766dd61fa0bc10fd3512cfe59b9ef4394a36f64` |
| `reports/near_wall_check.png` | `377f614f3d43dbb3a6834f4524e85963cf4e5ee7896b338ab4ab02a040440fc9` |

## Amendment 6 (2026-12-30): reporting additions (presentation only)

| file | sha256 |
|---|---|
| `configs/protocol.md` | `b28c8420ece60946d4ac9c47862a06b1ae72db4ed537c43a60cb3a4e311908a8` |
| `scripts/analyze.py` | `94d62ae96d3219ee6467fb74f876e1d6c83ec6defa0e8c33d1ba7ec048477e24` |

## Final results (2027-01-01): experiment complete, 78 main runs + timing

| file | sha256 |
|---|---|
| `scripts/analyze.py` | `4cbf82394e375e4a8a1afb2e21f2fa54c20cc01855824a4bbc86a2d65b084b0d` |
| `reports/results.md` | `69fd4d667e0f9596030d3cfa0d4a90657138650b4ad9711489610de0c744b79e` |
| `reports/timing.csv` | `d556f760e82b2b831762a0c9cf20bd5b074feae097bd6f5e3acef71fb38cecde` |
| `reports/results/comparisons_ablation.csv` | `b1c275419342ef0d4cd1d27d93e6d351dff2e7c063ec027a2dbf2f155f0771e2` |
| `reports/results/comparisons_main.csv` | `8c8254fb85ab963c821a47417fa70ae5b533ba71f01d055bfffbf23e3bc3a3c2` |
| `configs/protocol.md` | `99b85f679535cca3524770457f3f865d8986daf7ae3b3dadb020e66f800da279` |
| `scripts/make_figures.py` | `5b8c01cc220bc7badb3423a3db95ffa90b03e361bad40a6549d404038e2934a7` |
| `scripts/check_resume.py` | `8128e59864d8d16bd832cdc1613c8f3f6f1210f755a87645219f7b8db7f9dda8` |
| `reports/resume_check.md` | `786368b693a158470b3067bbb12ca359c4193a6bf5b2823ed6f705c93ef888c9` |
| `reports/results/comparisons_regions.csv` | `a7adcc64f2ed08336dd2847050516e3d943b01190725165f96b9dc399e916724` |
| `reports/results/seed_diagnostics.csv` | `349cd0f10b36431f4e6e6b16e87ae4ab25cc5a535baf2286b0f60406817b875d` |
| `reports/figures/bl_profiles_hard.png` | `a3523f2949f191048f3c2d5965a2b6c4daff5c1de1b0a764ef3238a411ea683a` |
| `reports/figures/bl_profiles_typical.png` | `398e43823e9cd6341739d1f1fbd50e4207cb6794c4f8a6feb634aabc65222547` |
| `reports/figures/fields_hard_cp.png` | `13b9aecaed2fd36bcebe98c5f8a5dc6b614e84485ea9f07e28e3212d0dfa8a61` |
| `reports/figures/fields_hard_ux.png` | `e3445d631450e7eb48d27edd3900869222727d1afc21d78c1259d45c3453e600` |
| `reports/figures/fields_typical_cp.png` | `47f5fb288b29ca7f52ff87aaf4652c039a05ef2af0455ce972e3f5f113d9cbfe` |
| `reports/figures/fields_typical_ux.png` | `f4f31c9faf4a6a2bc9348fe65bc7fc957472f308f1c418ffaf9c0fc56adcfd56` |
| `reports/figures/forces_scatter.png` | `d4c449641ceda4ad815739030d28c1629b8dfbd8636af2cf2ce21730bea790f7` |
| `reports/figures/pareto.png` | `f6289051967b91eb47ef6dd045456380887b2a74739a42f5c596f2952550fc33` |
| `reports/figures/per_seed.png` | `9febfc0f9c7103410f8dcc358b3b109bb0f871895105c2f4abda4a9cf91675c0` |
| `reports/figures/regions.png` | `1b4cf01a2b5c033575437e6bdf7b8945264f0f5dc8bbd77a3cfdec18330080f7` |
| `reports/figures/regions_sensitivity.png` | `8f15a7453cf0998fefcd3a5301c50556af3b9642f6adf0e8cfe859caad7304d7` |
| `reports/figures/surface_hard.png` | `fd4a452a83e702ef7375da9d357bde01eb4bfd61b30b4a6adc6dc2680876523b` |
| `reports/figures/surface_typical.png` | `59e15d130de94a7d8c7d97a04df7cca0d950f8b32f7cc3c9bb84b1e8461c8c7f` |
