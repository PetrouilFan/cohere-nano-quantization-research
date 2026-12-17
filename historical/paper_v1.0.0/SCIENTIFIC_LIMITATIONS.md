# Scientific limitations and threats to validity

This document expands Section 12 of the manuscript. It is published alongside the public
technical report/preprint (release v1.0.0, 2026-12-17), which has not been peer-reviewed or
accepted at a venue. Bracketed "Submission" notes below reflect the pre-publication research
assessment and are retained as historical documentation.

## 1. Evidence scope and data

- **Historical regression data, not virgin external test sets.** Historical full (10,062
  clips), dev200, screening_80, selection_320, confirmation_200, audit_192 and matched450 are
  all drawn from the historical evaluation pool (or matched450) used across earlier phases.
  They are recording-ID disjoint and mostly speaker-disjoint where metadata exists, but
  upstream Cohere pretraining exposure to Common Voice/FLEURS/LibriSpeech/STOMA-like data is
  unknown. No claim of fully blind external generalization is made.
- **STOMA overlap.** STOMA evaluation is same-speaker with respect to training; prompt texts
  are shared across speakers in STOMA. STOMA results should not be read as speaker-disjoint
  generalization.
- **FLEURS speaker metadata.** FLEURS publishes no speaker IDs; the two synthetic labels do
  not allow speaker-disjoint verification. Speaker overlap with matched450 is unavoidable
  (content-disjoint/label-balanced).
- **Small adaptation pool.** Phase 5.12 adaptation pools are ≤5.03 h (mostly 256–2,048 rows;
  256-row base subset for most candidates), heavily Greek with small English replay. LoRA
  rank/parameters are small; no broad QAT or full fine-tune was attempted. Cohere's upstream
  corpus is unpublished.
- **Greek-only macro correction.** Archived new-cohort "Greek macro" was a six-domain mean
  including English LibriSpeech clean/other sets (E-002). Corrected Greek-only macro (mean
  over CV, FLEURS, STOMA, VoxForge) is used throughout; pooled WER/CER were unaffected but
  old macro statements/figures are superseded. All-992 combined JSON also had H5/KD5 labels
  swapped (E-001); corrected raw-file values are used. Historical reports remain unmodified.
- **No human bilingual/code-switch benchmark.** Greek-English code-switch/assistant-command
  evaluation has no human recordings; synthetic bilingual evidence is not a substitute.
- **Matched450.** Locked during Phase 5.12 because the dev200 C3 gate was not met. Under the
  separate overnight amended desktop release-qualification pre-registration (signed off by
  independent audit 22:10 EET before execution), frozen H5 Basic reached 11.4683% pooled WER /
  12.0642% Greek macro (3 families) / CER 3.6139% (450/450 EOS, 0 empty/limit); Extended/All
  were identical at 11.4548% / 11.9708% / 3.6029% with 341/450 tokens equal Basic (paired
  pooled -0.0135 pp CI [-0.292,+0.226], macro -0.0934 pp CI [-0.385,+0.180]). H5 Basic was
  behind C3 (11.0496/11.5430), public Greek Enhanced v1.0.0 (8.7397/9.3152) and public INT4
  (9.0774/9.7599). These desktop results do not reopen Phase 5.12 selection, were not board-
  tested, and must be read under the amendment.

## 2. Model/recognition claims

- Greek adaptation E2b (encoder LoRA rank 8, merged) improves historical full Greek macro
  9.2901% → 8.4378% (0.85 pp) and matched450 10.44% → 9.32%, but Cohere 2B remains better
  (6.06% matched450) and Parakeet is faster; no state-of-the-art Greek ASR claim.
- Public INT4 loses 0.19 pp full-base Greek macro (8.63% vs 8.44%) and 0.44 pp matched450;
  LibriSpeech test-other regresses 0.16 pp for the Enhanced model vs original Nano; no
  English improvement is claimed.
- H5-Final dev200 pooled WER ties H4-Final (8.3938%), improves Greek macro (−0.206 pp,
  CI includes 0) and CER (−0.357 pp); it trails C3 by +0.484 pp pooled / +0.464 pp macro
  (point estimate, CI includes zero). H5 is not proven superior to C3.
- Phase 5.12 found no new recognition state of the art: all 25 exported candidates rejected
  against H5; H6-KD5 screening/selection gains did not confirm on confirmation_200, dev200
  or audit_192; corrected all-992 pooled difference is −0.0579 pp (CI [−0.367,+0.268],
  p=.738) in KD5's favor while corrected Greek macro favors H5 (+0.147 to +0.253 pp).
