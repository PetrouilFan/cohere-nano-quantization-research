# Methodology

This repository curates methods behind the public Greek Enhanced release and the W8A8 embedded
deployment research (Phases 5.12, 5.14 and 5.17). Current decisions are in
`historical/CURRENT_DECISIONS.md`; errata are in `docs/EVIDENCE_ERRATA.md`; detailed numerical findings
are in `docs/NUMERICAL_FINDINGS.md` and accelerator methodology in
`docs/HARDWARE_METHODOLOGY.md`.

## 1. Public Greek adaptation and baseline variants

- **Public v1.0.0 standard checkpoint (E2b):** merged encoder rank-8 LoRA derivative of
  `CohereLabs/cohere-transcribe-2.0-nano` (alpha 16, dropout 0.05, 600 steps, 6,896 clips /
  15.145 h duration-balanced mixture: STOMA, FLEURS `el_gr`, Common Voice 17 `el`, LibriSpeech
  train-clean-100 English replay). Architecture, tokenizer and generation config are unchanged.
  Weights are stored in FP16 and executed in FP32; FP16 storage is a lossy numerical conversion
  even though no WER change was observed on the 900-clip precision cohort.
- **Negative adaptation evidence:** decoder-only adaptation regressed cross-domain Greek;
  longer exposure beyond ~5–10 h did not improve the external mean; speaker balancing did not
  improve the mean; rank-16 gain was below the pre-declared promotion threshold; matched
  distillation did not beat matched supervision; synthetic bilingual adaptation regressed real
  Greek and is not part of the release.
- **ONNX INT4:** symmetric 4-bit MatMulNBits (block 32, accuracy_level=4) weights for encoder,
  cached decoder and cache initializer with floating activations; adapted from the independent
  `onnx-melser` conversion lineage (Apache-2.0, source revision `1ea4724e...`). No timestamps.
  Complete download 487,807,044 bytes (46.7% smaller than standard 915,556,427 bytes). Measured
  penalty: full historical Greek4 8.4378% -> 8.6268%, matched450 Greek3 9.3152% -> 9.7599%.
- **Precision study:** 900-clip fixed cohort comparing FP32, FP16/BF16 storage with FP32
  execution and native FP16/BF16 execution; FP16 storage/FP32 execution gave 0.000 pp delta and
  900/900 identical token sequences; BF16 storage/FP32 changed 15/900 tokens (+0.015 pp).

## 2. Rotated W8A8 encoder contract (H5-Final)

- **Residual rotation:** orthogonal `R = blockdiag(H_256, H_256, H_256)` on the 768-channel
  residual stream; entry projections fold `diag(gamma) R`, exit projections fold `R^T`; gamma
  is folded into projections and output restoration uses `R^T diag(gamma_out)`. Non-equivariant
  sub-block operations (depthwise convolution, QK RMSNorm, RoPE, attention, SiLU/gate product)
  stay in original coordinates. Active-network FP32 equivalence ~1.2–1.5e-6 relative L2.
- **Quantization:** per-output-channel symmetric INT8 weights; UINT8 activations (zero point
  128) with a per-block residual scale ramp; 96 residual quantizers and 1,248 quantizers in
  the 24-block stack. Runtime mask inputs: `attn_mask_q [1,1,438,438]` uint8 (128 valid / 0
  invalid, scale 0.5) and `conv_mask_q [1,1,438]` uint8 (255 valid / 128 invalid).
- **H5-Final (rotation + mask scale 0.5 + merged learned rank-4 correction):** rank-4 LoRA
  correction on 288 Conv1x1 projections (2,727,936 params) merged into INT8 weight codes via
  per-output-channel scales; no runtime ops added. It is not a lossless conversion and is not
  distributed.
- **Compiler contract:** QAIRT 2.52.0, ORT 1.32.0, `onnxruntime_qnn` 2.8.0, target
  `soc_model=93, htp_arch=68, vtcm_mb=2`, fallback disabled; one EPContext partition, zero CPU
  nodes; context wrapper IR normalised to 13 without altering context binary. `optimize=False`
  compilation is rejected (13 unsupported Conv ops), so accepted contexts rely on host ORT
  graph fusion during compilation.

## 3. Recognition evaluation and statistics

