# Phase 5.27 data dictionary (public-safe aggregates)

- `method`: S0 Retain Frozen, S1 Uniform random, S2 Full-tensor MAE (M1), S3 Valid-frame MAE
  (M2), S4 Hidden relative L2 (M3), S5 Teacher-forced KL (M6), S6 Top-1 disagreement (M8),
  S7 Pseudo-WER (M12), S8 Human-labelled WER, F1 exploratory failure-aware hidden relative L2.
- `wer_complete_pct`, `wer_failure_excluded_pct`: selected held-out WER (%) on the complete
  2,048-recording cohort and the evaluation-only common-failure-excluded sensitivity (n=2,045).
- `point_delta_vs_S4_*_pp`: mean paired WER difference (method minus S4) in percentage points.
- `predictive_ci95_*`: 95% predictive Monte Carlo interval from 2,000 paired draws (seed 52430;
  one stored calibration replicate plus cluster bootstrap within fold-by-dataset strata).
- `mean_over_draws_ci95_*`: evaluation-bootstrap interval with selection frequencies fixed at the
  mean over 1,000 stored calibration draws.
- `prob_calibration_draw_any_generation_limit_event`: fraction of stored calibration draws whose
  sampled recordings contain at least one candidate output with `hit_limit` true.
- `prob_decision_changed_vs_S4`: fraction of calibration draw/fold decisions where F1 differs from S4.
- `prob_decision_selected_config_heldout_generation_limit_failure`: fraction of fold decisions
  whose selected candidate has at least one `hit_limit` recording in that held-out evaluation fold.
- `mean_heldout_generation_limit_recordings_per_replicate`: expected affected held-out recordings
  across a five-fold replicate.
- `hit_limit`: stored generation-limit termination metadata (equals missing EOS in audited records;
  not combined/double-counted).
- `candidate_id` in frequency table uses public S0/S1 candidate names; no recording IDs, cluster
  labels, raw tokens, transcripts, private weights or credentials are included.
