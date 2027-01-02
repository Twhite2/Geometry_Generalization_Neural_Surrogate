# Results

Test sets as frozen in `splits/splits.json`. Each cell: mean over test simulations, then mean ± standard deviation over the 3 training seeds. Primary metrics (protocol Section 5): field MSE = normalised volume MSE averaged over u_x, u_y, p, ν_t; drag relative error; lift absolute error. Statistics: per-simulation errors averaged over seeds, paired two-sided Wilcoxon signed-rank tests, Holm correction over all pairwise comparisons within one metric and split; difference = error(first) − error(second), negative = first model better.

## RQ1: unseen-shape test set (200 airfoils farthest from their NACA family's median shape, stratified by family: 98 four-digit, 102 five-digit; protocol Section 1)

| model | seeds | Field MSE (vol.) | Drag rel. err. | Lift abs. err. | Lift rel. err. | Drag abs. err. | Spearman CD | Spearman CL | CL within 5% |
|---|---|---|---|---|---|---|---|---|---|
| No geometry (baseline) | 3 | 0.4010 ± 0.0041 | 1.9609 ± 0.0878 | 0.1881 ± 0.0144 | 0.4654 ± 0.0777 | 0.0277 ± 0.0019 | -0.284 ± 0.110 | 0.921 ± 0.011 | 0.117 ± 0.014 |
| Distance field (SDF) | 3 | 0.2435 ± 0.0017 | 1.7745 ± 0.0713 | 0.1596 ± 0.0073 | 0.3237 ± 0.0362 | 0.0257 ± 0.0012 | 0.012 ± 0.093 | 0.924 ± 0.007 | 0.180 ± 0.020 |
| Point cloud | 3 | 0.1171 ± 0.0414 | 21.3417 ± 0.2767 | 0.0863 ± 0.0198 | 0.2054 ± 0.0470 | 0.2492 ± 0.0026 | 0.166 ± 0.035 | 0.967 ± 0.027 | 0.403 ± 0.073 |
| Radius graph | 3 | 0.1392 ± 8.74e-04 | 1.1915 ± 0.0561 | 0.1005 ± 0.0096 | 0.2080 ± 0.0168 | 0.0171 ± 8.33e-04 | 0.176 ± 0.049 | 0.966 ± 0.006 | 0.278 ± 0.051 |

## All splits: primary metrics

| Field MSE (vol.) | unseen_shape | full | aoa | reynolds | scarce |
|---|---|---|---|---|---|
| No geometry (baseline) | 0.4010 ± 0.0041 | 0.3261 ± 0.0132 | 1.4171 ± 0.2098 | 0.5089 ± 0.0224 | 0.4952 ± 0.0247 |
| Distance field (SDF) | 0.2435 ± 0.0017 | 0.1497 ± 0.0014 | 1.1667 ± 0.2828 | 0.5221 ± 0.0527 | 0.5031 ± 0.0368 |
| Point cloud | 0.1171 ± 0.0414 | 0.0398 ± 0.0060 | 0.2648 ± 0.1687 | 0.0905 ± 0.0058 | 0.1293 ± 0.0052 |
| Radius graph | 0.1392 ± 8.74e-04 | 0.0688 ± 8.80e-04 | 0.3505 ± 0.0235 | 0.2642 ± 0.1330 | 0.1813 ± 0.0142 |

| Drag rel. err. | unseen_shape | full | aoa | reynolds | scarce |
|---|---|---|---|---|---|
| No geometry (baseline) | 1.9609 ± 0.0878 | 1.5548 ± 0.0770 | 1.6037 ± 0.2176 | 2.7398 ± 0.8313 | 2.1306 ± 0.2212 |
| Distance field (SDF) | 1.7745 ± 0.0713 | 1.4155 ± 0.1985 | 2.1372 ± 0.0717 | 2.9423 ± 0.3620 | 2.3824 ± 0.1837 |
| Point cloud | 21.3417 ± 0.2767 | 20.9765 ± 1.1811 | 17.2718 ± 0.3578 | 22.5782 ± 1.3667 | 24.6953 ± 1.3542 |
| Radius graph | 1.1915 ± 0.0561 | 0.8381 ± 0.0372 | 0.9859 ± 0.3574 | 2.0052 ± 0.5658 | 1.8654 ± 0.7252 |

| Lift abs. err. | unseen_shape | full | aoa | reynolds | scarce |
|---|---|---|---|---|---|
| No geometry (baseline) | 0.1881 ± 0.0144 | 0.1127 ± 0.0013 | 0.2369 ± 0.0387 | 0.2738 ± 0.0571 | 0.1892 ± 0.0359 |
| Distance field (SDF) | 0.1596 ± 0.0073 | 0.0997 ± 0.0060 | 0.2066 ± 0.0634 | 0.2488 ± 0.0153 | 0.2249 ± 0.0249 |
| Point cloud | 0.0863 ± 0.0198 | 0.0451 ± 0.0145 | 0.0566 ± 0.0018 | 0.0869 ± 0.0093 | 0.0951 ± 0.0013 |
| Radius graph | 0.1005 ± 0.0096 | 0.0589 ± 0.0029 | 0.0786 ± 0.0167 | 0.1329 ± 0.0459 | 0.1189 ± 0.0311 |

Supporting: **median** over test simulations (then mean ± sd over seeds). Where mean and median rank two models differently, a few simulations with very large errors drive the mean; the paired tests below follow the typical simulation.

| Field MSE (vol.) (median) | unseen_shape | full | aoa | reynolds | scarce |
|---|---|---|---|---|---|
| No geometry (baseline) | 0.2111 ± 0.0028 | 0.2220 ± 0.0127 | 0.4246 ± 0.0262 | 0.2962 ± 0.0181 | 0.2903 ± 0.0121 |
| Distance field (SDF) | 0.0775 ± 8.02e-04 | 0.0613 ± 0.0020 | 0.2526 ± 0.0377 | 0.2087 ± 0.0357 | 0.3081 ± 0.0304 |
| Point cloud | 0.0360 ± 0.0020 | 0.0295 ± 0.0058 | 0.0482 ± 2.58e-04 | 0.0546 ± 0.0092 | 0.0601 ± 0.0118 |
| Radius graph | 0.0680 ± 0.0013 | 0.0431 ± 5.80e-04 | 0.1076 ± 0.0022 | 0.0949 ± 0.0197 | 0.1021 ± 0.0124 |

| Drag rel. err. (median) | unseen_shape | full | aoa | reynolds | scarce |
|---|---|---|---|---|---|
| No geometry (baseline) | 1.6014 ± 0.1032 | 1.3874 ± 0.1445 | 1.2309 ± 0.2888 | 2.3587 ± 0.8916 | 1.6486 ± 0.2623 |
| Distance field (SDF) | 1.4256 ± 0.0222 | 1.1531 ± 0.1582 | 1.9861 ± 0.0912 | 2.2341 ± 0.3501 | 1.6520 ± 0.1024 |
| Point cloud | 21.0218 ± 0.4346 | 20.8006 ± 1.3415 | 18.3182 ± 0.3213 | 20.1403 ± 0.8416 | 24.2320 ± 1.0609 |
| Radius graph | 0.8564 ± 0.1179 | 0.6901 ± 0.0435 | 0.7535 ± 0.3085 | 1.6528 ± 0.4914 | 1.6001 ± 0.6740 |

| Lift abs. err. (median) | unseen_shape | full | aoa | reynolds | scarce |
|---|---|---|---|---|---|
| No geometry (baseline) | 0.1458 ± 0.0309 | 0.0678 ± 0.0059 | 0.1484 ± 0.0459 | 0.1912 ± 0.0654 | 0.1375 ± 0.0402 |
| Distance field (SDF) | 0.0914 ± 0.0099 | 0.0570 ± 0.0057 | 0.1278 ± 0.0174 | 0.1767 ± 0.0171 | 0.1776 ± 0.0409 |
| Point cloud | 0.0422 ± 0.0071 | 0.0310 ± 0.0067 | 0.0443 ± 0.0013 | 0.0560 ± 0.0025 | 0.0700 ± 0.0155 |
| Radius graph | 0.0529 ± 0.0070 | 0.0414 ± 0.0027 | 0.0558 ± 0.0112 | 0.0859 ± 0.0288 | 0.0846 ± 0.0348 |

## Generalization gap (unseen-shape / full-data test error)

Ratio of run-level mean errors, computed per seed, then mean ± sd over seeds. 1 = no loss on unseen shapes; larger = more degradation.

| model | Field MSE (vol.) | Drag rel. err. | Lift abs. err. | Lift rel. err. | Drag abs. err. |
|---|---|---|---|---|---|
| No geometry (baseline) | 1.23 ± 0.06 | 1.26 ± 0.11 | 1.67 ± 0.13 | 1.56 ± 0.27 | 1.27 ± 0.15 |
| Distance field (SDF) | 1.63 ± 0.03 | 1.27 ± 0.14 | 1.60 ± 0.07 | 1.27 ± 0.18 | 1.28 ± 0.09 |
| Point cloud | 3.00 ± 1.22 | 1.02 ± 0.04 | 2.00 ± 0.64 | 1.40 ± 0.35 | 1.04 ± 0.05 |
| Radius graph | 2.03 ± 0.04 | 1.42 ± 0.10 | 1.71 ± 0.23 | 1.25 ± 0.33 | 1.56 ± 0.10 |

Supporting: absolute increase (unseen-shape − full-data error), per seed, then mean ± sd. A ratio can be large only because the full-data error is small.

