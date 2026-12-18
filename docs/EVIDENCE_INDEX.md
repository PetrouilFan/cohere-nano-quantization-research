# Evidence index: what each artifact supports

This repository separates **current claims** from **historical records** and from
**archived raw evidence that is not redistributed**. Every material number in the
manuscript and README is traceable to an aggregate record below. Per-recording raw
predictions, audio, transcripts, tensors, model weights and compiled accelerator contexts are
not included; therefore aggregate-only reproduction cannot recreate per-recording bootstrap
CIs or randomization p-values from scratch (those are frozen source-analysis outputs and are
reported with their method).

## 1. Evidence levels and labels

- **E1 host compilation / E2 physical execution / E3 recognition-level functionality /
  E4 strict numerical equivalence / E5 production readiness** are separate categories
  (see `../historical/STATUS_TERMINOLOGY.md`). E1, E2 and E3 are established for the frozen rotated W8A8
  encoder on the target hardware; **E4 fails** (strict numerical parity is not met); **E5 is
  not claimed**. Releases **v1.1.0** and patch **v1.1.1** add the focused public preprint and the public-safe
  padding-aware audit; its aggregate claims are in `analysis/padding/results/` and
  `analysis/padding/PUBLIC_RESULTS.md`, with public reproduction described in
  `analysis/padding/README.md`.
- Phase 5.14 physical ratings: **N-C** (numerical divergence materially localized, exact
  kernel unresolved), **Q-B** (complete/safe physical matched450, but prompt non-inferiority
  margins not established), **C-C** (no shorter context qualifies), **D-B** (functional
  physical runtime and paced traceability pass, but full-throughput thermally capped at
  6.96 min and prototype hardening limits remain), **L-C** (constructed-only long-form,
  mixed/inconclusive).
- Phase 5.17 focused investigation ratings: **N2** (partial arithmetic emulator, below
  usefulness threshold), **G2** (G4 raw-fidelity improvement without demonstrated
  recognition benefit; not promoted), **T4** (hardware-aware training unjustified and not
  run; 0 GPU-h, 0 steps), **C3** (S438 only; S256 fails >=90% exact-token requirement),
  **D2** (Extended explicit optional performance profile; Basic canonical), **H1** (prerecorded
  whole-clip 1x stream sustained on prototype), **Final B** (retain frozen H5-Final and close
  quantization training). The pre-publication gate was superseded by the public release on
  2026-12-17 (companion model repository v1.1.0 with toolkit 1.2.0; this research repository
  release v1.0.0; public technical report/preprint, not peer-reviewed).

## 2. Cohort and metric definitions

| term | definition |
|---|---|
| matched450 | 450 clips: 150 each VoxForge, Common Voice 17, FLEURS Greek; 3,788.53 s = 1.0524 h; STOMA excluded; Greek macro is **three-family** unweighted mean. |
| full historical | 10,062 clips / 19.04 h across STOMA 1,478, VoxForge 674, Common Voice 1,701, FLEURS 650, LibriSpeech clean 2,620, other 2,939. Greek macro is **four-family** (includes STOMA); no-STOMA/three-family values also tabulated. |
| screening80 / screening24 / board_set | small diagnostic/physical cohorts; screening80 is 80 rows (64 Greek/16 English), board_set has 8 diagnostic/stress rows (not representative WER). |
| dev200 | 200 rows (40/domain) historical regression cohort. |
| combined 992 | screening80 + selection320 + confirmation200 + dev200 + audit192 (historically exposed). Greek 4-family macro: STOMA, VoxForge, Common Voice, FLEURS. |
| 1200 desktop / Tier A / Tier B | Tier A 992 pre-existing rows; Tier B 208 newer historical rows; different frozen encoder execution paths (cached graphout vs fresh stack24 CPU-split). |
| Phase 5.17 WP6 physical 272 | screening80 80 + audit192 192; Tier A rows only. |
| Phase 5.17 WP7 physical 392 | audit192 192 + confirmation200 200; S256 383 ok + 9 explicit capacity rejects; eligible paired n=383. |
| WER / CER | corpus edit distance / reference units after conventional normalization (NFC, lowercase, punctuation removed, accents and final sigma preserved). |
| pooled vs macro | pooled = total edits / total reference words; macro = unweighted mean of per-family corpus WER. Never interchange. |

## 3. Key public artifacts

