# Hardware / accelerator methodology (sanitized)

No proprietary SDK binaries, runtime libraries, compiled contexts or private device files are
redistributed. Measurements below distinguish historical overnight/Phase 5.12 board records,
new Phase 5.14 physical replication, and Phase 5.17 focused physical runs. Current decisions are
in `../historical/CURRENT_DECISIONS.md`.

## 1. Target and deployment topology

- **Target:** Dragon Q6A / Q6A-class Hexagon v68 HTP SoC, 8 cores (4x Cortex-A78 + 4x Cortex-A55),
  7.4 GiB RAM, aarch64; runtime ORT 1.32.0 + `onnxruntime_qnn` 2.8.0 (QAIRT/QNN 2.52.0),
  transformers 5.27.0, torch 2.14.1 aarch64. Contexts compiled on desktop with QAIRT 2.52.0:
  `soc_model=93`, `htp_arch=68`, `vtcm_mb=2`, fallback disabled, single EPContext partition,
  zero CPU nodes, wrapper ONNX IR normalised to 13 without altering the context binary.
- **Graph contract:** `x0_q [1,438,768] uint8`, `attn_mask_q [1,1,438,438] uint8` (128 valid /
  0 invalid), `conv_mask_q [1,1,438] uint8` (255 valid / 128 invalid), output `b23_qr4_q
  [1,438,768] uint8`; 3 inputs / 1 output. Host restoration (unit RMSNorm, structured FWHT,
  gamma_out) and frozen quantized decoder run on the host CPU. The 438-frame graph always
  executes all positions, so encoder latency is near constant for clips up to ~35 s.

## 2. Verification requirements and deployment evidence categories

1. **Placement evidence:** provider logs must show all graph nodes on the accelerator provider;
   disable CPU fallback and refuse sessions that silently fall back.
2. **Execution evidence:** deterministic repeat runs over multiple input vectors; distinct
   outputs for distinct inputs; load/warm latency; EOS/limit/empty diagnostics.
3. **Strict numerical parity (E4):** compare raw uint8 codes and restored hidden states against
   the canonical CPU QDQ reference. **This fails**: divergence starts inside block 1 and
   compounds across 24 blocks. Functional recognition must not be presented as numerical parity.
4. **Recognition parity (E3):** pre-registered cohorts, pooled WER, Greek-only macro WER, CER,
   EOS/empty/limit counts, paired CIs and valid paired sign-flip p-values.
5. **Performance and thermal:** report isolated sweeps separately from reconstructed shared-run
   timing; report peak RSS, thread counts, duty cycle and sustained thermal behavior; fixed-shape
   graphs pay full cost for short clips.
6. **Licensing:** proprietary Qualcomm/QAIRT/QNN binaries and compiled contexts are subject to
   third-party licence terms; no redistribution without review.

**Evidence categories (supersede legacy DEP3/DEP4 wording; see `../historical/STATUS_TERMINOLOGY.md`):**
**E1** host compilation PASS; **E2** physical execution PASS; **E3** recognition-level
functionality qualified per cohort (do not read as numerical equality); **E4** strict numerical
equivalence FAIL; **E5** production readiness NOT claimed.

## 3. Current verified physical anchors