| model | Field MSE (vol.) | Drag rel. err. | Lift abs. err. |
|---|---|---|---|
| No geometry (baseline) | 0.0749 ± 0.0154 | 0.4061 ± 0.1608 | 0.0754 ± 0.0147 |
| Distance field (SDF) | 0.0938 ± 0.0030 | 0.3590 ± 0.1714 | 0.0599 ± 0.0052 |
| Point cloud | 0.0773 ± 0.0434 | 0.3652 ± 0.9185 | 0.0412 ± 0.0196 |
| Radius graph | 0.0705 ± 0.0017 | 0.3534 ± 0.0767 | 0.0416 ± 0.0116 |

Per seed, field MSE (vol.): unseen-shape / full-data (ratio).

| model | seed 0 | seed 1 | seed 2 |
|---|---|---|---|
| No geometry (baseline) | 0.4002 / 0.3408 (1.17) | 0.3974 / 0.3223 (1.23) | 0.4055 / 0.3153 (1.29) |
| Distance field (SDF) | 0.2425 / 0.1504 (1.61) | 0.2426 / 0.1505 (1.61) | 0.2454 / 0.1481 (1.66) |
| Point cloud | 0.1649 / 0.0376 (4.38) | 0.0957 / 0.0466 (2.05) | 0.0907 / 0.0351 (2.58) |
| Radius graph | 0.1400 / 0.0683 (2.05) | 0.1383 / 0.0698 (1.98) | 0.1394 / 0.0682 (2.04) |
| a: coordinates + inlet only | 0.1798 / 0.1124 (1.60) | 0.2077 / 0.1148 (1.81) | 0.1793 / 0.1170 (1.53) |
| c: + distance | 0.0666 / 0.0465 (1.43) | 0.0570 / 0.0300 (1.90) | 0.0642 / 0.0314 (2.04) |
| d: + normals + distance | 0.0602 / 0.0126 (4.79) | 0.0613 / 0.0167 (3.66) | 0.0577 / 0.0174 (3.32) |

Per seed, field MSE (vol.) on every split: mean / median over test simulations. A seed whose mean departs from the others while its median does not is driven by a few test simulations.

| split | model | seed 0 | seed 1 | seed 2 |
|---|---|---|---|---|
| unseen_shape | No geometry (baseline) | 0.4002 / 0.2141 | 0.3974 / 0.2106 | 0.4055 / 0.2085 |
| unseen_shape | Distance field (SDF) | 0.2425 / 0.0769 | 0.2426 / 0.0773 | 0.2454 / 0.0784 |
| unseen_shape | Point cloud | 0.1649 / 0.0362 | 0.0957 / 0.0340 | 0.0907 / 0.0379 |
| unseen_shape | Radius graph | 0.1400 / 0.0692 | 0.1383 / 0.0665 | 0.1394 / 0.0682 |
| full | No geometry (baseline) | 0.3408 / 0.2362 | 0.3223 / 0.2182 | 0.3153 / 0.2116 |
| full | Distance field (SDF) | 0.1504 / 0.0625 | 0.1505 / 0.0589 | 0.1481 / 0.0623 |
| full | Point cloud | 0.0376 / 0.0273 | 0.0466 / 0.0360 | 0.0351 / 0.0251 |
| full | Radius graph | 0.0683 / 0.0432 | 0.0698 / 0.0436 | 0.0682 / 0.0424 |
| aoa | No geometry (baseline) | 1.5779 / 0.4548 | 1.1798 / 0.4108 | 1.4936 / 0.4081 |
| aoa | Distance field (SDF) | 0.8791 / 0.2110 | 1.1767 / 0.2623 | 1.4444 / 0.2846 |
| aoa | Point cloud | 0.1824 / 0.0483 | 0.1531 / 0.0479 | 0.4589 / 0.0483 |
| aoa | Radius graph | 0.3384 / 0.1094 | 0.3355 / 0.1082 | 0.3775 / 0.1052 |
| reynolds | No geometry (baseline) | 0.4959 / 0.2785 | 0.4961 / 0.2956 | 0.5347 / 0.3147 |
| reynolds | Distance field (SDF) | 0.5709 / 0.2499 | 0.5292 / 0.1865 | 0.4663 / 0.1897 |
| reynolds | Point cloud | 0.0845 / 0.0524 | 0.0960 / 0.0647 | 0.0910 / 0.0467 |
| reynolds | Radius graph | 0.2241 / 0.0883 | 0.4126 / 0.1170 | 0.1559 / 0.0792 |
| scarce | No geometry (baseline) | 0.5014 / 0.2860 | 0.5162 / 0.3040 | 0.4680 / 0.2809 |
| scarce | Distance field (SDF) | 0.4645 / 0.2738 | 0.5069 / 0.3315 | 0.5378 / 0.3190 |
| scarce | Point cloud | 0.1300 / 0.0662 | 0.1341 / 0.0465 | 0.1239 / 0.0676 |
| scarce | Radius graph | 0.1915 / 0.1145 | 0.1651 / 0.0896 | 0.1874 / 0.1023 |

Radius graph on the Reynolds split, field MSE (vol.) mean / median by Reynolds band (training range 3–5 M). Best validation loss per seed: seed 0 0.0917 (epoch 390, 1 session), seed 1 0.0862 (epoch 390, 3 sessions), seed 2 0.0815 (epoch 390, 1 session). Validation simulations come from the training range, so validation cannot show extrapolation quality. Full numbers: `reports/results/seed_diagnostics.csv`, `reynolds_by_band.csv`, `reynolds_graph_worst.csv`.

| Reynolds band | test sims | seed 0 | seed 1 | seed 2 |
|---|---|---|---|---|
| 2.0–2.5 M | 125 | 0.3169 / 0.0751 | 0.3097 / 0.2123 | 0.0777 / 0.0650 |
| 2.5–3.0 M | 127 | 0.0894 / 0.0445 | 0.1193 / 0.0570 | 0.0514 / 0.0375 |
| 3.0–5.0 M | 2 | 0.0426 / 0.0426 | 0.0436 / 0.0436 | 0.0439 / 0.0439 |
| 5.0–5.5 M | 108 | 0.1431 / 0.0882 | 0.1974 / 0.0943 | 0.1358 / 0.0924 |
| 5.5–6.0 M | 128 | 0.3247 / 0.1766 | 0.9336 / 0.2032 | 0.3254 / 0.2028 |

## Unseen-shape test set by NACA family

| model | family | Field MSE (vol.) | Drag rel. err. | Lift abs. err. |
|---|---|---|---|---|
| No geometry (baseline) | 4-digit | 0.4034 ± 0.0054 | 2.3897 ± 0.1114 | 0.2881 ± 0.0148 |
| No geometry (baseline) | 5-digit | 0.3988 ± 0.0036 | 1.5489 ± 0.1269 | 0.0920 ± 0.0142 |
| Distance field (SDF) | 4-digit | 0.2452 ± 0.0029 | 2.1102 ± 0.1322 | 0.2463 ± 0.0138 |
| Distance field (SDF) | 5-digit | 0.2419 ± 0.0054 | 1.4520 ± 0.1035 | 0.0763 ± 0.0024 |
| Point cloud | 4-digit | 0.1344 ± 0.0778 | 20.5607 ± 0.5702 | 0.1269 ± 0.0370 |
| Point cloud | 5-digit | 0.1004 ± 0.0086 | 22.0921 ± 0.5026 | 0.0473 ± 0.0035 |
| Radius graph | 4-digit | 0.1434 ± 0.0016 | 1.4893 ± 0.0798 | 0.1594 ± 0.0120 |
| Radius graph | 5-digit | 0.1352 ± 0.0019 | 0.9054 ± 0.0337 | 0.0439 ± 0.0082 |

## Pairwise comparisons (Wilcoxon, Holm within metric and split)

### unseen_shape

| metric | comparison | median diff [95% CI] | Hodges–Lehmann [95% CI] | rank-biserial [95% CI] | p (Holm) | significant |
|---|---|---|---|---|---|---|
| Field MSE (vol.) | baseline − sdf | 0.1242 [0.1013, 0.1377] | 0.1345 [0.1172, 0.1541] | 0.97 [0.92, 1.00] | 4.6e-32 | **yes** |
| Field MSE (vol.) | baseline − point_cloud | 0.1736 [0.1478, 0.1854] | 0.1931 [0.1639, 0.2313] | 0.90 [0.82, 0.97] | 8.5e-28 | **yes** |
| Field MSE (vol.) | baseline − mesh_graph | 0.1342 [0.1159, 0.1491] | 0.1554 [0.1331, 0.1838] | 1.00 [1.00, 1.00] | 8.7e-34 | **yes** |
| Field MSE (vol.) | sdf − point_cloud | 0.0318 [0.0207, 0.0454] | 0.0517 [0.0384, 0.0660] | 0.80 [0.69, 0.89] | 4.9e-22 | **yes** |
| Field MSE (vol.) | sdf − mesh_graph | 0.0041 [0.0018, 0.0082] | 0.0124 [0.0059, 0.0265] | 0.39 [0.24, 0.52] | 2.3e-06 | **yes** |
| Field MSE (vol.) | point_cloud − mesh_graph | -0.0229 [-0.0295, -0.0183] | -0.0290 [-0.0364, -0.0226] | -0.69 [-0.81, -0.56] | 4.9e-17 | **yes** |
| Drag rel. err. | baseline − sdf | 0.1742 [0.0505, 0.2561] | 0.1678 [0.0628, 0.2715] | 0.26 [0.10, 0.41] | 0.0015 | **yes** |
| Drag rel. err. | baseline − point_cloud | -20.0139 [-20.9370, -18.2984] | -19.4110 [-20.6732, -18.1426] | -1.00 [-1.00, -1.00] | 8.6e-34 | **yes** |
| Drag rel. err. | baseline − mesh_graph | 0.5758 [0.4656, 0.8463] | 0.7129 [0.5729, 0.8578] | 0.76 [0.66, 0.84] | 5e-20 | **yes** |
| Drag rel. err. | sdf − point_cloud | -20.0511 [-21.2532, -18.5014] | -19.6936 [-20.9298, -18.4707] | -1.00 [-1.00, -1.00] | 8.6e-34 | **yes** |
| Drag rel. err. | sdf − mesh_graph | 0.4487 [0.3234, 0.6048] | 0.5308 [0.4146, 0.6552] | 0.68 [0.57, 0.78] | 1.2e-16 | **yes** |
| Drag rel. err. | point_cloud − mesh_graph | 20.3385 [18.7445, 21.8040] | 20.2428 [19.0087, 21.4400] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Lift abs. err. | baseline − sdf | 0.0133 [0.0069, 0.0244] | 0.0223 [0.0111, 0.0347] | 0.32 [0.17, 0.46] | 0.00021 | **yes** |
| Lift abs. err. | baseline − point_cloud | 0.0852 [0.0662, 0.1054] | 0.0963 [0.0800, 0.1121] | 0.86 [0.79, 0.93] | 1.5e-25 | **yes** |
| Lift abs. err. | baseline − mesh_graph | 0.0657 [0.0571, 0.0770] | 0.0794 [0.0665, 0.0936] | 0.95 [0.91, 0.98] | 9.7e-31 | **yes** |
| Lift abs. err. | sdf − point_cloud | 0.0431 [0.0257, 0.0556] | 0.0522 [0.0397, 0.0669] | 0.68 [0.56, 0.79] | 1.4e-16 | **yes** |
| Lift abs. err. | sdf − mesh_graph | 0.0372 [0.0279, 0.0496] | 0.0456 [0.0375, 0.0543] | 0.88 [0.81, 0.93] | 3.3e-26 | **yes** |
| Lift abs. err. | point_cloud − mesh_graph | -0.0070 [-0.0125, 0.0018] | -0.0085 [-0.0167, -6.91e-04] | -0.17 [-0.33, -0.02] | 0.032 | **yes** † |

