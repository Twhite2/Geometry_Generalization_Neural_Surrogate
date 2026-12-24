# Region calibration (training simulations only)

29 training simulations, angle of attack -4.9° to 14.9°. delta_99 from vertical wall profiles (line length 0.3 m; edge = total pressure back to 99% of free stream).

## Boundary-layer thickness delta_99 (m): median [max]

|      x |   ('median', 'pressure') |   ('median', 'suction') |   ('max', 'pressure') |   ('max', 'suction') |
|-------:|-------------------------:|------------------------:|----------------------:|---------------------:|
| 0.3000 |                   0.0021 |                  0.0053 |                0.0064 |               0.0146 |
| 0.6000 |                   0.0057 |                  0.0137 |                0.0132 |               0.0336 |
| 0.9000 |                   0.0100 |                  0.0274 |                0.0240 |               0.0683 |
| 0.9700 |                   0.0127 |                  0.0345 |                0.0302 |               0.0800 |

### Suction side by angle of attack, x = 0.9 and 0.97 (m)

| aoa_bin   |   ('median', 0.9) |   ('median', 0.97) |   ('max', 0.9) |   ('max', 0.97) |   ('count', 0.9) |   ('count', 0.97) |
|:----------|------------------:|-------------------:|---------------:|----------------:|-----------------:|------------------:|
| (-5, 0]   |            0.0153 |             0.0178 |         0.0193 |          0.0263 |           7.0000 |            7.0000 |
| (0, 5]    |            0.0195 |             0.0236 |         0.0274 |          0.0354 |           6.0000 |            6.0000 |
| (5, 10]   |            0.0281 |             0.0345 |         0.0381 |          0.0508 |           6.0000 |            6.0000 |
| (10, 13]  |            0.0345 |             0.0442 |         0.0480 |          0.0633 |           3.0000 |            3.0000 |
| (13, 15]  |            0.0525 |             0.0736 |         0.0683 |          0.0800 |           7.0000 |            7.0000 |

Profiles with reversed flow next to the wall (separation): 10 of 232; profiles where delta_99 reached the end of the line: 0

Share of profiles whose delta_99 fits inside each cut-off:

| cut-off | all profiles | suction side, x >= 0.9 |
|---|---|---|
| 0.01 m | 50% | 3% |
| 0.02 m | 78% | 28% |
| 0.04 m | 92% | 67% |
| 0.08 m | 100% | 98% |

## Region sizes (% of mesh nodes; mean over the same simulations)

|   bl_delta |   trailing_edge |   boundary_layer |   wake |   far_field |
|-----------:|----------------:|-----------------:|-------:|------------:|
|       0.01 |            8.78 |            41.60 |   7.48 |       42.14 |
|       0.02 |            8.78 |            46.29 |   7.48 |       37.45 |
|       0.04 |            8.78 |            51.17 |   7.48 |       32.57 |
|       0.08 |            8.78 |            57.16 |   6.45 |       27.61 |

Minimum node count per region in any one simulation (main cut-off 0.02 m):  
trailing_edge 15,220, boundary_layer 73,441, wake 13,330, far_field 61,080
