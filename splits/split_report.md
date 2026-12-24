# Split report

`splits/splits.json` sha256: `6119bf14f84d82c53b43b086f534ff7da5a1feb604656d6920dfc747493f302e`

## Sizes

| task | train | val | test |
|---|---|---|---|
| unseen_shape | 720 | 80 | 200 |
| full | 720 | 80 | 200 |
| scarce | 180 | 20 | 200 |
| reynolds | 454 | 50 | 496 |
| aoa | 724 | 80 | 196 |

## Unseen-shape split

Stratified by NACA family (test places in proportion to family size; standardisation and median airfoil computed within each family).

| family | test places | median thickness | median camber | distance cut-off |
|---|---|---|---|---|
| 4-digit | 98 | 12.47% | 2.37% | 1.774 |
| 5-digit | 102 | 12.65% | 2.13% | 1.778 |

### Composition by subset

| subset   |   n |   pct_4digit |   thick_min |   thick_max |   camber_min |   camber_max |   pct_symmetric |
|:---------|----:|-------------:|------------:|------------:|-------------:|-------------:|----------------:|
| train    | 720 |         47.9 |      0.0516 |       0.2   |            0 |       0.0643 |            12.2 |
| val      |  80 |         57.5 |      0.0542 |       0.193 |            0 |       0.0607 |            13.8 |
| test     | 200 |         49   |      0.0501 |       0.2   |            0 |       0.07   |            10.5 |

Test airfoils with camber above anything in train/val: 30  
Test airfoils by family: {'5-digit': 102, '4-digit': 98}  
Airfoils with camber > 5% (all 4-digit): 101, of which in test: 58

### Flow-condition balance (two-sample Kolmogorov–Smirnov)

A small p-value would mean the subsets differ in Reynolds number or angle of attack, so an accuracy drop could not be blamed on shape alone.

| variable   | pair          |     KS |   p_value |   p_holm |
|:-----------|:--------------|-------:|----------:|---------:|
| reynolds   | train vs val  | 0.0917 |    0.556  |    1     |
| reynolds   | train vs test | 0.0628 |    0.546  |    1     |
| reynolds   | val vs test   | 0.147  |    0.154  |    0.615 |
| aoa_deg    | train vs val  | 0.0986 |    0.463  |    1     |
| aoa_deg    | train vs test | 0.0992 |    0.0857 |    0.429 |
| aoa_deg    | val vs test   | 0.185  |    0.0359 |    0.216 |

The generalization gap divides unseen-shape test error by full-data test error, so those two test sets must also match in flow conditions:

| variable   | pair                     |   KS |   p_value |   p_holm |
|:-----------|:-------------------------|-----:|----------:|---------:|
| reynolds   | unseen_test vs full_test | 0.08 |     0.545 |    0.545 |
| aoa_deg    | unseen_test vs full_test | 0.12 |     0.112 |    0.225 |

| subset   |   ('reynolds', 'mean') |   ('reynolds', 'std') |   ('aoa_deg', 'mean') |   ('aoa_deg', 'std') |
|:---------|-----------------------:|----------------------:|----------------------:|---------------------:|
| train    |              4.026e+06 |             1.158e+06 |                 4.66  |                5.537 |
| val      |              4.056e+06 |             1.158e+06 |                 5.281 |                5.295 |
| test     |              3.949e+06 |             1.141e+06 |                 3.743 |                5.265 |