† Significant, but the bootstrap interval of the median paired difference includes zero: the test and that interval measure different things. The Hodges–Lehmann estimate and its interval belong to the Wilcoxon test; read these differences as small.

### full

| metric | comparison | median diff [95% CI] | Hodges–Lehmann [95% CI] | rank-biserial [95% CI] | p (Holm) | significant |
|---|---|---|---|---|---|---|
| Field MSE (vol.) | baseline − sdf | 0.1493 [0.1268, 0.1632] | 0.1609 [0.1433, 0.1817] | 0.96 [0.90, 1.00] | 1.5e-31 | **yes** |
| Field MSE (vol.) | baseline − point_cloud | 0.1907 [0.1611, 0.2219] | 0.2225 [0.1919, 0.2562] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Field MSE (vol.) | baseline − mesh_graph | 0.1667 [0.1414, 0.2017] | 0.1976 [0.1691, 0.2291] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Field MSE (vol.) | sdf − point_cloud | 0.0284 [0.0215, 0.0462] | 0.0454 [0.0364, 0.0594] | 0.98 [0.97, 0.99] | 6.8e-33 | **yes** |
| Field MSE (vol.) | sdf − mesh_graph | 0.0108 [0.0066, 0.0152] | 0.0259 [0.0157, 0.0368] | 0.68 [0.57, 0.79] | 7.6e-17 | **yes** |
| Field MSE (vol.) | point_cloud − mesh_graph | -0.0113 [-0.0149, -0.0080] | -0.0169 [-0.0216, -0.0130] | -0.86 [-0.92, -0.79] | 5.5e-26 | **yes** |
| Drag rel. err. | baseline − sdf | 0.1678 [0.0388, 0.2327] | 0.1392 [0.0646, 0.2174] | 0.29 [0.13, 0.44] | 0.00047 | **yes** |
| Drag rel. err. | baseline − point_cloud | -19.5003 [-20.7320, -18.6832] | -19.3472 [-20.5334, -18.1071] | -1.00 [-1.00, -1.00] | 8.6e-34 | **yes** |
| Drag rel. err. | baseline − mesh_graph | 0.5907 [0.4438, 0.7122] | 0.6626 [0.5323, 0.7941] | 0.78 [0.69, 0.86] | 5.1e-21 | **yes** |
| Drag rel. err. | sdf − point_cloud | -19.7815 [-20.9578, -18.8440] | -19.5570 [-20.7008, -18.3092] | -1.00 [-1.00, -1.00] | 8.6e-34 | **yes** |
| Drag rel. err. | sdf − mesh_graph | 0.3404 [0.2510, 0.4646] | 0.4736 [0.3516, 0.6192] | 0.66 [0.55, 0.77] | 9.7e-16 | **yes** |
| Drag rel. err. | point_cloud − mesh_graph | 20.1550 [19.2400, 21.1759] | 20.0290 [18.8351, 21.1701] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Lift abs. err. | baseline − sdf | 0.0107 [0.0054, 0.0155] | 0.0115 [0.0067, 0.0165] | 0.37 [0.23, 0.52] | 9e-06 | **yes** |
| Lift abs. err. | baseline − point_cloud | 0.0339 [0.0282, 0.0395] | 0.0425 [0.0343, 0.0526] | 0.87 [0.80, 0.93] | 5.4e-26 | **yes** |
| Lift abs. err. | baseline − mesh_graph | 0.0333 [0.0224, 0.0448] | 0.0412 [0.0327, 0.0510] | 0.79 [0.70, 0.86] | 2.4e-21 | **yes** |
| Lift abs. err. | sdf − point_cloud | 0.0254 [0.0193, 0.0317] | 0.0318 [0.0245, 0.0403] | 0.72 [0.61, 0.81] | 3.9e-18 | **yes** |
| Lift abs. err. | sdf − mesh_graph | 0.0184 [0.0120, 0.0256] | 0.0273 [0.0201, 0.0346] | 0.75 [0.65, 0.84] | 1.4e-19 | **yes** |
| Lift abs. err. | point_cloud − mesh_graph | -0.0067 [-0.0129, -0.0022] | -0.0082 [-0.0133, -0.0034] | -0.27 [-0.42, -0.11] | 0.001 | **yes** |

### aoa

| metric | comparison | median diff [95% CI] | Hodges–Lehmann [95% CI] | rank-biserial [95% CI] | p (Holm) | significant |
|---|---|---|---|---|---|---|
| Field MSE (vol.) | baseline − sdf | 0.1597 [0.1305, 0.1902] | 0.1937 [0.1659, 0.2270] | 0.95 [0.89, 1.00] | 1.9e-30 | **yes** |
| Field MSE (vol.) | baseline − point_cloud | 0.3502 [0.2529, 0.4810] | 0.5589 [0.4191, 0.8539] | 0.99 [0.97, 1.00] | 1.7e-32 | **yes** |
| Field MSE (vol.) | baseline − mesh_graph | 0.2768 [0.2120, 0.3966] | 0.4885 [0.3508, 0.6851] | 1.00 [0.99, 1.00] | 4.8e-33 | **yes** |
| Field MSE (vol.) | sdf − point_cloud | 0.1796 [0.0863, 0.2333] | 0.3291 [0.2268, 0.6012] | 0.98 [0.94, 1.00] | 4.6e-32 | **yes** |
| Field MSE (vol.) | sdf − mesh_graph | 0.0974 [0.0608, 0.1580] | 0.2667 [0.1609, 0.4180] | 0.98 [0.96, 1.00] | 4.2e-32 | **yes** |
| Field MSE (vol.) | point_cloud − mesh_graph | -0.0405 [-0.0596, -0.0287] | -0.0642 [-0.0829, -0.0496] | -0.91 [-0.98, -0.82] | 2.9e-28 | **yes** |
| Drag rel. err. | baseline − sdf | -0.5422 [-0.7722, -0.2802] | -0.5456 [-0.7422, -0.3451] | -0.42 [-0.55, -0.27] | 4.5e-07 | **yes** |
| Drag rel. err. | baseline − point_cloud | -17.7466 [-19.4086, -9.7245] | -15.0316 [-17.0347, -13.6330] | -1.00 [-1.00, -1.00] | 3.9e-33 | **yes** |
| Drag rel. err. | baseline − mesh_graph | 0.6580 [0.4128, 0.7492] | 0.6040 [0.4556, 0.7505] | 0.61 [0.48, 0.72] | 3.6e-13 | **yes** |
| Drag rel. err. | sdf − point_cloud | -16.3661 [-17.7378, -9.5801] | -14.5574 [-16.6394, -13.0562] | -1.00 [-1.00, -1.00] | 3.9e-33 | **yes** |
| Drag rel. err. | sdf − mesh_graph | 1.1317 [0.9913, 1.3105] | 1.1366 [1.0111, 1.2640] | 0.93 [0.88, 0.97] | 6.2e-29 | **yes** |
| Drag rel. err. | point_cloud − mesh_graph | 18.3196 [10.7776, 19.3188] | 15.6609 [14.2725, 17.7536] | 1.00 [1.00, 1.00] | 3.9e-33 | **yes** |
| Lift abs. err. | baseline − sdf | 0.0136 [0.0031, 0.0213] | 0.0182 [0.0085, 0.0294] | 0.30 [0.15, 0.45] | 0.00021 | **yes** |
| Lift abs. err. | baseline − point_cloud | 0.0888 [0.0717, 0.1147] | 0.1403 [0.1080, 0.1756] | 0.93 [0.89, 0.97] | 5.1e-29 | **yes** |
| Lift abs. err. | baseline − mesh_graph | 0.0745 [0.0568, 0.1088] | 0.1187 [0.0926, 0.1499] | 0.93 [0.87, 0.97] | 8.8e-29 | **yes** |
| Lift abs. err. | sdf − point_cloud | 0.0870 [0.0713, 0.1054] | 0.1123 [0.0900, 0.1425] | 0.92 [0.87, 0.96] | 2e-28 | **yes** |
| Lift abs. err. | sdf − mesh_graph | 0.0759 [0.0577, 0.0901] | 0.0912 [0.0734, 0.1156] | 0.92 [0.86, 0.96] | 2.5e-28 | **yes** |
| Lift abs. err. | point_cloud − mesh_graph | -0.0132 [-0.0187, -0.0073] | -0.0154 [-0.0220, -0.0093] | -0.40 [-0.54, -0.25] | 2.4e-06 | **yes** |

