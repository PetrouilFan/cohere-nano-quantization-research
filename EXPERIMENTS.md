# Experiments: names, historical IDs and verified evidence

Machine-readable maps: `experiments/registry.json` (26 curated IDs),
`experiments/phase5_17_registry.jsonl` (26 Phase 5.17 work-package entries) and
`results/measurements/phase5_17_experiment_database.jsonl` (**161 entries**: 123 historical +
12 Phase 5.14 + 26 Phase 5.17; historical prefix preserved except sanitized local workdir
strings). Public paths below are relative to this repository; raw-archive paths in the database
are historical provenance labels, not redistributed files. Plain-name to ID map:
`docs/HISTORICAL_IDS.md`.

## Current public/benchmark baseline experiments

| human-readable experiment | historical ID / alias | status | main verified evidence |
|---|---|---|---|
| Greek Enhanced adaptation (E2b, rank-8 encoder LoRA) | `public-e2b-encoder-lora-r8`; E2b | selected public v1.0.0 | matched450 Greek3 macro 9.3152% / pooled 8.7397%; full historical Greek4 8.4378% (from 9.2901%); `results/tables/matched450_recognition.csv`, `full_historical_per_set.csv` |
| FastDecoder runtime variant | `public-fastdecoder`; `fast_decoder` | selected runtime variant (CUDA) | matched450 Greek3 9.3152% / pooled 8.7397%; 1.68x GPU relative speed; `results/tables/performance_cpu_gpu.csv` |
| ONNX INT4 variant | `public-onnx-int4`; `int4` | selected CPU variant | matched450 9.7599% / 9.0774%; full Greek4 8.6268%; 487,807,044 B complete; 2.08x original Nano CPU; no timestamps |
| Precision 900 (FP16/BF16 storage/execution) | `precision-900-fp16-bf16` | selected FP16 storage/FP32 execution | 0.000 pp delta, 900/900 exact tokens; BF16 storage +0.015 pp, 885/900 tokens; conversions are lossy (`results/tables/precision_900.csv`) |
| Multilingual retention (FLEURS 14 languages) | `multilingual-retention-fleurs` | historical aggregate | per-language deltas and CIs; `results/tables/multilingual_retention.csv` |
| Calibrated W8A8 reference (C3) | `e6_q1c_best750_hostmeta` | historical reference, not distributed | matched450 pooled 11.0496% / Greek3 11.5430% / CER 3.4926% (`results/measurements/historical_w8a8_hardware.json`) |
| Rotated W8A8 + merged rank-4 (H5-Final) | `t4_lora_r4_m05`; H5 | frozen reference, not distributed | dev200 8.3938/10.3527/CER 2.565%; matched450 desktop 11.4683/12.0642/3.6139; physical Basic 11.8465/12.3851/3.6955 (Q-B) |
| H6-KD5 candidate | `p512d_kd5_all_m05`; KD5 | rejected after non-confirmation | screening80 7.3596% -> confirmation200 8.0218% vs H5 7.8854%; audit192 8.3912 vs 8.2650; combined 992 H5 8.3227% / KD5 8.2648% pooled (valid p=.756), Greek4 10.8304 vs 10.9773 |
| p512a / p512c / p512b variants | `p512a_r4_lr4e3_s511_m05`; `p512c_h5p_r4_lr3e3_1024rows_m05`; `p512b_data_scaling_and_p512j_joint` | rejected | p512c 0.071% code changes -> +1.097 pp screening WER despite improved validation loss; data scaling/joint blends no robust gain |
| Mask x LoRA ablation | `P512-MASK-FIX-ABLATION` | completed methodological finding | mask fix alone / weak-mask LoRA alone hurt dev200; combined H5 recovered pooled and improved macro/CER |
| QDQ parity and simulator diagnostics | `P512-SIM-QDQ-PARITY` | completed methodological finding | QDQ bug fixed (100% ORT agreement); free-running simulator still threshold-divergent; validation loss not a recognition proxy |
| Decoder optimization profiles | `P512-DECODER-EXTENDED` | non-canonical opt-in only | board Extended/All 61/80 tokens equal Basic on screening80; desktop screening80 69/80; tokens drift despite small pooled changes |
| Historical physical H5 deployment | `P512-QNN-H5-HISTORICAL` | historical physical record | 1 EPContext partition / 0 CPU nodes; 380,497,920 B context; historical screening80 7.9406%; strict numerical parity failed (E4) |

## Phase 5.14 physical replication entries (P514-01..P514-12; all final)

