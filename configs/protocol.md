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
- **Training settings** (copied 2026-12-24 from the AirfRANS reference implementation,
  github.com/Extrality/AirfRANS, `params.yaml` and `train.py`): Adam, learning rate 1e-3,
  OneCycleLR with max_lr = learning rate over (n_train + 1) × epochs steps (PyTorch defaults
  otherwise), **398 epochs**, batch size 1, a new random 32,000-node sample of every
  training simulation each epoch.
- **Loss** (AirfRANS `MSE_weighted`, weight 1): mean over the four normalised fields of the
  MSE on volume nodes + the same on surface nodes.
- **Validation** every 10 epochs (AirfRANS `val_iter`) on a fixed 32k-node sample of each
  validation simulation; the checkpoint with the lowest validation loss is the one evaluated.
- Precision: float32 with TF32 matrix multiplication, the same for every model.
- **Parameter target (decided 2026-12-24): 75,000 parameters, ±10%**, for every model
  (the AirfRANS PointNet has 75,244; MLP 19,988 and GraphSAGE 29,204). At this size the
  graph model fits the 8 GB GPU without recomputation at every tuned depth.
- **Tuning grid (decided 2026-12-24, before any tuning run):** depth {2, 4, 6} (width
  re-solved for each depth to stay inside the ±10% band) × learning rate {3e-4, 1e-3,
  3e-3} = 9 trials per model, each 50 epochs with the same OneCycle schedule compressed to
  50 epochs, seed 0, validation every 10 epochs, unseen-shape split (train/val only).
- **Selection rule (fixed in advance, applied by script):** the trial with the lowest
  best validation loss is chosen; it is written with all 9 trial results to
  `runs/tune/chosen.json` and `reports/tuning.md`. The tuned models are baseline, sdf,
  point_cloud and mesh_graph. The ablation variants (a, c, d) are **not tuned separately**:
  they use the point_cloud model's chosen depth and learning rate, so that only the input
  features differ from variant b (= point_cloud).
- **Run order** (`scripts/run_queue.py`): (1) tune baseline, sdf, point_cloud; (2) their
  main runs and the ablation; (3) tune mesh_graph; (4) mesh_graph main runs; (5) timing.
  The graph model goes last only because it is ~10× slower; its tuning uses only its own
  validation losses and the fixed rule above, so results of other models cannot influence it.
  Small-model jobs run up to 3 at a time; graph jobs and the timing benchmark run alone.
- **Interruptions:** training state is saved every epoch and a stopped run resumes from the
  last finished epoch with the same data sample (verified: bit-identical for the MLP models).
- **Reproducibility note:** graph-model training is not bit-for-bit repeatable, because GPU
  scatter-add sums messages in arbitrary order (two identical runs differ by ~2e-5 in loss
  after 6 epochs); all other models repeat exactly. This is far below seed-to-seed spread.
- Code: `src/models/surrogates.py`, `src/train.py`; size/speed probe in
  `reports/model_probe.md`.

### Model design (fixed before training, 2026-12-24)

- Every model: shared per-node **encoder** MLP [in_dim, 64, 64] → representation-specific
  **core** (64 → 64) → shared **decoder** MLP [64, 64, 4]. Encoder and decoder have fixed
  width 64 in every model, so they are identical apart from the encoder's input width;
  size matching adjusts only the core width h. GELU activations; LayerNorm, never BatchNorm
  (AirfRANS uses batch statistics even at inference, which would make predictions depend
  on how a mesh is chunked).
- **Neural field** (sdf) and **baseline**: residual MLP blocks on [latent, Fourier features
  of the normalised coordinates]; 32 random frequencies, σ = 2, fixed (not tuned). The
  baseline is the same core without the distance input.
- **PointNet** (point_cloud and the ablation variants): L per-point layers, max-pool to a
  global feature of width 2h, concatenated to every point, L per-point layers.
- **Graph** (mesh_graph): L message-passing blocks over the radius graph; message =
  MLP(x_src, x_dst, edge displacement and distance), **mean**-aggregated at the receiving
  node (degrees range from 0 to 64), residual node update with LayerNorm. Departures from
  full MeshGraphNets, forced by the 8 GB GPU and measured in `reports/model_probe.md`: no
  persistent edge latent between blocks and no LayerNorm on the 1.66M edge messages (per-edge
  LayerNorm alone took ~60% of GPU time). No self-loops (AirfRANS GraphSAGE adds them; our
  residual update already carries each node's own state). Exact re-orderings used for
  memory/speed (edge batching, checkpointing when memory runs out, the first message layer
  applied per node) change no result (verified to 1e-15).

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
  hardware recorded. Run on the seed-0 unseen-shape model of each representation, on the
  first 20 unseen-shape test simulations, after all training has finished and with no other
  job on the GPU (`scripts/run_timing.py` → `reports/timing.csv`). Speed-up = 1,500 s (OpenFOAM, 25 min on 16 cores) / end-to-end time.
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

### Amendment 3: compiled training (2026-12-24)

- **Date:** 2026-12-24, 12:25–12:45, after the first 3 tuning trials (baseline, depth 2) had
  finished and 3 more had reached epoch 6. No main run had started; no test simulation had
  been opened.
- **Change:** training and validation forward passes use `torch.compile` (default mode).
  Same model, data, float32 + TF32 precision and settings. Test evaluation and the RQ3 timing
  benchmark stay **uncompiled for every model**, so prediction times remain comparable.
  The graph block's fast path processes all edges in one pass (edge slices only with
  memory-saving recomputation), which avoided recompilation for every edge count. Compared
  with the 8-slice version: outputs and gradients equal to 1e-7, same peak memory.
