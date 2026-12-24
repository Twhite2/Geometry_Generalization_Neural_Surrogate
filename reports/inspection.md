# AirfRANS inspection

Root: `data/Dataset`  
Simulation folders on disk: **1000**

## Manifest splits

| split | count |
|---|---|
| full_train | 800 |
| scarce_train | 200 |
| reynolds_train | 504 |
| aoa_train | 804 |
| full_test | 200 |
| reynolds_test | 496 |
| aoa_test | 196 |

Folders not in any split: 0; split names without folder: 0

## Flow conditions and geometry (parsed from names, all simulations)

|           |   count |       mean |        std |        min |        25% |        50% |        75% |        max |
|:----------|--------:|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|
| u_inf     |    1000 | 62.19      | 17.89      | 31.28      | 46.45      | 62.4       | 77.35      | 93.59      |
| aoa_deg   |    1000 |  4.527     |  5.476     | -4.94      | -0.214     |  3.994     |  9.031     | 14.93      |
| reynolds  |    1000 |  4.013e+06 |  1.154e+06 |  2.018e+06 |  2.997e+06 |  4.027e+06 |  4.991e+06 |  6.039e+06 |
| thickness |    1000 |  0.1251    |  0.0427    |  0.05008   |  0.09082   |  0.1258    |  0.1614    |  0.1999    |
| camber    |    1000 |  0.02415   |  0.01878   |  0         |  0.007945  |  0.02193   |  0.03707   |  0.06998   |

NACA families: {'4-digit': 489, '5-digit': 511}  
Distinct NACA parameter sets: 1000; sets used by >1 simulation: 0 (covering 0 simulations)  
Kinematic viscosity used for Re: 1.5498e-05 m²/s, chord 1.0 m

## One simulation in detail: `airFoil2D_SST_36.622_11.319_3.941_5.424_1.0_16.283`

- nodes: 181,794 (surface nodes: 1,025; airfoil .vtp points: 1,025)
- read time: 0.29 s; in memory 16.6 MB (float64) / 8.3 MB (float32)
- domain x (-2.159128189086914, 4.226741313934326), y (-1.6180307865142822, 1.6138869524002075)
- minimum distance-to-airfoil value: 0.000e+00 (should be >= 0: all nodes are in the fluid)
- non-zero normals on non-surface nodes: 0 (should be 0)

Column ranges (layout used by `af.dataset.load`):

|         |         mean |         std |        min |       max |
|:--------|-------------:|------------:|-----------:|----------:|
| x       |    0.5005    |   0.701     |    -2.159  |   4.227   |
| y       |    0.02529   |   0.3422    |    -1.618  |   1.614   |
| u_in_x  |   35.91      |   1.421e-14 |    35.91   |  35.91    |
| u_in_y  |    7.188     |   8.882e-16 |     7.188  |   7.188   |
| dist    |    0.2307    |   0.4749    |     0      |   3.542   |
| n_x     |    0.001763  |   0.04464   |    -0.9977 |   1       |
| n_y     |    0.0001369 |   0.06035   |    -1      |   1       |
| ux      |   21.99      |  16.82      |   -16.8    |  65.92    |
| uy      |   12.38      |  17.99      |    -6.223  |  64.46    |
| p       | -236.4       | 591.7       | -1944      | 671.1     |
| nut     |    0.001172  |   0.003836  |     0      |   0.02677 |
| surface |    0.005638  |   0.07488   |     0      |   1       |

Reference force coefficients (from true CFD fields): CD = 0.02276 (pressure 0.01510, viscous 0.00766), CL = 1.3882 (pressure 1.3877, viscous 0.00048); computed in 0.51 s

## Mesh size over 25 random simulations

|            |   count |         mean |        std |         min |         25% |          50% |          75% |          max |
|:-----------|--------:|-------------:|-----------:|------------:|------------:|-------------:|-------------:|-------------:|
| n_nodes    |      25 |    1.805e+05 | 5821       |   1.651e+05 |    1.78e+05 |    1.809e+05 |    1.832e+05 |    1.945e+05 |
| n_surface  |      25 | 1016         |   39.58    | 911         | 1000        | 1019         | 1034         | 1110         |
| read_s     |      25 |    0.2667    |    0.01539 |   0.2427    |    0.2532   |    0.2674    |    0.2797    |    0.2931    |
| mb_float64 |      25 |   16.53      |    0.5329  |  15.12      |   16.3      |   16.56      |   16.77      |   17.8       |

Estimated whole dataset in RAM: 16.1 GB float64 / 8.1 GB float32

## Radius graph on a 32,000-node sample (r = 0.05 m, max 64 neighbours, cuda)

- edges: 1,665,998; mean degree 52.1, nodes at the 64 cap: 74.7%, isolated nodes: 474
- build time: 76.7 ms (first call includes warm-up)
- one edge-feature tensor at width 64: 0.40 GB (training stores several per message-passing layer)
- one edge-feature tensor at width 128: 0.79 GB (training stores several per message-passing layer)
