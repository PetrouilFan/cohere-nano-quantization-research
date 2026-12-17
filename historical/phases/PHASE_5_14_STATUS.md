> **Dated historical record (Phase 5.14, 2026-12-16).** Preserved as a dated snapshot of that campaign's final status. For the authoritative current decision table and curated public claims, see [`historical/CURRENT_DECISIONS.md`](../CURRENT_DECISIONS.md), [`docs/EVIDENCE_INDEX.md`](../../docs/EVIDENCE_INDEX.md) and [`docs/EVIDENCE_ERRATA.md`](../../docs/EVIDENCE_ERRATA.md). The historical release gates below were superseded by the public publication on 2026-12-17; see the repository `README.md`. The pre-release toolkit long-form defect noted below was fixed before the first public toolkit 1.2.0 release.

# Phase 5.14 physical replication — final research status (revised copy)

**Status:** final consolidated Phase 5.14 results integrated (2026-12-16): N-C, Q-B, C-C,
D-B, L-C; public release P-B; revised research package R-B; scientific contribution SCI-B.
This revised copy contains the final sanitized aggregates and synced manuscript; the original
repository `~/Projects/cohere-transcribe-nano-research/` remains untouched. All CIs use the
canonical record-paired family-stratified bootstrap (2,000 replicates; seeds 5124/5125/5126).

## Evidence origins (distinguished throughout)

- **Historical Phase 5.12 physical:** Dragon Q6A / Q6A-class Hexagon v68 HTP SoC, frozen H5 S438
  rotated W8A8 encoder + P8-D decoder; screening80 Basic 7.9406% / Greek4 11.1021% / CER 2.2792%,
  numerical parity failed (5.6% exact codes; hidden rel L2 0.38–0.96).
- **New Phase 5.14 physical (2026-12-16):** same frozen package re-verified 121/121 artifacts
  (4,284,681,076 B; manifest sha `d2d95dbc…8719`), fallback-disabled single-partition QNN context,
  ORT 1.32.0 / onnxruntime_qnn 2.8.0 / QAIRT-QNN 2.52.0, `soc_model=93 htp_arch=68 vtcm_mb=2`.
  Preflight/smoke PASS; `authorized short smoke clip` → expected short phrase
  tokens five expected tokens (EOS), EOS.
- **Desktop x86 measurements:** canonical H5 desktop screening80 Basic 7.8115% / 10.1517% /
  CER 2.1806%, EOS 80/0/0, 36/80 tokens equal physical Basic.
- **Host-only compilation/offline verification:** short contexts S64/S128/S256 were previously
  host-compiled only; now physically executed in Phase 5.14 (see below).
- **Simulated/hypothesis analyses:** fixed-QDQ simulator/perturbation diagnostics; not physical
  claims. No numerical correction (P7) was adopted; frozen artifacts unchanged.

## Verified new physical baseline results

| Run (n) | Pooled WER | Greek4 macro | CER | EOS/limit/empty | Token agreement |
|---|---:|---:|---:|---|---|
| screening80 physical Basic (80) | 7.9406% | 11.1021% | 2.2792% | 80/0/0 | 80/80 exact historical physical; 36/80 vs desktop |
| screening80 physical Extended / All (80) | 8.0052% | 11.3068% | 2.2902% | 80/0/0 | Extended==All 80/80; 61/80 vs Basic |
| screening24 physical Basic (24) | 8.4034% | 16.0702% | 2.1639% | 24/0/0 | 24/24 exact historical physical; 12/24 vs desktop split |
| screening24 physical Extended / All (24) | 7.9832% | 15.3584% | 1.8446% | 24/0/0 | 24/24 exact historical extended; All==Extended |
| board_set physical Basic (8, diagnostic) | 30.0813% | — | 20.7991% | 8/0/1* | 8/8 exact historical physical; 4/8 vs fresh CPU split |
| board_set fresh CPU split (8) | 24.3902% | — | 17.7438% | 8/0/1* | reference |

