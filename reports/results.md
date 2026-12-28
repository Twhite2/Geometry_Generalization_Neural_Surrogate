# Results

> **Preliminary.** Not finished yet: mesh_graph (aoa: 0/3 seeds); mesh_graph (full: 0/3 seeds); mesh_graph (reynolds: 0/3 seeds); mesh_graph (scarce: 0/3 seeds); mesh_graph (unseen_shape: 2/3 seeds). These models are left out of the tables' statistics until all 3 seeds are done. Re-run `scripts/analyze.py` when the experiment has finished.

Test sets as frozen in `splits/splits.json`. Each cell: mean over test simulations, then mean ± standard deviation over the 3 training seeds. Primary metrics (protocol Section 5): field MSE = normalised volume MSE averaged over u_x, u_y, p, ν_t; drag relative error; lift absolute error. Statistics: per-simulation errors averaged over seeds, paired two-sided Wilcoxon signed-rank tests, Holm correction over all pairwise comparisons within one metric and split; difference = error(first) − error(second), negative = first model better.

## RQ1: unseen-shape test set (200 airfoils farthest from the median shape)

| model | seeds | Field MSE (vol.) | Drag rel. err. | Lift abs. err. | Lift rel. err. | Drag abs. err. | Spearman CD | Spearman CL | CL within 5% |
|---|---|---|---|---|---|---|---|---|---|
| No geometry (baseline) | 3 | 0.4010 ± 0.0041 | 1.9609 ± 0.0878 | 0.1881 ± 0.0144 | 0.4654 ± 0.0777 | 0.0277 ± 0.0019 | -0.284 ± 0.110 | 0.921 ± 0.011 | 0.117 ± 0.014 |
| Distance field (SDF) | 3 | 0.2435 ± 0.0017 | 1.7745 ± 0.0713 | 0.1596 ± 0.0073 | 0.3237 ± 0.0362 | 0.0257 ± 0.0012 | 0.012 ± 0.093 | 0.924 ± 0.007 | 0.180 ± 0.020 |
| Point cloud | 3 | 0.1171 ± 0.0414 | 21.3417 ± 0.2767 | 0.0863 ± 0.0198 | 0.2054 ± 0.0470 | 0.2492 ± 0.0026 | 0.166 ± 0.035 | 0.967 ± 0.027 | 0.403 ± 0.073 |
| Radius graph | 2 | 0.1391 ± 0.0012 | 1.1910 ± 0.0793 | 0.1057 ± 0.0045 | 0.2177 ± 0.0018 | 0.0171 ± 0.0012 | 0.185 ± 0.065 | 0.963 ± 0.005 | 0.250 ± 0.021 |

## All splits: primary metrics

| Field MSE (vol.) | unseen_shape | full | aoa | reynolds | scarce |
|---|---|---|---|---|---|
| No geometry (baseline) | 0.4010 ± 0.0041 | 0.3261 ± 0.0132 | 1.4171 ± 0.2098 | 0.5089 ± 0.0224 | 0.4952 ± 0.0247 |
| Distance field (SDF) | 0.2435 ± 0.0017 | 0.1497 ± 0.0014 | 1.1667 ± 0.2828 | 0.5221 ± 0.0527 | 0.5031 ± 0.0368 |
| Point cloud | 0.1171 ± 0.0414 | 0.0398 ± 0.0060 | 0.2648 ± 0.1687 | 0.0905 ± 0.0058 | 0.1293 ± 0.0052 |
| Radius graph | 0.1391 ± 0.0012 | – | – | – | – |

| Drag rel. err. | unseen_shape | full | aoa | reynolds | scarce |
|---|---|---|---|---|---|
| No geometry (baseline) | 1.9609 ± 0.0878 | 1.5548 ± 0.0770 | 1.6037 ± 0.2176 | 2.7398 ± 0.8313 | 2.1306 ± 0.2212 |
| Distance field (SDF) | 1.7745 ± 0.0713 | 1.4155 ± 0.1985 | 2.1372 ± 0.0717 | 2.9423 ± 0.3620 | 2.3824 ± 0.1837 |
| Point cloud | 21.3417 ± 0.2767 | 20.9765 ± 1.1811 | 17.2718 ± 0.3578 | 22.5782 ± 1.3667 | 24.6953 ± 1.3542 |
| Radius graph | 1.1910 ± 0.0793 | – | – | – | – |

| Lift abs. err. | unseen_shape | full | aoa | reynolds | scarce |
|---|---|---|---|---|---|
| No geometry (baseline) | 0.1881 ± 0.0144 | 0.1127 ± 0.0013 | 0.2369 ± 0.0387 | 0.2738 ± 0.0571 | 0.1892 ± 0.0359 |
| Distance field (SDF) | 0.1596 ± 0.0073 | 0.0997 ± 0.0060 | 0.2066 ± 0.0634 | 0.2488 ± 0.0153 | 0.2249 ± 0.0249 |
| Point cloud | 0.0863 ± 0.0198 | 0.0451 ± 0.0145 | 0.0566 ± 0.0018 | 0.0869 ± 0.0093 | 0.0951 ± 0.0013 |
| Radius graph | 0.1057 ± 0.0045 | – | – | – | – |