| measurement | verified value | phase / scope |
|---|---|---|
| Artifact preflight | 121/121 artifacts, 4,284,681,076 B; manifest prefix `d2d95dbc` | Phase 5.14; new physical package |
| Screening80 physical Basic | 7.9406% WER / 11.1021% Greek4 macro / 2.2792% CER; 80/80 tokens identical historical Phase 5.12 physical | Phase 5.14; exact historical reproduction |
| Screening80 physical Extended=All | 8.0052% / 11.3068% / 2.2902%; Extended==All 80/80; 61/80 tokens equal Basic | Phase 5.14 |
| Matched450 physical Basic | **11.8465% pooled / 12.3851% Greek3 macro / 3.6955% CER**; families CV 13.8568%, FLEURS 10.7447%, VF 12.5538%; EOS 450/0/0 | Phase 5.14D; Q-B, historically exposed |
| Matched450 physical Extended=All | **11.9546% / 12.5315% / 3.6955%**; families 14.0878/10.6879/12.8188%; Extended==All 450/450 | Phase 5.14D; Q-B |
| Matched450 physical Basic − desktop Basic | pooled +0.3782 pp CI [-0.1609,+0.8921]; macro +0.3209 pp CI [-0.3348,+1.0058]; tokens equal 174/450 | Phase 5.14D; corrected p=.1709/.3427 |
| Matched450 physical Extended − desktop Extended | pooled +0.4998 pp CI [-0.0266,+0.9748]; macro +0.5607 pp CI [-0.0828,+1.2319]; tokens equal 179/450 | Phase 5.14D; corrected p=.0590/.0916 |
| Physical Extended − physical Basic | pooled +0.1081 pp CI [-0.1582,+0.3878]; macro +0.1464 pp CI [-0.2084,+0.4777]; CER 0; tokens 321/450 | Phase 5.14D |
| Short contexts S64/S128/S256 physical | explicit capacity rejections 49/32/5; none meets margins and >=90% tokens | Phase 5.14E -> **C-C**, S438 only |
| WP7 S256 physical eligible 383 | S256 8.7011%/11.1217%/3.4947% vs S438 eligible 8.8588%/11.2072%/3.5324%; ΔWER -0.1576 pp CI [-0.5437,+0.2155]; tokens **218/383=56.92% <90%**; 9 capacity rejects | Phase 5.17 WP7 -> **C3** |
| WP6 desktop 1,200 | Basic 8.6666% / Extended 8.6569% (Δ -0.0097 pp CI [-0.1374,+0.1040]); macro 10.9873 vs 11.0528 (Δ +0.0655 pp CI [-0.0979,+0.2251]); tokens 968/1200=80.67% | Phase 5.17 WP6; Tier A 992 pass, Tier B 208 regress (+0.3281 pp, CI [+0.0319,+0.6518]; macro +0.4037 pp; tokens 166/208) |
| WP6 physical 272 (Tier A only) | Basic 8.5611%/11.6040%/2.7852%; Extended 8.3704%/11.6309%/2.7412%; ΔWER -0.1907 pp CI [-0.4801,+0.0872]; macro +0.0269 pp CI [-0.3195,+0.3973]; tokens 214/272=78.68%; EOS 272/0/0 | Phase 5.17 WP6 -> **D2** (Extended optional, Basic canonical) |
| G4 deterministic graph correction | raw-code MAE vs desktop 7.757 -> 6.721 (-13.4%); signed bias -1.594 -> -0.487 (-69%); hidden rel-L2 0.4295 -> 0.3920; cosine 0.9073 -> 0.9222; n=96 | Phase 5.17 WP3; recognition WER 7.2420% vs frozen 7.3024% (Δ -0.0604 pp CI [-0.7857,+0.6386], p=1.0; tokens 62/96) -> **G2**, not promoted |
| Emulator E6 vs E0 | C64 MAE 7.718 -> 7.144 (-7.4%); D42 8.525 -> 7.664 (-10.1%); block1 improved ~27.8-29.2% | Phase 5.17 WP2 -> **N2**, below >=20% whole-encoder threshold |
| Attention mask probes | quantized invalid mass **exactly 0** over 32,640 desktop rows and 71/71 physical block-0 probes; float invalid mean 4.53e-5, max row-mean 1.6166% | Phase 5.17 WP4 -> **M0** retained; historical 15.77% belongs to earlier pre-fix config |
| Training (Phase 5.17 WP5) | 0.0 GPU-h, 0 optimizer steps, 0 checkpoints; prior 34 runs / 1.7455 GPU-h negative | **T4**; unjustified, not experimentally disproved |

## 4. Performance and thermal measurements (separate scopes, do not conflate)

- **Encoder speedup (board_set n=8, fresh runner):** QNN encode wall median **0.658 s**
  (frontend+stack+restore) vs board ARM CPU-split **5.870 s** = **8.91x** for one encoder stack
  partition. This excludes host decoder and full application.