- **Canonical path:** actual exported ONNX artifacts, never simulators. Encoder ORT
  `GraphOptimizationLevel.ORT_DISABLE_ALL` on desktop CPU; frozen P8-D quantized decoder with
  ORT_ENABLE_BASIC, greedy, EOS-aware, max_new=256, no penalties. Saved/reloaded ONNX is
  authoritative.
- **Metrics:** conventional corpus WER/CER (NFC, lowercase, punctuation removed, accents and
  final sigma preserved). Pooled WER = total edits / total reference words; macro WER =
  unweighted mean of per-family corpus WER. Greek-only macro explicitly excludes English
  LibriSpeech sets (`ls_clean`, `ls_other`, `librispeech`). Corrected Greek macro definitions:
  matched450 Greek3 (VoxForge, Common Voice, FLEURS; STOMA excluded), full historical Greek4
  (+STOMA), new-cohort Greek4.
- **Cohorts:** full historical 10,062 clips / 19.04 h; matched450 (150 each VoxForge, Common
  Voice 17, FLEURS; 3,788.53 s = 1.0524 h); dev200; Phase 5.12 disjoint new cohorts
  (screening80, selection320, confirmation200, audit192); combined 992; expanded desktop
  1,200 (Tier A 992 + Tier B 208); Phase 5.17 new128 replay fixtures (A32/B32/C64; 119/128
  appeared in earlier Phase 5.12 `adapt_all`, disclosed). Cohorts are historically exposed
  regression data, not virgin external benchmarks.
- **Uncertainty (Phase 5.14/5.17 corrected inference):** primary inference is paired 95%
  bootstrap CIs and point differences (2,000 replicates; pooled seed 5124, Greek macro seed
  5125, CER seed 5126). Phase 5.17 WP0 removed invalid centered ordinary-bootstrap p-values
  and added a valid two-sided paired sign-flip randomization test (10,000 swaps; add-one
  p-value; seeds 6124/6125/6126; optional speaker-cluster sensitivity seeds 7124/7125/7126).
  The same valid sign-flip method was applied to the corrected 992 KD5-vs-H5 and audit192
  pooled/macro claims (p=.756/.569 and .795/.821). CIs/primary decisions are unchanged by
  replacing old p-values.
- **Exposure controls:** Phase 5.12 adaptation pools are train-only (adapt_all 3,262 rows /
  5.0289 h) and disjoint from evaluation/test/matched450; STOMA evaluation is same-speaker;
  FLEURS has only two synthetic speaker labels; upstream Cohere pretraining exposure is
  unknown.

## 4. Phase 5.14 physical replication methods

- Preflight verified 121/121 frozen deployment artifacts, 4,284,681,076 bytes; smoke test
  expected Greek phrase with EOS; physical runs separated from desktop/host-only/simulated
  evidence.
- Physical screening80 Basic reproduced historical Phase 5.12 physical baseline exactly
  (80/80 tokens; pooled 7.9406%, Greek4 11.1021%, CER 2.2792%); screening24 and board_set
  anchors reproduced; host-compiled S438 recompile bit-identical 8/8.
- Numerical localization on 42 deterministic fixtures: full-stack physical vs desktop exact
  6.12%, MAE 8.52 codes, signed -1.56, hidden rel-L2 0.459; earliest divergence at block-1
  RMSNorm1 output quantization (`b0_qn1_q`), followed by softmax natural-uint8 intermediate
  and small negative Conv/MatMul bias; exact fixed-point kernel unresolved (~1.3 MAE residual
  block-1 emulator). Classification **N-C**; floor-like RMSNorm rounding is treated as an
  empirical approximation, not a documented vendor specification.
- Short-context physical qualification (S64/S128/S256) with explicit capacity rejection (no
  truncation/CPU fallback); none met margins and >=90% token agreement -> **C-C**, S438 only.
- Matched450 physical qualification of frozen S438 Basic/Extended/All (450x3 complete, EOS
  450/0/0, Extended==All 450/450): prompt margins +0.30 pp pooled / +0.50 pp Greek macro were
  corrected at 11:45 before full results; point and CI-upper criteria not met -> **Q-B**.
