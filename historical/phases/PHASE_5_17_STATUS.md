> **Dated historical record (Phase 5.17, 2026-12-16).** Preserved as a dated snapshot of that campaign's final status. For the authoritative current decision table and curated public claims, see [`historical/CURRENT_DECISIONS.md`](../CURRENT_DECISIONS.md), [`docs/EVIDENCE_INDEX.md`](../../docs/EVIDENCE_INDEX.md) and [`docs/EVIDENCE_ERRATA.md`](../../docs/EVIDENCE_ERRATA.md). The historical release gates below were superseded by the public publication on 2026-12-17; see the repository `README.md`.

# Phase 5.17 Status — Focused Qualcomm Deployment Investigation and Closure

**Date:** 2026-12-16. **Scope:** local research closure; no public uploads, pushes,
submissions, model training, or frozen/public/staging/original-repository modifications.

## Final classifications and decisions

| Axis | Classification | Decision |
|---|---|---|
| Numerical emulator | **N2** | Partial diagnostic approximation; full 24-block unresolved; below predeclared 20% whole-encoder threshold |
| Deterministic correction | **G2** | G4 improves raw desktop fidelity but no recognition gain; not promoted |
| Hardware-aware training | **T4** | Not justified or performed: 0 GPU-h, 0 optimizer steps, 0 candidate checkpoints |
| Context | **C3** | S438 only; S256 physical 392-row qualification passes margins but exact tokens 56.92% < 90% |
| Decoder | **D2** | Extended optional recommended performance profile; Basic remains canonical default |
| Thermal / real-time | **H1** | Prerecorded 1x source-aligned stream sustained cleanly 65 min on prototype; back-to-back max-throughput D-B ceiling 6.96 min unchanged |
| Research closure | **Final B** | Retain frozen H5-Final; close quantization training |
| Public release | **P-B** | No public release; REL-F1 NOTICE mismatch and owner legal/affiliation/proofread/upload gates remain |

## Key verified results

- **WP0:** invalid centered ordinary-bootstrap p-values removed; paired bootstrap CIs
  preserved (max difference 0.0); paired sign-flip randomization (>=10,000 swaps, seeds
  6124/6125/6126) added. Timing schema corrected; reconstructed profile latency separated
  from isolated end-to-end sweeps; legacy cumulative wall retired. Derived reports only;
  historical raw files untouched.
- **WP1:** 128 new fixtures (A32/B32/C64; 32 each CommonVoice/FLEURS/STOMA/LibriSpeech;
  96 Greek/32 English; 954.36 s) disjoint from evaluation/test/matched450/emulator fit;
  119/128 appeared in prior Phase 5.12 adapt_all (disclosed). Physical QNN fullbounds
  128/128 and block1diag_AB 64/64 deterministic; raw tensors private/local.
- **WP2:** independent C64 E0 final MAE 7.718 -> E6 7.144 codes (-7.4%), depth1 -27.8%;
  D42 8.525 -> 7.664 (-10.1%). Block-scale gain does not reach >=20% whole-encoder
  usefulness and does not improve recognition/ranking (canonical D42 E0 6.7760%,
  physical 10.9290%, E6 11.1475%; C64 E0 9.4836%, physical 9.2019%, E6 10.2347%).
- **WP3:** G4 folds +0.04*s_out into 312 existing Conv biases and sets 24 softmax
  natural-uint8 initializers; single HTP EPContext partition/0 CPU nodes; output quantizer
  unchanged. G4 vs desktop raw MAE 7.757 -> 6.721 (-13.4%), signed bias -1.594 -> -0.487
  (-69%), hidden relL2 .4295 -> .3921, cosine .9073 -> .9222; physical recognition n=96
  G4 WER 7.2420% vs frozen 7.3024% (Delta -0.0604 pp CI [-0.7857,+0.6386] p=1.0), token
  exact 62/96; no recognition gain -> G2, not promoted.
- **WP4:** quantized invalid attention probability mass exactly zero over 32,640 desktop
  rows and physical block0 64+7 probes; mask M0 retained. Softmax output encoding clipping
  dominates valid distortion (TV .0560 vs natural8 .0402).
- **WP6:** desktop expanded 1,200 (Tier A 992 passes; Tier B 208 regresses: Delta WER
  +0.3281 pp CI [+0.0319,+0.6518], Greek macro +0.4037 pp CI [+0.0686,+0.7846], tokens
  166/208). Physical confirmation n=272 passes aggregate margins (Delta WER -0.1907 pp
  CI [-0.4801,+0.0872], Greek macro +0.0269 pp CI [-0.3195,+0.3973], token exact 214/272)
  but Tier B regression, ~20% token inequivalence and screening80 macro CI upper +.8333
  prevent preferred-default promotion -> D2.
- **WP7:** S256 383 ok + 9 explicit capacity rejects; S438 392 ok; paired eligible n=383
  S256-S438 Delta WER -0.1576 pp CI [-0.5437,+0.2155], Delta Greek macro -0.0855 pp
  CI [-0.6111,+0.3774], CER -0.0377 pp; margins and failure safety pass, but exact tokens
  218/383 = 56.92% < 90% -> C3. Isolated e2e S256 0.9714 s vs S438 1.2518 s (~1.28x).
- **WP8:** primary C65 457/457 jobs ok, 0 drops/failures/overflows/safety stops, 65.109 min
  wall, effective offered 0.970324x including 0.25 s gaps, active 712.344 s (18.23% duty),
  max all-zone 70.558 C UFS / SoC 66.2 C, peak RSS 2,011,136 kB, canonical WER 11.5493% /
  CER 3.6252%, tokens 457/457 identical frozen physical Extended baseline. Predeclared
  exact-1.0x no-gap confirmatory run: completed_clean, 470/470 jobs, wall 65.064 min, 0.999498x effective rate, max 77.570°C UFS/SoC 70.9°C, canonical WER 11.5234%/CER 3.6167%, tokens 470/470 identical baseline.
- **WP9/WP10:** final candidate matrix retains frozen H5-Final S438 Basic (canonical) and
  Extended (optional D2); no deterministic or trained candidate promoted; 12 final figures
  regenerated with historical/new labels, canonical scoring and caveats.
- **WP11/WP12:** updated manuscript, 67 claims, experiment database (prior prefix
  preserved), registry 26 unique entries, tests pass; independent audit and final archive
  verification recorded under `phase5_17/audit/` and `phase5_17/evaluation/`.

## Release gates

Public v1.0.0 and staging v1.1.0 remain pristine; no upload/push/submission. Staging
v1.1.0 bundled NOTICE mismatch (REL-F1) is unfixed. Publication requires a separately
reviewed NOTICE rebuild/errata, owner legal/licensing review, affiliation/funding/conflict
confirmation, human proofread and explicit authorization.