Supporting: **median** over test simulations (then mean ± sd over seeds). Where mean and median rank two models differently, a few simulations with very large errors drive the mean; the paired tests below follow the typical simulation.

| Field MSE (vol.) (median) | unseen_shape | full | aoa | reynolds | scarce |
|---|---|---|---|---|---|
| No geometry (baseline) | 0.2111 ± 0.0028 | 0.2220 ± 0.0127 | 0.4246 ± 0.0262 | 0.2962 ± 0.0181 | 0.2903 ± 0.0121 |
| Distance field (SDF) | 0.0775 ± 8.02e-04 | 0.0613 ± 0.0020 | 0.2526 ± 0.0377 | 0.2087 ± 0.0357 | 0.3081 ± 0.0304 |
| Point cloud | 0.0360 ± 0.0020 | 0.0295 ± 0.0058 | 0.0482 ± 2.58e-04 | 0.0546 ± 0.0092 | 0.0601 ± 0.0118 |
| Radius graph | 0.0678 ± 0.0019 | – | – | – | – |

| Drag rel. err. (median) | unseen_shape | full | aoa | reynolds | scarce |
|---|---|---|---|---|---|
| No geometry (baseline) | 1.6014 ± 0.1032 | 1.3874 ± 0.1445 | 1.2309 ± 0.2888 | 2.3587 ± 0.8916 | 1.6486 ± 0.2623 |
| Distance field (SDF) | 1.4256 ± 0.0222 | 1.1531 ± 0.1582 | 1.9861 ± 0.0912 | 2.2341 ± 0.3501 | 1.6520 ± 0.1024 |
| Point cloud | 21.0218 ± 0.4346 | 20.8006 ± 1.3415 | 18.3182 ± 0.3213 | 20.1403 ± 0.8416 | 24.2320 ± 1.0609 |
| Radius graph | 0.8030 ± 0.1033 | – | – | – | – |

| Lift abs. err. (median) | unseen_shape | full | aoa | reynolds | scarce |
|---|---|---|---|---|---|
| No geometry (baseline) | 0.1458 ± 0.0309 | 0.0678 ± 0.0059 | 0.1484 ± 0.0459 | 0.1912 ± 0.0654 | 0.1375 ± 0.0402 |
| Distance field (SDF) | 0.0914 ± 0.0099 | 0.0570 ± 0.0057 | 0.1278 ± 0.0174 | 0.1767 ± 0.0171 | 0.1776 ± 0.0409 |
| Point cloud | 0.0422 ± 0.0071 | 0.0310 ± 0.0067 | 0.0443 ± 0.0013 | 0.0560 ± 0.0025 | 0.0700 ± 0.0155 |
| Radius graph | 0.0569 ± 2.98e-04 | – | – | – | – |

## Generalization gap (unseen-shape / full-data test error)

Ratio of run-level mean errors, computed per seed, then mean ± sd over seeds. 1 = no loss on unseen shapes; larger = more degradation.

| model | Field MSE (vol.) | Drag rel. err. | Lift abs. err. | Lift rel. err. | Drag abs. err. |
|---|---|---|---|---|---|
| No geometry (baseline) | 1.23 ± 0.06 | 1.26 ± 0.11 | 1.67 ± 0.13 | 1.56 ± 0.27 | 1.27 ± 0.15 |
| Distance field (SDF) | 1.63 ± 0.03 | 1.27 ± 0.14 | 1.60 ± 0.07 | 1.27 ± 0.18 | 1.28 ± 0.09 |
| Point cloud | 3.00 ± 1.22 | 1.02 ± 0.04 | 2.00 ± 0.64 | 1.40 ± 0.35 | 1.04 ± 0.05 |

Supporting: absolute increase (unseen-shape − full-data error), per seed, then mean ± sd. A ratio can be large only because the full-data error is small.

| model | Field MSE (vol.) | Drag rel. err. | Lift abs. err. |
|---|---|---|---|
| No geometry (baseline) | 0.0749 ± 0.0154 | 0.4061 ± 0.1608 | 0.0754 ± 0.0147 |
| Distance field (SDF) | 0.0938 ± 0.0030 | 0.3590 ± 0.1714 | 0.0599 ± 0.0052 |
| Point cloud | 0.0773 ± 0.0434 | 0.3652 ± 0.9185 | 0.0412 ± 0.0196 |

Per seed, field MSE (vol.): unseen-shape / full-data (ratio).

| model | seed 0 | seed 1 | seed 2 |
|---|---|---|---|
| No geometry (baseline) | 0.4002 / 0.3408 (1.17) | 0.3974 / 0.3223 (1.23) | 0.4055 / 0.3153 (1.29) |
| Distance field (SDF) | 0.2425 / 0.1504 (1.61) | 0.2426 / 0.1505 (1.61) | 0.2454 / 0.1481 (1.66) |
| Point cloud | 0.1649 / 0.0376 (4.38) | 0.0957 / 0.0466 (2.05) | 0.0907 / 0.0351 (2.58) |
| a: coordinates + inlet only | 0.1798 / 0.1124 (1.60) | 0.2077 / 0.1148 (1.81) | 0.1793 / 0.1170 (1.53) |
| c: + distance | 0.0666 / 0.0465 (1.43) | 0.0570 / 0.0300 (1.90) | 0.0642 / 0.0314 (2.04) |
| d: + normals + distance | 0.0602 / 0.0126 (4.79) | 0.0613 / 0.0167 (3.66) | 0.0577 / 0.0174 (3.32) |

