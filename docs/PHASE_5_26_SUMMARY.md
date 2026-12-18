# Phase 5.26 final scientific revision summary

**Date:** 2026-12-18. **Release:** v1.3.0. **Title:** *Rare Decoder Failures and Numerical Fidelity
in Quantized ASR Deployment: A Physical NPU Case Study* (Petros Fanioudakis).

## What changed in the final revision

- **Repositioned contribution:** candidate distinguishability, rare decoder failure sensitivity,
  and selection cost versus evidence; no universal claim, new metric or new quantization algorithm.
- **Candidate distinguishability:** all 66 paired WER comparisons verified against existing
  per-recording records; 20/66 nominal cluster-bootstrap intervals exclude zero, 9/66 Holm
  significant, 15/66 BH significant; separate 11-contrast Holm family resolves only 3
  configurations worse than the empirical best, leaving 9 unresolved configurations including the
  best; best candidate bootstrap winner probability 50.5%. Failure-excluded sensitivity (N=2,045)
  gives 30/66 nominal, 12/66 Holm and winner probability 32.4%.
- **Rare decoder failures:** 5/24,576 outputs on 3/2,048 recordings hit the 256-token limit;
  common exclusion changes the Orig +0.06 vs Corr +0.06 word-edit gap from 123 to 5, with VF-A
  contributing 113 edits. Historical replay 12/12 exact; controlled interventions and bounded
  mechanistic interpretation retained.
- **Selection:** prespecified S5 teacher-forced KL vs S4 hidden relative L2 at B=128 remains
  −0.1101 pp (95% predictive interval [−0.8756,+0.1765]); no reference-transcript-free method
  resolves an advantage over random/simple baselines; oracles remain secondary and optimistic;
  calibration-budget and design-illustration analyses added without retrospective power claims.
- **Datasets:** dataset-specific counts, words, clusters, duration, WER and equal-dataset-weight
  sensitivity added; pooled word weighting stated (LibriSpeech 71.8%, VoxForge 14.7%, Common Voice
  13.5%); language confounding stated.
- **Attention diagnostics:** not completed; no attention tensors saved and graph instrumentation
  would require recompilation/changed runtime. Documented as a limitation; no attention mechanism
  is claimed.
- **Manuscript:** 10 pages total (8 scientific-body pages), 4 figures, 3 tables; supplement 5 pages;
  all 18 references cited and checked against live source URLs; 68 automated numeric/text checks
  pass; no `??`, placeholders, private paths or removed boilerplate.

## Public artifacts

`results/phase5_26/` contains sanitized aggregates, figure data, manifest and SHA256SUMS.
`analysis/phase5_26/` contains a CPU-only verifier and figure-regeneration script.
Historical releases/tags v1.0.0–v1.2.2 remain unchanged.