- **Reason:** the GPU was 99% busy with tiny operations; compiled steps are 1.6–3.9× faster
  (non-graph) and 1.8–1.9× faster (graph), which shortens the experiment by several days.
- **Evidence:** `reports/compile_check.md` (`scripts/bench_compile.py`): the same initial
  weights and samples, eager vs compiled. In full float32 they agree to ~1e-7 (outputs and
  losses); under TF32 they differ by ~1e-4, the TF32 rounding level (the graph model
  differs by as much between two eager runs). Training simulations only.
- **Consequence:** the 6 tuning trials started without compilation were set aside
  (`runs_smoke/eager_tuning_before_compile/`) and re-run compiled, so every tuning trial and
  main run uses the same code. Training times (RQ3) are therefore all compiled-training
  times, including ~10–40 s of compilation per run.

### Amendment 4: validation memory leak fixed; RQ3 training cost measured separately (2026-12-27)

- **Date:** 2026-12-27, during the first graph-model main run (unseen-shape, seed 0, at
  epoch 151 of 398 when the laptop shut down on a flat battery). All non-graph runs and all
  tuning had finished.
- **Bug:** PyTorch Geometric's `Data.to(device)` moves a batch in place, so `validate()` left
  every validation sample and its radius graph on the GPU after the first validation (~4 GB
  for 80 samples). From epoch 10 on, the graph models at depth 6 (3 tuning trials, the main
  run above) and one depth-4 trial ran out of memory and switched to the memory-saving
  recomputation mode for the rest of the run.
- **Effect on results: none.** Validation losses, training data and training maths are
  unchanged; the recomputation mode is an exact re-ordering (Section 4). The tuning choice
  is unaffected. Affected: speed (~2× slower graph epochs) and the peak GPU memory recorded in
  each run's config.json (it includes the leaked batches).
- **Fix:** batches are copied before they are moved (`src/train.py`); a resumed run starts in
  the fast mode again. Measured: no memory left after validation; depth-6 graph training
  peaks at ~4.2 GB.
- **RQ3 training cost:** the training times in each run's config.json are not comparable
  between models (non-graph runs shared the GPU 3 ways; the leak; interruptions on battery).
  Training cost for RQ3 is therefore measured in the timing stage, for every model under the
  same conditions: alone on the idle GPU, compiled, fast mode, median training-step time
  over 25 steps after 15 warm-up steps on unseen-shape training samples, peak GPU memory of a
  training step, projected run time = step time × 720 × 398; plus peak GPU memory during
  prediction (`scripts/run_timing.py`).
- **Power cuts:** two cuts ended runs on a flat battery (24 and 27 Dec). The queue now pauses
  on battery and resumes when mains returns, and starts at login; this changes no result.

### Amendment 5: drag error explained by its pressure and friction parts (2026-12-27, post hoc)

- **Date and status:** 2026-12-27, **after** the test results of the 63 non-graph runs had been
  seen (graph-model runs still training). This amendment is therefore **post hoc**; it adds
  supporting analyses and changes **no primary metric, test, or model**.
- **Finding:** drag relative errors were 1.8–2.0 (baseline, SDF) and ~21 (every model that
  receives surface normals) on the unseen-shape test set. On validation simulations (no test
  data used for the diagnosis), the error is dominated by the **viscous (skin-friction)
  part**, which the AirfRANS force routine takes from the velocity gradient in the
  micrometre-thick near-wall cells. No model resolves that gradient: the baseline predicts a
  smooth field (friction drag ≈ 0, i.e. ~100% error on a part worth ~18% of CD), while the
  normal-aware models predict near-zero surface velocity next to wrong near-wall values and
  so produce friction drag up to ~40× too large. The pressure part is also poorly predicted
  by all models (relative errors 2–4) but ranks them like the field errors do.
- **Checked:** the force pipeline is correct for the reference fields (Section 6). The
  AirfRANS training repository's `metrics.py` imposes no-slip (surface velocity and ν_t set to
  zero) before computing forces; the AirfRANS library routine named in this protocol does
  not. On validation simulations, imposing no-slip changes the point cloud's drag error
  little and makes the baseline's much larger, so it does not remove the effect.
