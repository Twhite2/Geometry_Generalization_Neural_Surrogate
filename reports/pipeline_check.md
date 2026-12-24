# Pipeline check

1. Cache matches `airfrans` layout for `airFoil2D_SST_31.283_-4.156_0.919_6.98_14.32`: max |diff| = 1.31e-07 (float32 rounding only)
2. Normalised values over 40 training simulations (mean / std / max |z|):  
   x -0.00/1.00/5, y -0.00/1.00/5, uin_x -1.63/0.05/2, uin_y -0.46/0.53/1, dist +0.00/1.00/7, n_x +0.00/0.04/1, n_y +0.00/0.06/1, ux -0.68/0.47/4, uy -0.19/0.49/5, p +0.12/0.25/4, nut -0.11/0.64/11

3. One training sample per representation (32,000 nodes):

| representation | encoder | node features | in_dim | edges | mean degree | isolated nodes | build ms |
|---|---|---|---|---|---|---|---|
| baseline | pointwise_mlp | x, y, uin_x, uin_y | 4 | - | - | - | 0.0 |
| sdf | neural_field | x, y, uin_x, uin_y, dist | 5 | - | - | - | 0.0 |
| point_cloud | pointnet | x, y, uin_x, uin_y, normals | 6 | - | - | - | 0.0 |
| mesh_graph | graph | x, y, uin_x, uin_y | 4 | 1,661,115 | 51.9 | 513 | 136.2 |
| abl_none | pointnet | x, y, uin_x, uin_y | 4 | - | - | - | 0.0 |
| abl_normals | pointnet | x, y, uin_x, uin_y, normals | 6 | - | - | - | 0.0 |
| abl_dist | pointnet | x, y, uin_x, uin_y, dist | 5 | - | - | - | 0.0 |
| abl_both | pointnet | x, y, uin_x, uin_y, dist, normals | 7 | - | - | - | 0.0 |

4. Sampling: same (seed, epoch) reproducible: True; new epoch gives a new sample: True; surface nodes in a sample: 175 of 994
5. Full-mesh evaluation of `airFoil2D_SST_31.812_1.334_0.371_3.287_0.0_19.548`: 6 chunks, sizes 29838–29839, covers 179,033/179,033 nodes, duplicates: 0
6. Loader + GPU graph build, 0 workers: 53.7 samples/s
6. Loader + GPU graph build, 4 workers: 51.4 samples/s
7. Graph batch + one width-128 edge tensor: peak GPU 0.84 GB of 7.6 GB
