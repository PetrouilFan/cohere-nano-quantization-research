# Phase 5.24 public analysis and reproduction notes

This directory contains sanitized public analysis scripts and documentation for the revised study.
It does **not** contain raw audio, human transcripts, recording-linked token trajectories, private
speaker mappings, private model weights, compiled accelerator contexts, credentials, or
proprietary SDKs; those remain in private private research archives.

## Public results
Public-safe aggregate records are in `results/phase5_24/`:
- `CANDIDATE_GRID.csv`, `CANDIDATE_NUMERICAL_RESULTS.csv`, `CANDIDATE_RECOGNITION_RESULTS.csv`,
  `CANDIDATE_RUNTIME_RESULTS.csv`, `CANDIDATE_EFFECTIVE_DISTINCTNESS.json`
- `SELECTION_RESULTS.csv`, `SELECTION_STABILITY.csv`, `SELECTION_SELECTED_FREQUENCIES.csv`,
  `SELECTION_SENSITIVITY.csv`, `SELECTION_COSTS.csv`, `REGRET_ANALYSIS_PUBLIC.json`,
  `SELECTION_DURATION_EXPLORATORY_RESULTS.csv`
- `FAILURE_INFLUENCE_PUBLIC.csv` (case labels VF-A/VF-B/LS-A/VF-C, no recording IDs/tokens)
- `CLAIM_EVIDENCE_MATRIX.csv`, `MANIFEST.json`, `SHA256SUMS`, and `figure_data/*.csv`

## Scripts
- `scripts/verify_public_evidence.py` — hash/manifest, aggregate-value, schema and privacy checks.
- `scripts/make_public_figures_from_data.py` — regenerates Figures 2–7 and Supplementary Figure S1
  from `results/phase5_24/` public data.
- `scripts/make_public_figure1.py` — regenerates the study-design schematic.
- `scripts/selection_core.py`, `run_selection_s8.py`, `evaluate_selection.py`,
  `selection_duration_budgets.py`, `selection_sensitivity.py`, `build_selection_costs.py` —
  sanitized selection/statistics code. Core unlabelled selection accepts only schema-whitelisted
  metric/metadata tables; S8 human-labelled calibration is isolated in a separate script/table.
  Full per-recording inputs are private and not redistributed; public tests exercise the
  separation, sampling, and schema logic on synthetic fixtures.

## Reproduction levels
1. **CPU-only synthetic**: `python -m pytest -q` and `bash scripts/check_all.sh` (no private data).
2. **Public aggregate/figure verification**: run the verifier and figure scripts above; all inputs
   are under `results/phase5_24/`.
3. **Full physical/private replay**: requires external datasets, private quantized artifacts,
   proprietary QAIRT/QNN tooling, and a physical board; scripts and logs are preserved in the
   private evidence archive. Public reproduction is partial by design.

## Caveats
- The primary cohort (2,048 recordings; blocks B000–B015) had four historical candidate outcomes
  known before Phase 5.24; eight new candidate outcomes were prospectively measured. It is not a
  virgin external cohort and upstream foundation-model pretraining exposure is unknown.
- Historical 96 recordings are retrospective and all in the local training/adaptation inventory
  (89/96 `adapt_all`).
- The desktop reference is a quantized QDQ CPU ONNX Runtime graph, not FP32.
- The negative selection result (Outcome B) is bounded to this model family, hardware/toolchain,
  near-baseline candidate grid, and cohort exposure; non-significance is not equivalence.