- Tiny code perturbations (0.07–0.3% of INT8 codes) can change screening WER by 0.1–1.1 pp;
  identical-config/seed runs differ due to process nondeterminism. Therefore small
  single-cohort gains should not be interpreted causally without pre-registered independent
  confirmation.

## 3. Numerical and simulator claims

- QDQ legacy formula bug (`round(x/s+zp)` vs `round(x/s)+zp`) is fixed; fixed QDQ agrees
  100% with ORT on 400k test values and on identical float inputs. However H4-m05 bit-exact
  local parity holds only on a short row with no threshold crossing; H5/longer rows diverge
  by 11–19% final codes from 1-ULP kernel differences (Conv1x1 only 27% bit-exact).
- Validation/simulator loss metrics do not reliably rank exported WER (Pearson r = +0.43
  to +0.77 depending on subset; hidden MSE r = −0.88; macro correlations ~0). This is an
  empirical finding on the tested candidates, not a general claim that all validation metrics
  are useless.
- Free-running parity/perturbation numbers are from diagnostic rows and fixed-QDQ simulator;
  they explain mechanism but are not guarantees for arbitrary inputs or other quantizers.
- Overnight WP20 massive-token stage-1 analysis uses 24 stratified screening rows; broader
  interventions/perturbation sweeps (WP17/WP20) are reported separately and may refine
  magnitudes but not the direction.

## 4. Physical board evidence

- **Board unavailable overnight.** The physical board Dragon Q6A / physical board SoC board was available only
  in Phase 5.12 and intentionally unavailable during the overnight campaign. All physical
  evidence (context compile/load, placement/profile, 9 vectors, screening80 n=80, performance,
  thermal) is archived Phase 5.12 raw JSON/logs with verified hashes; it was not re-executed
  overnight.
- **Single-session n=80 physical recognition.** Physical H5 QNN canonical screening_80 was
  collected in four paced chunks in one session; board CPU-split n=80 was not collected
  because the board went offline at ~15:33 EET. Small differences (pooled +0.129 pp,
  corrected macro +0.950 pp; CIs include zero) are compatible with no difference, but do not
  prove equivalence; 44/80 rows differ token-wise.
- **Frontend confound.** Board transformers 5.27.0 with torch 2.14.1 aarch64 versus desktop
  torch 2.9.1 x86 changes log-mel features and frontend x0 codes (0–12,795/336,384, mostly
  silence). Part of board-vs-desktop token difference is preprocessing rounding, not HTP
  stack numerics. Isolated QNN-stack decoding gives 4/8 token-exact.
- **Strict numerical parity fails.** Mean exact final-code agreement 5.6%, hidden rel L2
  0.38–0.96, block-1 origin and depth compounding. Mechanism is inferred from localization
  and QNN fixed-point logs; native kernel accumulator/requantization details were not
  independently introspected. `validate.py` strict parity reports DEP3 (hidden rel L2 ~0.45
  on tested row), i.e. category E4 strict numerical equivalence fails; recognition-level
  functional qualification corresponds to E3 qualified (not numerical equivalence), and E5
  production readiness is not claimed (legacy DEP5).
- **Context constraints.** QAIRT 2.52.0, ORT 1.32.0, onnxruntime_qnn 2.8.0, soc93/htp68/vtcm2,
  fallback disabled, wrapper IR13. Other runtimes/SoCs may behave differently; wrapper IR
  version must be lowered without altering the context binary. `optimize=False` compilation
  is rejected (13 Conv ops).
- **Performance/thermal caveats.** Board CPU timings are bimodal with big.LITTLE frequency
  and thermal state; board temperature sensors sampled periodically, not continuously; no
  power meter. Thermal tests are 218–259 s canonical stops and 15-min stack-only / paced-fast
  runs; longer multi-hour behavior not measured. Decoder optimization profiles/faster
  frontend/bucket are not canonical-equivalent and produce token drift on subsets.
- **KD5 physical addendum** was validation of a non-selected frozen finalist; it does not
  replace H5 and its raw-code agreement (7.45% mean exact) also fails numerical parity.

## 5. Novelty and publication limitations

- Rotation, outlier suppression, massive activations, low-bit Conformer quantization and
  embedded/NPU ASR deployment have prior art (see `research/PRIOR_ART_MATRIX.csv` and
  `research/NOVELTY_ASSESSMENT.md`). No algorithmic or first-deployment novelty is claimed.
