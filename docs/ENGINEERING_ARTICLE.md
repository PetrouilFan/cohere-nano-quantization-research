# From Quantization Fidelity to Recognition Quality: An Engineering Field Guide for W8A8 Conformer Deployment

*Companion engineering note to the research manuscript and repository, published 2026-12-17
as part of research release v1.0.0. No new experiments were run for this note; all numbers are
prior-phase measurements with origins labelled. This is an engineering field guide, not a
peer-reviewed publication.*

## The problem in one paragraph

A 456M-parameter multilingual FastConformer ASR model (Cohere Transcribe 2.0 Nano) was adapted
to Greek, quantized to strict 8-bit integer arithmetic (W8A8), and compiled into a single
fallback-free accelerator context for an embedded Hexagon v68 HTP. The engineering question
was not only "does it run?" but "does it preserve the task?" Those are different questions.
The project produced real acceleration and a working embedded prototype, but strict numerical
equivalence failed, improved raw numerical fidelity did not translate into better
transcription, and aggregate WER parity on small cohorts did not imply token-level or
row-level equivalence. This guide summarizes what we measured, which assumptions failed, and
what we would do differently in production.

## What was built

- **Public baselines:** a Greek-adapted model (rank-8 encoder LoRA merged into base weights,
  stored FP16 / executed FP32) and public FastDecoder and ONNX INT4 variants. On the matched
  450-clip Greek cohort (VoxForge, Common Voice, FLEURS; STOMA excluded), three-family Greek
  macro WER is 9.3152% for Greek Enhanced/FastDecoder, 9.7599% for ONNX INT4 and 10.4385%
  for original Cohere Nano; Cohere 2B is 6.0624%. On the full 10,062-clip historical cohort,
  four-family Greek macro (including STOMA) improves from 9.2901% to 8.4378% (INT4 8.6268%),
  with a small English test-other regression (+0.16 pp).
- **Deployed research encoder (frozen "H5-Final"):** a 24-block rotated W8A8 encoder using an
  exact block-Hadamard residual transform (three 256-channel blocks), per-output-channel INT8
  weights, UINT8 quantized residual interfaces, runtime attention/convolution masks, a
  per-block residual scale ramp, and a merged learned rank-4 correction on 288 projections.
  Active-network FP32 equivalence is ~1.2–1.5e-6 relative L2. The graph compiles to one
  EPContext partition with zero CPU nodes, fallback disabled, on the target with QAIRT 2.52 /
  ONNX Runtime 1.32.
- **Evidence categories:** we kept five claims separate: E1 host compilation (pass), E2
  physical execution (pass), E3 recognition-level functionality (qualified per cohort, not
  numerical equality), E4 strict numerical equivalence (fail), E5 production readiness (not
  claimed).

## Six assumptions that failed

1. **"Exact FP32 rotation + fallback-free compile implies the quantized model works."**
   Rotation is exact on the active FP32 network, and the graph really runs on the HTP. But
   quantized outputs diverge from the desktop CPU QDQ reference from inside block 1 and
   compound over 24 blocks. On 42 deterministic fixtures, final raw-code exact agreement is
   only 6.12% (MAE 8.52 codes, signed mean −1.56, restored hidden relative L2 0.459). The
   biggest observed effects are floor/truncation-like RMSNorm output quantization, a
   natural-uint8 softmax intermediate, and small negative Conv/MatMul requantization bias.
   These are empirical operator approximations, not documented vendor kernel specifications.
2. **"If raw numerical error goes down, WER will go down."** It did not. A deterministic
   initializer-only correction ("G4", softmax natural encoding + folding a +0.04-code
   projection bias into 312 Conv biases) cut raw-code MAE against desktop by 13.4%, signed
   bias by 69%, and hidden relative L2 from 0.4295 to 0.3921 on 96 physical recordings —
   while recognition WER changed by −0.0604 pp (95% CI [−0.7857,+0.6386], p=1.0; token exact
   62/96). Raw fidelity and task quality are correlated only loosely in this regime.
3. **"Attention-mask leakage is the main numerical problem."** For the current frozen model,
   quantized invalid attention probability mass is exactly zero across 32,640 desktop probe
   rows and 71/71 physical block-0 probes. An older 15.77% invalid-mass figure belongs to an
   earlier pre-fix configuration and must not be quoted as current. The dominant measured
   attention distortion is clipping/quantization of the softmax output distribution.
