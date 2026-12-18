# Phase 5.27 public-safe results (v1.3.1)

Corrective release material supporting the revised preprint
*Rare Decoder Failures and Numerical Fidelity in Quantized ASR Deployment: A Physical NPU Case Study*.

## Contents

- `failure_excluded_selection_B128.csv`, `failure_excluded_selection_all_budgets.csv`:
  evaluation-only failure-excluded selection sensitivity using original stored calibration decisions
  (no recalibration). At B=128 hidden relative L2 is the lowest point estimate (5.5364%) but paired
  predictive intervals do not establish superiority over other reference-transcript-free methods;
  only the fixed Frozen baseline difference excludes zero.
- `method_pairwise_contrasts_B128.csv`: all 36 paired method contrasts at B=128 for complete and
  failure-excluded evaluation, with predictive and mean-over-draws 95% intervals.
- `FAILURE_AWARE_SELECTION_SUMMARY.json`, `failure_aware_budget_summary.csv`,
  `failure_aware_pairwise_B128.csv`, `failure_aware_candidate_frequencies.csv`,
  `calibration_event_exposure.csv`: exploratory post hoc failure-aware hidden relative-L2 baseline
  (F1). It uses only stored generation-limit (`hit_limit`) metadata on sampled calibration subsets
  and existing metric means. At B=128 it changed 5.92% of decisions, did not improve WER
  (+0.0024 pp; 95% predictive interval [-0.0457,+0.0831]), and 17.78% of calibration draws
  contained an observable generation-limit event. Actual campaign cost is 65.20 s/recording
  (2.35 s encoder analysis + 62.85 s free-running candidate decodes), not encoder-only.
- `DATASET_DECOMPOSITION_SUMMARY.json`, `dataset_decomposition.csv`,
  `failure_recording_gap_contribution.csv`: dataset-level decomposition of the Orig +0.06 versus
  Corr +0.06 gap (+123 edits; VoxForge +132, Common Voice -2, LibriSpeech -7; VF-A 113/123 net;
  +5 after common failure exclusion). No candidate is lowest on every dataset.
- `REPETITION_SAFEGUARD_SUMMARY.json`: restored post hoc offline token-filter counterfactual on
  18,156 stored historical outputs (3 triggers, all baseline generation-limit cases); not deployed
  or prospectively validated and not a failure detector.
- `figure_data/`: public-safe source data for Figures 1--3 (new Figure 3 data here; Figures 1--2
  data remain in `results/phase5_26/figure_data/`).

All results are aggregate/public-safe; recording identifiers, speaker-cluster labels, raw tokens,
transcripts, private weights and credentials are excluded. Verify with
`python analysis/phase5_27/scripts/verify_public_evidence.py`.