## Unseen-shape test set by NACA family

| model | family | Field MSE (vol.) | Drag rel. err. | Lift abs. err. |
|---|---|---|---|---|
| No geometry (baseline) | 4-digit | 0.4034 ± 0.0054 | 2.3897 ± 0.1114 | 0.2881 ± 0.0148 |
| No geometry (baseline) | 5-digit | 0.3988 ± 0.0036 | 1.5489 ± 0.1269 | 0.0920 ± 0.0142 |
| Distance field (SDF) | 4-digit | 0.2452 ± 0.0029 | 2.1102 ± 0.1322 | 0.2463 ± 0.0138 |
| Distance field (SDF) | 5-digit | 0.2419 ± 0.0054 | 1.4520 ± 0.1035 | 0.0763 ± 0.0024 |
| Point cloud | 4-digit | 0.1344 ± 0.0778 | 20.5607 ± 0.5702 | 0.1269 ± 0.0370 |
| Point cloud | 5-digit | 0.1004 ± 0.0086 | 22.0921 ± 0.5026 | 0.0473 ± 0.0035 |
| Radius graph | 4-digit | 0.1425 ± 3.69e-04 | 1.4909 ± 0.1127 | 0.1651 ± 0.0097 |
| Radius graph | 5-digit | 0.1359 ± 0.0020 | 0.9029 ± 0.0473 | 0.0487 ± 4.67e-04 |

## Pairwise comparisons (Wilcoxon, Holm within metric and split)

### unseen_shape (pending, not compared: mesh_graph)

| metric | comparison | median diff [95% CI] | rank-biserial [95% CI] | p (Holm) | significant |
|---|---|---|---|---|---|
| Field MSE (vol.) | baseline − sdf | 0.1242 [0.1013, 0.1377] | 0.97 [0.92, 1.00] | 2.8e-32 | **yes** |
| Field MSE (vol.) | baseline − point_cloud | 0.1736 [0.1478, 0.1854] | 0.90 [0.82, 0.97] | 4.3e-28 | **yes** |
| Field MSE (vol.) | sdf − point_cloud | 0.0318 [0.0207, 0.0454] | 0.80 [0.69, 0.89] | 1.6e-22 | **yes** |
| Drag rel. err. | baseline − sdf | 0.1742 [0.0505, 0.2561] | 0.26 [0.10, 0.41] | 0.0015 | **yes** |
| Drag rel. err. | baseline − point_cloud | -20.0139 [-20.9370, -18.2984] | -1.00 [-1.00, -1.00] | 4.6e-34 | **yes** |
| Drag rel. err. | sdf − point_cloud | -20.0511 [-21.2532, -18.5014] | -1.00 [-1.00, -1.00] | 4.6e-34 | **yes** |
| Lift abs. err. | baseline − sdf | 0.0133 [0.0069, 0.0244] | 0.32 [0.17, 0.46] | 0.0001 | **yes** |
| Lift abs. err. | baseline − point_cloud | 0.0852 [0.0662, 0.1054] | 0.86 [0.79, 0.93] | 1.1e-25 | **yes** |
| Lift abs. err. | sdf − point_cloud | 0.0431 [0.0257, 0.0556] | 0.68 [0.56, 0.79] | 9.2e-17 | **yes** |

### full (pending, not compared: mesh_graph)

| metric | comparison | median diff [95% CI] | rank-biserial [95% CI] | p (Holm) | significant |
|---|---|---|---|---|---|
| Field MSE (vol.) | baseline − sdf | 0.1493 [0.1268, 0.1632] | 0.96 [0.90, 1.00] | 5e-32 | **yes** |
| Field MSE (vol.) | baseline − point_cloud | 0.1907 [0.1611, 0.2219] | 1.00 [1.00, 1.00] | 4.3e-34 | **yes** |
| Field MSE (vol.) | sdf − point_cloud | 0.0284 [0.0215, 0.0462] | 0.98 [0.97, 0.99] | 3.4e-33 | **yes** |
| Drag rel. err. | baseline − sdf | 0.1678 [0.0388, 0.2327] | 0.29 [0.13, 0.44] | 0.00047 | **yes** |
| Drag rel. err. | baseline − point_cloud | -19.5003 [-20.7320, -18.6832] | -1.00 [-1.00, -1.00] | 4.3e-34 | **yes** |
| Drag rel. err. | sdf − point_cloud | -19.7815 [-20.9578, -18.8440] | -1.00 [-1.00, -1.00] | 4.3e-34 | **yes** |
| Lift abs. err. | baseline − sdf | 0.0107 [0.0054, 0.0155] | 0.37 [0.23, 0.52] | 4.5e-06 | **yes** |
| Lift abs. err. | baseline − point_cloud | 0.0339 [0.0282, 0.0395] | 0.87 [0.80, 0.93] | 2.7e-26 | **yes** |
| Lift abs. err. | sdf − point_cloud | 0.0254 [0.0193, 0.0317] | 0.72 [0.61, 0.81] | 2.6e-18 | **yes** |

### aoa (pending, not compared: mesh_graph)