- Engineering documentation (ailia, Qualcomm, Arm) is not peer-reviewed; I-Parakeet is an
  arXiv preprint under review; one or two cited items are preprints/workshop papers as marked
  in `research/references.bib`.
- No institutional affiliation, coauthors, funding or endorsement is claimed. AI-assisted
  tools were used extensively; final human review remains the author's responsibility, and the
  manuscript is a public technical report/preprint rather than a peer-reviewed publication.
- Citation metadata were verified from primary pages on 2026-12-15/16; venue status can
  change (e.g., accepted/in-press STOMA, ICLR/NeurIPS/ICML proceedings pages).

## "Do not claim" quick list

- Do not claim first rotation/Hadamard quantization for Conformer or ASR.
- Do not claim first discovery of activation outliers/massive activations in speech models.
- Do not claim first Conformer/Whisper on Qualcomm/embedded NPU.
- Do not claim first study of quantization error propagation or INT8 cross-backend
  non-portability.
- Do not claim numerical equivalence (E4), bit-exact HTP outputs, production readiness (E5), or legacy DEP5.
- Overnight profile acceptance: Extended/All pass predeclared engineering thresholds on 992
  cached cohorts (max raw-set Δ +0.491 pp, family max +0.396 pp, clean 2-thread decoder 6.32×/
  7.30×) but are not token-equivalent (802/992 Basic-equal); Basic remains canonical and
  acceptance is not formal statistical equivalence. Clean benchmark is 4 rows/2 threads desktop,
  no board validation.
- Short fixed contexts: S64/S128/S256 frontends are bit-exact and host-QNN compile accepted (1
  partition, 0 CPU), but shorter stacks drift (hidden relL2 0.32–0.43); desktop subsets S64
  (n=31) and S128 (n=48) are token-inequivalent (20/31 and 27/48 equal; S128 WER 9.7609 vs
  8.9641 full same rows). Phase 5.14 subsequently physically executed all new contexts and classified them C-C (none qualified; S438 remains only default; short contexts explicit experimental/opt-in only).
- Robustness probes: 8 non-speech, 22 labeled TTS command/term/bilingual (WER 16.13%), 25
  synthetic stress, 8 format/error and 8 repeats are small synthetic/TTS probes, not a
  population recognition claim; the 40 s single probe goes beyond nominal 35.04 s context and
  is not board-verified.
- Numerical follow-ups: WP17 final 64 rows (7 full-design/57 compact), WP20 64-row stats + 24-row
  oracle interventions (diagnostic, not causal/deployable), WP18 n=25 nested candidates exploratory,
  WP19 raw HTP residuals unavailable for screening80/24/board_set (offline tensor analysis only for 9 archived vectors + block/frontend probes); archived board prediction recomputations are not new board runs; WP21 skipped cleanly.
- Release scope: the evidence supported excluding the rotated W8A8/INT8 encoder and
  Extended/All decoder toggle from the public model release (which keeps Standard/FastDecoder/INT4);
  the prior public v1.0.0 was not modified during the study. The owner-authorized public model
  repository v1.1.0 was published on 2026-12-17 with unchanged model weights/ONNX files and
  toolkit 1.2.0.
- Do not claim state-of-the-art Greek ASR or matched450 improvement from Phase 5.12; overnight
  matched450 frozen H5 desktop is 11.468/12.064 (Basic), behind C3 and public Enhanced/INT4.
- Do not cite invalid historical numbers: 3.59e-8 FP32 gate, 0.20%/15.77% attention leakage,
  block-rel 0.0914/0.1585, six-domain new-cohort Greek macro, swapped all-992 labels,
  default-ORT Phase 5.6 values, Phase 5.2 calibration outputs, or Phase 5.5 truncated-audio
  training claims without correction notes.

## 6. Phase 5.14 final evidence, classifications and additional limitations

- **Final classifications at research closure:** N-C, Q-B, C-C, D-B, L-C; public release P-B
  and research package R-B at the pre-publication audit (both subsequently superseded by the
  2026-12-17 public release: model repository v1.1.0, research repository v1.0.0); scientific
  contribution SCI-B. Evidence categories E1–E5 remain separate from these axes:
  E1 host compilation PASS; E2 physical execution PASS; E3 recognition-level functionality
  recorded with Q-B rating (complete 450×3 but prompt margins not established); E4 strict
  numerical equivalence FAIL (validator DEP3; N-C); E5 production readiness NOT CLAIMED (D-B).
