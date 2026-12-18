# Phase 5.26 public-safe results

Aggregate, public-safe evidence supporting the final preprint
*Rare Decoder Failures and Numerical Fidelity in Quantized ASR Deployment: A Physical NPU Case Study*.

## Contents

- `DISTINGUISHABILITY_SUMMARY.json`, `PAIRWISE_CONTRASTS_COMPLETE.csv`,
  `PAIRWISE_CONTRASTS_FAILURE_EXCLUDED.csv`: all 66 paired candidate WER contrasts under
  dataset-stratified speaker-metadata-cluster bootstrap (20,000 replicates, seed 52420),
  nominal and Holm/BH multiplicity summaries, winner bootstrap frequencies, dataset-balanced and
  failure-excluded sensitivity.
- `CANDIDATE_DISTINGUISHABILITY.csv`: candidate endpoints, numerical metrics, bootstrap winner
  frequencies and dataset-balanced/failure-excluded WER.
- `DATASET_LEVEL_RESULTS.csv`, `DATASET_BALANCED_PAIRWISE.csv`: dataset-specific recording,
  cluster, word, duration, WER and failure-exclusion aggregates; equal-dataset-weight sensitivity.
- `CALIBRATION_BUDGET_SUMMARY.csv`, `SELECTION_POWER_SIMULATION.csv`,
  `SELECTION_POWER_SUMMARY.json`: stored calibration-budget summaries and the hierarchical
  Gaussian variance-component design illustration (not independent evidence or retrospective power).
- `FAILURE_*`: aggregate rare-failure influence, gap decomposition, intervention aggregates and
  public-safe synthesis. Recording identifiers and speaker-cluster labels are withheld; opaque
  case labels VF-A/VF-B/VF-C/LS-A are used.
- `figure_data/`: source data for Figures 1--4.

## Verify

Run `python analysis/phase5_26/scripts/verify_public_evidence.py` from the repository root.
Checksums are in `SHA256SUMS` and `MANIFEST.json`.