4. **"More hardware-aware training will recover the lost accuracy."** Phase 5.17 ran zero
   training: 0 GPU-hours, 0 optimizer steps, 0 checkpoints. A configurable arithmetic emulator
   improved whole-encoder MAE by only 7.4% on independent C64 fixtures (7.718→7.144 codes) and
   10.1% on D42 (8.525→7.664), below a predeclared 20% usefulness threshold; deterministic
   corrections improved fidelity without recognition gain; and prior 34 adaptation runs
   (1.7455 GPU-h) were negative. Training was judged unjustified by the evidence gates — not
   experimentally disproved. Residual per-channel learnable signal remains untested.
5. **"Faster decoder profiles and shorter contexts are free speedups."** Aggregate WER can
   look unchanged while token sequences drift. On the same physical 383 eligible rows, the
   S256 context passed pooled and Greek-macro non-inferiority margins and ran ~1.28× faster,
   yet exact token agreement was 218/383 = 56.92%, far below the predeclared 90% requirement
   (9 rows were explicit capacity rejects, never truncated). For the Extended decoder profile,
   1,200 desktop rows passed aggregate margins (ΔWER −0.0097 pp, 95% CI [−0.1374,+0.1040];
   Greek macro +0.0655 pp), but the newer 208-row Tier B slice regressed significantly (ΔWER
   +0.3281 pp, 95% CI [+0.0319,+0.6518]; Greek macro +0.4037 pp, CI [+0.0686,+0.7846]; tokens
   166/208 = 79.81%). Tier A used a cached encoder path; Tier B used a fresh stack24 CPU-split
   path. The 272 physical confirmation rows cover Tier A only and cannot arbitrate Tier B.
6. **"A 65-minute thermal run means the device is production-ready."** Two different things
   were measured. Unrestricted full-throughput decoding hit the configured 88 °C stop after
   **6.96 min** (417.6 s, 290/290 iterations ok; D-B). A prerecorded source-boundary-aligned
   1× prototype stream ran cleanly for **65.109 min** (457/457 jobs, 0 drops/failures, effective
   0.970324× including 0.25 s gaps, 18.23% duty, max all-zone 70.558 °C UFS / SoC 66.2 °C,
   tokens 457/457 identical to baseline), and a predeclared exact-1.0× no-gap confirmatory
   replay ran **65.064 min** (470/470 jobs, 0.999498× processed/wall, tokens 470/470 identical
   to baseline, hottest sensor 77.570 °C UFS-thermal / SoC max 70.9 °C). That qualifies a
   prototype envelope (H1) with a loopback service and no live microphone; it does not certify
   production security, multi-client operation, or unrestricted batch throughput (E5 not
   claimed).

## Three decisive experiments

### 1. Physical matched450: acceleration is real, accuracy leadership is not

Frozen H5 S438 was evaluated on all 450 matched450 clips for Basic, Extended and All
(1,350 ok records; EOS 450/0/0; Extended==All 450/450). Physical Basic scored **11.8465%
pooled WER / 12.3851% three-family Greek macro / 3.6955% CER** (S/D/I 755/57/65 over 7,403
reference words; families CommonVoice 13.8568%, FLEURS 10.7447%, VoxForge 12.5538%).
Extended/All scored **11.9546% / 12.5315% / 3.6955%**. Desktop H5 Basic was 11.4683% /
12.0642% / 3.6139%; physical minus desktop pooled Δ is +0.3782 pp (95% CI [−0.1609,+0.8921])
and macro +0.3209 pp (CI [−0.3348,+1.0058]). The operational non-inferiority margins
(+0.30 pp pooled / +0.50 pp Greek macro, point and CI upper bound) were **not established**,
so the classification is Q-B: complete and safe, no material regression, but not
non-inferior. Physical H5 remains behind historical public Greek Enhanced (9.3152% macro),
ONNX INT4 (9.7599%) and Cohere 2B (6.0624%) on the same cohort.

Acceleration was real: one encoder stack partition on board_set ($n=8$, frontend+stack+restore)
ran **0.658 s** on QNN versus **5.870 s** on an ARM CPU-split (**8.91×**, host decoder
excluded). This is not the same number as the end-to-end decoder comparison: on the same 12
isolated sweep items, Extended e2e median was **1353.1 ms** versus Basic **5054.6 ms**
(**3.74×** total; decode 742.8 vs 4356.8 ms = **5.87×**). The separate Extended 21-item sweep
median is 1457.7 ms; do not pair it with Basic to compute 3.74×.