*Expected silence empty output. Board_set includes stress/synthetic items (not representative).
S/D/I screening80 Basic 103/8/12 (reference words 1,549). New physical Basic − desktop screening80:
pooled +0.1291 pp (CI [-0.7586,+1.0024]), Greek4 +0.9504 pp (CI [-0.5579,+2.3395]), CER +0.0986 pp (CI [-0.2623,+0.4538]).
Extended − Basic: pooled +0.0646 pp (CI [-0.2609,+0.4068]), Greek4 +0.2047 pp (CI [-0.2513,+0.8165]), CER +0.0110 pp (CI [-0.2039,+0.2209]); tokens equal 61/80.
CIs are the canonical record-paired bootstrap with Greek macro stratified within family (2,000 replicates; fixed seeds 5124/5125/5126); a plain row-bootstrap (5,000 reps, seed 20261216) gives identical point estimates with Monte Carlo CI differences of a few hundredths of pp.

## Physical short contexts (S256 / S128 / S64) — final qualification C-C

- All three contexts execute physically with QNN HTP EP + CPU EP; capacity rejects over-length
  audio explicitly at valid 65/129/257 (never truncation/CPU fallback); 6/6 boundary fixtures pass
  expected accept/reject.
- Frontends bit-exact prefix-compatible with S438 on fitting items (12/12, 8/8, 4/4); padding
  feature/x0 perturbations leave valid outputs invariant; masks show no leakage.
- Hidden/raw outputs still differ from S438 (mean hidden rel L2 0.421/0.430/0.457; raw exact
  10.59/10.56/11.99%); tokens equal S438 5/12, 6/8, 3/4; a synthetic S128 max boundary fixture
  hit the 256-token limit with repetition. Short-context drift is intrinsic to shape computation
  plus HTP fixed-point rounding, not frontend/mask leakage.
- Encode latency (resident alternating medians): S438 537 ms, S256 249 ms, S128 124 ms, S64 75.9 ms.
  Resident four-context RSS ~1.05 GB, 4.52 GiB MemAvailable; full reload 4.99 s. S438 remains the
  conservative default; final classification C-C (no shorter context qualifies; shorter contexts
  explicit experimental/opt-in only).

## Host-compiled S438 recompile physically verified

Bit-identical raw/hidden/tokens/text to historical selected S438 on 8/8 board_set rows
(stack median 235.3 vs 239.4 ms).

## Production board runtime validation (private package)

Physical board validation PASS after clean reboot: install/verify active S438 17 files /
952,721,944 B; strict QNN refusal exit 3 / no silent CPU fallback; real QNN transcribe
expected short phrase; explicit context switching S438/S128/S64 identical tokens; CLI/benchmark/verify;
loopback HTTP service real transcribe/batch/error/queue/privacy/graceful shutdown. Two defects
found and fixed: >35 s silent feature clipping prevented by canonical capacity pre-check and
post-extraction frame-count assertion (`CapacityError`); validation allowed-root fixed.
Sustained/thermal final result is D-B: continuous full-throughput stops at 6.96 min at
88 °C; paced 35.005 min wall run passes 421/421 ok at 27.8% duty (9.72 min active + 25.06 min
cooldown, 0 errors, stable RSS/FD, 341/341 revisits identical); D-A not assigned.

## Final numerical localization — classification N-C (2026-12-16, Agent A final)

- 42 deterministic fixtures (40 independent real + 2 flagged historical special; 30 el/12 en;
  444.1 s; locked matched450 never used), byte-identical serialized inputs; S438 QNN vs desktop
  x86 CPU: exact 6.12%, <=1 16.8%, MAE 8.52 codes, signed mean -1.56 on all 42, centered relL2
  0.421, cosine 0.9929 (cosine similarity), restored hidden relL2 0.459 (0.337-0.890); valid
  exact 9.70% vs padded 4.88%.
- Fresh physical block boundaries exact/MAE: 1b 35.41/1.710; 2b 14.10/3.193; 4b 9.68/3.524;
  8b 15.22/2.297; 12b 9.77/3.656; 16b 5.76/7.463; 20b 5.85/8.348; 24b 6.12/8.525; signed bias
  -0.408 to -1.560. Instrumentation effect zero (full 24-output boundary bit-identical to
  original S438 42/42; block1 42-output endpoint == ctx_1b 7/7).
