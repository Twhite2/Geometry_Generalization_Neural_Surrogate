# Experimental protocol: decisions fixed before training

Recorded 2026-12-24, before any model was trained. Implements thesis Chapter 3 (revised
Chapters 1–3). Changes after this date must be listed under "Amendments" with a reason.

## 1. Unseen-shape split (Section 3.1) — FROZEN

- Test: the 200 airfoils farthest from their family's median airfoil in standardised
  (max thickness, max camber) space, **stratified by NACA family** with test places in
  proportion to family size (98 four-digit, 102 five-digit). Standardisation and the median
  are computed within each family. Validation: 80 random from the remaining 800 (seed 0);
  train: 720.
- Why stratified: without it the test set was 77% four-digit vs 42% in training, so the test
  would partly measure NACA family rather than unseen shape.
- Results are **also reported separately for 4-digit and 5-digit airfoils**.
- Flow-condition balance: no subset pair differs in Reynolds number or angle of attack after
  Holm correction (smallest adjusted p = 0.22; unseen test vs full test p = 0.55 / 0.11).
  Test mean angle of attack is 0.9° below training; reported as a limitation.
- Standard tasks: 10% of each AirfRANS training list held out for validation (seed 0).
- Files: `splits/splits.json`, `splits/split_report.md`; hashes in `splits/FROZEN.md`.

## 2. Normalisation (Section 3.1)

- Inputs and targets standardised with node-weighted mean/std over the **training
  simulations of each task only**, as in AirfRANS.
- **Exception: surface normals are left unscaled** (already unit vectors). AirfRANS-style
  standardisation inflates them to ±24 on surface nodes because they are zero on ~99.4% of
  nodes; that would distort only the models that receive normals (point cloud, ablation b
  and d) and so bias the comparison under study.
- File: `splits/normalization.json`.

## 3. Regions for the failure analysis (Section 3.4.3)

Each node belongs to exactly one region, assigned in priority order:

| priority | region | definition |
|---|---|---|
| 1 | trailing edge | within 0.05 m of the trailing edge (1, 0) |
| 2 | boundary layer | distance to the airfoil ≤ **0.02 m** (main value) |
| 3 | wake | downstream of the trailing edge, within ±0.10 m of the line from (1, 0) along the free-stream direction, to the end of the cropped domain (x ≈ 4.23 m) |
| 4 | far field | all remaining nodes (control) |

- Sensitivity check: boundary-layer cut-off also at **0.01, 0.04 and 0.08 m** (0.08 m added
  by Amendment 1). The main value stays 0.02 m: raising it would pull outer flow into the
  boundary layer on the pressure side and at low angles.
- **Sensitivity results are supporting results only.** They are reported descriptively and
  are not part of the Holm-corrected main tests, so they do not enlarge the family of
  comparisons for the main results.
- Calibrated on training simulations only (`reports/region_calibration.md`): the 0.02 m
  value contains 78% of measured boundary-layer profiles overall but only 28% on the
  suction side near the trailing edge, where δ99 reaches 0.05–0.08 m at 13–15°.
- **Region interaction.** Because the trailing-edge region comes first, part of the thick
  suction-side boundary layer near x = 1 at high angles is counted under "trailing edge",
  not "boundary layer". At the 0.08 m sensitivity value the boundary layer likewise takes
  nodes from the start of the wake (wake share 7.5% → 6.5% of nodes).
- **The wake band is an approximation.** At 15° the real wake leaves the trailing edge
  flatter than the free-stream line before turning towards it; the ±0.10 m band contains
  most but not all of it. Listed under threats to validity.
- Code: `src/eval/regions.py`.

## 4. Models and tuning (Sections 3.2, 3.4.5)

- **Size first**: one target parameter count for all models, each within ±10% of it
  (target to be set in week 4 from the AirfRANS baseline sizes and the 8 GB GPU limit).
- **Tuning**: depth is tuned with width adjusted to stay inside the ±10% band; the learning
  rate is tuned freely. Equal number of trials per model.
- **Tune once**, on the validation set of the **unseen-shape split**; reuse the chosen
  settings for every split and seed.
- Equal parameter counts do not mean equal compute: training time, prediction time and peak
  GPU memory are reported for every model (RQ3).
- Training settings (optimiser, schedule, epochs, batch size 1) follow AirfRANS; exact values
  to be copied from the AirfRANS reference configuration in week 4 and recorded here.
- Loss: volume MSE + surface MSE (summed), as in AirfRANS.

## 5. Evaluation

- Full-mesh prediction in **random** chunks of ~30k nodes covering every node once (same
  node density as training; contiguous spatial chunks would cut graph neighbourhoods and
  change what global pooling sees).
- Run count: 4 models × 5 splits × 3 seeds = 60, plus 3 new ablation variants × 2 splits ×
  3 seeds = 18 (variant b is the point-cloud model) → 78 runs.
- Laptop vs cloud GPU: decided after one timed pilot run per model (week 4).
- Experiment tracking: local MLflow.

## 6. Evaluation pipeline (week 3, built 2026-12-24)