| metric | comparison | median diff [95% CI] | rank-biserial [95% CI] | p (Holm) | significant |
|---|---|---|---|---|---|
| Field MSE (vol.) | baseline − sdf | 0.1597 [0.1305, 0.1902] | 0.95 [0.89, 1.00] | 9.5e-31 | **yes** |
| Field MSE (vol.) | baseline − point_cloud | 0.3502 [0.2529, 0.4810] | 0.99 [0.97, 1.00] | 1e-32 | **yes** |
| Field MSE (vol.) | sdf − point_cloud | 0.1796 [0.0863, 0.2333] | 0.98 [0.94, 1.00] | 3.1e-32 | **yes** |
| Drag rel. err. | baseline − sdf | -0.5422 [-0.7722, -0.2802] | -0.42 [-0.55, -0.27] | 4.5e-07 | **yes** |
| Drag rel. err. | baseline − point_cloud | -17.7466 [-19.4086, -9.7245] | -1.00 [-1.00, -1.00] | 2e-33 | **yes** |
| Drag rel. err. | sdf − point_cloud | -16.3661 [-17.7378, -9.5801] | -1.00 [-1.00, -1.00] | 2e-33 | **yes** |
| Lift abs. err. | baseline − sdf | 0.0136 [0.0031, 0.0213] | 0.30 [0.15, 0.45] | 0.00021 | **yes** |
| Lift abs. err. | baseline − point_cloud | 0.0888 [0.0717, 0.1147] | 0.93 [0.89, 0.97] | 2.5e-29 | **yes** |
| Lift abs. err. | sdf − point_cloud | 0.0870 [0.0713, 0.1054] | 0.92 [0.87, 0.96] | 1e-28 | **yes** |

### reynolds (pending, not compared: mesh_graph)

| metric | comparison | median diff [95% CI] | rank-biserial [95% CI] | p (Holm) | significant |
|---|---|---|---|---|---|
| Field MSE (vol.) | baseline − sdf | 0.0515 [0.0421, 0.0569] | 0.33 [0.23, 0.43] | 1e-10 | **yes** |
| Field MSE (vol.) | baseline − point_cloud | 0.2391 [0.2065, 0.2757] | 0.95 [0.91, 0.98] | 1.8e-74 | **yes** |
| Field MSE (vol.) | sdf − point_cloud | 0.1586 [0.1358, 0.1875] | 0.98 [0.96, 1.00] | 1.2e-79 | **yes** |
| Drag rel. err. | baseline − sdf | 0.0725 [-0.0658, 0.1753] | -0.04 [-0.14, 0.06] | 0.45 | no |
| Drag rel. err. | baseline − point_cloud | -18.3682 [-19.1789, -17.5134] | -1.00 [-1.00, -1.00] | 1.7e-82 | **yes** |
| Drag rel. err. | sdf − point_cloud | -17.7464 [-18.8096, -16.8977] | -1.00 [-1.00, -1.00] | 1.7e-82 | **yes** |
| Lift abs. err. | baseline − sdf | 0.0109 [-2.93e-04, 0.0180] | 0.18 [0.08, 0.27] | 0.00052 | **yes** |
| Lift abs. err. | baseline − point_cloud | 0.1244 [0.0966, 0.1501] | 0.96 [0.94, 0.98] | 1.7e-76 | **yes** |
| Lift abs. err. | sdf − point_cloud | 0.1197 [0.1052, 0.1363] | 0.95 [0.93, 0.97] | 7.1e-75 | **yes** |

### scarce (pending, not compared: mesh_graph)

| metric | comparison | median diff [95% CI] | rank-biserial [95% CI] | p (Holm) | significant |
|---|---|---|---|---|---|
| Field MSE (vol.) | baseline − sdf | -0.0120 [-0.0144, -0.0087] | -0.32 [-0.48, -0.17] | 6.8e-05 | **yes** |
| Field MSE (vol.) | baseline − point_cloud | 0.2226 [0.1785, 0.2652] | 1.00 [1.00, 1.00] | 4.3e-34 | **yes** |
| Field MSE (vol.) | sdf − point_cloud | 0.2420 [0.1981, 0.2802] | 1.00 [1.00, 1.00] | 4.3e-34 | **yes** |
| Drag rel. err. | baseline − sdf | -0.1384 [-0.2768, 0.0427] | -0.20 [-0.34, -0.03] | 0.015 | **yes** |
| Drag rel. err. | baseline − point_cloud | -22.6344 [-24.3404, -20.5597] | -1.00 [-1.00, -1.00] | 5e-34 | **yes** |
| Drag rel. err. | sdf − point_cloud | -22.8552 [-24.5039, -20.7208] | -1.00 [-1.00, -0.99] | 5e-34 | **yes** |
| Lift abs. err. | baseline − sdf | -0.0391 [-0.0493, -0.0232] | -0.48 [-0.61, -0.33] | 5.2e-09 | **yes** |
| Lift abs. err. | baseline − point_cloud | 0.0644 [0.0536, 0.0839] | 0.83 [0.75, 0.90] | 3.3e-24 | **yes** |
| Lift abs. err. | sdf − point_cloud | 0.1031 [0.0898, 0.1256] | 0.95 [0.91, 0.99] | 4.8e-31 | **yes** |