- Earliest divergence all 7 block-1 fixtures: `b0_qn1_q` RMSNorm1+quant exact 59.21% mean,
  MAE 0.408, max 1, every mismatch -1; block-1 final exact 34.88%/MAE 1.733/max 18/signed -0.413.
- Intrinsic semantics (7 fixtures): all six RMSNorms floor/truncation best (MAE 0.038-0.072 vs
  RNE 0.408-0.456; bs_02 floor(v+delta) delta +0.043..+0.060 exact 98.3-99.7%); softmax RNE +
  natural uint8 1/256 intermediate exact 99.96%/MAE 0.0012 vs RNE 0.206; Conv/MatMul RNE-like
  with small negative bias -0.04..-0.06 code (MAE 0.043-0.059); sigmoid/prod/mask-add/later
  residuals mostly 100%; floor rejected elsewhere. Exact HTP fixed-point kernel not bit-reproduced
  (~1.3 MAE residual block-1 emulator).
- Controlled synthetic 3-op batch 3/3: rmsnorm1 floor 95.86%/0.0414 vs RNE 67.43%/0.3257;
  ffn1_gate RNE 95.15%/0.0485 vs floor 55.71%/0.4429; attn_softmax natural-8 99.97%/0.0008 vs
  RNE 65.15%/0.3965. Replays: 21/40 clean pre-incident all_ok/deterministic/input-hash match/CPU
  replay == full checkpoint 100%; 19 RMSNorm/FFN skipped after incident, covered by intrinsic
  emulation. ARM CPU vs x86 CPU n=8: MAE 7.01, hidden relL2 0.366, signed -0.027 (unbiased);
  QNN vs x86 MAE 9.63/0.459/-1.50; QNN vs ARM 9.93/0.458.
- Causal: softmax-natural alt local replay 99.94-99.96% (MAE 0.0004); block-1 final MAE
  improved bs_02 1.744->1.621, bs_04 1.496->1.435, x80_04 1.716->1.512; alt-CPU full-42 WER
  49.95% vs desktop original 47.43% (20/42 token-exact vs 19/42 physical original); full-24 alt
  compiled accepted 380,280,832 B/103.16 s but not physically run; RMSNorm +0.5-LSB compensation
  rejected (6 partitions/12 CPU nodes). Attention mask not driver (b0_m_scale 0.5, invalid
  clamped -7.114; float invalid mass mean <=0.72% max 2.45% on 9-frame clip; quantized invalid
  mass 0 desktop+physical all 7; old 15.77% not repeated).
- Board CDSP glink hang after 40 rapid QNN process replays ~11:22:43; clean reboot 11:32:26;
  no persistent changes; pre-incident completed outputs valid; post-reboot smoke and B/C/A runs
  clean. **Final classification: N-C** (materially localized; full cause unresolved; no
  deployable correction within frozen scope).

## Final matched450 physical qualification — classification Q-B (2026-12-16)

- Complete 450 rows x 3 profiles (1,350 ok records; audio SHA-256 matches desktop; EOS 450/450,
  limit 0, empty 0; Extended==All tokens/text 450/450; tokens Basic==desktop 174/450,
  Extended==desktop Extended 179/450).
- Physical Basic: WER **11.8465%** / Greek3 macro **12.3851%** / CER **3.6955%**, S/D/I
  755/57/65 (877 edits/7,403 words); absolute 95% CI pooled [10.8905,12.8993], macro
  [11.2262,13.5707]; families CV 13.8568 / FLEURS 10.7447 / VoxForge 12.5538.
- Physical Extended=All: WER 11.9546% / macro 12.5315% / CER 3.6955%, S/D/I 757/59/69 (885
  edits); absolute CI pooled [11.0012,13.0477], macro [11.3951,13.6347]; families
  14.0878/10.6879/12.8188.