| artifact | contents |
|---|---|
| `results/measurements/PUBLIC_EVIDENCE_INDEX.csv` | Sanitized index of 18 key claims with values, uncertainty, evidence level, current/historical flag and repository paths. |
| `results/measurements/CLAIM_EVIDENCE_MATRIX.csv` | 67-claim evidence matrix (C01–C67; public curation noted in changelog). Historical raw-archive paths are provenance labels; use PUBLIC_EVIDENCE_INDEX for redistributed files. |
| `results/measurements/verified_benchmark_records.json` | Verified aggregate record for matched450 historical baselines, full historical cohort, precision900, multilingual, performance, storage, research evaluations and 992 decoder profiles. |
| `results/tables/matched450_recognition.csv` | Historical matched450 Greek3 macro / pooled WER summary. |
| `results/tables/full_historical_per_set.csv` | Full 10,062-clip per-set WER, Greek4 macro, no-STOMA macro and pooled Greek4. |
| `results/measurements/historical_w8a8_hardware.json` | Sanitized historical W8A8/KD5/hardware aggregates. |
| `results/measurements/phase5_14_physical_summary.json` | Sanitized Phase 5.14 physical aggregates (preflight, screening80/24/board_set, short contexts, matched450, performance, sustained, long-form status). |
| `results/measurements/phase5_17_summary.json` | Machine-readable Phase 5.17 final summary (classifications, WP0–WP12 metrics, training zero accounting, final candidate map). |
| `results/measurements/phase5_17_claims.json` | 67 claims in JSON form, regenerated from the curated claim matrix; every field of all 9 columns equals `CLAIM_EVIDENCE_MATRIX.csv` (asserted by tests). |
| `results/measurements/phase5_17_experiment_database.jsonl` | 161-entry historical + Phase 5.17 experiment database (123 historical + 12 Phase 5.14 + 26 Phase 5.17); local workdir paths sanitized. |
| `results/measurements/phase5_17_experiment_summary.csv` | Flat summary of the same database. |
| `results/tables/phase5_17/consolidated_phase517_metrics.csv` | Consolidated Phase 5.17 key metrics. |
| `results/tables/phase5_17/matched450_corrected_comparisons.csv` | Matched450 physical/desktop paired deltas, CIs, valid randomization p-values and old invalid values retained only for contrast. |
| `results/tables/phase5_17/wp6_expanded1200_desktop_basic_vs_extended.csv` | WP6 desktop 1,200 / Tier A 992 / Tier B 208 results. |
| `results/tables/phase5_17/corrected_timing_table.csv` | Corrected reconstructed shared-run timing; isolated sweeps are separate. |
| `results/figures/` | 8 public-facing figures (PNG/SVG) regenerated from verified aggregate records; `phase5_17/` contains 12 static Phase 5.17 figure PNGs. |
| `paper/technical_report.pdf` | Current manuscript PDF (built from `paper/` LaTeX source). |
| `experiments/registry.json` | Public experiment-ID to evidence map. |
| `docs/HISTORICAL_IDS.md` | Human-readable name to historical ID map. |
| `docs/CHRONOLOGY.md` | Dated phase chronology and evidence-origin labels. |
| `docs/EVIDENCE_ERRATA.md` | Historical corrections, withdrawn values and conflict resolutions. |

## 4. Material numerical anchors (current claims)

- Matched450 historical Greek3 macro WER: Greek Enhanced Nano / FastDecoder **9.3152%**;
  ONNX INT4 **9.7599%**; Original Cohere Nano **10.4385%**; Cohere 2B 6.0624%; Parakeet Greek
  Balanced 10.4794%; Whisper large-v3-turbo 16.5410%. Pooled WER: Enhanced 8.7397%, INT4
  9.0774%, Original 9.2935%.
- Full historical cohort (10,062 clips): Greek4 macro Original **9.2901%** -> Enhanced
  **8.4378%**; no-STOMA Greek3 macro 10.1088% -> 9.4402%; pooled Greek4 8.8587% -> 7.9954%;
  ONNX INT4 Greek4 8.6268%. English LS-other moves 4.2489% -> 4.4056% (+0.16 pp).
- Matched450 physical S438 Basic **11.8465%** pooled / **12.3851%** Greek3 macro / **3.6955%**
  CER (families: CommonVoice 13.8568%, FLEURS 10.7447%, VoxForge 12.5538%); Extended=All
  **11.9546%** / **12.5315%** / 3.6955% (families 14.0878% / 10.6879% / 12.8188%).
- Corrected combined 992: H5 Basic **8.3227%** pooled / **10.8304%** Greek4 macro / 2.7375%
  CER; KD5 **8.2648%** / 10.9773% / 2.7375%; KD5-H5 pooled -0.0579 pp, 95% CI
  [-0.3672,+0.2684], valid paired sign-flip p=.756. Greek4 delta +0.1469 pp, CI
  [-0.3600,+0.6634], sign-flip p=.569.
