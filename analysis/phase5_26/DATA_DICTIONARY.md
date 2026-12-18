# Phase 5.26 data dictionary (public-safe aggregates)

- `candidate_id`: one of 12 experimental configurations; S0 = Orig Softmax, S1 = Corr
  (1/256-lattice) Softmax; suffixes encode projection-bias offset in percent scale units
  (`bm02` = -0.02, `b00` = 0, `bp02` = +0.02, ..., `bp08` = +0.08).
- `wer_pct`, `ci_low`, `ci_high`: pooled corpus WER (%) and dataset-stratified speaker-metadata-cluster bootstrap 95% interval.
- `bootstrap_p_two_sided`, `holm_adjusted_p`, `bh_q_value`: exploratory paired percentile-bootstrap
  p-value and multiplicity adjustments across all 66 contrasts.
- `winner_bootstrap_frequency`: fraction of 20,000 bootstrap replicates in which a candidate has lowest WER.
- `failure_union`: recordings with at least one generation-limit output, identified only by case label (VF-A/VF-B/VF-C).
- `simulated_true_advantage_pp`, `prob_selecting_truly_better_candidate`: design-illustration
  simulation quantities conditional on this fixed dataset and assumed true paired advantage.
- `case_label`: VF-A (VoxForge Greek), VF-B (VoxForge Greek), VF-C (VoxForge Greek), LS-A (LibriSpeech, historical replay outside primary 2,048 cohort).
No raw audio, transcripts, token trajectories, private speaker mappings, weights, compiled contexts or credentials are included.