- Physical Basic − desktop Basic: pooled Δ +0.3782 pp CI [-0.1609,+0.8921] p=.506; macro
  +0.3209 CI [-0.3348,+1.0058] p=.528; CER +0.0816 CI [-0.1308,+0.2803]; family deltas
  VoxForge +0.5631 / CV +0.1155 / FLEURS +0.2843 pp (all <+1.0); CER deltas
  +0.2015/+0.0412/-0.0044. Desktop Basic 11.4683/12.0642/3.6139 S/D/I 739/51/59.
- Physical Extended − desktop Extended: pooled +0.4998 CI [-0.0266,+0.9748] p=.513; macro
  +0.5607 CI [-0.0828,+1.2319] p=.495; CER +0.0927; tokens 179/450; families
  +0.7618/+0.6928/+0.2274. Desktop Ext 11.4548/11.9708/3.6029 S/D/I 737/53/58.
- Physical Ext − Physical Basic: pooled +0.1081 CI [-0.1582,+0.3878] p=.552; macro +0.1464
  CI [-0.2084,+0.4777]; CER 0.0000 CI [-0.0994,+0.1136]. All−Extended identical 450/450.
- **Classification Q-B**: complete, safe, no Q-C/material regression (family max +0.5631
  <+1.0; Ext/All vs Basic +0.1081 <=+0.30; All==Extended 450/450), but prompt non-inferiority
  margins NOT established: pooled point +0.3782 and upper CI +0.8921 exceed +0.30 pp; macro
  point +0.3209 is within +0.50 pp but upper CI +1.0058 exceeds +0.50 pp. Q-A not met; safer
  default retained and more evaluation required; matched450 historically exposed; physical H5
  remains materially above public desktop baselines (Enhanced 8.7397/9.3152, INT4
  9.0774/9.7599, Cohere 2B 5.5923/6.0624). Canonical scorer nboot=2000 seeds 5124/5125/5126.

## Final short-context physical qualification — classification C-C (2026-12-16)

- Eligibility/capacity safe: S64 31/80 eligible (49 capacity rejections), S128 48/80 (32
  rejected), S256 75/80 (5 rejected); all short-context eligible runs EOS=eligible, limit 0,
  empty 0; rejections explicit, never truncation/CPU fallback.
- S64 Extended vs S438 Extended same items: WER 9.6916 vs 9.2511 (Δ+0.441 pp, CI
  [-1.409,+2.294]); Greek macro 18.1678 vs 15.2102 (Δ+2.958 pp, CI [+1.714,+3.932]; material
  macro regression); tokens equal 22/31 (71.0%).
- S128: WER 9.9602 vs 9.1633 (Δ+0.797 pp, CI [-1.010,+2.598]); macro 11.5277 vs 10.6415
  (Δ+0.886 pp, CI [-1.029,+2.832]); tokens 29/48 (60.4%).
- S256: WER 9.1362 vs 9.0532 (Δ+0.083 pp, CI [-0.680,+0.903]); macro 11.4950 vs 11.6720
  (Δ-0.177 pp, CI [-1.073,+0.657]); tokens 47/75 (62.7%).
- Dynamic smallest-fitting policy (routing S64 31 / S128 17 / S256 27 / S438 5): WER 8.2634
  vs always-S438 Extended 8.0052 (Δ+0.2582 pp, CI [-0.4139,+0.9545]); macro 11.3732 vs
  11.3068 (Δ+0.0664 pp); tokens equal 48/80 (60.0%); latency estimate mean 1.088 vs 1.444 s
  (sum ratio 1.327x, same-run per-row components only, not standalone performance claim).
  Dynamic policy fails token >=90% and CI-margin requirements.
- **Classification C-C**: no shorter context qualifies recognition-equivalently under the
  corrected margins and token agreement >=90%; S438 remains the only recommended default;
  short contexts explicit experimental/opt-in only; no dynamic routing promoted. Coverage
  limits: screening80 only, small eligible subsets (S64 FLEURS n=1 for Greek macro), 5-49
  capacity rejections per context, historical exposure; synthetic S128 max-boundary repetition
  limit disclosed.

## Final performance and sustained/thermal qualification — classification D-B (2026-12-16)