- **Acceptance margins transparency:** the 11:15 draft used +1.0/+1.5 pp pooled/macro; corrected
  at 11:45 to prompt +0.30 pp pooled / +0.50 pp Greek macro (point and upper CI) before full
  matched450 results (only 90 partial VoxForge rows observed: +0.6719 pp, canonical preliminary
  CI [-0.2273,+1.5652]); no matched450 tuning/selection. CIs use canonical record-paired
  family-stratified bootstrap (2,000 reps; seeds 5124/5125/5126); plain row-bootstrap differences
  are Monte Carlo only.
- **Q-B matched450 details:** physical Basic 11.8465% pooled / 12.3851% Greek3 macro / CER
  3.6955% (S/D/I 755/57/65; EOS 450/0/0) and Extended=All 11.9546/12.5315/3.6955% (757/59/69
  edits, EOS 450/0/0). Physical Basic−desktop Basic pooled +0.3782 pp CI [-0.1609,+0.8921],
  macro +0.3209 CI [-0.3348,+1.0058], CER +0.0816 CI [-0.1308,+0.2803], tokens 174/450; family
  deltas VoxForge +0.5631/CommonVoice +0.1155/FLEURS +0.2843 (<+1.0); Extended−Basic +0.1081
  CI [-0.1582,+0.3878] pooled. No Q-C/material regression, but pooled point/upper CI and macro
  upper CI exceed the prompt margins; safer default retained and more evaluation required.
  Historical matched450 exposure; physical H5 remains materially above public desktop baselines
  (Enhanced 8.7397/9.3152, INT4 9.0774/9.7599, Cohere 2B 5.5923/6.0624).
- **C-C context limits:** screening80 physical Extended eligible subsets vs S438 Extended; S64
  31/80 eligible (49 safe capacity rejections), Greek macro +2.958 pp CI [+1.714,+3.932], tokens
  22/31; S128 48/80, WER +0.797 CI [-1.010,+2.598], tokens 29/48; S256 75/80, WER +0.083 CI
  [-0.680,+0.903], tokens 47/75; dynamic policy WER +0.2582 CI [-0.4139,+0.9545], tokens 48/80
  (60.0%), latency estimate 1.088 vs 1.444 s sum ratio 1.327× from same-run components only (not
  standalone perf claim). Small eligible subsets (S64 FLEURS n=1), 5–49 rejections/context,
  historical exposure, synthetic S128 max-boundary repetition-limit case disclosed.
- **N-C numerical limits:** 42 deterministic fixtures (40 real + 2 flagged historical special;
  30 el/12 en; 444.1 s; locked matched450 never used), byte-identical inputs; S438 exact 6.12%,
  MAE 8.52, signed −1.56 all 42 negative, hidden relL2 0.459 (0.337–0.890), cosine similarity
  0.9929; block boundaries 1/2/4/8/12/16/20/24 exact 35.41/14.10/9.68/15.22/9.77/5.76/5.85/6.12
  and MAE 1.710/3.193/3.524/2.297/3.656/7.463/8.348/8.525; instrumentation effect zero (42/42,
  7/7); earliest b0_qn1_q RMSNorm1+quant exact 59.21%, MAE 0.408, max 1, every mismatch −1;
  all six RMSNorm slices floor/truncation-like (MAE 0.038–0.072 vs RNE 0.408–0.456); softmax
  natural uint8 1/256 intermediates 99.96% exact; Conv/MatMul RNE-like with small negative bias
  −0.04 to −0.06 code (MAE 0.043–0.059); controlled synthetic 3-op batch confirms; 21/40
  pre-incident replays clean, 19 skipped after CDSP incident covered by intrinsic emulation;
  ARM CPU subset n=8 vs x86 MAE 7.01/hidden relL2 0.366/signed −0.027; softmax-natural local
  replay 99.94–99.96% and modest block-1 MAE gains, but full 24-block alt compiled only and not
  physically run; RMSNorm +0.5-LSB compensation rejected (6 partitions/12 CPU nodes); exact HTP
  fixed-point kernel not bit-reproduced (~1.3 MAE residual emulator); attention mask not driver
  (float invalid mass mean ≤0.72%/max 2.45%; quantized invalid mass 0 all 7; old 15.77% not
  repeated). Board CDSP glink hang/clean reboot incident disclosed; pre-incident outputs verified.
