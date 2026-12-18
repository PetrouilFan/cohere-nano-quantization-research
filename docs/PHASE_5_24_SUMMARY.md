# Phase 5.24 scientific summary (public-safe)

- **Question**: can reference-transcript-free numerical or decoder-aware fidelity metrics to the
  quantized desktop QDQ reference guide selection of a quantized ASR deployment configuration on
  an embedded NPU?
- **Design**: 12 physically compiled W8A8 FastConformer configurations (2 Softmax encodings × 6
  projection-bias compensation levels) on a Dragon Q6A; 2,048 Greek/English recordings (99
  speaker clusters, 3.82 h, 33,048 scoring-normalized words); 128 new candidate-by-block cells and
  16,384 new outputs verified; all 12 effective configurations distinct; peak 68.833 °C for new
  candidates (72.642 °C across all 12 including reused blocks).
- **Endpoints**: complete-cohort best encoder fidelity S0_bp06 (valid MAE 5.305, hidden rel-L2
  0.3740); best fixed point WER S1_bp06 (5.610%, 1,854 edits) vs Frozen 6.134%; no universal-best
  claim. Failure sensitivity (N=2,045 excluding VF-A/VF-B/VF-C): S1_bp06 5.521%, S0_bp06 5.536%
  (gap 0.372→0.015 pp; VF-A 113/123 edits=91.9%), G3 5.551%, Frozen 5.745%; strict novel-label
  primary intersection n=308, 11 clusters, English-only LibriSpeech, candidate WER 2.682–2.959%.
- **Selection** (internally frozen protocol; not externally preregistered): 1,000 paired
  calibration draws, 5 metadata-cluster-grouped folds, methods S0–S9, 2,000 paired MC draws. Primary B=128
  S5 (TF KL) − S4 (valid hidden rel-L2) = −0.110 pp WER [−0.876, +0.176]; S5 − S7 = −0.017
  [−0.780, +0.758]; S7 − S8 = +0.029 [−0.737, +0.771]; no statistically resolved difference;
  equivalence not established. Per-fold oracle 5.492% WER (failure-excluded 5.402%). Mean WER at
  B=128 (full cohort): S0 6.134, S1 5.878, S2 5.929, S3 5.965, S4 5.976, S5 5.866, S6 5.849,
  S7 5.883, S8 5.854%; failure-excluded N=2,045: S4 5.536%, S5 5.557%, S8 5.616%, S1 5.663%,
  S0 5.745%. Per-recording accumulated desktop metric-analysis worker-wall cost 70.12 vs 2.35 s (~30×
  serial-equivalent worker-wall; ~9× B=128 batch wall under observed concurrency; ~14× including
  common board inference; annotation excluded). 128-label S8 did not approach oracle (5.854/5.616
  vs 5.492/5.402), so sufficient label budget is not established. **Outcome B — no reliable
  reference-transcript-free selection proxy emerged** (simple/random baselines no resolved
  difference, equivalence not established; bounded failure mechanism supporting D).
- **Selection statistical caveats**: Table 2 intervals sample one calibration draw plus evaluation
  cluster bootstrap (single-draw predictive), not CIs for the 1,000-draw mean; mean-over-draws
  S5−S4 CIs [−0.373,+0.045]/[−0.399,+0.053] span zero. Table 1 candidate intervals use
  dataset-stratified 20,000 bootstrap; Table 2 uses fold×dataset 2,000 MC (Frozen [5.390,7.058]
  vs [5.493,6.848]; dataset-stratified sensitivity [5.386,7.061]). Calibration samples recordings
  (mean 7.8 clusters at B=8); VoxForge strata have 4–5 clusters. Full outcome tables existed
  before final selection persistence: schema/code separation, not outcome-blind execution.
- **Failures**: three intensively analysed historical generation-limit recordings; two G3 cases explain
  363/378 (96.0%) of historical G3-vs-G4 word-edit difference; common 4,536 sensitivity and bounded
  decoder replay/interventions reported; decoder equivalence 178 paired free-running tasks exact
  plus 24 separate teacher-forced validation tasks; exploratory offline safeguard not deployed.
- **Public outputs**: `results/phase5_24/`, `paper/preprint.pdf` (18 pages total: 17 main-text + 1 references), `paper/supplementary.pdf`, `paper/CLAIM_EVIDENCE_MATRIX_FINAL.csv`, `docs/EVIDENCE_ERRATA.md`.