## RQ2: error by flow region (unseen-shape test set, 0.02 m boundary layer)

Normalised MSE per region, mean over the four fields (per-field values in `reports/results/regions_unseen_shape.csv`). Region priority: trailing edge > boundary layer > wake > far field.

| model | trailing edge | boundary layer | wake | far field |
|---|---|---|---|---|
| No geometry (baseline) | 0.1762 ± 0.0041 | 0.6313 ± 0.0098 | 0.8032 ± 0.0159 | 0.0883 ± 0.0022 |
| Distance field (SDF) | 0.1177 ± 0.0013 | 0.3217 ± 0.0046 | 0.8665 ± 0.0085 | 0.0518 ± 5.59e-04 |
| Point cloud | 0.0694 ± 0.0164 | 0.1745 ± 0.0932 | 0.1987 ± 0.0100 | 0.0429 ± 0.0026 |
| Radius graph | 0.1697 ± 3.04e-04 | 0.0971 ± 0.0023 | 0.7977 ± 0.0024 | 0.0496 ± 2.41e-05 |

## Ablation: fixed PointNet encoder, geometric inputs varied

### unseen_shape

| model | seeds | Field MSE (vol.) | Drag rel. err. | Lift abs. err. | Lift rel. err. | Drag abs. err. | Spearman CD | Spearman CL | CL within 5% |
|---|---|---|---|---|---|---|---|---|---|
| a: coordinates + inlet only | 3 | 0.1889 ± 0.0162 | 1.7774 ± 0.2585 | 0.1715 ± 0.0434 | 0.4395 ± 0.0732 | 0.0256 ± 0.0039 | 0.063 ± 0.058 | 0.829 ± 0.091 | 0.273 ± 0.045 |
| b: + normals | 3 | 0.1171 ± 0.0414 | 21.3417 ± 0.2767 | 0.0863 ± 0.0198 | 0.2054 ± 0.0470 | 0.2492 ± 0.0026 | 0.166 ± 0.035 | 0.967 ± 0.027 | 0.403 ± 0.073 |
| c: + distance | 3 | 0.0626 ± 0.0050 | 1.2393 ± 0.1800 | 0.1074 ± 0.0310 | 0.3037 ± 0.0911 | 0.0171 ± 0.0033 | 0.070 ± 0.187 | 0.967 ± 0.016 | 0.312 ± 0.083 |
| d: + normals + distance | 3 | 0.0597 ± 0.0019 | 6.3115 ± 1.4499 | 0.0579 ± 0.0079 | 0.1400 ± 0.0100 | 0.0758 ± 0.0200 | 0.246 ± 0.243 | 0.993 ± 0.004 | 0.452 ± 0.088 |

Pairwise comparisons, unseen_shape:

| metric | comparison | median diff [95% CI] | rank-biserial [95% CI] | p (Holm) | significant |
|---|---|---|---|---|---|
| Field MSE (vol.) | abl_none − point_cloud | 0.0421 [0.0347, 0.0531] | 0.89 [0.80, 0.97] | 1.7e-27 | **yes** |
| Field MSE (vol.) | abl_none − abl_dist | 0.0683 [0.0585, 0.0812] | 0.99 [0.96, 1.00] | 3.8e-33 | **yes** |
| Field MSE (vol.) | abl_none − abl_both | 0.0730 [0.0630, 0.0874] | 1.00 [0.99, 1.00] | 1.1e-33 | **yes** |
| Field MSE (vol.) | point_cloud − abl_dist | 0.0183 [0.0156, 0.0237] | 0.96 [0.91, 1.00] | 1.4e-31 | **yes** |
| Field MSE (vol.) | point_cloud − abl_both | 0.0277 [0.0210, 0.0301] | 0.96 [0.90, 1.00] | 1.4e-31 | **yes** |
| Field MSE (vol.) | abl_dist − abl_both | 0.0047 [0.0041, 0.0053] | 0.75 [0.62, 0.87] | 2.7e-20 | **yes** |
| Drag rel. err. | abl_none − point_cloud | -19.4244 [-21.1849, -18.6136] | -1.00 [-1.00, -0.99] | 9.7e-34 | **yes** |
| Drag rel. err. | abl_none − abl_dist | 0.2070 [0.1402, 0.3171] | 0.47 [0.34, 0.60] | 6.6e-09 | **yes** |
| Drag rel. err. | abl_none − abl_both | -4.7434 [-5.0445, -4.3079] | -0.94 [-0.98, -0.88] | 2.1e-30 | **yes** |
| Drag rel. err. | point_cloud − abl_dist | 19.8478 [18.8008, 21.4311] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Drag rel. err. | point_cloud − abl_both | 13.9021 [13.2414, 15.4969] | 0.99 [0.96, 1.00] | 4e-33 | **yes** |
| Drag rel. err. | abl_dist − abl_both | -4.8563 [-5.2564, -4.5371] | -0.99 [-1.00, -0.99] | 1.3e-33 | **yes** |
| Lift abs. err. | abl_none − point_cloud | 0.0324 [0.0258, 0.0401] | 0.72 [0.62, 0.82] | 3.6e-18 | **yes** |
| Lift abs. err. | abl_none − abl_dist | 0.0162 [0.0110, 0.0274] | 0.42 [0.29, 0.56] | 2.2e-07 | **yes** |
| Lift abs. err. | abl_none − abl_both | 0.0382 [0.0314, 0.0460] | 0.86 [0.79, 0.92] | 2.8e-25 | **yes** |
| Lift abs. err. | point_cloud − abl_dist | -0.0138 [-0.0194, -0.0092] | -0.50 [-0.63, -0.36] | 2.1e-09 | **yes** |
| Lift abs. err. | point_cloud − abl_both | 0.0109 [0.0066, 0.0148] | 0.44 [0.30, 0.57] | 1.1e-07 | **yes** |
| Lift abs. err. | abl_dist − abl_both | 0.0242 [0.0185, 0.0363] | 0.79 [0.70, 0.87] | 1.3e-21 | **yes** |