*Engineering lesson:* measure both the accelerator stage and end-to-end pipeline, and never
let a speedup claim stand in for an accuracy claim.

### 2. Deterministic correction G4 and the emulator: fidelity improved, recognition did not

The best deterministic correction (G4) changed only existing initializer values while
keeping trained weights, rotation, host boundary and the final output quantizer unchanged.
It compiled to one HTP partition and executed deterministically on 96 physical recordings:
raw-code MAE versus desktop dropped 7.757→6.721 (−13.4%), signed bias −1.594→−0.487 (−69%),
hidden relative L2 0.4295→0.3921, cosine 0.9073→0.9222, closer on 91/96 fixtures. Yet
recognition was 7.2420% WER vs frozen physical 7.3024% (Δ −0.0604 pp, 95% CI
[−0.7857,+0.6386], p=1.0), Greek macro 10.0390% vs 10.1058%, CER 2.7939% vs 2.8993%, token
exact 62/96, EOS 96/0/0. Classification: G2 (numerical-fidelity improvement without
demonstrated recognition benefit), not promoted.

In parallel, a configurable hardware-arithmetic emulator reached only partial whole-encoder
fidelity (N2): E6 reduced MAE by 7.4% on independent C64 and 10.1% on D42, below the 20%
threshold, and did not improve canonical recognition (D42 E0 desktop 6.7760%, physical
10.9290%, E6 11.1475%; C64 E0 9.4836%, physical 9.2019%, E6 10.2347%). Block-1 local
reductions (about 28–29%) were much larger than whole-encoder reductions, showing how
operator-level mechanisms can be real yet insufficient end to end.

*Engineering lesson:* if the product metric is WER, accept or reject on WER (with paired
uncertainty and token-level diagnostics). Numerical parity is useful for debugging and
hardware qualification, but it is not a substitute acceptance metric.

### 3. S256 and Extended: aggregate WER margins can hide row-level failure

Two independent qualification tests showed why token agreement and cohort heterogeneity must
be predeclared alongside aggregate WER:

- **S256 context (physical, 392-row cohort; 383 eligible + 9 explicit capacity rejects):**
  S256 8.7011% WER / 11.1217% Greek macro / 3.4947% CER versus S438 eligible 8.8588% /
  11.2072% / 3.5324%; ΔWER −0.1576 pp (95% CI [−0.5437,+0.2155]), Δmacro −0.0855 pp
  (CI [−0.6111,+0.3774]). Margins passed, and it was ~1.28× faster (0.9714 s vs 1.2518 s
  isolated e2e), but exact tokens matched only **218/383 = 56.92% < 90%** → C3, S438 only.
- **Extended decoder (desktop 1,200 = Tier A 992 + Tier B 208):** aggregate pass but Tier B
  significant regression and execution-path difference; physical confirmation (272 rows,
  Tier A only) passed aggregate margins (ΔWER −0.1907 pp, CI [−0.4801,+0.0872]; macro
  +0.0269 pp, CI [−0.3195,+0.3973]; tokens 214/272 = 78.68%, no new generation failures) but
  cannot confirm Tier B. Extended is therefore an optional performance profile (D2); Basic
  stays canonical.

*Engineering lesson:* require token/row-level agreement, failure safety (EOS/limit/empty),
and equivalent path coverage across every slice used to qualify a default. An aggregate mean
over a mixed population can be dominated by the slice that happens to pass.

### Also: statistical mistakes are deployment bugs

Two reporting defects were caught and fixed, and both matter to engineers reading benchmark
tables:

- **Centered ordinary-bootstrap p-values are not tests.** An earlier scorer compared the
  observed paired delta against a bootstrap delta distribution centered at that same delta,
  producing near-0.5 p-values for every comparison. Current claims retain paired 95% bootstrap
  CIs and report valid two-sided paired sign-flip randomization p-values (10,000 swaps,
  add-one correction) as secondary evidence. Historical p-values are preserved only as errata.
- **Correct the labels, not just the averages.** The combined 992-row H5/KD5 block had labels
  swapped in an early aggregate; raw-file labels give H5 Basic 8.3227% pooled and KD5 8.2648%
  (KD5−H5 −0.0579 pp, CI [−0.3672,+0.2684], valid sign-flip p=.756; Greek four-family macro
  10.8304% vs 10.9773%, p=.569). Historical evaluation also includes reused regression
  cohorts, so small differences must be read with exposure and interval caveats.