- Performance final: Extended 21-item sweep (63 warm runs, 206.2 s) e2e median 1457.7 ms, mean
  1576.4 / P90 2581.4 / P95 3143.4 / min 697.3 / max 3599.0, RTF median 0.174, TTFT median
  721.6 ms (cold first 1008.7 ms / TTFT 863.8 ms); stage medians frontend 267.7, stack 250.8,
  restore 13.9, features 38.1, cache_init 24.4, decoder 835.4 ms (~16.1 ms/step). Basic 12-item
  sweep (36 runs, 267.9 s): e2e median 5054.6 ms, RTF 0.711, TTFT 1255.4 ms, cache_init 81.5,
  decoder 4356.8 ms (~89.1 ms/step); Extended 3.74x faster total / 5.87x faster decode on same
  12 items. matched450 per-row medians Basic 6.043 s / RTF 0.671, Extended 1.631 / 0.195, All
  1.622 / 0.192. Cold load 5.23 s; S438 init 1.30-2.14 s; stack load 694-971 ms; four-context
  RSS 1.03 GiB, MemAvailable 4.52 GiB; reload 4.99 s; alternating encode S438 537 / S256 249 /
  S128 124 / S64 76 ms; hostcompile 235.3 vs 239.4 ms; board_set QNN 0.658 s vs CPU 5.870 s
  (8.91x).
- Sustained: continuous full-throughput Extended run stopped safely at thermal limit after
  **6.96 min** (417.6 s; 290/290 ok, 0 errors; max true 88.8 C cpu4 / trigger 88.4 C cpu6 at
  88.0 C stop; no OS override; 210/210 revisits identical; FD 35->35). Paced 35-min wall run
  (pause >=80 C / resume <=68 C) completed **35.005 min wall** with 421/421 ok, 0 errors:
  active 583.4 s (9.72 min, 27.8% duty) + 25.06 min cooldown across 5 cycles each hitting the
  300 s cap before reaching 68 C (resumed 72.8-76.3 C); true 1 s max 84.22 C (UFS residual
  start; CPU max 79.4; iteration max 79.97); safety never triggered; 341/341 revisits
  token/text/hidden identical; EOS 421/0/0; RSS 1.566->2.013 GB early warmup stabilizes
  ~1.95-2.0 GB (~+30 MB over remaining 370 iterations, no leak); FD 35->35.
- **Classification D-B** (conservative; D-A explicitly not assigned): D-A-level capabilities
  documented separately (install/verify, strict QNN refusal/no silent CPU fallback, real QNN
  API/CLI/loopback service, host-compiled S438 recompile bit-equivalence, latency sweeps,
  35.005 min wall paced traceability 421/421 ok, complete thermal/memory/FD/output logs), but
  continuous throughput is thermally capped at 6.96 min, paced duty only 27.8% with 5 capped
  cooldowns, and prototype service-hardening limits remain (loopback-only, no TLS/auth, single
  worker). E5 production readiness not claimed.
- Operational anomalies disclosed: OpenCode server restart ~13:06-13:08 killed local
  wrapper/flock; remote paced PID continued; watcher reacquired lock 13:08:46 (brief local lock
  gap noted); raw thermal CSV unquoted commas recovered/parsed.

## Final long-form follow-up — classification L-C (2026-12-16)

- Constructed materials only (107 WAVs, 5.96 GB, local-only/excluded from archives): 107/107
  hashes verified; zero dev/final clip-ID or audio-path overlap; zero locked-matched450 overlap
  with dev or final; zero final-pool calibration overlap; dev pools overlap 400 calibration IDs
  disclosed. No real annotated meeting/lecture long-form recordings exist locally; no code-switch
  audio; all conclusions apply to constructed concatenations of authorized utterances.
- Held-out STOMA (1,326 final rows; studio read speech): bounded prototype L1 is strongest robust
  candidate on continuous speech: WER 6.29/5.88/6.18% at 5/15/30 min vs public toolkit L0
  8.01/6.59/6.81%; paired A/B L0-L1 +1.31 pp CI [-0.14,+2.86] p=.085 (5 min), +0.71
  [+0.02,+1.44] p=.046 (15 min, A+B), +0.63 [+0.07,+1.27] p=.029 (30 min, A only because L0 B
  OOM); deletions 26 vs 52 and CER 2.06 vs 2.78 at 30 min; pause L1/L0 indistinguishable (L1
  4.47-5.40%); constant ~1.9 GB peak VRAM. 60 min continuous L1 6.05% vs L7 6.40%; 120 min L7
  5.35% pause / 6.63% continuous (L0 not run).
