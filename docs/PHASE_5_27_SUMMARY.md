# Phase 5.27 corrective release summary

**Date:** 2026-12-18. **Release:** v1.3.1. **Title:** *Rare Decoder Failures and Numerical
Fidelity in Quantized ASR Deployment: A Physical NPU Case Study* (Petros Fanioudakis).

## What changed

- **Restored failure-excluded selection sensitivity:** evaluation-only exclusion of the three
  common generation-limit recordings (original calibration decisions and samples preserved; no
  recalibration). At B=128 hidden relative L2 is the lowest point estimate (5.5364%), followed by
  valid-frame MAE 5.5513%, full-tensor MAE 5.5529%, teacher-forced KL 5.5567%, top-1/pseudo-WER
  5.5806%/5.5814%, human-labelled WER 5.6163%, random 5.6630%, Frozen 5.7449%; failure-excluded
  fold oracle 5.4023%. Paired predictive intervals for S4 versus S2, S3, S5, S6, S7, S8 and S1
  all include zero; only Frozen differs with an interval excluding zero. Statistical superiority
  of hidden relative L2 is not claimed. The complete cohort remains primary.
- **Exploratory failure-aware hidden relative-L2 baseline (F1):** post hoc reference-transcript-free
  rule using stored calibration-subset generation-limit (`hit_limit`) counts, then M3 hidden
  relative L2, with frozen lexicographic tie-break. At B=128: complete WER 5.9784% versus S4
  5.9760% (+0.0024 pp, 95% predictive interval [-0.0457,+0.0831]), failure-excluded 5.5388% vs
  5.5364%; 5.92% decisions changed (296/5,000), 17.78% of calibration draws contained an
  observable generation-limit event (mean 0.309 events; 61.9% of replicates), selected configuration
  produced held-out generation-limit failure in 19.56% of fold decisions (0.978 affected recordings
  per replicate), identical to S4 at B=128. All budgets B=8–500 evaluated; no WER improvement.
  Actual campaign cost 65.20 s/recording (2.35 s encoder + 62.85 s free-running candidate decodes;
  ~27.7× encoder-only), versus 1.35 s to replay stored decisions; not encoder-only.
- **Dataset interpretation:** no candidate is lowest on every dataset (Common Voice: Orig +0.04;
  LibriSpeech: Orig +0.06; VoxForge: Corr +0.06). Orig +0.06 vs Corr +0.06 gap +123 edits
  decomposes to VoxForge +132 (+0.399 pp), Common Voice -2 (-0.006 pp), LibriSpeech -7
  (-0.021 pp); VF-A contributes 113/123 net edits; after common exclusion +5 edits (+0.015 pp).
  Dataset-dependent, failure-sensitive ranking; generation-limit outputs are legitimate failures.
- **Failure mechanism and safeguard:** explicitly distinguishes three primary-cohort VoxForge
  generation-limit recordings from three historical mechanistic replay trajectories (two VoxForge
  primary, one LibriSpeech outside primary cohort), preserves X01146 memory-swap counterexample,
  and restores the offline repetition-safeguard counterfactual (3/18,156 triggers, all baseline
  generation-limit cases; not deployed or prospectively validated; not a failure detector).
- **Manuscript improvements:** focused related-work discussion (211 words), bibliography process
  notes removed, 50.5% versus 55.35% bootstrap distinction explained, total (456M) versus encoder
  (~358M) parameter counts clarified, correct cost figure symlog axis with no misleading equal
  spacing, Gaussian design illustration demoted to supplement, conclusions qualified for both
  complete and failure-excluded evidence. Main manuscript 10 pages including references (3 figures,
  3 tables); supplement 6 pages.
- **Public artifacts:** new `results/phase5_27/` aggregate package, `analysis/phase5_27/` selector
  code, verifier and figure-regeneration script, public tests (59 tests in the full suite), updated
  README, changelog, citation metadata, reproducibility guide, limitations and phase summary.
  Historical releases/tags v1.0.0–v1.3.0 and model artifacts remain preserved.