### reynolds

| metric | comparison | median diff [95% CI] | Hodges–Lehmann [95% CI] | rank-biserial [95% CI] | p (Holm) | significant |
|---|---|---|---|---|---|---|
| Field MSE (vol.) | baseline − sdf | 0.0515 [0.0421, 0.0569] | 0.0501 [0.0370, 0.0633] | 0.33 [0.23, 0.43] | 1e-10 | **yes** |
| Field MSE (vol.) | baseline − point_cloud | 0.2391 [0.2065, 0.2757] | 0.2789 [0.2513, 0.3107] | 0.95 [0.91, 0.98] | 4.6e-74 | **yes** |
| Field MSE (vol.) | baseline − mesh_graph | 0.1913 [0.1683, 0.2208] | 0.2033 [0.1812, 0.2271] | 0.72 [0.65, 0.78] | 4.9e-43 | **yes** |
| Field MSE (vol.) | sdf − point_cloud | 0.1586 [0.1358, 0.1875] | 0.2154 [0.1898, 0.2481] | 0.98 [0.96, 1.00] | 2.5e-79 | **yes** |
| Field MSE (vol.) | sdf − mesh_graph | 0.0801 [0.0655, 0.1030] | 0.1306 [0.1083, 0.1575] | 0.81 [0.76, 0.87] | 3.3e-55 | **yes** |
| Field MSE (vol.) | point_cloud − mesh_graph | -0.0497 [-0.0586, -0.0386] | -0.0678 [-0.0795, -0.0581] | -0.92 [-0.95, -0.89] | 3.7e-70 | **yes** |
| Drag rel. err. | baseline − sdf | 0.0725 [-0.0658, 0.1753] | -0.0497 [-0.1827, 0.0764] | -0.04 [-0.14, 0.06] | 0.45 | no |
| Drag rel. err. | baseline − point_cloud | -18.3682 [-19.1789, -17.5134] | -19.3905 [-20.3447, -18.4796] | -1.00 [-1.00, -1.00] | 3.4e-82 | **yes** |
| Drag rel. err. | baseline − mesh_graph | 0.6820 [0.5988, 0.8018] | 0.7034 [0.6046, 0.8060] | 0.61 [0.53, 0.68] | 1.7e-31 | **yes** |
| Drag rel. err. | sdf − point_cloud | -17.7464 [-18.8096, -16.8977] | -19.1554 [-20.1317, -18.1944] | -1.00 [-1.00, -1.00] | 3.4e-82 | **yes** |
| Drag rel. err. | sdf − mesh_graph | 0.6329 [0.5110, 0.8016] | 0.8371 [0.7008, 0.9720] | 0.61 [0.54, 0.69] | 6.5e-32 | **yes** |
| Drag rel. err. | point_cloud − mesh_graph | 18.7808 [18.0680, 19.7233] | 20.1162 [19.2122, 21.0635] | 1.00 [1.00, 1.00] | 3.4e-82 | **yes** |
| Lift abs. err. | baseline − sdf | 0.0109 [-2.93e-04, 0.0180] | 0.0191 [0.0083, 0.0308] | 0.18 [0.08, 0.27] | 0.00052 | **yes** † |
| Lift abs. err. | baseline − point_cloud | 0.1244 [0.0966, 0.1501] | 0.1565 [0.1399, 0.1732] | 0.96 [0.94, 0.98] | 3.4e-76 | **yes** |
| Lift abs. err. | baseline − mesh_graph | 0.0925 [0.0848, 0.1048] | 0.1165 [0.1043, 0.1292] | 0.92 [0.90, 0.95] | 1.7e-70 | **yes** |
| Lift abs. err. | sdf − point_cloud | 0.1197 [0.1052, 0.1363] | 0.1403 [0.1273, 0.1541] | 0.95 [0.93, 0.97] | 1.8e-74 | **yes** |
| Lift abs. err. | sdf − mesh_graph | 0.0867 [0.0760, 0.0942] | 0.0997 [0.0888, 0.1114] | 0.87 [0.82, 0.90] | 3.8e-62 | **yes** |
| Lift abs. err. | point_cloud − mesh_graph | -0.0329 [-0.0410, -0.0241] | -0.0393 [-0.0465, -0.0325] | -0.58 [-0.65, -0.50] | 1.5e-28 | **yes** |

† Significant, but the bootstrap interval of the median paired difference includes zero: the test and that interval measure different things. The Hodges–Lehmann estimate and its interval belong to the Wilcoxon test; read these differences as small.

### scarce

| metric | comparison | median diff [95% CI] | Hodges–Lehmann [95% CI] | rank-biserial [95% CI] | p (Holm) | significant |
|---|---|---|---|---|---|---|
| Field MSE (vol.) | baseline − sdf | -0.0120 [-0.0144, -0.0087] | -0.0105 [-0.0146, -0.0060] | -0.32 [-0.48, -0.17] | 6.8e-05 | **yes** |
| Field MSE (vol.) | baseline − point_cloud | 0.2226 [0.1785, 0.2652] | 0.2738 [0.2319, 0.3210] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Field MSE (vol.) | baseline − mesh_graph | 0.1589 [0.1311, 0.2061] | 0.2210 [0.1838, 0.2677] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Field MSE (vol.) | sdf − point_cloud | 0.2420 [0.1981, 0.2802] | 0.2846 [0.2458, 0.3263] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Field MSE (vol.) | sdf − mesh_graph | 0.1857 [0.1615, 0.2099] | 0.2319 [0.1982, 0.2708] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Field MSE (vol.) | point_cloud − mesh_graph | -0.0341 [-0.0457, -0.0314] | -0.0448 [-0.0536, -0.0379] | -0.92 [-0.98, -0.84] | 6.1e-29 | **yes** |
| Drag rel. err. | baseline − sdf | -0.1384 [-0.2768, 0.0427] | -0.1625 [-0.3111, -0.0322] | -0.20 [-0.34, -0.03] | 0.045 | **yes** † |
| Drag rel. err. | baseline − point_cloud | -22.6344 [-24.3404, -20.5597] | -22.3892 [-24.0332, -20.6654] | -1.00 [-1.00, -1.00] | 9e-34 | **yes** |
| Drag rel. err. | baseline − mesh_graph | -0.1405 [-0.3612, 0.2691] | 0.0770 [-0.1509, 0.3296] | 0.06 [-0.11, 0.21] | 0.5 | no |
| Drag rel. err. | sdf − point_cloud | -22.8552 [-24.5039, -20.7208] | -22.3215 [-23.9449, -20.5665] | -1.00 [-1.00, -0.99] | 9e-34 | **yes** |
| Drag rel. err. | sdf − mesh_graph | -0.0422 [-0.3014, 0.3296] | 0.3039 [0.0131, 0.6012] | 0.17 [-0.00, 0.32] | 0.08 | no |
| Drag rel. err. | point_cloud − mesh_graph | 22.4746 [20.8359, 23.4605] | 22.5029 [21.0024, 23.9499] | 1.00 [1.00, 1.00] | 9e-34 | **yes** |
| Lift abs. err. | baseline − sdf | -0.0391 [-0.0493, -0.0232] | -0.0364 [-0.0480, -0.0249] | -0.48 [-0.61, -0.33] | 1e-08 | **yes** |
| Lift abs. err. | baseline − point_cloud | 0.0644 [0.0536, 0.0839] | 0.0780 [0.0638, 0.0946] | 0.83 [0.75, 0.90] | 6.6e-24 | **yes** |
| Lift abs. err. | baseline − mesh_graph | 0.0491 [0.0258, 0.0714] | 0.0579 [0.0431, 0.0747] | 0.62 [0.51, 0.73] | 6.7e-14 | **yes** |
| Lift abs. err. | sdf − point_cloud | 0.1031 [0.0898, 0.1256] | 0.1202 [0.1064, 0.1339] | 0.95 [0.91, 0.99] | 9.6e-31 | **yes** |
| Lift abs. err. | sdf − mesh_graph | 0.0863 [0.0744, 0.1103] | 0.0974 [0.0851, 0.1106] | 0.94 [0.89, 0.97] | 8.1e-30 | **yes** |
| Lift abs. err. | point_cloud − mesh_graph | -0.0075 [-0.0145, -0.0051] | -0.0138 [-0.0220, -0.0070] | -0.34 [-0.48, -0.19] | 2.6e-05 | **yes** |

† Significant, but the bootstrap interval of the median paired difference includes zero: the test and that interval measure different things. The Hodges–Lehmann estimate and its interval belong to the Wilcoxon test; read these differences as small.

## RQ2: error by flow region (unseen-shape test set, 0.02 m boundary layer)

Normalised MSE per region, mean over the four fields (per-field values in `reports/results/regions_unseen_shape.csv`). Region priority: trailing edge > boundary layer > wake > far field.

