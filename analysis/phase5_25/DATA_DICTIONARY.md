# Public Phase 5.25 data dictionary

All files live under `results/phase5_25/`. Values are aggregate-only; no recording identifiers or
speaker clusters are included.

- `SOFTMAX_PAIRED_EFFECTS.csv`: Corr (1/256-lattice; historical label corrected) minus Orig Softmax paired contrasts at six fixed
  bias levels, complete and failure-excluded cohorts, with 95% cluster bootstrap intervals.
- `SOFTMAX_MAIN_EFFECT_PUBLIC.json`: equal-weight average effects across six levels, estimand
  definition, bootstrap details and sensitivity summaries (case aliases only).
- `MATCHED_RANK_CORRELATIONS.csv`: Spearman/Kendall/pairwise/top-3/regret summaries for 12 metrics
  under full, fixed-excluded and matched failure-excluded cohorts.
- `RANKING_BOOTSTRAP_RESULTS_PUBLIC.json`: paired cluster-bootstrap means/intervals for rank
  correlations and changes (sanitized identifiers).
- `RANKING_INFLUENCE_PUBLIC.csv`: leave-one-failure and leave-one-dataset influence rows
  (single-speaker-cluster rows omitted; case aliases only).
- `RANKING_SUBGROUP_SENSITIVITY.csv`: family/subset sensitivity of rank agreement.
- `ORACLE_COMPARISON.csv`, `METHOD_PAIRWISE_CONTRASTS_B128.csv`,
  `METHOD_PAIRWISE_MEAN_OVER_DRAWS_B128.csv`, `CANDIDATE_PAIRWISE_CONTRASTS.csv`, `CER_AUDIT.csv`:
  selection-oracle, uncertainty and CER audit summaries.
- `FINAL_STATISTICAL_CORRECTIONS_PUBLIC.md`, `UNCERTAINTY_AUDIT_PUBLIC.md`,
  `COST_ACCOUNTING_PUBLIC.md`, `FAILURE_SENSITIVE_RANKING_PUBLIC.md`,
  `SOFTMAX_INTERVENTION_ANALYSIS_PUBLIC.md`, `SOFTMAX_SENSITIVITY_PUBLIC.md`: sanitized public
  documentation of the final analyses.
- `figure_data/`: source CSV data for regenerated public figures 2-7 and supplementary figures
  S1-S2.
- `MANIFEST.json`, `SHA256SUMS`: file sizes and SHA-256 checksums.
