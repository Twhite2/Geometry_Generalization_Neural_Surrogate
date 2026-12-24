# Evaluation pipeline check

10 validation simulations of the `unseen_shape` split (no test simulation opened). Device: cuda.

## 1. Oracle (true fields as prediction)

- PASS: volume MSE = 0 (max 6.4e-16)
- PASS: surface-pressure MSE = 0 (max 3.4e-15)
- PASS: relative L2 = 0 up to float32 rounding (max 1.3e-07)
- PASS: every regional MSE at every cut-off = 0 (max 8.8e-15)
- PASS: CD from predicted-field path matches AirfRANS reference (max relative difference 2.2e-07)
- PASS: CL from predicted-field path matches AirfRANS reference (max relative difference 1.5e-07)
- PASS: Spearman CD 1.0000, CL 1.0000
- PASS: regions cover every node (counts sum to the mesh size)

## 2. Truth + Gaussian noise, sigma = 0.1 (normalised units)

- PASS: volume MSE per field = sigma^2 = 0.010000000000000002: ux 0.01002, uy 0.01000, p 0.01000, nut 0.01000
- PASS: regional MSE = sigma^2 in all 16 region/field cells (range 0.00997–0.01010)
- info: noise of this size gives mean CD relative error 0.546, CL 0.281; Spearman CD 0.733

## 3. Training-mean predictor (no information)

- PASS: all metrics finite
- PASS: volume MSE large: 0.451
- PASS: generalization gap computes
- info: by family: mse_vol_all_4digit 0.455, mse_vol_all_5digit 0.411

## 4. Surface coefficients and boundary-layer profiles

- PASS: oracle Cp/Cf equal reference (max diff Cp 0.0e+00, Cf 0.0e+00)
- PASS: maximum Cp ~ 1 (stagnation point) near the nose: Cp 1.001 at x = 0.039
- PASS: Cf positive (100% of points) and of turbulent magnitude (median 0.0036) over 20–80% chord at AoA 0.9°
- PASS: airfoil connectivity from line cells has no false chords (longest segment 0.0077 m)
- PASS: oracle boundary-layer profiles equal reference (max diff 0.0e+00)

## 5. Statistics on synthetic paired errors (n = 200)

- PASS: clear improvement detected: p 1.4e-34, rank-biserial -1.00, median diff CI [-0.0133, -0.0108]
- PASS: no effect -> not significant: p 0.81, rank-biserial CI [-0.15, 0.19]
- PASS: identical errors -> p = 1, effect 0
- PASS: Holm adjustment correct: [0.04, 0.09, 0.09, 0.5]
- PASS: model comparison with seed averaging + Holm: {'A vs B': True, 'A vs C': True, 'B vs C': False}
- PASS: seed spread reported

## 6. Timing with a dummy network (pipeline overhead only, not a real model)

| representation | geometry | data | graph | model | forces | end-to-end | speed-up vs OpenFOAM |
|---|---|---|---|---|---|---|---|
| baseline | 0 ms | 31 ms | 0 ms | 3.3 ms | 382 ms | 0.42 s | 3588x |
| sdf | 256 ms | 30 ms | 0 ms | 3.2 ms | 381 ms | 0.68 s | 2213x |
| point_cloud | 1 ms | 33 ms | 0 ms | 3.3 ms | 383 ms | 0.42 s | 3582x |
| mesh_graph | 0 ms | 33 ms | 58 ms | 3.6 ms | 381 ms | 0.48 s | 3157x |

Hardware: NVIDIA GeForce RTX 4060 Laptop GPU; AMD Ryzen 9 7845HX with Radeon Graphics; torch 2.15.0+cu132. Median of 3 repeats on 3 simulations, batch size 1.

**ALL CHECKS PASSED**