- G4 deterministic correction (n=96 B32+C64): raw-code MAE vs desktop 7.757 -> 6.721
  (-13.4%), signed bias -1.594 -> -0.487 (-69%), hidden rel-L2 0.4295 -> 0.3920; recognition
  frozen physical 7.3024% vs G4 7.2420%, delta -0.0604 pp, 95% CI [-0.7857,+0.6386], p=1.0,
  token exact 62/96. No demonstrated recognition benefit (G2); not promoted.
- Phase 5.17 training: 0 GPU-hours, 0 optimizer steps, 0 checkpoints (T4; unjustified, not
  experimentally disproved).
- Current H5 quantized invalid attention probability mass = 0 on 32,640 desktop probe rows
  and 71/71 physical block-0 probes; historical 15.77% figure belongs to an earlier
  pre-fix configuration. Floor-like RMSNorm rounding is an empirical approximation.
- S256 WP7 physical: WER 8.7011% / macro 11.1217% / CER 3.4947% vs S438 eligible 8.8588% /
  11.2072% / 3.5324%; margins pass, but exact tokens **218/383 = 56.92% < 90%** -> C3.
- Extended: desktop 1,200 aggregate pass (delta WER -0.0097 pp, CI [-0.1374,+0.1040]; macro
  +0.0655 pp, CI [-0.0979,+0.2251]) but Tier B 208 regresses (delta WER +0.3281 pp, CI
  [+0.0319,+0.6518]; macro +0.4037 pp, CI [+0.0686,+0.7846]; tokens 166/208=79.81%).
  Physical 272 (Tier A only) passes aggregate margins (delta WER -0.1907 pp, CI
  [-0.4801,+0.0872]; macro +0.0269 pp, CI [-0.3195,+0.3973]; tokens 214/272=78.68%).
  Execution-path difference: Tier A cached graphout vs Tier B fresh stack24 CPU-split.
  Basic remains canonical; Extended optional (D2).
- Encoder acceleration 8.91x on board_set (QNN encode 0.658 s vs ARM CPU-split 5.870 s; one
  encoder stack partition, excludes host decoder). Separate decoder tradeoff: paired 12 items,
  Extended e2e median 1353.1 ms vs Basic 5054.6 ms = 3.74x total, decoder 742.8 ms vs
  4356.8 ms = 5.87x; Extended 21-item sweep median 1457.7 ms is a separate value.
- Unrestricted full-throughput thermal stop: 6.96 min (417.6 s; 290/290 ok; 0 errors; 88.8 C
  true 1s max cpu6; configured 88 C stop). Paced 35.005 min wall: 421/421 ok, 27.8% duty
  (9.72 min active + 25.06 min cooldown); D-B.
- WP8 primary prerecorded 1x stream: 65.109 min wall, 457/457 ok, 0 drops/failures/overflows,
  effective 0.970324x incl 0.25 s gaps, 18.23% duty, max all-zone 70.558 C (UFS) / SoC 66.2 C,
  tokens 457/457 identical baseline, canonical WER 11.5493% / CER 3.6252%.
- WP8 exact-1.0x no-gap confirmatory: 65.064 min wall, 470/470 ok, 0 drops/failures/overflows,
  schedule 1.0x / effective processed-wall 0.999498x, 18.32% duty, tokens 470/470 identical
  baseline, canonical WER 11.5234% / CER 3.6167%, hottest sensor 77.570 C (UFS-thermal) /
  SoC 70.9 C.


## Final release (v1.2.0)

- `docs/PHASE_5_25_SUMMARY.md` — failure-sensitive rank analysis, paired Softmax effects,
  oracle/uncertainty audit and final statistical corrections.
- `results/phase5_25/MANIFEST.json` — public-safe aggregate manifest and checksums.
- `analysis/phase5_25/scripts/verify_public_evidence.py` — public verifier.
- `paper/preprint.pdf`, `paper/supplementary.pdf` — final preprint and supplement.


## Phase 5.26 final revision (v1.3.0)

- `results/phase5_26/` — 12-candidate paired contrasts, distinguishability, failure synthesis, calibration-budget and selection-power aggregates, figure data, manifest and checksums.
- `analysis/phase5_26/scripts/verify_public_evidence.py` — CPU-only aggregate/privacy verifier.
- `analysis/phase5_26/scripts/regenerate_public_figures.py` — CPU-only regeneration of the four main figures from public data.
