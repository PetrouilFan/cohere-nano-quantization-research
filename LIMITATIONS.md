# Limitations, threats to validity and excluded scope

See `paper/SCIENTIFIC_LIMITATIONS.md` for the manuscript-length discussion and
`docs/EVIDENCE_ERRATA.md` for corrected reporting errors.

## 1. Data, cohorts and statistical scope

- **Historical exposure, not virgin external data.** Full historical (10,062 clips), dev200,
  screening80, selection320, confirmation200, audit192, matched450, combined 992 and expanded
  1,200 are reused regression/qualification data. Recording-ID disjoint where stated, but
  upstream pretraining exposure to public corpora is unknown. Matched450 was historically
  exposed by the time of the Phase 5.14 physical qualification; it is not a blind hold-out.
- **Replay fixture exposure.** Phase 5.17 new128 fixtures (A32/B32/C64) are disjoint from
  evaluation/test/matched450 and emulator fitting, but 119/128 (A30/B30/C59) appeared in the
  earlier Phase 5.12 `adapt_all` inventory; "independent" never means never-trained-on.
- **Speaker/data limits.** STOMA evaluation shares speakers with adaptation and repeats prompt
  texts across speakers; FLEURS has only two synthetic speaker labels (unavoidable speaker
  overlap with matched450, content-disjoint); adaptation pools are small (<=5.03 h); no human
  Greek-English code-switch/assistant recordings exist; no real annotated meeting/lecture
  long-form corpus exists. Long-form evidence is **constructed concatenation only (L-C)**.
- **Matched450 and full historical macros differ in definition.** matched450 Greek macro uses
  three Greek families (VoxForge, Common Voice, FLEURS; STOMA excluded); full historical and
  new-cohort Greek4 macro include STOMA. They are not interchangeable. An archived new-cohort
  macro bug that included English LibriSpeech sets is corrected.
- **Sample sizes and intervals.** Some qualification subsets are small (board_set n=8;
  screening24 n=24; screening80 n=80; physical WP6 n=272 Tier A only; WP7 n=383 eligible;
  G4 raw-fidelity evaluation n=96). Paired CIs and point estimates govern; small differences
  are not overinterpreted. Speaker-cluster sensitivity can widen uncertainty because metadata
  clusters are coarse.
- **Historical p-values.** Invalid centered ordinary-bootstrap p-values from Phase 5.14 and
  legacy aggregate blocks are withdrawn; current claims use valid paired sign-flip
  randomization p-values secondary to paired CIs. Historical artifacts remain unchanged for
  audit.

## 2. Model, recognition and negative results

- **No state-of-the-art claim.** Greek Enhanced (E2b) improves full historical Greek4 macro
  from 9.2901% to 8.4378%, but Cohere 2B remains better (matched450 Greek3 6.0624%); public
  INT4 trades 0.44 pp matched450 macro for size/speed and has no timestamps; English
  LS-other regresses +0.16 pp for Enhanced vs Original. Public W8A8/INT8 and Extended/All
  decoder profiles are excluded from public v1.1.0 / shipped backends.
- **Frozen H5-Final is below public baselines and FP32-quality alternatives on matched450.**
  Physical matched450 Basic 11.8465% pooled / 12.3851% Greek3 macro / 3.6955% CER; Extended=All
  11.9546/12.5315/3.6955; desktop matched450 H5 Basic 11.4683/12.0642/3.6139. NPU acceleration
  is an embedded engineering option, not an accuracy upgrade.
- **Code-basin fragility.** Tiny strict-INT8 code perturbations (0.07–0.3% of codes) can move
  screening WER by 0.1–1.1 pp; identical-config/seed runs differ due to process
  nondeterminism; validation/simulator losses do not reliably rank exported recognition. H5
  remains a narrow basin; H6-KD5 screening/selection gains did not confirm and it is rejected.