### full

| model | seeds | Field MSE (vol.) | Drag rel. err. | Lift abs. err. | Lift rel. err. | Drag abs. err. | Spearman CD | Spearman CL | CL within 5% |
|---|---|---|---|---|---|---|---|---|---|
| a: coordinates + inlet only | 3 | 0.1147 ± 0.0023 | 1.0660 ± 0.0646 | 0.0658 ± 0.0015 | 0.2244 ± 0.0394 | 0.0131 ± 3.11e-04 | 0.280 ± 0.142 | 0.988 ± 0.002 | 0.400 ± 0.031 |
| b: + normals | 3 | 0.0398 ± 0.0060 | 20.9765 ± 1.1811 | 0.0451 ± 0.0145 | 0.1486 ± 0.0249 | 0.2409 ± 0.0138 | 0.068 ± 0.011 | 0.995 ± 0.003 | 0.520 ± 0.089 |
| c: + distance | 3 | 0.0360 ± 0.0091 | 1.2300 ± 0.1015 | 0.0793 ± 0.0033 | 0.2593 ± 0.0509 | 0.0166 ± 0.0011 | 0.070 ± 0.058 | 0.983 ± 0.006 | 0.335 ± 0.040 |
| d: + normals + distance | 3 | 0.0156 ± 0.0026 | 7.6777 ± 0.6340 | 0.0448 ± 0.0026 | 0.1458 ± 0.0052 | 0.0872 ± 0.0074 | 0.130 ± 0.073 | 0.995 ± 8.41e-04 | 0.502 ± 0.015 |

Pairwise comparisons, full:

| metric | comparison | median diff [95% CI] | rank-biserial [95% CI] | p (Holm) | significant |
|---|---|---|---|---|---|
| Field MSE (vol.) | abl_none − point_cloud | 0.0505 [0.0434, 0.0582] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Field MSE (vol.) | abl_none − abl_dist | 0.0565 [0.0455, 0.0638] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Field MSE (vol.) | abl_none − abl_both | 0.0718 [0.0633, 0.0808] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Field MSE (vol.) | point_cloud − abl_dist | 0.0055 [0.0042, 0.0070] | 0.70 [0.57, 0.81] | 7.6e-18 | **yes** |
| Field MSE (vol.) | point_cloud − abl_both | 0.0201 [0.0179, 0.0225] | 0.98 [0.94, 1.00] | 5.6e-33 | **yes** |
| Field MSE (vol.) | abl_dist − abl_both | 0.0131 [0.0118, 0.0142] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Drag rel. err. | abl_none − point_cloud | -19.6518 [-21.0177, -18.8380] | -1.00 [-1.00, -1.00] | 8.6e-34 | **yes** |
| Drag rel. err. | abl_none − abl_dist | -0.0520 [-0.1065, 0.0638] | -0.13 [-0.28, 0.03] | 0.12 | no |
| Drag rel. err. | abl_none − abl_both | -6.9686 [-7.3433, -6.5614] | -1.00 [-1.00, -1.00] | 8.6e-34 | **yes** |
| Drag rel. err. | point_cloud − abl_dist | 19.6880 [18.6281, 20.9042] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Drag rel. err. | point_cloud − abl_both | 12.5549 [11.5534, 13.2611] | 1.00 [1.00, 1.00] | 8.6e-34 | **yes** |
| Drag rel. err. | abl_dist − abl_both | -6.9276 [-7.5768, -6.4568] | -0.99 [-1.00, -0.98] | 1.2e-33 | **yes** |
| Lift abs. err. | abl_none − point_cloud | 0.0117 [0.0077, 0.0149] | 0.55 [0.41, 0.67] | 5.2e-11 | **yes** |
| Lift abs. err. | abl_none − abl_dist | -0.0086 [-0.0125, -0.0015] | -0.28 [-0.42, -0.13] | 0.0013 | **yes** |
| Lift abs. err. | abl_none − abl_both | 0.0159 [0.0101, 0.0186] | 0.56 [0.42, 0.68] | 3.8e-11 | **yes** |
| Lift abs. err. | point_cloud − abl_dist | -0.0207 [-0.0246, -0.0150] | -0.72 [-0.81, -0.61] | 5.7e-18 | **yes** |
| Lift abs. err. | point_cloud − abl_both | 8.05e-04 [-0.0035, 0.0046] | 0.03 [-0.12, 0.19] | 0.67 | no |
| Lift abs. err. | abl_dist − abl_both | 0.0202 [0.0147, 0.0265] | 0.68 [0.56, 0.78] | 2.7e-16 | **yes** |

