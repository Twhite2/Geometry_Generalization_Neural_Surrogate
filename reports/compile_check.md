# torch.compile check

GPU: NVIDIA GeForce RTX 4060 Laptop GPU, torch 2.15.0+cu132, float32 + TF32. Same initial weights and the same 8 training samples (32k nodes) for both; 40 Adam steps (lr 1e-3); step time = median after 12 warm-up steps, GPU otherwise idle.

| model | depth | eager ms/step | compiled ms/step | speed-up | max forward diff | max loss rel. diff | loss after 40 steps (eager / compiled) |
|---|---|---|---|---|---|---|---|
| baseline | 4 | 12.2 | 6.8 | 1.80x | 1.9e-04 | 5.6e-05 | 0.7487 / 0.7487 |
| sdf | 4 | 12.2 | 6.8 | 1.81x | 2.5e-04 | 7.4e-05 | 0.7601 / 0.7601 |
| point_cloud | 4 | 20.5 | 6.8 | 3.03x | 6.7e-06 | 1.4e-04 | 0.8612 / 0.8612 |
| mesh_graph | 2 | 127.4 | 71.3 | 1.79x | 1.2e-04 | 5.6e-04 | 0.8171 / 0.8171 |
| mesh_graph | 4 | 184.3 | 101.7 | 1.81x | 1.4e-04 | 1.4e-05 | 0.8328 / 0.8328 |
| mesh_graph | 6 | 227.6 | 119.9 | 1.90x | 1.6e-04 | 1.5e-04 | 0.8373 / 0.8373 |
| baseline | 2 | 8.7 | 5.4 | 1.61x | 2.3e-04 | 6.5e-05 | 0.7420 / 0.7420 |
| point_cloud | 2 | 21.5 | 5.6 | 3.85x | 1.4e-05 | 4.2e-04 | 0.8775 / 0.8775 |