- **H6-KD5 corrected labels.** Combined 992 pooled WER H5 Basic 8.3227% vs KD5 8.2648%
  (KD5-H5 -0.0579 pp, CI [-0.3672,+0.2684], valid sign-flip p=.756); Greek4 macro favours H5
  (10.8304 vs 10.9773; delta +0.1469 pp, CI [-0.3600,+0.6634], p=.569). Early swapped labels
  and invalid p-values are historical errata only.
- **Hardware-aware training is unjustified, not scientifically disproved (T4).** Phase 5.17
  ran 0 GPU-h, 0 optimizer steps, 0 checkpoints; prior 34 Phase 5.12 runs (1.7455 GPU-h) were
  negative. Residual per-channel learnable structure untested by design remains a limitation,
  not evidence for another training campaign.
- **No production-readiness claim (E5 not claimed).** Early/long-form models, timestamps,
  streaming semantics, TLS/auth/rate limiting/multi-worker service, live microphone and
  far-field/multi-speaker meeting evaluation are out of scope.

## 3. Numerical and operator-instrumentation limits

- **Strict numerical parity fails (E4).** Physical QNN outputs diverge substantially from
  desktop ORT QDQ: Phase 5.14 42-fixture exact raw-code mean 6.12%, MAE 8.52 codes, signed
  mean -1.56, hidden rel-L2 0.459; Phase 5.17 new128 fullbound physical vs desktop similar
  (e.g. C64 exact 5.78%). Divergence begins inside block 1 and compounds across 24 blocks.
- **Operator explanations are empirical approximations.** Floor/truncation-like RMSNorm
  output rounding, softmax natural-uint8 intermediate and small negative Conv/MatMul
  requantization bias are inferred from input-output replay/emulation, **not documented
  Qualcomm/QAIRT kernel specifications**. Exact HTP fixed-point multiplier/accumulation
  semantics were not bit-reproduced (~1.3 MAE residual block-1 emulator); some replay contexts
  were skipped after the board incident and are disclosed in the archive history.
- **Emulator is partial (N2).** E6 reduces whole-encoder MAE by 7.4% (independent C64) and
  10.1% (D42), below the predeclared >=20% usefulness threshold; no recognition/ranking gain.
  Emulator parameters are fitted/analytic, not cycle-accurate.
- **Deterministic G4 correction helps raw fidelity only (G2).** MAE -13.4%, signed bias -69%,
  hidden rel-L2 0.4295->0.3921 on 96 fixtures, but recognition delta -0.0604 pp (95% CI
  [-0.7857,+0.6386], p=1.0; token exact 62/96); not promoted. B32 WER point worsened (+0.17
  pp), C64 improved (-0.19 pp); no significant recognition benefit.
- **Attention mask current evidence is bounded.** Quantized invalid probability mass is
  exactly zero on 32,640 desktop probe rows and 71/71 physical block-0 probes; full 24-block
  internal physical tensors were not collected; short contexts were verified only by
  identical encoding initializers (192 arrays), not per-context probes. Historical 15.77%
  invalid mass belongs to an earlier pre-fix configuration and is not a current claim.
  Dominant measured attention distortion is softmax output clipping/quantization.
- **Graph-optimization changes are representation changes.** ORT_ENABLE_EXTENDED/ALL change
  tokens; onnx artifacts (not simulators) are authoritative.

## 4. Device, timing and thermal specificity

- **Single target configuration.** Measurements target a Dragon Q6A / Q6A-class Hexagon v68
  HTP SoC with QAIRT 2.52.0, ORT 1.32.0, onnxruntime_qnn 2.8.0, `soc93/htp68/vtcm2`,
  fallback disabled. Other SoCs, runtimes, drivers, thread counts or thermal states may differ.
  Qualcomm/QAIRT binaries and compiled contexts are not distributed.
- **Frontend/runtime confound.** Board transformers 5.27.0/torch 2.14.1 aarch64 vs desktop
  torch changes log-mel features and some x0 codes; part of board-vs-desktop token difference
  is preprocessing rounding, not HTP arithmetic.
