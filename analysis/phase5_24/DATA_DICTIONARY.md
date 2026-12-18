# Data dictionary (public aggregate files)

All files in `results/phase5_24/` are public-safe aggregates. They contain no raw audio, raw
transcripts, token sequences, speaker-cluster identifiers, recording identifiers, private paths,
or credentials.

- `CANDIDATE_GRID.csv`: candidate_id; softmax (S0 original/S1 corrected); bias_delta (output-code
  equivalents); prior_phase5_23_name; role; phase_introduced; source model/context hashes.
- `CANDIDATE_NUMERICAL_RESULTS.csv`: candidate_id, softmax, bias_delta, prior name, n; mean and 95%
  cluster-bootstrap interval (B=20,000, seed 52420) for M1–M12 and M9 margin difference.
- `CANDIDATE_RECOGNITION_RESULTS.csv`: candidate_id, softmax, bias_delta, prior name, n,
  reference_words/chars, word/char edits, substitutions/deletions/insertions, WER/CER with 95%
  dataset-stratified speaker-cluster bootstrap CIs, hit-limit/EOS/empty/repeat counts, mean steps,
  recording-equal WER/CER.
- `CANDIDATE_RUNTIME_RESULTS.csv`: candidate_id, softmax, bias_delta, blocks/items/ok counts,
  determinism/status flags, forward timing summaries (ms), block wall/load seconds, peak observed
  temperature, unique context hash pairs.
- `CANDIDATE_EFFECTIVE_DISTINCTNESS.json`: n_recordings, n_candidates, candidate IDs, pair_count
  (66), effective_duplicate_pairs, minimum/maximum fraction of recordings differing per pair.
- `SELECTION_RESULTS.csv`: method × budget rows (S0–S8, budgets 8–500) with mean/median WER,
  calibration SD/quantiles, MC 95% CIs, regret vs fold/global oracle, paired WER deltas vs Frozen
  and S7 with MC CIs, selection probabilities, stability, audio durations, required resources.
- `SELECTION_STABILITY.csv`, `SELECTION_SELECTED_FREQUENCIES.csv`: per-draw stability summaries and
  candidate selection frequency distributions.
- `REGRET_ANALYSIS_PUBLIC.json`: oracle definitions, persistence timestamps/config hash, paired MC
  metadata, primary B=128 contrasts, Spearman/Kendall/pairwise candidate-rank associations.
- `SELECTION_COSTS.csv`: measured metric-analysis wall per recording and estimated B=128 cost,
  required reference/human labels, human transcripts required.
- `SELECTION_SENSITIVITY.csv`: pre-specified candidate-subset sensitivity summaries.
- `SELECTION_DURATION_EXPLORATORY_RESULTS.csv`: exploratory duration-budget (60/180/600 s) rows.
- `FAILURE_INFLUENCE_PUBLIC.csv`: sanitized influence rows keyed by case labels VF-A/VF-B/LS-A/VF-C
  (no recording IDs or tokens).
- `figure_data/*.csv`: numeric source data for public figures; Figure 7 contains only decision
  index, case label, role, EOS probability, and common-prefix length (no token IDs).
- `CLAIM_EVIDENCE_MATRIX.csv`: claim_id, claim, evidence, public_artifact pointers.
- `MANIFEST.json`, `SHA256SUMS`: byte sizes and SHA-256 hashes for public evidence integrity.