| model | trailing edge | boundary layer | wake | far field |
|---|---|---|---|---|
| No geometry (baseline) | 0.1762 ± 0.0041 | 0.6313 ± 0.0098 | 0.8032 ± 0.0159 | 0.0883 ± 0.0022 |
| Distance field (SDF) | 0.1177 ± 0.0013 | 0.3217 ± 0.0046 | 0.8665 ± 0.0085 | 0.0518 ± 5.59e-04 |
| Point cloud | 0.0694 ± 0.0164 | 0.1745 ± 0.0932 | 0.1987 ± 0.0100 | 0.0429 ± 0.0026 |
| Radius graph | 0.1707 ± 0.0018 | 0.0957 ± 0.0030 | 0.8065 ± 0.0152 | 0.0497 ± 5.60e-05 |

Pairwise comparisons by region (unseen_shape, 0.02 m; Holm within each region):

| metric | comparison | median diff [95% CI] | Hodges–Lehmann [95% CI] | rank-biserial [95% CI] | p (Holm) | significant |
|---|---|---|---|---|---|---|
| Trailing edge MSE | baseline − sdf | 0.0392 [0.0335, 0.0446] | 0.0526 [0.0441, 0.0614] | 0.97 [0.91, 1.00] | 1.3e-31 | **yes** |
| Trailing edge MSE | baseline − point_cloud | 0.0681 [0.0511, 0.0842] | 0.0802 [0.0686, 0.0923] | 0.94 [0.89, 0.98] | 2.7e-30 | **yes** |
| Trailing edge MSE | baseline − mesh_graph | 0.0041 [0.0034, 0.0050] | 0.0041 [0.0031, 0.0050] | 0.52 [0.38, 0.65] | 2.2e-10 | **yes** |
| Trailing edge MSE | sdf − point_cloud | 0.0180 [0.0156, 0.0231] | 0.0231 [0.0180, 0.0309] | 0.68 [0.56, 0.79] | 1.3e-16 | **yes** |
| Trailing edge MSE | sdf − mesh_graph | -0.0358 [-0.0440, -0.0323] | -0.0478 [-0.0559, -0.0404] | -0.98 [-1.00, -0.94] | 2.5e-32 | **yes** |
| Trailing edge MSE | point_cloud − mesh_graph | -0.0671 [-0.0827, -0.0464] | -0.0766 [-0.0878, -0.0662] | -0.94 [-0.97, -0.89] | 4.9e-30 | **yes** |
| Boundary layer MSE | baseline − sdf | 0.2351 [0.1966, 0.2653] | 0.2588 [0.2268, 0.2960] | 0.99 [0.97, 1.00] | 2.5e-33 | **yes** |
| Boundary layer MSE | baseline − point_cloud | 0.2488 [0.1987, 0.2867] | 0.2764 [0.2325, 0.3341] | 0.88 [0.79, 0.95] | 2.3e-26 | **yes** |
| Boundary layer MSE | baseline − mesh_graph | 0.2661 [0.2225, 0.2982] | 0.3064 [0.2616, 0.3621] | 1.00 [1.00, 1.00] | 8.7e-34 | **yes** |
| Boundary layer MSE | sdf − point_cloud | 0.0023 [-0.0028, 0.0085] | 0.0111 [0.0021, 0.0276] | 0.21 [0.05, 0.37] | 0.01 | **yes** † |
| Boundary layer MSE | sdf − mesh_graph | 0.0127 [0.0062, 0.0235] | 0.0339 [0.0189, 0.0661] | 0.53 [0.39, 0.64] | 2.2e-10 | **yes** |
| Boundary layer MSE | point_cloud − mesh_graph | 0.0153 [0.0138, 0.0177] | 0.0174 [0.0138, 0.0221] | 0.57 [0.43, 0.69] | 9.6e-12 | **yes** |
| Wake MSE | baseline − sdf | 0.0011 [-0.0036, 0.0056] | 0.0014 [-0.0038, 0.0061] | 0.04 [-0.12, 0.20] | 1 | no |
| Wake MSE | baseline − point_cloud | 0.3024 [0.2529, 0.3923] | 0.4096 [0.3386, 0.5052] | 0.98 [0.94, 1.00] | 1.5e-32 | **yes** |
| Wake MSE | baseline − mesh_graph | 0.0035 [-0.0019, 0.0081] | 0.0015 [-0.0046, 0.0072] | 0.04 [-0.12, 0.21] | 1 | no |
| Wake MSE | sdf − point_cloud | 0.2993 [0.2421, 0.4067] | 0.4049 [0.3396, 0.5052] | 0.98 [0.94, 1.00] | 1.5e-32 | **yes** |
| Wake MSE | sdf − mesh_graph | 0.0014 [-0.0022, 0.0065] | 7.46e-04 [-0.0038, 0.0051] | 0.02 [-0.13, 0.18] | 1 | no |
| Wake MSE | point_cloud − mesh_graph | -0.3144 [-0.4049, -0.2433] | -0.4129 [-0.5219, -0.3418] | -0.98 [-1.00, -0.94] | 1.5e-32 | **yes** |
| Far field MSE | baseline − sdf | 0.0246 [0.0218, 0.0294] | 0.0288 [0.0249, 0.0331] | 0.98 [0.95, 1.00] | 5.6e-33 | **yes** |
| Far field MSE | baseline − point_cloud | 0.0300 [0.0262, 0.0327] | 0.0357 [0.0310, 0.0413] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Far field MSE | baseline − mesh_graph | 0.0263 [0.0229, 0.0300] | 0.0307 [0.0266, 0.0354] | 1.00 [0.99, 1.00] | 9e-34 | **yes** |
| Far field MSE | sdf − point_cloud | 0.0030 [0.0024, 0.0037] | 0.0041 [0.0033, 0.0053] | 0.96 [0.92, 0.99] | 1.4e-31 | **yes** |
| Far field MSE | sdf − mesh_graph | 0.0018 [0.0014, 0.0020] | 0.0019 [0.0016, 0.0022] | 0.64 [0.51, 0.76] | 5.6e-15 | **yes** |
| Far field MSE | point_cloud − mesh_graph | -9.07e-04 [-0.0014, -3.39e-04] | -0.0021 [-0.0031, -0.0013] | -0.60 [-0.71, -0.48] | 1.6e-13 | **yes** |

† Significant, but the bootstrap interval of the median paired difference includes zero: the test and that interval measure different things. The Hodges–Lehmann estimate and its interval belong to the Wilcoxon test; read these differences as small.

### Sensitivity: boundary-layer cut-off (supporting, descriptive only)

Same table at every pre-registered cut-off (0.02 m is the main value). The cut-off moves nodes between the boundary layer and the wake / far field; the trailing-edge region (first in priority) does not change. Not part of the Holm-corrected tests (protocol Section 3).

| cut-off (m) | model | trailing edge | boundary layer | wake | far field |
|---|---|---|---|---|---|
| 0.01 | No geometry (baseline) | 0.1762 ± 0.0041 | 0.6465 ± 0.0113 | 0.8032 ± 0.0159 | 0.1340 ± 0.0030 |
| 0.01 | Distance field (SDF) | 0.1177 ± 0.0013 | 0.3443 ± 0.0055 | 0.8665 ± 0.0085 | 0.0597 ± 8.96e-04 |
| 0.01 | Point cloud | 0.0694 ± 0.0164 | 0.1834 ± 0.1036 | 0.1987 ± 0.0100 | 0.0489 ± 0.0028 |
| 0.01 | Radius graph | 0.1707 ± 0.0018 | 0.0932 ± 0.0034 | 0.8065 ± 0.0152 | 0.0573 ± 2.06e-04 |
| 0.02 | No geometry (baseline) | 0.1762 ± 0.0041 | 0.6313 ± 0.0098 | 0.8032 ± 0.0159 | 0.0883 ± 0.0022 |
| 0.02 | Distance field (SDF) | 0.1177 ± 0.0013 | 0.3217 ± 0.0046 | 0.8665 ± 0.0085 | 0.0518 ± 5.59e-04 |
| 0.02 | Point cloud | 0.0694 ± 0.0164 | 0.1745 ± 0.0932 | 0.1987 ± 0.0100 | 0.0429 ± 0.0026 |
| 0.02 | Radius graph | 0.1707 ± 0.0018 | 0.0957 ± 0.0030 | 0.8065 ± 0.0152 | 0.0497 ± 5.60e-05 |
| 0.04 | No geometry (baseline) | 0.1762 ± 0.0041 | 0.6089 ± 0.0087 | 0.8032 ± 0.0159 | 0.0417 ± 0.0014 |
| 0.04 | Distance field (SDF) | 0.1177 ± 0.0013 | 0.3094 ± 0.0038 | 0.8665 ± 0.0085 | 0.0303 ± 1.29e-04 |
| 0.04 | Point cloud | 0.0694 ± 0.0164 | 0.1734 ± 0.0852 | 0.1987 ± 0.0100 | 0.0246 ± 0.0015 |
| 0.04 | Radius graph | 0.1707 ± 0.0018 | 0.1039 ± 0.0026 | 0.8065 ± 0.0152 | 0.0294 ± 1.79e-04 |
| 0.08 | No geometry (baseline) | 0.1762 ± 0.0041 | 0.5707 ± 0.0078 | 0.8564 ± 0.0151 | 0.0123 ± 9.00e-04 |
| 0.08 | Distance field (SDF) | 0.1177 ± 0.0013 | 0.2988 ± 0.0033 | 0.9210 ± 0.0094 | 0.0092 ± 1.74e-04 |
| 0.08 | Point cloud | 0.0694 ± 0.0164 | 0.1689 ± 0.0766 | 0.2052 ± 0.0130 | 0.0051 ± 5.30e-04 |
| 0.08 | Radius graph | 0.1707 ± 0.0018 | 0.1137 ± 0.0022 | 0.8610 ± 0.0154 | 0.0088 ± 1.11e-04 |

## Ablation: fixed PointNet encoder, geometric inputs varied

### unseen_shape