| human-readable experiment | ID | final status/result |
|---|---|---|
| Preflight and baseline reproduction | P514-01 / P514-PREFLIGHT-BASELINE | 121/121 artifacts; screening80 Basic exact 80/80 tokens; screening24/board_set anchors; host S438 recompile bit-identical 8/8 |
| Numerical localization (42 fixtures) | P514-02 / P514-C / N-C | physical vs desktop exact 6.12%, MAE 8.52, hidden rel-L2 0.459; earliest `b0_qn1_q` RMSNorm1 output; softmax natural-uint8; Conv/MatMul negative bias; exact kernel unresolved |
| Host-compiled contexts / S438 recompile | P514-03 | short contexts execute physically with explicit capacity rejection; S438 recompile bit-identical 8/8 |
| Production runtime package | P514-04 / P514-PRODUCTION-RUNTIME | 73 desktop tests; board install/verify/API/CLI/loopback service PASS; strict QNN refusal; fixed >35 s silent clipping; hardening incomplete |
| Numerical alternative softmax-natural | P514-05 | local replay improvement; full 24-block alternative compiled only (not physically run) |
| Short-context physical qualification | P514-06 / P514-CONTEXT-PHYSICAL -> **C-C** | S64 31/80 eligible, macro +2.958 pp; S128 48/80; S256 75/80; dynamic policy tokens 60.0%; none qualifies; S438 only |
| Matched450 physical qualification | P514-07 / P514-MATCHED450-PHYSICAL -> **Q-B** | Basic 11.8465/12.3851/3.6955%; Extended=All 11.9546/12.5315/3.6955%; margins +0.30/+0.50 pp not established |
| Performance engineering | P514-08 / **D-B performance** | Extended 21-item median 1457.7 ms / RTF 0.174; Basic 12-item 5054.6 ms; paired 12-item Extended 1353.1 ms (3.74x total, 5.87x decode); board_set encoder 0.658 vs 5.870 s (8.91x) |
| Sustained/thermal | P514-09 / **D-B** | continuous stop 6.96 min (290/290 ok); paced 35.005 min wall, 27.8% duty, 421/421 ok, 341/341 revisits identical |
| Public toolkit long-form defect (pre-release history) | P514-10 | Pre-release 1.2.0 development snapshot long-region unbounded memory defect observed/disclosed; fixed before first public toolkit 1.2.0 release (bounded split windows, streaming); historical Phase 5.14 record preserved |
| Long-form follow-up | P514-11 / P514-LONG-FORM-FINAL -> **L-C** | constructed materials only; held-out STOMA continuous L1 6.29/5.88/6.18% vs L0 8.01/6.59/6.81% at 5/15/30 min; dev-selected L7 fails to replicate; no real meetings |
| Research/closure package | P514-12 | final N-C/Q-B/C-C/D-B/L-C; historical P-B/R-B gate superseded by 2026-12-17 public release |

## Phase 5.17 focused investigation (P517-01..P517-26; final classifications N2 G2 T4 C3 D2 H1 Final B)

| work package | key experiment entries / IDs | verified result |
|---|---|---|
| WP0 statistics/timing | P517-WP0-*; C51/C52 | invalid ordinary-bootstrap p-values removed; paired CIs kept; valid paired sign-flip p (10k swaps, seeds 6124/6125/6126); timing schema separates shared vs per-profile decoder; reconstructed vs isolated labelled |
| WP1 replay dataset | P517-WP1-01; C54 | new128 (A32/B32/C64) + D42; 128/128 full-bound deterministic; 64/64 block-1 deterministic; 119/128 prior `adapt_all` exposure disclosed |
| WP2 emulator | P517-WP2-*; C55; **N2** | C64 E0 7.718 -> E6 7.144 codes (-7.4%); D42 8.525 -> 7.664 (-10.1%); block1 -27.8/-29.2%; below 20% threshold; no recognition gain |
| WP3 deterministic corrections | P517-WP3-*; C56; **G2** | G4 raw MAE 7.757 -> 6.721 (-13.4%), bias -1.594 -> -0.487 (-69%); recognition 7.2420% vs 7.3024% (delta -0.0604 pp, CI [-0.7857,+0.6386], p=1.0); not promoted |
| WP4 attention mask | P517-WP4-*; C57; **M0** | quantized invalid mass 0 over 32,640 desktop rows and 71/71 physical block-0 probes; old 15.77% pre-fix; mask retained |
| WP5 training | P517-WP5-*; C58; **T4** | 0 GPU-h, 0 optimizer steps, 0 checkpoints; unjustified, not experimentally disproved |
| WP6 decoder | P517-WP6-*; C59/C60; **D2** | desktop 1200 pass (delta WER -0.0097 pp; macro +0.0655 pp; tokens 80.67%) but Tier B 208 regress (+0.3281 pp; macro +0.4037 pp; tokens 79.81%); physical272 Tier A-only pass (delta WER -0.1907 pp; macro +0.0269 pp; tokens 78.68%); Extended optional, Basic canonical |
| WP7 context | P517-WP7-*; C61; **C3** | S256 383 eligible WER 8.7011% vs S438 8.8588% (delta -0.1576 pp CI [-0.5437,+0.2155]); tokens 218/383=56.92% <90%; 9 capacity rejects; S438 only |
| WP8 sustained operation | P517-WP8-01/02; C62/C63; **H1** | primary 65.109 min 457/457 ok, 0 failures/drops, 0.970324x incl gaps, 18.23% duty, max all-zone 70.558 C UFS/SoC 66.2 C, tokens 457/457 baseline, WER 11.5493%/CER 3.6252%; exact-1.0x confirmatory 65.064 min 470/470 ok, 0.999498x processed/wall, tokens 470/470 baseline, WER 11.5234%/CER 3.6167%, hottest sensor 77.570 C UFS/SoC 70.9 C |
| WP9–WP10 qualification/Pareto | P517-WP9-*; P517-WP10-*; C64/C65 | frozen H5 S438 retained: Basic canonical, Extended D2 optional; S256 C3; G4 not promoted; no trained candidate; 12 figures regenerated |
| WP11–WP12 manuscript/repo/audit | P517-WP11-*; P517-WP12-*; C66/C67 | 67 claims, 161-entry database, 26 registry entries, independent audit 199/199 checks pass (pre-archive) and archive verification recorded privately; final curation 2026-12-17 |

## Reproduction pointers

- CPU quickstart: `examples/quickstart.py`; representative numerical workflow:
  `experiments/reproduce_qdq_rotation_fixture.py`.
- Aggregate checks/regeneration: `benchmarks/verify_records.py`,
  `benchmarks/verify_phase517_aggregates.py`, `benchmarks/build_tables.py`,
  `benchmarks/regenerate_figures.py`.
- Public tables/figures and measurements: `results/`.
- Full measured experiments (Level 3) require external datasets/weights/hardware; see
  `REPRODUCIBILITY.md` and `docs/HARDWARE_METHODOLOGY.md`.