- **Decision (author, 2026-12-27):** drag relative error **stays a primary metric**, reported as
  pre-registered. Added as **supporting, exploratory** analyses, labelled post hoc: per
  simulation, the pressure and viscous parts of drag and lift (predicted, true, errors) and
  the drag/lift errors with no-slip imposed (`noslip_*` columns). Exploratory paired tests on
  these use their own Holm family and are not part of the primary results.
- **Re-evaluation:** the 63 finished runs were evaluated again from the same checkpoints with
  the same evaluation seed to add these columns; the original files are kept as `*_v1`, and
  `reports/reevaluation.md` lists the largest change of any original column per run. Graph
  runs evaluated after this date include the columns directly.
- **Threat to validity (to be stated in the thesis):** total-drag error mainly measures how
  the near-wall velocity gradient is predicted, which none of these 32k-node surrogates
  resolve; drag rankings must be read together with the pressure/friction split.
- **Additions (2026-12-28, still post hoc and supporting only), after a review of the
  preliminary results:**
  - *Near-wall check* (`scripts/near_wall_check.py` → `reports/near_wall_check.md`, `.png`):
    seed-0 unseen-shape models, 4 test airfoils spread over angle of attack, velocity against
    distance from the wall and integrated wall shear (predicted ÷ true). Models with surface
    normals put ≈ 0 velocity on the wall but 40–70% of the inlet speed at the first nodes
    (true ≈ 4%), so wall shear is 6–50× too large; models without normals predict a flat,
    non-zero velocity across the first 10⁻⁴ m, so wall shear is 0.1–27% of the true value.
    This confirms the mechanism stated above.
  - *Drag convention:* the primary drag metric is the AirfRANS **library** routine applied to
    the predicted fields, without no-slip (Section 6), as frozen. The no-slip variant (AirfRANS
    training-repository convention) stays supporting. The thesis wording of Section 3.4.1 is
    to be made specific accordingly.
  - *Further supporting numbers in `reports/results.md`:* absolute and median pressure-drag
    error and an exploratory test on the absolute error (true |CD_p| is below 0.002 for 31 of
    the 200 unseen-shape test airfoils, which inflates its relative error); medians of the
    primary metrics per split; the generalization gap as an absolute increase and per seed.

### Amendment 6: reporting additions (2026-12-30, after preliminary results)

- **Status:** presentation only; no metric, test, Holm family or model changes.
- **Hodges–Lehmann estimate:** each pairwise comparison now also reports the Hodges–Lehmann
  estimate (median of Walsh averages) with the 95% interval that inverts the Wilcoxon
  signed-rank test (normal approximation; agrees with the unadjusted test). The
  pre-registered median paired difference with its bootstrap interval stays. Where a
  comparison is significant but the bootstrap interval of the median difference includes
  zero (3 of the non-graph comparisons, 2 involving the graph model), the table marks it
  with † and the difference is to be read as small.
- **Preliminary labels:** a model with fewer than 3 finished seeds on a split is marked
  *preliminary* in every table where it appears; it stays out of the tests until complete.
- **Test-set wording:** the RQ1 heading now states the frozen definition (farthest from the
  family median, stratified by NACA family, Section 1).
- **Per-seed table, all splits (2027-01-01):** field MSE mean / median per seed for every model
  and split, so that seed spread can be traced to a few test simulations (for example the
  radius graph on the Reynolds split, seed 1; the point cloud on the angle-of-attack split,
  seed 2).
- **Completing pre-registered reporting (2027-01-02):**
  - *RQ2 tests:* paired Wilcoxon tests of the per-simulation region errors (mean of the four
    fields, 0.02 m), Holm within each region, as implied by thesis Section 3.4.3 ("fails in a
    region if its error there is significantly higher").
  - *Boundary-layer sensitivity:* the region table at 0.01, 0.02, 0.04 and 0.08 m (Section 3,
    Amendment 1), descriptive only. The columns were computed at evaluation time for every
    run; only the reporting was missing.
  - *Figures* (`scripts/make_figures.py` → `reports/figures/`): fields, Cp / Cf, boundary-layer
    profiles at x = 0.1, 0.3, 0.6, 0.9 (Section 6), force scatter, regions, sensitivity,
    per-seed errors and the accuracy–cost plot (thesis Section 3.4.4).
  - *Seed diagnostics* (`reports/results/seed_diagnostics.csv`, `reynolds_by_band.csv`,
    `reynolds_graph_worst.csv`).
  - *Resume check* (`scripts/check_resume.py` → `reports/resume_check.md`): a run killed with
    SIGKILL mid-epoch and resumed is bitwise identical to an uninterrupted run (weights,
    optimiser state, learning rate, losses).
