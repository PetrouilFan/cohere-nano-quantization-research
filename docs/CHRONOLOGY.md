# Phase chronology and evidence-origin labels

Dates are Europe/Athens (EET). Historical raw reports and predictions were preserved; current
claims use corrected/verified aggregates (see `EVIDENCE_ERRATA.md`).

| period | phase / campaign | evidence origin and main outcome |
|---|---|---|
| 2026-12-07 | Upstream Cohere Transcribe 2.0 Nano release | Public Apache-2.0 base model used for independent Greek adaptation. |
| 2026-12-09 to 2026-12-11 | Phases 0–2 / public v1.0.0 | Rank-8 encoder LoRA Greek adaptation (E2b); FP16 storage / FP32 execution; public v1.0.0 release (Greek Enhanced); ONNX INT4 variant; full historical and precision900 evaluation. |
| 2026-12-10 to 2026-12-15 | Phases 3–5.11 | Quantization/rotation exploration; QDQ decoder rotation; static W8A8 failures; H1 fallback encoder; C3/C4 calibrated W8A8; exact residual rotation H4-Final; mask fix + merged rank-4 correction H5-Final. |
| 2026-12-15/16 (overnight) | Phase 5.12 overnight adaptation + amended matched450 desktop qualification | Overnight autonomous campaign: 25 exported candidates, 34 training runs (1.7455 GPU-h), H6-KD5 non-confirmation, robustness probes, WP17–WP20 numerical diagnostics; **overnight amended desktop matched450 qualification** of frozen H5 (Basic 11.4683/12.0642/3.6139; Extended/All 11.4548/11.9708/3.6029). Historical **Phase 5.12 physical** screening80 evidence came from earlier physical board work and is archived/labelled separately; the board was offline overnight. |
| 2026-12-16 (day) | Phase 5.14 physical replication | New physical board campaign: 121/121 package artifacts, exact screening80 baseline reproduction, short-context physical execution, 42-fixture numerical localization N-C (6.12% exact, MAE 8.52), complete matched450×3 qualification Q-B (Basic 11.8465/12.3851/3.6955; Extended=All 11.9546/12.5315/3.6955), performance and thermal D-B (6.96 min full-throughput stop; paced 35.005 min at 27.8% duty), constructed-only long-form L-C (Phase 5.16), pre-release toolkit 1.2.0 long-region memory defect observed (later fixed before first public toolkit release). |
| 2026-12-16 (afternoon/evening) | Phase 5.17 focused Qualcomm deployment investigation | WP0 statistical/timing corrections; WP1 new128 replay fixtures (119/128 prior adapt_all exposure); WP2 emulator N2; WP4 attention mask M0 (zero quantized invalid mass); WP3 deterministic G4 G2 (raw fidelity improvement, no recognition gain); WP5 T4 (0 training); WP6 Extended D2 (Tier B regression disclosed); WP7 S256 C3 (56.92% tokens); WP8 primary 65.109 min and exact-1.0x no-gap confirmatory 65.064 min replay H1; WP9–WP12 closure Final B; release gate P-B at that date. |
| 2026-12-16/17 (overnight) | Phase 5.18 release engineering | Public research repository curation, manuscript/PDF/source and developer engineering article prepared; toolkit 1.2.0 long-form defect repaired and REL-F1 NOTICE packaging fixed; independent audit passed. No new experiments, training or board model runs. |
| 2026-12-17 | Public publication | Owner-authorized publication: companion model repository v1.1.0 (unchanged weights; toolkit 1.2.0) and research release v1.0.0 with manuscript PDF/source and engineering article. Public technical report/preprint, not peer-reviewed; private artifacts excluded. |

## Evidence-origin distinctions used in this repository

- **Historical overnight (Phase 5.12 + overnight amended matched450 desktop):** archived
  desktop/overnight evidence; not new physical validation.
- **Phase 5.14 physical:** new board measurements on 2026-12-16 (replication, matched450,
  short contexts, performance/thermal, long-form follow-up).
- **Phase 5.17 focused physical:** new board measurements in the afternoon/evening of
  2026-12-16 (replay fixtures, G2/G4 candidates, WP6/WP7/WP8).
- **Simulated / emulator / diagnostic:** arithmetic emulator (E0–E6), desktop instrumented
  probes, oracle ablation, reconstructed shared-run timing; never presented as physical
  recognition unless explicitly measured physically.