- **Dedicated isolated sweeps (Phase 5.14):**
  - Basic 12-item sweep: e2e median **5054.6 ms**, RTF 0.711, TTFT 1255.4 ms; decoder
    4356.8 ms (~89.1 ms/step).
  - Extended 21-item sweep (63 warm runs): e2e median **1457.7 ms**, RTF 0.174, TTFT 721.6 ms.
  - **Same 12 items:** Extended e2e median **1353.1 ms** vs Basic 5054.6 ms = **3.74x total**;
    decoder median **742.8 ms** vs 4356.8 ms = **5.87x decode** (~16.1 vs ~89.1 ms/step). The
    3.74x ratio must not be computed from the 21-item 1457.7 ms Extended median.
- **Reconstructed shared-run timing (not independent e2e):** matched450 medians Basic 6.044 s /
  RTF 0.675, Extended 1.632 s / 0.186, All 1.622 s / 0.186; screening80 medians Basic 4.6307 s,
  Extended 1.3732 s, All 1.3580 s. Legacy cumulative `total_row_wall_s` is retired.
- **Continuous full-throughput thermal stop (Phase 5.14):** stopped safely at configured
  88.0 C after **417.6 s = 6.96 min**; 290/290 iterations ok, 0 errors; stop reason
  temperature_stop 88.4 C; true 1 s logger max **88.8 C cpu6** (cpu4 max 88.0 C); 210/210
  revisit outputs identical; FD stable.
- **Paced 35-min wall run (Phase 5.14):** 35.005 min wall, 421/421 ok, 0 errors; 9.72 min
  active (27.8% duty) + 25.06 min cooldown (5 cycles hit 300 s cap); true 1 s max 84.22 C
  (UFS residual), CPU max 79.4 C; 341/341 revisits identical; RSS stabilizes ~1.95-2.0 GB;
  classification **D-B** (D-A not assigned; E5 not claimed).
- **Phase 5.17 WP8 primary prerecorded 1x stream:** 65.109 min wall, 457/457 jobs ok, 0
  failures/drops/overflows/safety stops; effective offered rate **0.970324x** including
  predeclared 0.25 s inter-clip gaps (within-clip 1x); active 712.344 s (18.23% duty); max
  all-zone **70.558 C** (UFS) / SoC 66.2 C; peak RSS 2,011,136 kB; FD max 40; tokens 457/457
  identical frozen physical Extended baseline; canonical WER 11.5493% / CER 3.6252%; **H1**.
- **Phase 5.17 WP8 exact-1.0x no-gap confirmatory replay:** 65.064 min (3903.839 s), 470/470
  jobs ok, 0 failed/dropped/overflows/safety stops; schedule 1.0x, effective processed/wall
  0.999498x; active 715.349 s (18.324% duty); tokens 470/470 identical frozen physical
  Extended baseline; canonical WER 11.5234% / CER 3.6167%; **hottest sensor 77.570 C
  (UFS-thermal)**, **SoC max 70.9 C**; peak RSS 2,020,124 kB; FD max 38.
- **Scope caveats:** prototype is loopback-only, single-client/single persistent session, no
  live microphone, no TLS/auth/rate limiting/streaming/cancellation/multi-worker; production
  readiness not claimed. Unrestricted full-throughput ceiling remains 6.96 min / D-B.

## 5. Sanitized historical aggregate examples (explicitly historical)

| measurement | historical Phase 5.12 value |
|---|---|
| Stack latency / context | ~234.4 ms median stage sweep; 380,497,920 B context, 1 EPContext partition/0 CPU nodes |
| Stage-sweep stack vs CPU split | 234.4 ms vs 3.67-6.19 s (15.7-26.3x) on sweep items — historical only, superseded for current reporting by the 8.91x board_set encoder comparison |
| Canonical decoder share of wall | ~84.8-87.2% of full pipeline; ~89-94 ms/step on historical board CPU |
| Preliminary continuous stop | 217.6 s (218 s) at 88 C on the Phase 5.12 medium-clip sustained test — historical only; superseded by Phase 5.14 6.96 min stop and Phase 5.17 65-min H1 runs |
| Strict numerical parity | Failed (historical mean exact codes ~5.6%; hidden rel-L2 0.38-0.96 on nine vectors); Phase 5.14 42-fixture exact 6.12%, MAE 8.52 |