Code: `src/eval/` (`metrics.py`, `forces.py`, `predict.py`, `evaluate.py`, `stats.py`,
`profiles.py`, `regions.py`). Validation: `scripts/check_eval.py` →
`reports/eval_check.md`, run on 10 validation simulations only; all checks passed.

- **Field accuracy:** normalised MSE per field over volume (non-surface) nodes, their mean
  `mse_vol_all` (primary), surface-pressure MSE, relative L2 per field (physical units).
- **Lift and drag:** predicted fields go through the AirfRANS library's own force
  computation; reference coefficients precomputed in `reference/reference_coefficients.csv`.
  Per simulation: relative and absolute error. Per run: mean and median relative error,
  mean absolute error, Spearman correlation, share within 5%. Also reported per NACA family.
- **Primary metrics** (unseen-shape test set; these define the headline comparison):
  `mse_vol_all`, drag **relative** error `cd_rel_err`, lift **absolute** error
  `cl_abs_err` (Amendment 2). Secondary for comparison with AirfRANS: `cl_rel_err`,
  `cd_abs_err`, Spearman correlations.
- **Regions:** normalised MSE per region and field at 0.02 m, plus every sensitivity cut-off
  (supporting only).
- **Generalization gap:** run-level mean error on the unseen-shape test set divided by that on
  the full-data test set, per metric.
- **Statistics:** seed-averaged per-simulation errors; paired two-sided Wilcoxon; Holm within
  each metric; median paired difference and matched-pairs rank-biserial correlation with 95%
  bootstrap CIs (2,000 resamples of test airfoils); every comparison reported.
- **Timing (RQ3):** per simulation, components measured separately: geometry features from
  the airfoil (distance field via KD-tree over the airfoil polyline; normals), data
  preparation, graph construction, forward passes (= model-only time), force computation.
  End-to-end = sum. Formal numbers: 2 warm-up runs, then median of 5 repeats, batch size 1,
  hardware recorded. Speed-up = 1,500 s (OpenFOAM, 25 min on 16 cores) / end-to-end time.
  Mesh generation is excluded on both sides.
- **Surface and boundary-layer profiles:** Cp and Cf along the airfoil, and vertical
  boundary-layer profiles at x = 0.1, 0.3, 0.6, 0.9 on both sides, for prediction and CFD.

Findings from the validation run:
- The airfoil `.vtp` point order is not contour order (3 jumps per airfoil). Force
  integration in the AirfRANS library uses the line cells and is unaffected; our tangents
  and distance-field timing use the cell connectivity / point normals.
- With a dummy network, force computation (~0.44 s, CPU) dominates end-to-end time; the
  distance field (~0.25 s) costs more to build than the radius graph (~0.06 s).
- **Resolved by Amendment 2:** relative CL error is dominated by near-zero-lift cases, so
  the primary lift metric is the absolute CL error; relative CL error stays as a secondary
  metric.

## Amendments

### Amendment 1: 0.08 m boundary-layer sensitivity value (2026-12-24)

- **Date:** 2026-12-24, after the freeze commit `727f8ab` of the same day.
- **Change:** a fourth boundary-layer sensitivity cut-off, 0.08 m, added to 0.01, 0.02
  and 0.04 m. The main value (0.02 m), the region definitions and the priority order are
  unchanged.
- **Reason:** the planned region calibration found that the suction-side boundary layer
  near the trailing edge reaches 0.05–0.08 m (δ99) at high angles of attack (13–15°); the
  existing cut-offs contained at most 67% of those profiles. With 0.08 m, 98% are contained.
- **Evidence used:** training simulations of the unseen-shape split only (29 simulations,
  angle of attack −4.9° to 14.9°). No validation or test simulation was opened.
- **Timing:** made before any model was trained; the test set is untouched.

### Amendment 2: absolute error as the primary lift metric (2026-12-24)

- **Date:** 2026-12-24, after the evaluation-pipeline commit `09a2bc9` of the same day.
- **Change:** the primary lift metric is the **absolute** error of the lift coefficient,
  |CL_pred − CL_true|, instead of the relative error. The relative CL error is still computed
  and reported as a secondary metric, for comparison with AirfRANS. Drag is unchanged: its
  primary metric stays the relative error, because CD never approaches zero (0.007–0.035).
- **Reason:** relative error divides by the true lift, which is close to zero for some
  airfoils at small angles of attack. On the training set, 31 of 720 simulations have
  |CL| < 0.05 and 3 have |CL| < 0.01. For a model with the same absolute lift error (0.02)
  on every airfoil, the mean relative error would be 9.3% against a median of 3.0%, with the
  five lowest-lift airfoils supplying 14% of the mean. The headline number would describe a
  handful of airfoils rather than the model. CL is already dimensionless, so its absolute
  error compares fairly across airfoils.
- **Evidence used:** reference lift coefficients of the 720 training simulations of the
  unseen-shape split only. Reference coefficients were computed for all 1,000 simulations
  (needed for evaluation), but only the training values were examined.
- **Timing:** made before any model was trained; the test set is untouched.