- Performance/thermal: dedicated isolated sweeps (21-item Extended median 1457.7 ms; 12-item
  Basic median 5054.6 ms; paired 12-item Extended 1353.1 ms -> 3.74x total, 5.87x decode;
  encoder board_set 8.91x) kept separate from reconstructed shared-run timing. Continuous
  full-throughput stops safely at 6.96 min (290/290 ok); paced 35.005 min wall run at 27.8%
  duty; long-form follow-up uses constructed utterance concatenations only -> **L-C**, no
  real meeting recordings. The historical pre-release toolkit 1.2.0 development snapshot had
  an unbounded long-region memory defect that was fixed before the first public toolkit 1.2.0
  release (bounded split windows, streaming/resume); the dated Phase 5.14 evidence record is
  preserved as history.

## 5. Phase 5.17 focused investigation methods

- **WP0:** corrected statistics/timing (above); speaker-cluster sensitivity; reconstructed vs
  isolated timing. **WP1:** new128 replay fixtures (A32/B32/C64) + D42; all physical outputs
  deterministic; raw tensors private.
- **WP2 (N2):** configurable emulator E0–E6 fitted on A32/B32, validated on C64/D42; E6
  reduces whole-encoder MAE 7.4% (C64) / 10.1% (D42), below predeclared 20% threshold; no
  recognition benefit.
- **WP3 (G2):** deterministic graph-only candidates G1–G4 preserving weights/scales/rotation
  and host boundary; G4 (G2 softmax natural encoding + G3 Conv bias fold) compiles as one HTP
  partition, physically evaluated on 96 B32+C64 fixtures (96/96 deterministic), reduces raw
  MAE 13.4% and signed bias 69% vs desktop, but recognition WER difference -0.0604 pp
  (95% CI [-0.7857,+0.6386], p=1.0; tokens 62/96); not promoted.
- **WP4 (M0):** desktop instrumented graph probe (170 fixtures x 24 blocks x 8 heads = 32,640
  rows) and physical block-0 probes (71 fixtures); quantized invalid attention mass exactly
  zero; historical 15.77% figure belongs to earlier pre-fix configuration; softmax output
  encoding clipping dominates valid distortion; short contexts share identical mask/score/
  probability encodings.
- **WP5 (T4):** eligibility gates assessed before any training; no training authorized/run
  (0 GPU-h, 0 steps, 0 checkpoints); hardware-aware training judged unjustified, not
  experimentally disproved; residual per-channel learnable signal untested.
- **WP6 (D2):** expanded desktop 1,200 (Tier A 992 cached graphout vs Tier B 208 fresh stack24
  CPU-split); combined aggregate passes, Tier B significantly regresses; physical confirmation
  272 rows (screening80+audit192) covers Tier A only; token drift ~20%; Extended optional only,
  Basic canonical.
- **WP7 (C3):** physical 392-row cohort; S256 383 ok + 9 explicit capacity rejects; paired
  eligible n=383; WER/macro margins pass; exact tokens 218/383=56.92% <90% -> S438 only.
- **WP8 (H1):** prerecorded source-boundary-aligned whole-clip 1x stream with persistent single
  QNN session, bounded queue (8 jobs/60 s, reject-new), loopback prototype; primary 65.109 min
  with 0.25 s gaps (effective 0.970324x) and predeclared exact-1.0x no-gap confirmatory
  65.064 min; tokens identical to frozen physical Extended baseline 457/457 and 470/470; no
  failures/drops/overflows/safety stops; H1 for this prototype envelope, E5 production
  readiness not claimed; unrestricted full-throughput ceiling remains 6.96 min (D-B).
- **WP9–WP12:** final qualification retains frozen H5-Final S438 (Basic canonical, Extended D2),
  closes quantization training (Final B), updates manuscript/claims/database/repository, and
  records independent audit verification. The pre-publication gate P-B was superseded by the
  public release on 2026-12-17 (model repository v1.1.0 / toolkit 1.2.0; research release
  v1.0.0); private deployment artifacts remain excluded.

## 6. Reproduction levels

1. **CPU-only quickstart/tests** with deterministic synthetic fixtures (NumPy; optional
   ONNX/ONNXRuntime for quantizer parity; matplotlib for figures).
2. **Aggregate regeneration** of curated benchmark tables/figures and consistency checks from
   permitted aggregate records; per-recording CIs/p-values are frozen source-analysis outputs
   and are not recreated from aggregates.
3. **Full measured experiments** require external datasets, model weights, hardware and
   third-party runtimes not redistributed; unavailable inputs are identified in
   `REPRODUCIBILITY.md`.