- **Hardware acceleration figures have distinct scope.** 8.91x encoder speedup is board_set
  (n=8) QNN vs ARM CPU-split for one encoder stack partition (0.658 s vs 5.870 s; frontend+
  stack+restore), excluding host decoder/full application. 3.74x total / 5.87x decode is
  Extended vs Basic on the same 12 isolated sweep items (1353.1 ms vs 5054.6 ms; decoder
  742.8 vs 4356.8 ms). Extended 21-item sweep median is 1457.7 ms separately. Shared-run
  reconstructed timing (matched450 Basic 6.044 s, Extended 1.632 s, All 1.622 s medians) is
  not independent e2e latency. CPU-split timings are bimodal with big.LITTLE/frequency/thermal
  state; no power meter.
- **Thermal scope.** Continuous full-throughput decoding stops safely at 6.96 min (290/290 ok;
  88.8 C true 1s max) -> D-B; paced 35.005 min wall is 27.8% active duty (9.72 min active +
  25.06 min cooldown, five 300 s-capped cycles) -> D-B. Phase 5.17 H1 covers only a prerecorded
  whole-clip source-aligned 1x stream on a persistent loopback prototype: primary 65.109 min
  (457/457 jobs, 0 failures/drops, effective 0.970324x incl 0.25 s gaps, 18.23% duty, max
  all-zone 70.558 C UFS / SoC 66.2 C, tokens 457/457 identical baseline, WER 11.5493% /
  CER 3.6252%) and predeclared exact-1.0x no-gap confirmatory 65.064 min (470/470 jobs,
  0.999498x processed/wall, tokens 470/470 identical baseline, WER 11.5234% / CER 3.6167%,
  77.570 C hottest UFS sensor / 70.9 C SoC). No live microphone, no TLS/auth/streaming/
  cancellation/multi-worker; independent service RSS and clean-target offline install not
  qualified.
- **WP6/WP7 physical guards.** Physical WP6 confirmation (272) covers Tier A rows only; Tier B
  208 desktop regression (+0.3281 pp WER, CI [+0.0319,+0.6518]; macro +0.4037 pp) cannot be
  arbitrated by physical Tier A rows because the Tier B encoder execution path differs (fresh
  frozen stack24 CPU-split vs cached graphout). Audit192 recorded 36 post-row transient
  temperature snapshots >=88 C (max 88.8 C) because the guard checks before each row; no safety
  stop event and chunk-end health <=85.323 C, disclosed and not used for sustained
  qualification. S256 passes aggregate WER margins on 383 eligible rows but fails exact-token
  agreement (218/383 = 56.92% < 90%); 9 explicit capacity rejects, no truncation.

## 5. Repository, licensing and publication status

- **Curated subset.** No audio, transcripts, raw predictions, cohort manifests, private paths,
  board credentials, model weights, training caches, proprietary SDK binaries or compiled
  contexts are included. Raw-archive relative paths in the claim matrix are provenance labels;
  redistributed evidence is mapped in `docs/EVIDENCE_INDEX.md`.
- **Licence and published status.** Original code and documentation in this repository are
  released under Apache-2.0 (`LICENSE`, `NOTICE`) as research release v1.0.0 (2026-12-17);
  this is not legal advice. Third-party datasets, models and dependencies keep their own
  licences. No affiliation, coauthors, funding, endorsement or peer-reviewed venue is claimed;
  the manuscript is a public technical report/preprint, not a peer-reviewed publication.
- **Public companion artifacts.** The public Greek-adapted model repository v1.1.0 and its
  included inference toolkit 1.2.0 are distributed via
  https://huggingface.co/Petrouil/cohere-transcribe-2.0-nano-greek under their own licence
  files and notices. Private research W8A8 graphs, replay tensors, physical board runs and
  proprietary runtime artifacts are excluded from both public repositories.
- **What cannot be reproduced from this repository alone.** Full adaptation/training sweeps,
  full recognition evaluations on restricted/consented corpora, private physical replay
  tensors, and accelerator compilation/execution require external data, weights, hardware and
  third-party SDKs not redistributed. Aggregate-only regeneration does not recreate
  per-recording CIs or randomization p-values.
