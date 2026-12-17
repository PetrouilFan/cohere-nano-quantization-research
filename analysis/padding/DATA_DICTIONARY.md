# Data dictionary: public padding-aware package

No raw audio, transcript text, transcript hashes, original speaker identifiers, speaker-cluster
labels, private file paths or proprietary artifacts are included in this package.

## Public input table (existing release v1.0.2)

`analysis/data/per_recording_derived_metrics_sanitized.csv` — 96 rows, 81 columns, one per paired
recording (B32 32, C64 64). It predates the padding-aware audit and contains **no**
`speaker_cluster` column.

- Identity/geometry: `fid`, `split` (B32/C64), `language` (el/en), `set` (dataset), `family`,
  `duration_s`, `valid_frames`, `feature_frames`, `padding_fraction`.
- Recognition per system (`desktop`, `frozen`, `g2`, `g4`): `*_wer_pct`, `*_cer_pct`,
  `*_word_edits`, `*_ref_words`, `*_substitutions`, `*_deletions`, `*_insertions`, `*_empty`,
  `*_limit`, `*_eos`.
- Numerical per system and region (`full` in the CSV name suffix is the full tensor, plus
  `valid` and `padded`): `*_mae` (full tensor), `*_valid_mae`, `*_padded_mae`,
  `*_signed_mean`, `*_rel_l2_centered`, `*_hidden_rel_l2`, `*_exact_fraction`,
  `*_within1_fraction`, `*_within4_fraction`.
- Pair flags for G4 versus frozen: `frozen_g4_text_equal`, `frozen_g4_tokens_equal`,
  `transcript_changed_g4`, `tokens_changed_g4`, `delta_wer_g4_minus_frozen_pp`,
  `delta_cer_g4_minus_frozen_pp`, `delta_mae_g4_minus_frozen`, and related delta fields.
- Valid/padded identity per recording: `full_mae = (valid_frames/438) * valid_mae +
  ((438 - valid_frames)/438) * padded_mae` for recording-equal region means. The public CSV is
  rounded to 8 decimals, so the identity residual is ≤ ~5×10⁻⁹ (the full-precision private
  table gives ~1.78×10⁻¹⁵). Reference character counts are not present in the public CSV, so
  pooled CER cannot be recomputed from it; stored aggregate CER is reported in the JSON.

## Public aggregate JSON/CSV outputs (`results/`)

- `padding_decomposition.json`: `decomposition.primary_pair` is the recording-equal
  frozen→G4 MAE decomposition; `by_weighting_mae_frozen_g4` gives recording/speaker/language/
  duration/valid-frame weighting; `pairs_secondary` gives frozen→G2 and G2→G4; `cancellation`
  gives the G2 padded/valid sign reversal and counts; `leave_one_out` gives recording/dataset/
  speaker-cluster share ranges (range-only for cluster/recording; dataset has aggregate
  per-dataset entries) without per-recording or per-cluster identifiers; top-level
  `public_release_note` records the sanitization.
- `recognition_statistical_validation.json`: canonical and high-replication bootstraps, exact
  sign-flip enumeration, range-only leave-one-out sensitivity, largest-cluster size and removal
  delta without a label, partial correlations, exploratory Poisson/logistic models, subgroup
  estimates, precision/power and reproducible cluster aggregate values. Internal key prefix
  `independent_implementation_*` documents an independent recomputation.
- `padding_distribution.json`, `padding_distribution_groups.csv`: padding geometry and grouped
  summaries (dataset/language/split aggregate).
- `padding_dependence.json`, `correlation_summary.csv`: padding vs error and region-dependence
  rank associations.
- `recognition_relevance.json`: within-runtime numerical-vs-recognition associations.
- `per_channel_summary.json`: per-channel aggregate error profile.
- `boundary_summary.json`: aggregate boundary-distance profiles (recording-mean summaries only).
- `metric_aggregates.csv`: recording-equal region aggregates for every system/region/metric.
- `initializer_diff_summary.csv`: 408 initializer-level diff rows (48 G2 + 360 G4) with tensor
  names, roles, shapes, old/new scalar ranges and block/layer fields; no private paths or
  model binary payloads.
- `intervention_provenance.json`: public-safe full graph and compiled-context SHA-256 hashes,
  initializer edit counts (G1 proxy-only; G2 48; G3 312; G4 360), manifest hash and
  unchanged-contract summary; no paths, binaries or private runtime details.

## Synthetic fixture (`synthetic/`)

- `cluster_bootstrap_fixture.csv`: 24 synthetic rows with columns `synthetic_record` (`SYN_001`–
  `SYN_024`), `cluster_id` (`SYN_C01`–`SYN_C11`), `ref_words`, `word_edits_frozen`,
  `word_edits_candidate`. Arbitrary integers; no real data.
- `EXPECTED_RESULTS.json`: `synthetic: true`, cluster sizes, seed 20261218, 2,000 cluster
  resamples, pooled ΔWER −0.427350427 pp, cluster bootstrap CI [−3.8465665, +2.1460381] pp and
  leave-one-cluster-out range [−1.0101010, +0.4524887] pp. Used only to validate code.

## Figure naming

`fig1_tensor_regions`, `fig2_padding_distribution`, `fig3_region_error`, `fig4_decomposition`,
`fig5_paired_changes`, `fig6_sensitivity_precision`, `fig7_within_runtime`, each as `.pdf`,
`.png` (300 dpi) and `.svg`; figure numbers match the focused preprint captions.
