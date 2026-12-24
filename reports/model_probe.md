# Model probe (training step on one 32k-node sample, batch size 1)

GPU: NVIDIA GeForce RTX 4060 Laptop GPU. Model compute only (no data loading). Projected time = step time x 720 steps x 398 epochs.

| model | target | depth | width h | params | core params | step ms | peak GPU GB | graph checkpointing | projected run h |
|---|---|---|---|---|---|---|---|---|---|
| baseline | 75k | 2 | 106 | 75,426 | 66,526 | 8.7 | 0.21 | - | 0.7 |
| baseline | 75k | 4 | 79 | 75,561 | 66,661 | 12.4 | 0.26 | - | 1.0 |
| baseline | 75k | 6 | 66 | 75,690 | 66,790 | 13.9 | 0.29 | - | 1.1 |
| baseline | 150k | 2 | 164 | 149,840 | 140,940 | 8.3 | 0.28 | - | 0.7 |
| baseline | 150k | 4 | 120 | 149,484 | 140,584 | 9.1 | 0.35 | - | 0.7 |
| baseline | 150k | 6 | 100 | 150,864 | 141,964 | 10.8 | 0.40 | - | 0.9 |
| baseline | 300k | 2 | 246 | 300,966 | 292,066 | 15.8 | 0.38 | - | 1.3 |
| baseline | 300k | 4 | 178 | 299,994 | 291,094 | 21.3 | 0.48 | - | 1.7 |
| baseline | 300k | 6 | 147 | 300,465 | 291,565 | 26.4 | 0.55 | - | 2.1 |
| sdf | 75k | 2 | 106 | 75,490 | 66,526 | 8.1 | 0.21 | - | 0.6 |
| sdf | 75k | 4 | 79 | 75,625 | 66,661 | 11.6 | 0.26 | - | 0.9 |
| sdf | 75k | 6 | 66 | 75,754 | 66,790 | 13.9 | 0.29 | - | 1.1 |
| sdf | 150k | 2 | 164 | 149,904 | 140,940 | 8.3 | 0.28 | - | 0.7 |
| sdf | 150k | 4 | 120 | 149,548 | 140,584 | 9.1 | 0.35 | - | 0.7 |
| sdf | 150k | 6 | 100 | 150,928 | 141,964 | 10.8 | 0.40 | - | 0.9 |
| sdf | 300k | 2 | 246 | 301,030 | 292,066 | 15.8 | 0.38 | - | 1.3 |
| sdf | 300k | 4 | 178 | 300,058 | 291,094 | 21.3 | 0.48 | - | 1.7 |
| sdf | 300k | 6 | 147 | 300,529 | 291,565 | 26.4 | 0.55 | - | 2.1 |
| point_cloud | 75k | 2 | 88 | 75,092 | 66,064 | 19.3 | 0.22 | - | 1.5 |
| point_cloud | 75k | 4 | 71 | 74,341 | 65,313 | 18.2 | 0.26 | - | 1.5 |
| point_cloud | 75k | 6 | 62 | 75,556 | 66,528 | 17.7 | 0.30 | - | 1.4 |
| point_cloud | 150k | 2 | 133 | 150,737 | 141,709 | 26.4 | 0.31 | - | 2.1 |
| point_cloud | 150k | 4 | 107 | 149,797 | 140,769 | 24.3 | 0.36 | - | 1.9 |
| point_cloud | 150k | 6 | 92 | 149,116 | 140,088 | 23.4 | 0.42 | - | 1.9 |
| point_cloud | 300k | 2 | 195 | 301,397 | 292,369 | 30.7 | 0.45 | - | 2.4 |
| point_cloud | 300k | 4 | 156 | 298,316 | 289,288 | 30.7 | 0.49 | - | 2.4 |
| point_cloud | 300k | 6 | 135 | 301,637 | 292,609 | 34.9 | 0.55 | - | 2.8 |
| mesh_graph | 75k | 2 | 68 | 74,584 | 65,684 | 132.4 | 2.87 | no | 10.5 |
| mesh_graph | 75k | 4 | 49 | 74,771 | 65,871 | 193.4 | 4.22 | no | 15.4 |
| mesh_graph | 75k | 6 | 40 | 73,964 | 65,064 | 236.2 | 5.10 | no | 18.8 |
| mesh_graph | 150k | 2 | 102 | 149,010 | 140,110 | 184.3 | 4.23 | no | 14.7 |
| mesh_graph | 150k | 4 | 73 | 149,051 | 140,151 | 274.8 | 5.99 | no | 21.9 |
| mesh_graph | 150k | 6 | 60 | 149,664 | 140,764 | 473.9 | 7.41 | yes | 37.7 |
| mesh_graph | 300k | 2 | 150 | 301,314 | 292,414 | 299.7 | 6.12 | no | 23.9 |
| mesh_graph | 300k | 4 | 107 | 301,609 | 292,709 | 549.1 | 7.33 | yes | 43.7 |
| mesh_graph | 300k | 6 | 87 | 297,543 | 288,643 | 683.1 | 7.31 | yes | 54.4 |

## Data loading throughput (CPU workers, no model)

- baseline, 2 persistent workers: 128 samples/s (incl. GPU graph build)
- baseline, 4 persistent workers: 155 samples/s (incl. GPU graph build)
- baseline, 8 persistent workers: 144 samples/s (incl. GPU graph build)
- point_cloud, 2 persistent workers: 129 samples/s (incl. GPU graph build)
- point_cloud, 4 persistent workers: 152 samples/s (incl. GPU graph build)
- point_cloud, 8 persistent workers: 149 samples/s (incl. GPU graph build)
- mesh_graph, 2 persistent workers: 65 samples/s (incl. GPU graph build)
- mesh_graph, 4 persistent workers: 64 samples/s (incl. GPU graph build)
- mesh_graph, 8 persistent workers: 61 samples/s (incl. GPU graph build)