| model | seeds | Field MSE (vol.) | Drag rel. err. | Lift abs. err. | Lift rel. err. | Drag abs. err. | Spearman CD | Spearman CL | CL within 5% |
|---|---|---|---|---|---|---|---|---|---|
| a: coordinates + inlet only | 3 | 0.1889 ± 0.0162 | 1.7774 ± 0.2585 | 0.1715 ± 0.0434 | 0.4395 ± 0.0732 | 0.0256 ± 0.0039 | 0.063 ± 0.058 | 0.829 ± 0.091 | 0.273 ± 0.045 |
| b: + normals | 3 | 0.1171 ± 0.0414 | 21.3417 ± 0.2767 | 0.0863 ± 0.0198 | 0.2054 ± 0.0470 | 0.2492 ± 0.0026 | 0.166 ± 0.035 | 0.967 ± 0.027 | 0.403 ± 0.073 |
| c: + distance | 3 | 0.0626 ± 0.0050 | 1.2393 ± 0.1800 | 0.1074 ± 0.0310 | 0.3037 ± 0.0911 | 0.0171 ± 0.0033 | 0.070 ± 0.187 | 0.967 ± 0.016 | 0.312 ± 0.083 |
| d: + normals + distance | 3 | 0.0597 ± 0.0019 | 6.3115 ± 1.4499 | 0.0579 ± 0.0079 | 0.1400 ± 0.0100 | 0.0758 ± 0.0200 | 0.246 ± 0.243 | 0.993 ± 0.004 | 0.452 ± 0.088 |

Pairwise comparisons, unseen_shape:

| metric | comparison | median diff [95% CI] | Hodges–Lehmann [95% CI] | rank-biserial [95% CI] | p (Holm) | significant |
|---|---|---|---|---|---|---|
| Field MSE (vol.) | abl_none − point_cloud | 0.0421 [0.0347, 0.0531] | 0.0535 [0.0450, 0.0656] | 0.89 [0.80, 0.97] | 1.7e-27 | **yes** |
| Field MSE (vol.) | abl_none − abl_dist | 0.0683 [0.0585, 0.0812] | 0.0848 [0.0726, 0.0997] | 0.99 [0.96, 1.00] | 3.8e-33 | **yes** |
| Field MSE (vol.) | abl_none − abl_both | 0.0730 [0.0630, 0.0874] | 0.0906 [0.0782, 0.1074] | 1.00 [0.99, 1.00] | 1.1e-33 | **yes** |
| Field MSE (vol.) | point_cloud − abl_dist | 0.0183 [0.0156, 0.0237] | 0.0223 [0.0193, 0.0263] | 0.96 [0.91, 1.00] | 1.4e-31 | **yes** |
| Field MSE (vol.) | point_cloud − abl_both | 0.0277 [0.0210, 0.0301] | 0.0296 [0.0255, 0.0340] | 0.96 [0.90, 1.00] | 1.4e-31 | **yes** |
| Field MSE (vol.) | abl_dist − abl_both | 0.0047 [0.0041, 0.0053] | 0.0051 [0.0045, 0.0059] | 0.75 [0.62, 0.87] | 2.7e-20 | **yes** |
| Drag rel. err. | abl_none − point_cloud | -19.4244 [-21.1849, -18.6136] | -19.6981 [-20.9084, -18.5309] | -1.00 [-1.00, -0.99] | 9.7e-34 | **yes** |
| Drag rel. err. | abl_none − abl_dist | 0.2070 [0.1402, 0.3171] | 0.2817 [0.1843, 0.3961] | 0.47 [0.34, 0.60] | 6.6e-09 | **yes** |
| Drag rel. err. | abl_none − abl_both | -4.7434 [-5.0445, -4.3079] | -4.4972 [-4.8717, -4.1256] | -0.94 [-0.98, -0.88] | 2.1e-30 | **yes** |
| Drag rel. err. | point_cloud − abl_dist | 19.8478 [18.8008, 21.4311] | 20.1203 [18.9234, 21.3122] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Drag rel. err. | point_cloud − abl_both | 13.9021 [13.2414, 15.4969] | 14.9412 [13.8473, 16.0629] | 0.99 [0.96, 1.00] | 4e-33 | **yes** |
| Drag rel. err. | abl_dist − abl_both | -4.8563 [-5.2564, -4.5371] | -4.8563 [-5.1706, -4.5585] | -0.99 [-1.00, -0.99] | 1.3e-33 | **yes** |
| Lift abs. err. | abl_none − point_cloud | 0.0324 [0.0258, 0.0401] | 0.0378 [0.0293, 0.0484] | 0.72 [0.62, 0.82] | 3.6e-18 | **yes** |
| Lift abs. err. | abl_none − abl_dist | 0.0162 [0.0110, 0.0274] | 0.0240 [0.0146, 0.0356] | 0.42 [0.29, 0.56] | 2.2e-07 | **yes** |
| Lift abs. err. | abl_none − abl_both | 0.0382 [0.0314, 0.0460] | 0.0496 [0.0395, 0.0633] | 0.86 [0.79, 0.92] | 2.8e-25 | **yes** |
| Lift abs. err. | point_cloud − abl_dist | -0.0138 [-0.0194, -0.0092] | -0.0181 [-0.0249, -0.0124] | -0.50 [-0.63, -0.36] | 2.1e-09 | **yes** |
| Lift abs. err. | point_cloud − abl_both | 0.0109 [0.0066, 0.0148] | 0.0122 [0.0079, 0.0170] | 0.44 [0.30, 0.57] | 1.1e-07 | **yes** |
| Lift abs. err. | abl_dist − abl_both | 0.0242 [0.0185, 0.0363] | 0.0333 [0.0265, 0.0411] | 0.79 [0.70, 0.87] | 1.3e-21 | **yes** |

### full

| model | seeds | Field MSE (vol.) | Drag rel. err. | Lift abs. err. | Lift rel. err. | Drag abs. err. | Spearman CD | Spearman CL | CL within 5% |
|---|---|---|---|---|---|---|---|---|---|
| a: coordinates + inlet only | 3 | 0.1147 ± 0.0023 | 1.0660 ± 0.0646 | 0.0658 ± 0.0015 | 0.2244 ± 0.0394 | 0.0131 ± 3.11e-04 | 0.280 ± 0.142 | 0.988 ± 0.002 | 0.400 ± 0.031 |
| b: + normals | 3 | 0.0398 ± 0.0060 | 20.9765 ± 1.1811 | 0.0451 ± 0.0145 | 0.1486 ± 0.0249 | 0.2409 ± 0.0138 | 0.068 ± 0.011 | 0.995 ± 0.003 | 0.520 ± 0.089 |
| c: + distance | 3 | 0.0360 ± 0.0091 | 1.2300 ± 0.1015 | 0.0793 ± 0.0033 | 0.2593 ± 0.0509 | 0.0166 ± 0.0011 | 0.070 ± 0.058 | 0.983 ± 0.006 | 0.335 ± 0.040 |
| d: + normals + distance | 3 | 0.0156 ± 0.0026 | 7.6777 ± 0.6340 | 0.0448 ± 0.0026 | 0.1458 ± 0.0052 | 0.0872 ± 0.0074 | 0.130 ± 0.073 | 0.995 ± 8.41e-04 | 0.502 ± 0.015 |

Pairwise comparisons, full:

| metric | comparison | median diff [95% CI] | Hodges–Lehmann [95% CI] | rank-biserial [95% CI] | p (Holm) | significant |
|---|---|---|---|---|---|---|
| Field MSE (vol.) | abl_none − point_cloud | 0.0505 [0.0434, 0.0582] | 0.0586 [0.0511, 0.0672] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Field MSE (vol.) | abl_none − abl_dist | 0.0565 [0.0455, 0.0638] | 0.0646 [0.0565, 0.0743] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Field MSE (vol.) | abl_none − abl_both | 0.0718 [0.0633, 0.0808] | 0.0809 [0.0718, 0.0919] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Field MSE (vol.) | point_cloud − abl_dist | 0.0055 [0.0042, 0.0070] | 0.0063 [0.0051, 0.0075] | 0.70 [0.57, 0.81] | 7.6e-18 | **yes** |
| Field MSE (vol.) | point_cloud − abl_both | 0.0201 [0.0179, 0.0225] | 0.0221 [0.0201, 0.0245] | 0.98 [0.94, 1.00] | 5.6e-33 | **yes** |
| Field MSE (vol.) | abl_dist − abl_both | 0.0131 [0.0118, 0.0142] | 0.0144 [0.0130, 0.0164] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Drag rel. err. | abl_none − point_cloud | -19.6518 [-21.0177, -18.8380] | -19.7132 [-20.8519, -18.5701] | -1.00 [-1.00, -1.00] | 8.6e-34 | **yes** |
| Drag rel. err. | abl_none − abl_dist | -0.0520 [-0.1065, 0.0638] | -0.0747 [-0.1768, 0.0197] | -0.13 [-0.28, 0.03] | 0.12 | no |
| Drag rel. err. | abl_none − abl_both | -6.9686 [-7.3433, -6.5614] | -6.6821 [-7.0675, -6.2908] | -1.00 [-1.00, -1.00] | 8.6e-34 | **yes** |
| Drag rel. err. | point_cloud − abl_dist | 19.6880 [18.6281, 20.9042] | 19.6392 [18.4428, 20.8154] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Drag rel. err. | point_cloud − abl_both | 12.5549 [11.5534, 13.2611] | 12.8202 [11.9625, 13.6991] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Drag rel. err. | abl_dist − abl_both | -6.9276 [-7.5768, -6.4568] | -6.6121 [-7.0288, -6.2003] | -0.99 [-1.00, -0.98] | 1.2e-33 | **yes** |
| Lift abs. err. | abl_none − point_cloud | 0.0117 [0.0077, 0.0149] | 0.0137 [0.0098, 0.0182] | 0.55 [0.41, 0.67] | 5.2e-11 | **yes** |
| Lift abs. err. | abl_none − abl_dist | -0.0086 [-0.0125, -0.0015] | -0.0088 [-0.0140, -0.0038] | -0.28 [-0.42, -0.13] | 0.0013 | **yes** |
| Lift abs. err. | abl_none − abl_both | 0.0159 [0.0101, 0.0186] | 0.0161 [0.0118, 0.0208] | 0.56 [0.42, 0.68] | 3.8e-11 | **yes** |
| Lift abs. err. | point_cloud − abl_dist | -0.0207 [-0.0246, -0.0150] | -0.0226 [-0.0275, -0.0180] | -0.72 [-0.81, -0.61] | 5.7e-18 | **yes** |
| Lift abs. err. | point_cloud − abl_both | 8.05e-04 [-0.0035, 0.0046] | 6.10e-04 [-0.0024, 0.0039] | 0.03 [-0.12, 0.19] | 0.67 | no |
| Lift abs. err. | abl_dist − abl_both | 0.0202 [0.0147, 0.0265] | 0.0232 [0.0182, 0.0288] | 0.68 [0.56, 0.78] | 2.7e-16 | **yes** |

