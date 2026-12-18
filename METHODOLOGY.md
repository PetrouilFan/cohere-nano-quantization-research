# Methodology summary (v1.2.1)

The final study combines Phase 5.23 historical evidence with Phase 5.24 prospective physical
and selection experiments. Key points superseding earlier documentation:
- 12 initializer-only W8A8 FastConformer encoder configurations cross two Softmax output encodings
  (Orig original encoding; Corr 1/256-lattice encoding, historically labelled "corrected" without implying improved physical arithmetic) with six bias-compensation levels
  (−0.02, 0, +0.02, +0.04, +0.06, +0.08 output-code equivalents applied to 312 convolution bias
  initializers); topology, learned weights, rotation, I/O, runtime, decoder, and data are fixed.
- Physical execution uses a single Qualcomm QNN EPContext partition and zero CPU encoder nodes on a
  Dragon Q6A board. All 12 nominal configurations are effectively distinct on 2,048 recordings.
- Reference definitions: `R_QDQ` is the frozen desktop W8A8 QDQ CPU ONNX Runtime graph (not FP32);
  `R_FP` is the original adapted FP32 parent used only as a historical-96 diagnostic. No
  expanded-cohort FP32 inference was performed.
- Metrics M1–M5 are encoder reconstruction/agreement; M6–M11 are teacher-forced decoder-aware
  metrics under identical R_QDQ-generated prefixes; M12 is free-running pseudo-transcript
  disagreement. All are reference-transcript-free but reference-model-dependent (not fully
  reference-free); human references are used only for recognition evaluation and the isolated S8
  labelled-calibration baseline.
- Selection uses 5 metadata-cluster-grouped folds (99 clusters), 1,000 paired calibration draws
  per budget (8–500 recordings; seed 52400), and 2,000 paired Monte Carlo draws with stratified
  cluster bootstrap within folds (seed 52430). Selection is persisted before joining human-reference outcomes; regression tests verify no
  human-reference field access in core selection code, although recognition outcome tables
  pre-existed persistence and four candidate outcomes were previously known (software/data-path
  separation, not an outcome-blind historical archive).
- Decoder equivalence between authoritative frozen Basic and accelerated dynamic-weight Basic
  runtimes was verified on 178 paired executions (172 primary + 6 addendum) plus 24 teacher-forced
  validation tasks, exact on tokens/transcripts/EOS/length/logits/final caches.
- Full details, corrections, and limitations are in `paper/preprint.pdf`,
  `paper/supplementary.pdf`, `docs/EVIDENCE_ERRATA.md`, and `paper/CLAIM_EVIDENCE_MATRIX_FINAL.csv`.

## Final analyses (v1.2.0)
- Exploratory paired Softmax intervention contrasts across six fixed bias levels with shared
  speaker-cluster bootstrap weights and explicit equal-weight level estimand; no naive six-trial
  binomial test.
- Exploratory matched failure-sensitive rank analysis across 12 related configurations, with
  common-union exclusion, matched numerical aggregates, single-failure/speaker-cluster/dataset
  influence and 20,000 paired dataset-stratified speaker-cluster bootstrap replicates. Intervals
  condition on this fixed family, not a population of architectures.
- Uncertainty audit distinguishing single-draw predictive Monte Carlo intervals from
  mean-over-draw sensitivity; per-fold and single best fixed global empirical oracles reported
  with bootstrap recomputation; cost accounting verified from timing logs; reference systems
  `R_QDQ` (frozen W8A8 QDQ CPU graph) and historical-only `R_FP` kept distinct.