## Supporting, post hoc (Amendment 5): drag split into pressure and friction

_Exploratory; added after the non-graph test results were seen. Primary results above are unchanged._ Relative errors of total drag, its pressure part and its viscous (skin-friction) part; mean predicted vs true friction drag; total drag error with no-slip imposed on the surface (AirfRANS `metrics.py` convention).

### unseen_shape

| model | CD rel. | CD pressure rel. | CD pressure rel. (median) | CD pressure abs. | CD friction rel. | CD friction pred. | CD friction true | CD rel., no-slip | CL pressure abs. | CL friction abs. |
|---|---|---|---|---|---|---|---|---|---|---|
| No geometry (baseline) | 1.9609 ± 0.0878 | 5.0574 ± 0.0457 | 4.0687 ± 0.2801 | 0.0248 ± 0.0015 | 0.9979 ± 2.16e-05 | 1.54e-05 ± 1.70e-07 | 0.0071 ± 0.0000 | 13.4685 ± 0.6045 | 0.1881 ± 0.0144 | 1.80e-04 ± 2.97e-07 |
| Distance field (SDF) | 1.7745 ± 0.0713 | 4.4803 ± 0.2499 | 3.4405 ± 0.1928 | 0.0236 ± 0.0013 | 0.9224 ± 0.0053 | 5.63e-04 ± 4.11e-05 | 0.0071 ± 0.0000 | 3.0084 ± 0.2781 | 0.1596 ± 0.0073 | 1.59e-04 ± 8.39e-06 |
| Point cloud | 21.3417 ± 0.2767 | 2.7247 ± 0.2789 | 1.7319 ± 0.2629 | 0.0147 ± 0.0026 | 36.3307 ± 0.5159 | 0.2657 ± 0.0037 | 0.0071 ± 0.0000 | 21.4106 ± 0.3011 | 0.0840 ± 0.0160 | 0.0245 ± 0.0181 |
| Radius graph | 1.1910 ± 0.0793 | 2.7600 ± 0.0415 | 1.9210 ± 0.0930 | 0.0151 ± 2.40e-04 | 0.9380 ± 1.74e-04 | 4.61e-04 ± 9.26e-06 | 0.0071 ± 0.0000 | 1.8834 ± 0.2166 | 0.1058 ± 0.0046 | 2.93e-04 ± 3.01e-05 |
| a: coordinates + inlet only | 1.7774 ± 0.2585 | 4.4576 ± 0.5769 | 2.5740 ± 0.2165 | 0.0231 ± 0.0031 | 0.9809 ± 0.0025 | 1.37e-04 ± 1.69e-05 | 0.0071 ± 0.0000 | 11.4109 ± 1.3149 | 0.1715 ± 0.0435 | 2.07e-04 ± 3.63e-05 |
| c: + distance | 1.2393 ± 0.1800 | 2.6629 ± 0.2947 | 1.7521 ± 0.0198 | 0.0138 ± 0.0028 | 0.8745 ± 0.0034 | 8.83e-04 ± 2.01e-05 | 0.0071 ± 0.0000 | 0.9951 ± 0.2104 | 0.1075 ± 0.0310 | 3.07e-04 ± 9.44e-05 |
| d: + normals + distance | 6.3115 ± 1.4499 | 1.9676 ± 0.2704 | 1.4293 ± 0.3414 | 0.0106 ± 0.0021 | 10.8103 ± 2.7772 | 0.0830 ± 0.0197 | 0.0071 ± 0.0000 | 6.3386 ± 1.3684 | 0.0565 ± 0.0088 | 0.0094 ± 0.0010 |

True pressure drag on this test set: median 0.0037, smallest |CD_p| 4.58e-04; 31 of 200 simulations have |CD_p| < 0.002, where a relative error is inflated by the small denominator. Read the pressure part through its absolute and median errors.

Exploratory comparisons (unseen_shape; own Holm family per metric):

| metric | comparison | median diff [95% CI] | rank-biserial [95% CI] | p (Holm) | significant |
|---|---|---|---|---|---|
| CD pressure abs. | baseline − sdf | 0.0010 [-6.77e-05, 0.0022] | 0.15 [-0.02, 0.30] | 0.071 | no |
| CD pressure abs. | baseline − point_cloud | 0.0061 [0.0043, 0.0081] | 0.70 [0.58, 0.80] | 4e-17 | **yes** |
| CD pressure abs. | sdf − point_cloud | 0.0041 [0.0026, 0.0049] | 0.67 [0.56, 0.77] | 5.9e-16 | **yes** |
| CD pressure rel. | baseline − sdf | 0.3690 [-0.0284, 0.6787] | 0.25 [0.08, 0.40] | 0.0026 | **yes** |
| CD pressure rel. | baseline − point_cloud | 1.9624 [1.4073, 2.5814] | 0.75 [0.65, 0.84] | 1.3e-19 | **yes** |
| CD pressure rel. | sdf − point_cloud | 1.1027 [0.7519, 1.5288] | 0.68 [0.57, 0.78] | 1.2e-16 | **yes** |
| CD friction rel. | baseline − sdf | 0.0696 [0.0663, 0.0752] | 1.00 [1.00, 1.00] | 4.3e-34 | **yes** |
| CD friction rel. | baseline − point_cloud | -32.7114 [-34.4590, -31.5376] | -1.00 [-1.00, -1.00] | 4.3e-34 | **yes** |
| CD friction rel. | sdf − point_cloud | -32.7941 [-34.5724, -31.6068] | -1.00 [-1.00, -1.00] | 4.3e-34 | **yes** |