- **D-B performance/sustained limits:** Extended 21-item sweep (63 warm runs) e2e median
  1457.7 ms, mean 1576.4/P90 2581.4/P95 3143.4, RTF 0.174, TTFT 721.6 ms (cold first 1008.7/
  TTFT 863.8); stage medians frontend 267.7/stack 250.8/restore 13.9/features 38.1/cache_init
  24.4/decoder 835.4 ms (~16.1 ms/step). Basic 12-item sweep e2e median 5054.6 ms, RTF 0.711,
  TTFT 1255.4 ms, cache_init 81.5/decoder 4356.8 ms (~89.1 ms/step). On the same 12 items,
  Extended e2e median 1353.1 ms vs Basic 5054.6 ms = 3.74× total; decoder 742.8 vs 4356.8 ms =
  5.87× decode. The 1457.7 ms 21-item median is separate and is not the numerator of 3.74×. matched450 reconstructed shared-encoder medians (full n=450) Basic 6.044 s/RTF 0.675,
  Extended 1.632/0.186, All 1.622/0.186 (attributed proxy, not isolated e2e; clean post-reboot
  n=360 5.375/1.514/1.498 s). Cold load 5.23 s; S438 init 1.30–2.14 s; stack load 694–971 ms; four-context RSS
  1.03 GiB, MemAvailable 4.52 GiB; reload 4.99 s; alternating encode S438 537/S256 249/S128
  124/S64 76 ms; hostcompile 235.3 vs 239.4 ms; board_set QNN 0.658 s vs CPU 5.870 s (8.91×).
  Continuous full-throughput stopped safely at 6.96 min (417.6 s; 290/290 ok; max true 88.8 °C
  cpu4/trigger 88.4 °C cpu6 at 88.0 °C stop; no OS override; 210/210 revisits identical; FD 35);
  paced 35.005 min wall = 9.72 min active (27.8% duty) + 25.06 min cooldown (5×300 s cap,
  resumed 72.8–76.3 °C vs 68 °C target), 421/421 ok, 0 errors, safety not triggered, true 1 s max
  84.22 °C (UFS residual start), CPU max 79.4 °C, 341/341 revisits identical, EOS 421/0/0, RSS
  1.566→2.013 GB stabilizing ~1.95–2.0 GB (~+30 MB over remaining 370 iters, no leak), FD 35→35.
  D-A explicitly not assigned; prototype loopback service limits; operational anomalies disclosed.
- **L-C long-form and public toolkit defect:** constructed concatenations only (107 WAVs,
  5.96 GB local-only/excluded; no real meetings/lectures/code-switch; dev/final disjoint; final
  pools exclude calibration and matched450; dev overlaps 400 calibration IDs disclosed). Held-out
  STOMA continuous L0 8.01/6.59/6.81% vs L1 6.29/5.88/6.18% at 5/15/30 min; paired A/B L0−L1
  +1.31 pp CI [-0.14,+2.86] p=.085 (5 min), +0.71 [+0.02,+1.44] p=.046 (15 min), +0.63
  [+0.07,+1.27] p=.029 (30 min); deletions 26 vs 52; CER 2.06 vs 2.78; pause L1/L0
  indistinguishable (L1 4.47–5.40%); L1 ~1.9 GB peak VRAM. Dev-selected L7 fails to replicate:
  continuous 7.30/6.50/6.65% vs L1; pause indistinguishable; B reverses dev ordering; insertions
  40 vs 27, segments 121 vs 98, boundary errors 92 vs 56 at 30 min; TTFS 15.3 s/60 min and
  30.7 s/120 min; L5 significantly worse on pause (p=.026/.001/.028), L6 safe no gain. ILSP
  dialect 49.6–57.6% WER all configs (~45 pp domain gap); LibriSpeech English 3.03–4.25/4.26–5.05%
  within ~0.5 pp all CIs cross zero; SAA small support L1>L0, L7 worse than L1 pause (+2.37 pp
  p=.010); silence fixed L2 5 fabricated words (+1.5 pp) vs VAD 0–1; timestamps approximate
  monotonic 619/617 words 0 crossings not human-validated. A long-region memory defect observed
  in the pre-release toolkit 1.2.0 development snapshot (`_split_long` pieces padded 0.15 s and
  re-merged `a<=prev_end+0.12` create unbounded regions batched by `TorchBackend`; VRAM
  2.37/3.83/5.91/5.95 GB at 1/5/15/30 min and one recorded OOM row on STOMA B 30 min continuous)
  is historical: it was fixed before the first public toolkit 1.2.0 release with bounded split
  windows, streaming and resume, without silently altering validated defaults. **L-C**
  (L-A/L-B not claimed).