## Practical recommendations

1. **Make the saved/reloaded ONNX artifact on the target runtime the source of truth.**
   Simulators are diagnostic filters only; validate QDQ arithmetic (rounding order matters:
   `round(x/s)+zp`, not `round(x/s+zp)`) and never promote from validation loss alone.
2. **Separate numerical fidelity from recognition quality from product readiness.** Use
   explicit evidence categories (E1–E5) and quote them separately in release notes.
3. **Pre-register acceptance criteria with four parts:** (a) paired CI/point margins, (b)
   exact-token or row-level agreement threshold, (c) generation-failure safety (EOS/limit/
   empty, repeats/truncation), and (d) slice-level checks (including execution-path
   heterogeneity). Do not change the criteria after seeing partial data.
4. **Keep a single canonical default and make alternatives explicit opt-ins.** Frozen
   H5-Final S438 Basic is canonical; Extended is optional (D2) with documented token drift;
   no shorter context qualifies (C3).
5. **Do not deploy deterministic numerical corrections for accuracy unless recognition
   improves** (G4 was G2, diagnostic only). Do not launch training without predeclared
   evidence gates (T4); close the loop explicitly if gates fail.
6. **Measure performance at the right granularity and thermal duty.** Encoder-only
   acceleration, paired end-to-end speedups, reconstructed shared-run timing, and isolated
   sweeps are different quantities. Separate unrestricted throughput limits (6.96 min thermal
   stop) from 1× stream sustainability (65 min prototype) and separate hottest-sensor readings
   from SoC readings (77.57 °C UFS vs 70.9 °C SoC).
7. **Report counter-evidence and errata openly.** Attenuation of mask leakage, invalid
   p-values, label swaps and macro-definition bugs matter to downstream users; attach an
   evidence index mapping every headline to a file/field and preserve historical errata.
8. **Plan for licence and data boundaries up front.** Model/dataset licences differ; do not
   redistribute weights, audio, transcripts, proprietary runtimes or compiled accelerator
   contexts without review. Keep raw tensors and per-recording outputs private.

## Limitations to state in any deployment review

- **Historical exposure and sample size:** evaluation cohorts are reused regression data,
  not virgin external test sets; matched450, 992, expanded 1,200 and the new 128 replay
  fixtures are historically exposed (119/128 replay fixtures appeared in an earlier
  adaptation pool). STOMA shares speakers with adaptation; FLEURS speaker metadata are
  synthetic; no real meeting/code-switch corpus exists locally.
- **Operator instrumentation and device specificity:** floor-like RMSNorm, softmax
  natural-uint8 and projection bias are empirical input-output approximations; the exact
  fixed-point kernel is not bit-reproduced. Results target one Dragon Q6A / Q6A-class
  Hexagon v68 HTP configuration (QAIRT 2.52, ORT 1.32, fallback disabled) and one board;
  other SoCs/runtimes/thermal states may differ. A board incident during rapid replay process
  creation caused a clean reboot; skipped replay contexts are disclosed.
- **Prototype service scope:** the 65-min runs use prerecorded whole clips, loopback only,
  single client/persistent session, no live microphone, no TLS/auth/rate limiting/streaming/
  cancellation/multi-worker. Per-row guard granularity allowed transient 88.8 °C row-end
  snapshots in a 192-row audit (no safety-stop event; chunk-end health ≤85.323 °C).
- **Licensing/publication:** released 2026-12-17 under Apache-2.0 as part of the public
  research repository v1.0.0 and companion model repository v1.1.0. No institutional
  affiliation, funding, external endorsement, DOI or peer-reviewed venue is claimed; third-party
  datasets and dependencies keep their own licences.

## Where to look in the repository

- `README.md` — quickstart (`python examples/quickstart.py`), main results, navigation.
- `CURRENT_DECISIONS.md` — one authoritative decision table.
- `docs/EVIDENCE_INDEX.md`, `docs/EVIDENCE_ERRATA.md`, `docs/CHRONOLOGY.md`,
  `docs/HISTORICAL_IDS.md` — evidence map, errata, dated origins, name-to-ID map.
- `results/tables/` and `results/measurements/PUBLIC_EVIDENCE_INDEX.csv` — exact numbers.
- `paper/technical_report.pdf` — full manuscript with prior-art boundary, negative results
  and threats to validity.