## Supporting, post hoc (Amendment 5): drag split into pressure and friction

_Exploratory; added after the non-graph test results were seen. Primary results above are unchanged._ Relative errors of total drag, its pressure part and its viscous (skin-friction) part; mean predicted vs true friction drag; total drag error with no-slip imposed on the surface (AirfRANS `metrics.py` convention).

### unseen_shape

| model | CD rel. | CD pressure rel. | CD pressure rel. (median) | CD pressure abs. | CD friction rel. | CD friction pred. | CD friction true | CD rel., no-slip | CL pressure abs. | CL friction abs. |
|---|---|---|---|---|---|---|---|---|---|---|
| No geometry (baseline) | 1.9609 ± 0.0878 | 5.0574 ± 0.0457 | 4.0687 ± 0.2801 | 0.0248 ± 0.0015 | 0.9979 ± 2.16e-05 | 1.54e-05 ± 1.70e-07 | 0.0071 ± 0.0000 | 13.4685 ± 0.6045 | 0.1881 ± 0.0144 | 1.80e-04 ± 2.97e-07 |
| Distance field (SDF) | 1.7745 ± 0.0713 | 4.4803 ± 0.2499 | 3.4405 ± 0.1928 | 0.0236 ± 0.0013 | 0.9224 ± 0.0053 | 5.63e-04 ± 4.11e-05 | 0.0071 ± 0.0000 | 3.0084 ± 0.2781 | 0.1596 ± 0.0073 | 1.59e-04 ± 8.39e-06 |
| Point cloud | 21.3417 ± 0.2767 | 2.7247 ± 0.2789 | 1.7319 ± 0.2629 | 0.0147 ± 0.0026 | 36.3307 ± 0.5159 | 0.2657 ± 0.0037 | 0.0071 ± 0.0000 | 21.4106 ± 0.3011 | 0.0840 ± 0.0160 | 0.0245 ± 0.0181 |
| Radius graph | 1.1915 ± 0.0561 | 2.6943 ± 0.1174 | 1.9571 ± 0.0908 | 0.0149 ± 3.87e-04 | 0.9394 ± 0.0024 | 4.50e-04 ± 2.09e-05 | 0.0071 ± 0.0000 | 1.8171 ± 0.1914 | 0.1006 ± 0.0096 | 3.08e-04 ± 3.32e-05 |
| a: coordinates + inlet only | 1.7774 ± 0.2585 | 4.4576 ± 0.5769 | 2.5740 ± 0.2165 | 0.0231 ± 0.0031 | 0.9809 ± 0.0025 | 1.37e-04 ± 1.69e-05 | 0.0071 ± 0.0000 | 11.4109 ± 1.3149 | 0.1715 ± 0.0435 | 2.07e-04 ± 3.63e-05 |
| c: + distance | 1.2393 ± 0.1800 | 2.6629 ± 0.2947 | 1.7521 ± 0.0198 | 0.0138 ± 0.0028 | 0.8745 ± 0.0034 | 8.83e-04 ± 2.01e-05 | 0.0071 ± 0.0000 | 0.9951 ± 0.2104 | 0.1075 ± 0.0310 | 3.07e-04 ± 9.44e-05 |
| d: + normals + distance | 6.3115 ± 1.4499 | 1.9676 ± 0.2704 | 1.4293 ± 0.3414 | 0.0106 ± 0.0021 | 10.8103 ± 2.7772 | 0.0830 ± 0.0197 | 0.0071 ± 0.0000 | 6.3386 ± 1.3684 | 0.0565 ± 0.0088 | 0.0094 ± 0.0010 |

True pressure drag on this test set: median 0.0037, smallest |CD_p| 4.58e-04; 31 of 200 simulations have |CD_p| < 0.002, where a relative error is inflated by the small denominator. Read the pressure part through its absolute and median errors.

Exploratory comparisons (unseen_shape; own Holm family per metric):

| metric | comparison | median diff [95% CI] | Hodges–Lehmann [95% CI] | rank-biserial [95% CI] | p (Holm) | significant |
|---|---|---|---|---|---|---|
| CD pressure abs. | baseline − sdf | 0.0010 [-6.77e-05, 0.0022] | 0.0013 [-1.29e-04, 0.0027] | 0.15 [-0.02, 0.30] | 0.14 | no |
| CD pressure abs. | baseline − point_cloud | 0.0061 [0.0043, 0.0081] | 0.0080 [0.0062, 0.0102] | 0.70 [0.58, 0.80] | 5.3e-17 | **yes** |
| CD pressure abs. | baseline − mesh_graph | 0.0067 [0.0051, 0.0088] | 0.0082 [0.0065, 0.0101] | 0.75 [0.65, 0.84] | 1.6e-19 | **yes** |
| CD pressure abs. | sdf − point_cloud | 0.0041 [0.0026, 0.0049] | 0.0058 [0.0043, 0.0076] | 0.67 [0.56, 0.77] | 8.9e-16 | **yes** |
| CD pressure abs. | sdf − mesh_graph | 0.0051 [0.0041, 0.0068] | 0.0069 [0.0053, 0.0085] | 0.74 [0.64, 0.84] | 3.3e-19 | **yes** |
| CD pressure abs. | point_cloud − mesh_graph | 4.83e-04 [-8.44e-04, 0.0013] | 2.63e-04 [-9.35e-04, 0.0015] | 0.04 [-0.12, 0.20] | 0.65 | no |
| CD pressure rel. | baseline − sdf | 0.3690 [-0.0284, 0.6787] | 0.4974 [0.1658, 0.8599] | 0.25 [0.08, 0.40] | 0.0052 | **yes** † |
| CD pressure rel. | baseline − point_cloud | 1.9624 [1.4073, 2.5814] | 2.2039 [1.7956, 2.6484] | 0.75 [0.65, 0.84] | 2.2e-19 | **yes** |
| CD pressure rel. | baseline − mesh_graph | 1.8351 [1.4866, 2.4351] | 2.1464 [1.7288, 2.5772] | 0.76 [0.67, 0.85] | 4.2e-20 | **yes** |
| CD pressure rel. | sdf − point_cloud | 1.1027 [0.7519, 1.5288] | 1.4582 [1.0893, 1.8618] | 0.68 [0.57, 0.78] | 1.9e-16 | **yes** |
| CD pressure rel. | sdf − mesh_graph | 1.3477 [1.1022, 1.6934] | 1.5357 [1.2380, 1.8627] | 0.74 [0.63, 0.84] | 5.2e-19 | **yes** |
| CD pressure rel. | point_cloud − mesh_graph | 0.1581 [-0.1672, 0.4559] | 0.0797 [-0.2115, 0.3701] | 0.05 [-0.11, 0.21] | 0.57 | no |
| CD friction rel. | baseline − sdf | 0.0696 [0.0663, 0.0752] | 0.0738 [0.0685, 0.0793] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| CD friction rel. | baseline − point_cloud | -32.7114 [-34.4590, -31.5376] | -34.6851 [-36.1548, -33.1914] | -1.00 [-1.00, -1.00] | 8.6e-34 | **yes** |
| CD friction rel. | baseline − mesh_graph | 0.0514 [0.0387, 0.0762] | 0.0577 [0.0391, 0.0769] | 0.45 [0.31, 0.59] | 5.6e-08 | **yes** |
| CD friction rel. | sdf − point_cloud | -32.7941 [-34.5724, -31.6068] | -34.7618 [-36.2358, -33.2752] | -1.00 [-1.00, -1.00] | 8.6e-34 | **yes** |
| CD friction rel. | sdf − mesh_graph | -0.0180 [-0.0347, -0.0075] | -0.0176 [-0.0368, 0.0024] | -0.14 [-0.30, 0.02] | 0.079 | no |
| CD friction rel. | point_cloud − mesh_graph | 32.7053 [31.5897, 34.5801] | 34.7585 [33.2540, 36.2183] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |

† Significant, but the bootstrap interval of the median paired difference includes zero: the test and that interval measure different things. The Hodges–Lehmann estimate and its interval belong to the Wilcoxon test; read these differences as small.

### full

