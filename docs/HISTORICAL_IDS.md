# Human-readable names mapped to historical IDs

Use the plain names in prose; historical IDs are retained for traceability to the research
archive and experiment database.

## Models, releases and decoder profiles

| plain name | historical ID(s) / alias | notes |
|---|---|---|
| Cohere Transcribe 2.0 Nano | upstream `CohereLabs/cohere-transcribe-2.0-nano` (455.95M params; 2026-12-07) | base FP32; revision `5c711e69...` |
| Greek Enhanced Nano (public v1.0.0) | E2b; `public_enhanced`; Standard backend | encoder rank-8 LoRA merged; FP16 storage / FP32 execution |
| Public FastDecoder | `fast_decoder`; Fast backend | explicit KV-cache lean greedy decoder; CUDA |
| Public ONNX INT4 | `int4`; ONNX INT4 backend | symmetric 4-bit MatMulNBits; no timestamps |
| C3 (calibrated W8A8 reference) | `e6_q1c_best750_hostmeta` | per-channel int8 weights + partially quantized QDQ activations; not distributed |
| C4 (weight QAT) | Phase 5.7 C4 | rejected after matched450 macro regression; not distributed |
| H1 (fallback full encoder) | Phase 5.8 H1 | rejected; repetition failure; not distributed |
| H4 / H4-M / H5-L / H5-Final | Phase 5.10/5.11; H5 = `t4_lora_r4_m05` | H4 = rotated W8A8 + runtime masks; H5 = mask scale 0.5 + merged rank-4 correction on 288 Conv1x1 projections |
| H6-KD5 | `p512d_kd5_all_m05`; `KD5` | best screening candidate; failed confirmation/dev200/audit192; rejected |
| p512a / p512b / p512c | Phase 5.12 candidate IDs | p512a same recipe/seed as KD5; p512b data scaling + joint scales/LoRA; p512c H5-parent tiny nudge (0.071% codes, +1.097 pp WER) |
| Final candidate matrix | F0–F5 | F0 = frozen H5 S438 Basic (canonical); F1 = H5 S438 Extended (optional D2); F2 = G2/G4; F3 = trained candidate (none, T4); F4 = S256 (fails, C3); F5 = combined (not applicable) |

## Runtime profiles and contexts

| plain name | historical ID | note |
|---|---|---|
| Basic decoder profile | `basic` | ORT_ENABLE_BASIC; canonical default |
| Extended decoder profile | `extended` | ORT_ENABLE_EXTENDED; faster but token-drifting (~20% rows); optional only |
| All decoder profile | `all` | ORT_ENABLE_ALL; token-identical to Extended on tested cohorts |
| Canonical full context S438 | S438 | 438 encoder frames / ~35.04 s capacity; only default context |
| Shorter contexts | S256, S128, S64 | capacity 256/128/64 frames; explicit experimental/opt-in only; S256 failed token criterion (C3) |
| Dynamic smallest-fitting policy | dynamic policy | screening80 only; fails token and CI criteria; not promoted |

## Physical campaigns, work packages and candidate families

| human name | ID / label |
|---|---|
| Phase 5.17 work packages | WP0 statistics/timing; WP1 replay fixtures; WP2 emulator; WP3 deterministic corrections; WP4 attention mask; WP5 targeted training; WP6 decoder qualification; WP7 context qualification; WP8 real-time sustainability; WP9 final qualification; WP10 figures/metrics; WP11 manuscript/repository; WP12 audit/closure |
| Arithmetic emulator modes | E0 canonical desktop; E1 RMSNorm rounding; E2 softmax natural-uint8; E3 projection requantization offset; E4 = E1+E2; E5 = E1+E2+E3; E6 best refined approximation |
| Deterministic correction candidates | G0 frozen H5; G1 RMSNorm compensation (rejected); G2 softmax natural encoding; G3 Conv bias fold (+0.04*s_out); G4 = G2+G3; G5 compiler-friendly equivalent (= G4 initializers) |
| Replay fixture splits | A32 characterization; B32 development/selection; C64 independent emulator validation; D42 historical diagnostic fixtures; full new128 = A32+B32+C64 |
| Phase 5.14 rating axes | N (numerical), Q (physical recognition), C (context), D (deployment), L (long-form), P (public release), R (research package) |
| Final Phase 5.14 ratings | N-C, Q-B, C-C, D-B, L-C; P-B, R-B |
| Final Phase 5.17 ratings | N2, G2, T4, C3, D2, H1, Final B |
| Deployment evidence categories | E1 host compilation, E2 physical execution, E3 recognition-level functionality, E4 strict numerical equivalence (fails), E5 production readiness (not claimed); legacy validator wording DEP3 = E4 fail, legacy DEP4 = E3 qualified |
| Experiment database IDs | P0-xx/P5xx historical; P512-xx Phase 5.12; P514-xx Phase 5.14; P517-xx Phase 5.17 (161 entries, 26 registry entries) |
| Claim matrix IDs | C01–C50 historical (corrected values noted); C51–C67 Phase 5.17; public curated 67-claim CSV |
| Benchmark shorthand | VF = VoxForge; CV = Common Voice 17; FLEURS `el_gr`; STOMA; LS-clean / LS-other = LibriSpeech test-clean/test-other; SAA = Speech Accent Archive; ILSP = Greek dialect set |
| Objective labels | WER, CER, RTF, TTFT, EOS/limit/empty, pooled, Greek3 macro (matched450), Greek4 macro (full historical / new cohorts), no-STOMA macro |