- Dev-selected L7 does NOT replicate: held-out continuous STOMA 7.30/6.50/6.65% vs L1
  6.29/5.88/6.18% (insertions 40 vs 27; segments 121 vs 98; boundary errors 92 vs 56; B reverses
  dev-A ordering), pause indistinguishable; L7 TTFS 15.3 s at 60 min / 30.7 s at 120 min vs L1
  energy VAD 0.55-1.21 s. L5 significantly worse than L1 on pause (+2.57 p=.026 / +1.32 p=.001 /
  +0.59 p=.028 at 5/15/30 min). L6 safe but no accuracy gain.
- Other pools: ILSP dialect Greek 49.6-57.6% WER (CER 22-27%) all configs (~45 pp domain gap;
  differences <=~1.5 pp mixed); LibriSpeech English 3.03-4.25% pause / 4.26-5.05% continuous
  within ~0.5 pp, CIs cross 0 (60 min L7 3.41/4.29%); SAA 11-speaker Greek-accented English pause
  L0/L1/L7 4.87/3.95/6.32 and continuous 7.77/5.93/5.40 (L7 worse than L1 pause +2.37 pp p=.010)
  supports bounded L1 over L0 only. Silence: fixed-window L2 fabricates 5 words (+1.5 pp WER);
  VAD configs 0 (L4/L7 0-1 borderline). Timestamps monotonic (619/617 words, 0 clip-span
  crossings) but approximate forced alignment, not human-validated.
- Candidate streaming memory tracemalloc 4.51→12.72 MB and VmHWM 88.4→115.4 MB across 1-120 min
  constructed audio excluding model weights; 11 candidate tests pass.
- **Public v1.2.0 toolkit L0 long-region memory defect (not modified, disclosed):**
  `longform.py` `_split_long` splits >30 s regions but `segment_waveform` pads each piece 0.15 s
  and re-merges when `a<=prev_end+0.12`, so adjacent pieces re-merge into an unbounded region
  (STOMA continuous 5 min: 1 region=300 s; 15/30 min: 2-3 regions ~590-600 s); `TorchBackend`
  batches all automatic processor chunks, peaking at 2.37/3.83/5.91/5.95 GB VRAM at 1/5/15/30 min
  (vs ~1.9 GB candidate) and OOMing on B 30 min continuous (one recorded error row; earlier 15 min
  retry also OOM'd). Recommended separate reviewed fix: keep long regions bounded, make
  padding/merge conditional on non-overlap, and bound/sequence automatic chunk batching; do not
  silently change validated v1.2.0 defaults.
- **Classification L-C** (mixed/inconclusive improvement; constructed materials only): not L-B
  because dev-selected L7 failed held-out, pause gain absent, English within noise, and all audio
  constructed (no real meetings); L-A not claimed. Public defaults unchanged; no long-form-specific
  model training justified by these findings alone; collect a real annotated Greek long-form
  benchmark before deployment claims.

## Final status

All Phase 5.14 final classifications are integrated: **N-C, Q-B, C-C, D-B, L-C**;
public release **P-B** (minor REL-F1 bundled NOTICE revision; owner disposition and
legal/publication gates remain); research package **R-B** (ready for public review after
owner/legal/proofread checks). Final revised PDF: 54 pages, 17 figures, 20 tables, sha256
`6ec9b576795c21fdb7eccfd35341ad34f8e3c3daeb1a51576c5dbe1c7b4fce70`; updated claim matrix 50
claims (C01-C50, original 39 preserved) and experiment database 135 entries (123 originals +
12 P514 entries preserved as prefix). Original repository `~/Projects/cohere-transcribe-nano-research/`
remains untouched; no uploads/pushes.