| model | CD rel. | CD pressure rel. | CD pressure rel. (median) | CD pressure abs. | CD friction rel. | CD friction pred. | CD friction true | CD rel., no-slip | CL pressure abs. | CL friction abs. |
|---|---|---|---|---|---|---|---|---|---|---|
| No geometry (baseline) | 1.5548 ± 0.0770 | 3.6127 ± 0.6886 | 3.0047 ± 0.6475 | 0.0184 ± 0.0029 | 0.9990 ± 5.73e-05 | 7.10e-06 ± 3.87e-07 | 0.0070 ± 0.0000 | 9.8673 ± 0.9611 | 0.1127 ± 0.0013 | 1.50e-04 ± 3.41e-07 |
| Distance field (SDF) | 1.4155 ± 0.1985 | 3.0518 ± 0.5217 | 2.3024 ± 0.3615 | 0.0164 ± 0.0017 | 0.9189 ± 0.0047 | 5.75e-04 ± 3.37e-05 | 0.0070 ± 0.0000 | 1.4776 ± 0.1530 | 0.0997 ± 0.0060 | 1.56e-04 ± 2.81e-05 |
| Point cloud | 20.9765 ± 1.1811 | 1.7958 ± 0.3433 | 1.1572 ± 0.4134 | 0.0083 ± 0.0029 | 33.9518 ± 1.6114 | 0.2482 ± 0.0116 | 0.0070 ± 0.0000 | 20.9659 ± 1.1908 | 0.0441 ± 0.0150 | 0.0107 ± 0.0013 |
| Radius graph | 0.8381 ± 0.0372 | 1.8735 ± 0.0285 | 1.5251 ± 0.0548 | 0.0091 ± 4.52e-04 | 0.9237 ± 0.0156 | 5.41e-04 ± 1.02e-04 | 0.0070 ± 0.0000 | 0.9310 ± 0.0679 | 0.0589 ± 0.0029 | 2.64e-04 ± 9.14e-06 |
| a: coordinates + inlet only | 1.0660 ± 0.0646 | 2.4884 ± 0.1542 | 1.5725 ± 0.1105 | 0.0099 ± 8.55e-04 | 0.9852 ± 0.0017 | 1.05e-04 ± 1.22e-05 | 0.0070 ± 0.0000 | 4.3605 ± 0.0587 | 0.0658 ± 0.0015 | 1.59e-04 ± 1.01e-05 |
| c: + distance | 1.2300 ± 0.1015 | 3.0605 ± 0.6221 | 2.0049 ± 0.5687 | 0.0143 ± 0.0016 | 0.8963 ± 0.0088 | 7.23e-04 ± 6.72e-05 | 0.0070 ± 0.0000 | 1.0632 ± 0.1399 | 0.0793 ± 0.0032 | 1.81e-04 ± 3.99e-05 |
| d: + normals + distance | 7.6777 ± 0.6340 | 1.8463 ± 0.1419 | 1.0874 ± 0.1439 | 0.0079 ± 0.0010 | 12.6136 ± 1.0212 | 0.0960 ± 0.0073 | 0.0070 ± 0.0000 | 7.6530 ± 0.6018 | 0.0418 ± 0.0019 | 0.0088 ± 0.0015 |

True pressure drag on this test set: median 0.0034, smallest |CD_p| 5.82e-04; 38 of 200 simulations have |CD_p| < 0.002, where a relative error is inflated by the small denominator. Read the pressure part through its absolute and median errors.

Exploratory comparisons (full; own Holm family per metric):

| metric | comparison | median diff [95% CI] | Hodges–Lehmann [95% CI] | rank-biserial [95% CI] | p (Holm) | significant |
|---|---|---|---|---|---|---|
| CD pressure abs. | baseline − sdf | 0.0019 [0.0012, 0.0027] | 0.0022 [0.0015, 0.0030] | 0.45 [0.30, 0.58] | 8.3e-08 | **yes** |
| CD pressure abs. | baseline − point_cloud | 0.0056 [0.0042, 0.0076] | 0.0066 [0.0055, 0.0080] | 0.85 [0.77, 0.92] | 1.2e-24 | **yes** |
| CD pressure abs. | baseline − mesh_graph | 0.0054 [0.0038, 0.0064] | 0.0065 [0.0052, 0.0080] | 0.81 [0.73, 0.89] | 1.5e-22 | **yes** |
| CD pressure abs. | sdf − point_cloud | 0.0035 [0.0024, 0.0046] | 0.0045 [0.0034, 0.0058] | 0.66 [0.54, 0.77] | 1.7e-15 | **yes** |
| CD pressure abs. | sdf − mesh_graph | 0.0027 [0.0018, 0.0038] | 0.0042 [0.0031, 0.0055] | 0.62 [0.50, 0.74] | 5.6e-14 | **yes** |
| CD pressure abs. | point_cloud − mesh_graph | -5.82e-04 [-0.0012, 5.72e-05] | -7.13e-04 [-0.0014, -1.79e-05] | -0.16 [-0.32, -0.00] | 0.044 | **yes** † |
| CD pressure rel. | baseline − sdf | 0.4680 [0.3456, 0.6334] | 0.5242 [0.3452, 0.7173] | 0.43 [0.29, 0.57] | 2e-07 | **yes** |
| CD pressure rel. | baseline − point_cloud | 1.6384 [1.3826, 1.8526] | 1.7123 [1.4907, 1.9484] | 0.88 [0.81, 0.94] | 1.4e-26 | **yes** |
| CD pressure rel. | baseline − mesh_graph | 1.5055 [1.2992, 1.7251] | 1.6061 [1.3629, 1.8680] | 0.86 [0.78, 0.92] | 4.2e-25 | **yes** |
| CD pressure rel. | sdf − point_cloud | 1.0532 [0.7658, 1.2265] | 1.1432 [0.8993, 1.4061] | 0.68 [0.56, 0.78] | 3.3e-16 | **yes** |
| CD pressure rel. | sdf − mesh_graph | 0.8471 [0.6060, 1.1723] | 1.0129 [0.7663, 1.2823] | 0.63 [0.51, 0.74] | 2.9e-14 | **yes** |
| CD pressure rel. | point_cloud − mesh_graph | -0.1576 [-0.3505, 0.0120] | -0.1600 [-0.3366, 0.0159] | -0.15 [-0.31, 0.02] | 0.074 | no |
| CD friction rel. | baseline − sdf | 0.0809 [0.0767, 0.0867] | 0.0801 [0.0760, 0.0842] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| CD friction rel. | baseline − point_cloud | -31.0801 [-32.5083, -29.4892] | -32.1856 [-33.5053, -30.9600] | -1.00 [-1.00, -1.00] | 8.6e-34 | **yes** |
| CD friction rel. | baseline − mesh_graph | 0.0710 [0.0597, 0.0842] | 0.0726 [0.0595, 0.0863] | 0.73 [0.63, 0.82] | 6.4e-19 | **yes** |
| CD friction rel. | sdf − point_cloud | -31.1553 [-32.6029, -29.5748] | -32.2765 [-33.5937, -31.0356] | -1.00 [-1.00, -1.00] | 8.6e-34 | **yes** |
| CD friction rel. | sdf − mesh_graph | -0.0073 [-0.0277, 0.0085] | -0.0079 [-0.0221, 0.0066] | -0.09 [-0.25, 0.07] | 0.28 | no |
| CD friction rel. | point_cloud − mesh_graph | 31.0686 [29.5755, 32.6812] | 32.2578 [31.0253, 33.5764] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |

† Significant, but the bootstrap interval of the median paired difference includes zero: the test and that interval measure different things. The Hodges–Lehmann estimate and its interval belong to the Wilcoxon test; read these differences as small.

## RQ3: cost (protocol Section 6 and Amendment 4)

Seed-0 unseen-shape model of each representation, first 20 unseen-shape test simulations, batch size 1, 2 warm-up runs then median of 5 repeats, GPU otherwise idle (NVIDIA GeForce RTX 4060 Laptop GPU, AMD Ryzen 9 7845HX with Radeon Graphics, torch 2.15.0+cu132). Times per simulation on the full mesh; end-to-end = sum of the parts; speed-up = 1,500 s (OpenFOAM, 25 min on 16 cores) ÷ end-to-end. Training: compiled step time in fast mode, projected to 720 simulations × 398 epochs. Training hours logged in each run are not comparable between models (shared GPU, power cuts; Amendment 4) and are not reported here.

| model | parameters | geometry (s) | data prep. (s) | graph (s) | model (s) | forces (s) | end-to-end (s) | speed-up vs OpenFOAM | train step (ms) | training, projected (h) | peak GPU train / predict (GB) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| No geometry (baseline) | 75,690 | 0.000 | 0.019 | 0.000 | 0.050 | 0.246 | 0.315 | 4,755× | 7.2 | 0.57 | 0.29 / 0.06 |
| Distance field (SDF) | 75,625 | 0.150 | 0.019 | 0.000 | 0.039 | 0.245 | 0.451 | 3,326× | 7.0 | 0.56 | 0.26 / 0.07 |
| Point cloud | 75,092 | 0.001 | 0.019 | 0.000 | 0.012 | 0.245 | 0.277 | 5,421× | 5.4 | 0.43 | 0.20 / 0.07 |
| Radius graph | 73,964 | 0.000 | 0.020 | 0.054 | 0.564 | 0.247 | 0.886 | 1,693× | 118.6 | 9.44 | 3.91 / 0.80 |
| a: coordinates + inlet only | 74,964 | 0.000 | 0.019 | 0.000 | 0.012 | 0.246 | 0.277 | 5,418× | 5.6 | 0.45 | 0.20 / 0.07 |
| c: + distance | 75,028 | 0.149 | 0.019 | 0.000 | 0.013 | 0.245 | 0.427 | 3,512× | 5.7 | 0.45 | 0.20 / 0.07 |
| d: + normals + distance | 75,156 | 0.150 | 0.019 | 0.000 | 0.012 | 0.244 | 0.425 | 3,534× | 5.7 | 0.46 | 0.20 / 0.07 |