- **Release/research ratings and publication status:** at the pre-publication audit the public
  v1.1.0 staging was **P-B** (129/129 sums, 130 files, clean-env 67/67; bundled NOTICE finding
  REL-F1 open) and the revised research package **R-B**; scientific contribution **SCI-B**.
  REL-F1 was then resolved by clean rebuild of the toolkit distributions so NOTICE/LICENSE files
  agree everywhere, and the pre-release toolkit 1.2.0 long-form memory defect was fixed before
  publication. On 2026-12-17 the owner-authorized public release occurred: model repository
  v1.1.0 (weights/ONNX unchanged; toolkit 1.2.0), research repository v1.0.0, and this public
  technical report/preprint (not peer-reviewed). No institutional affiliation, funding,
  external endorsement or DOI is claimed; private research and deployment artifacts remain
  excluded.

## Phase 5.17 closure limitations

- **Emulator (N2):** E0–E6 fit only on A32/B32 characterization; E6 reduces whole-encoder C64 MAE only7.4 % (D42 10.1 %), below the predeclared ≥20 % threshold, with block1 reductions~28–30 % and residual per-channel thresholds ±0.03 uncaptured. Names floor/natural-uint8/offset describe observed behavior, not documented Qualcomm specifications. C64 E1–E5 recognition decoding was incomplete and not claimed. Earlier draft raw-split WER values were erroneous (F517-09) and replaced by canonical metrics; raw files untouched.
- **Deterministic corrections (G2):** G1 rejected; G2 softmax-only neutral/mixed; G4 improves raw fidelity vs desktop13.4 % and hidden relL2 −8.7 % but recognition ΔWER −0.0604 pp CI [−0.7857,+0.6386] p=1.0, token exact62/96, not promoted. Final output quantizer unchanged; provenance amendment authoritative. G3 threshold not triggered.
- **Attention mask:** frozen/quantized invalid probability mass exactly zero across 32,640 desktop probe rows and physical block0 64+7 fixtures; short-context encodings identical192 arrays (no per-context probe); softmax output clipping dominates distortion; M0 retained; old15.77 % not repeated.
- **Training (T4):** no training authorized/launched;0 GPU-h; eligibility gates not met; prior34 runs/1.7455 GPU-h negative; residual per-channel learnable signal untested is a limitation not justification.
- **Decoder (D2):** desktop expanded1200 primary passes but Tier B208 (different encoder execution path) significantly regresses/fails margins; physical272 confirmation covers Tier A only and cannot arbitrate Tier B; token exact78.68 % physical/80.67 % desktop; screening80-only macro CI upper+0.8333 >+0.50; WP6 audit192 no safety-stop events but36 row-end snapshots≥88 °C max88.8 °C transient due pre-row guard (chunk health≤85.323 °C), disclosed; Extended optional, Basic default.
- **Context (C3):** S256 9/392 explicit capacity rejections (no silent truncation), eligible n383; margins pass and latency~1.28× faster but exact token agreement56.92 %<90 %; S438 only. Cohort historically exposed, not virgin external.
- **WP8 (H1):** primary C65 prerecorded whole-clip source-aligned stream with0.25 s gaps (effective0.970324×; within-clip1×), no live mic, single persistent process, loopback prototype; exact-1.0× no-gap confirmatory run predeclared18:54 EET reported separately. Max all-zone70.558 °C is UFS sensor with SoC/CPU66.2 °C; sustained H1 does not qualify continuous max-throughput (6.96 min88 °C ceiling D-B), multi-client, streaming/TLS/auth/rate limiting/multi-worker production service. Canonical WER/CER primary; +0.30 pp analysis-only check not predeclared; runner repetition detector0, audit heuristic4/457 baseline-identical (no new repetition).
- **Data/release:** new128 training-inventory fixtures disjoint from evaluation/test/matched450/emulator fit but 119/128 appeared in earlier Phase 5.12 adapt_all (not never-trained-on); metadata duration 954.57 s vs actual 954.36 s; WP6/WP7 physical subsets historically exposed. At Phase 5.17 close no public uploads/pushes/submissions had occurred and REL-F1 remained open; both were subsequently resolved and owner-authorized public release of the sanitized model/research repositories occurred on 2026-12-17. Raw tensors/audio/private deployment bundles remain local-only and excluded from public repositories.