### full

| model | CD rel. | CD pressure rel. | CD pressure rel. (median) | CD pressure abs. | CD friction rel. | CD friction pred. | CD friction true | CD rel., no-slip | CL pressure abs. | CL friction abs. |
|---|---|---|---|---|---|---|---|---|---|---|
| No geometry (baseline) | 1.5548 ± 0.0770 | 3.6127 ± 0.6886 | 3.0047 ± 0.6475 | 0.0184 ± 0.0029 | 0.9990 ± 5.73e-05 | 7.10e-06 ± 3.87e-07 | 0.0070 ± 0.0000 | 9.8673 ± 0.9611 | 0.1127 ± 0.0013 | 1.50e-04 ± 3.41e-07 |
| Distance field (SDF) | 1.4155 ± 0.1985 | 3.0518 ± 0.5217 | 2.3024 ± 0.3615 | 0.0164 ± 0.0017 | 0.9189 ± 0.0047 | 5.75e-04 ± 3.37e-05 | 0.0070 ± 0.0000 | 1.4776 ± 0.1530 | 0.0997 ± 0.0060 | 1.56e-04 ± 2.81e-05 |
| Point cloud | 20.9765 ± 1.1811 | 1.7958 ± 0.3433 | 1.1572 ± 0.4134 | 0.0083 ± 0.0029 | 33.9518 ± 1.6114 | 0.2482 ± 0.0116 | 0.0070 ± 0.0000 | 20.9659 ± 1.1908 | 0.0441 ± 0.0150 | 0.0107 ± 0.0013 |
| a: coordinates + inlet only | 1.0660 ± 0.0646 | 2.4884 ± 0.1542 | 1.5725 ± 0.1105 | 0.0099 ± 8.55e-04 | 0.9852 ± 0.0017 | 1.05e-04 ± 1.22e-05 | 0.0070 ± 0.0000 | 4.3605 ± 0.0587 | 0.0658 ± 0.0015 | 1.59e-04 ± 1.01e-05 |
| c: + distance | 1.2300 ± 0.1015 | 3.0605 ± 0.6221 | 2.0049 ± 0.5687 | 0.0143 ± 0.0016 | 0.8963 ± 0.0088 | 7.23e-04 ± 6.72e-05 | 0.0070 ± 0.0000 | 1.0632 ± 0.1399 | 0.0793 ± 0.0032 | 1.81e-04 ± 3.99e-05 |
| d: + normals + distance | 7.6777 ± 0.6340 | 1.8463 ± 0.1419 | 1.0874 ± 0.1439 | 0.0079 ± 0.0010 | 12.6136 ± 1.0212 | 0.0960 ± 0.0073 | 0.0070 ± 0.0000 | 7.6530 ± 0.6018 | 0.0418 ± 0.0019 | 0.0088 ± 0.0015 |

True pressure drag on this test set: median 0.0034, smallest |CD_p| 5.82e-04; 38 of 200 simulations have |CD_p| < 0.002, where a relative error is inflated by the small denominator. Read the pressure part through its absolute and median errors.

Exploratory comparisons (full; own Holm family per metric):

| metric | comparison | median diff [95% CI] | rank-biserial [95% CI] | p (Holm) | significant |
|---|---|---|---|---|---|
| CD pressure abs. | baseline − sdf | 0.0019 [0.0012, 0.0027] | 0.45 [0.30, 0.58] | 4.2e-08 | **yes** |
| CD pressure abs. | baseline − point_cloud | 0.0056 [0.0042, 0.0076] | 0.85 [0.77, 0.92] | 5.9e-25 | **yes** |
| CD pressure abs. | sdf − point_cloud | 0.0035 [0.0024, 0.0046] | 0.66 [0.54, 0.77] | 8.6e-16 | **yes** |
| CD pressure rel. | baseline − sdf | 0.4680 [0.3456, 0.6334] | 0.43 [0.29, 0.57] | 1e-07 | **yes** |
| CD pressure rel. | baseline − point_cloud | 1.6384 [1.3826, 1.8526] | 0.88 [0.81, 0.94] | 6.9e-27 | **yes** |
| CD pressure rel. | sdf − point_cloud | 1.0532 [0.7658, 1.2265] | 0.68 [0.56, 0.78] | 1.6e-16 | **yes** |
| CD friction rel. | baseline − sdf | 0.0809 [0.0767, 0.0867] | 1.00 [1.00, 1.00] | 4.3e-34 | **yes** |
| CD friction rel. | baseline − point_cloud | -31.0801 [-32.5083, -29.4892] | -1.00 [-1.00, -1.00] | 4.3e-34 | **yes** |
| CD friction rel. | sdf − point_cloud | -31.1553 [-32.6029, -29.5748] | -1.00 [-1.00, -1.00] | 4.3e-34 | **yes** |

