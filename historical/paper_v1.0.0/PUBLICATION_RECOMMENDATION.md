# Publication recommendation

> **Status note (updated 2026-12-17):** This document is a historical pre-publication research
> recommendation from the overnight research campaign. Owner review was subsequently completed
> and the author-authorized public release took place on 2026-12-17: companion Hugging Face model
> repository v1.1.0 (unchanged weights/ONNX; toolkit 1.2.0 with corrected notices and long-form
> fix) and GitHub research repository release v1.0.0 with this manuscript as a public technical
> report/preprint. The manuscript has **not** been peer-reviewed, accepted at a venue, or
> submitted to arXiv/PyPI/Zenodo. No institutional affiliation, funding, external endorsement or
> DOI is claimed. Statements below about pre-publication gates are preserved as historical
> context.

**Prepared by:** Agent C (scientific research and publication), overnight 2026-12-15/16
**Status at preparation:** recommendation only; no uploads or submissions performed at that time.

## Verdict

**Publishable as an applied systems / measurement / negative-results paper (workshop or
engineering track), not as a new-method main-track paper.** The work has moderate-to-good
empirical and audit value and clear reproducibility evidence, but weak algorithmic novelty
because rotation, outlier suppression, low-bit Conformer quantization, mobile-NPU ASR and
INT8 cross-backend non-portability are established prior art (QuaRot, SpinQuant, SmoothQuant,
Wagner 2024, I-Parakeet 2026, Shin 2026, Q-ASR, 4-bit/2-bit/1-bit Conformer, GenPTQ,
Edge-ASR, etc.).

## Recommended framing and target

- **Working title (2026-12-17 curation):** *From Quantization Fidelity to Recognition Quality:
  An Empirical Study of W8A8 Conformer Deployment on Embedded Accelerators* (with subtitle
  *With a Greek-adapted Cohere Transcribe 2.0 Nano case study and negative adaptation results*).
  Earlier draft title: *Quantization, Numerical Stability and Hardware Deployment of a
  Multilingual Conformer Speech Recognition Model: A Rotated W8A8 Case Study on a Qualcomm
  physical board SoC NPU with Negative Adaptation Results*.
- **Primary contribution:** audited end-to-end measurement of a frozen multilingual
  FastConformer adapted to Greek and deployed as a strict rotated W8A8 single-partition
  fallback-free physical board SoC HTP context, with physical execution proof, strict numerical
  divergence characterization (code/hidden/block-depth/perturbation), recognition-level
  qualification on a pre-registered cohort, decoder/thermal bottleneck analysis, and a
  25-candidate pre-registered negative-results campaign plus corrections record.
- **Target venues (author to verify deadlines/scope):** efficient-ML/on-device ASR
  workshops; systems/engineering tracks of speech or ML conferences; deployment/measurement
  workshops. A journal/short-paper route is possible if the physical validation is expanded.
- **Do not target** as a new-method main-track submission unless a genuinely new technical
  contribution is added (e.g., native HTP-parity mechanism/fix, semantics-preserving decoder
  rewrite, or ONNX-aligned training method with positive independent gains).

## Required revisions before submission

1. **Author/affiliation and disclosure:** confirm author name spelling, affiliation (currently
   marked "to be confirmed"), conflict/funding statement (none claimed), and AI-assisted
   disclosure (Section 14). Human verification of all text/numbers required.
2. **Overnight evidence integration (updated 23:45 EET):** integrated matched450 amended
   qualification (Basic 11.4683 pooled / 12.0642 Greek3 macro / CER 3.6139; absolute 10k CI
   [10.4120,12.5421]/[10.8811,13.2723]; Extended/All 11.4548/11.9708/3.6029, 341/450 tokens
   equal Basic; behind C3 11.050/11.543 and public Enhanced 8.740/9.315/INT4 9.077/9.760),
   992 cached profile evidence + predeclared acceptance PASSED (Extended/All 8.2475/10.8166,
   speedup 6.32–7.30×, tokens 802/992 equal Basic), WP17 final stage-1 24 rows, WP18, WP19
   archived recomputation/honesty, robustness probes, S64/S128/S256 short-context subsets with
   boundary dispatch, final WP17 64-row stage 1+2, WP20 64-row statistics + 24-row oracle
   interventions, WP19 archived tensors, final Agent A runtime/CPU/GPU/long-form/runner/GPU/
   INT4 results, Agent D staging/research-repo release verification, and Agent F board package
   and loopback service prototype. Only Agent E final audit refresh and Principal archive build
   remain; keep historical locked matched450 separate.
3. **Audit responses:** address any Major/Critical findings from Agent E (e.g., already
   integrated E-001 label swap, E-002 Greek-macro bug; watch for further alerts). Re-run
   55/55 raw verification and 26/26 hashes after final edits.
4. **Physical validation (strongly recommended if hardware returns):** board CPU-split n=80
   comparison; larger pre-registered physical cohort ≥200–500 rows incl. EOS stress and
   long-form; repeated session stability; continuous thermal/power logging. Current physical
   evidence is Phase-5.12-only, n=80 single session, board offline overnight.
5. **Novelty framing:** keep explicit prior-art paragraph and verified BibTeX entries;
   avoid "first" claims; emphasize measurement/audit/negative-results contributions.
6. **Figures/tables:** final proof of 38-page PDF (10 figures, 13 tables); keep corrected Greek-only macro
   definition footnote/statement; consider moving some tables to appendices if a venue has
   a 15–20 page limit (main body is ~29 pages with floats; a condensed 12–16 page version
   could move tab02/03/05/06 and some figures to supplement).
7. **Data/code availability:** point to frozen internal artifacts/hashes and the sanitized
   research repository staged by Agent D; do not redistribute model weights/audio/proprietary
   QNN libraries without licence review. Public v1.0.0 release remains unchanged; no NPU/QNN
   claims in public release docs unless release owner explicitly decides.
8. **Statements of scope:** do not claim matched450 improvement from Phase 5.12; overnight
   matched450 frozen H5 desktop (11.468/12.064 Basic) is behind C3 (11.050/11.543) and
   public Enhanced (8.740/9.315)/INT4 (9.077/9.760). Extended/All pass engineering profile
   acceptance on 992 rows (6.3–7.3× clean decoder speedup) but are not token-equivalent
   (802/992); Basic stays canonical. Shorter S64/S128/S256 contexts are host-QNN compilable
   but token-inequivalent and physically unverified (S256 recognition not run). Robustness
   probes are small/synthetic/TTS-based. The evidence supports the release-owner lean to keep
   public v1.1.0 on Standard/FastDecoder/INT4 and exclude the rotated W8A8/INT8 encoder and
   Extended/All toggle; public v1.0.0 untouched. Clearly distinguish historical physical
   board evidence (Phase 5.12) from new overnight desktop results.

## Late evidence bullets (verified and integrated)

- **Matched450 (desktop, amended pre-registration, E-signed 22:10 EET):** H5 Basic 11.4683%
  pooled / 12.0642% Greek3 macro / CER 3.6139%, 450/450 EOS, S/D/I 739/51/59; absolute 10k
  within-family bootstrap CI pooled [10.4120,12.5421]%, macro [10.8811,13.2723]%; paired
  H5−C3 +0.4187 pp pooled CI [−0.183,+1.024], macro +0.5212 pp CI [−0.285,+1.264], I/T/D
  86/260/104, token equal 130/450. Extended/All identical tokens/hyp/steps 450/450:
  11.4548% / 11.9708% / 3.6029%, paired vs Basic pooled −0.0135 pp CI [−0.292,+0.226],
  macro −0.0934 pp CI [−0.385,+0.180], tokens equal 341/450.
- **Profiles on 992 non-locked cohorts:** Extended==All (992/992); pooled 8.2475 vs 8.3227
  Basic (Δ −0.0752 pp CI [−0.2093,+0.0527]), Greek4 macro 10.8166 vs 10.8304 (Δ −0.0138 pp
  CI [−0.1856,+0.1562]; Phase 5.17 corrected scoring), CER +0.0128 pp CI [−0.0451,+0.0726], English +0.0176 pp, EOS 992/0/0, tokens equal 802/992;
  predeclared acceptance PASSED (max raw-set Δ +0.491 pp, family max +0.396 pp; clean decoder
  2-thread 6.32×/7.30×, 4-thread 7.04×/7.29×); note Phase 5.17 TierB 208 regressed and combined 1,200 is mixed (see P517 claims).
- **WP17 final stage 1 (24 rows/750 conditions):** k0±1 median changed 88.2% (95.8% in band);
  all-interface median 85.1%, p05 5.1%; k23 10.2% (0% in band); 207 decoded conditions tokens
  equal 75.4% despite 73.4% hidden relL2>0.2; hidden vs token-edit rho 0.178.
- **WP18:** weak/inconsistent representation-metric correlations across 25 candidates; LOGO
  held-out collapses to chance; no metric safe for selection.
- **WP19:** archived board recomputation/hashes verified; board extended tokens 61/80, WER
  +0.0646 pp CI [−0.267,+0.408]; raw HTP residuals only for 9 WP9 vectors + block-depth/front
  probes, not recognition cohorts.
- **WP8 robustness:** non-speech empty/no hallucination; TTS probes WER 16.13%; stress 0 fail;
  formats OK; corrupt/missing LibsndfileError; repeat identical; 40 s EOS 100 steps.
- **Short contexts:** S64/S128 desktop subset non-equivalent (WER 9.69%/9.76% vs 10.57%/8.96%
  full on same rows; tokens equal 20/31 and 27/48); S256 unrun; host compile only.

## Venue-fit matrix (qualitative)

| Venue type | Fit | Reason |
|---|---|---|
| Efficient ML / on-device ASR workshop | **High** | Systems measurements, hardware constraints, negative results, reproducibility |
| Speech systems/engineering track | **Medium–High** | End-to-end deployment, thermal/performance audit; needs stronger physical scale for main track |
| Main ML conference | **Low** | No new algorithm; prior-art overlap on rotation/outliers/low-bit/NPU portability |
| Journal (applied/systems) | **Medium** | Requires expanded validation, longer physical reliability study, full related work |

## Claim discipline checklist

- Use corrected Greek-only macro everywhere; do not quote six-domain new-cohort macro.
- Use corrected all-992 labels (H5 8.3227 / KD5 8.2648; KD5−H5 −0.0579 pp CI[−0.367,+0.268]).
- Do not cite invalid old numbers (3.59e-8 gate, 0.20%/15.77% leakage, 0.0914/0.1585
  block-rel, Phase 5.2 calibration, truncated Phase 5.5 training, Phase 5 microbench, old
  default-ORT 5.6 metrics).
- Keep explicit evidence categories distinct: E1 host compilation (pass), E2 physical execution
  (pass), E3 recognition-level functionality (qualified), E4 strict numerical equivalence
  (failed; strict validator reports DEP3), E5 production readiness (not claimed). Legacy
  "DEP4 recognition-level only" wording is superseded by E3 qualified.
- State STOMA same-speaker overlap, FLEURS speaker uncertainty, historical test pool reuse,
  board unavailable overnight (new Phase 5.14 physical follow-up completed), historical matched450 exposure, no power meter, AI assistance.

**Recommendation:** proceed to author review and (if desired) a workshop/engineering-track
submission after integrating overnight numerical/runtime/audit results and completing a
final human proofread; do not submit to a main-track new-method venue without additional
technical novelty.

## Final Phase 5.14 integration (supersedes pending items above)

**Final ratings:** P-B (public release staging: 129/129 SHA256SUMS, clean-env 67/67; minor
REL-F1 bundled wheel/sdist NOTICE revision open for owner disposition, no blocker);
R-B (revised research package: strong applied report/repository, all Phase 5.14 evidence
integrated; owner/legal/proofread gates and minor editorial revisions remain); scientific
contribution SCI-B (applied systems/measurement/negative-results, not new-method).

**Final Phase 5.14 classifications:** N-C (42 deterministic fixtures; S438 QNN vs desktop x86 exact
6.12%, MAE 8.52, signed -1.56, hidden relL2 0.459; earliest divergence b0_qn1_q RMSNorm1
floor/truncation-like; softmax natural-uint8; Conv/MatMul negative bias; exact fixed-point kernel
unresolved; no deployable correction); Q-B (complete matched450×3: physical Basic
11.8465/12.3851/CER 3.6955%, Extended=All 11.9546/12.5315/3.6955%, EOS 450/0/0; physical
Basic−desktop pooled +0.3782 pp CI [-0.1609,+0.8921], macro +0.3209 CI [-0.3348,+1.0058]; no
Q-C/material regression, family max +0.5631 <+1.0, Ext/All vs Basic +0.1081 <=+0.30, but prompt
+0.30/+0.50 pp margins not established; safer default retained; historical exposure); C-C
(physical S64/S128/S256 eligible subsets fail margins/token >=90%: S64 macro +2.958 pp CI
[+1.714,+3.932], S128/S256 tokens 60.4%/62.7%, dynamic policy 60.0% tokens; S438 only default;
short contexts opt-in only); D-B (Extended 21-item e2e median 1457.7 ms/RTF 0.174/TTFT 721.6 ms
vs Basic 12-item 5054.6 ms/0.711/1255.4 ms; continuous full throughput stops at 88 C after
6.96 min; paced 35.005 min wall = 9.72 min active/27.8% duty + 25.06 min cooldown, 421/421 ok,
0 errors, 341/341 revisits identical, stable RSS/FD; D-A not assigned; production readiness not
claimed); L-C (constructed-only long-form: bounded L1 held-out continuous STOMA 6.29/5.88/6.18%
vs public L0 8.01/6.59/6.81% at 5/15/30 min; dev-selected L7 fails to replicate; pause gain
absent; English within noise; ILSP dialect ~49.6-57.6%; pre-release toolkit 1.2.0 L0
long-region memory defect VRAM 2.37-5.95 GB + one OOM row disclosed (fixed before first public
toolkit release); no real meetings; L-A not claimed).

**Acceptance-margin correction disclosure:** the 11:15 draft used +1.0/+1.5 pp pooled/macro
margins; corrected at 11:45 to prompt section 9.2 +0.30 pp pooled / +0.50 pp Greek macro (point
and upper CI) before full matched450 results (only 90 partial VoxForge rows seen: +0.6719 pp,
canonical preliminary CI [-0.2273,+1.5652]); no tuning/selection used matched450. CIs use the
canonical record-paired family-stratified bootstrap (2,000 replicates; fixed seeds
5124/5125/5126); plain row bootstrap differences are Monte-Carlo only.

**Final package:** revised PDF 54 pages, 17 figures,
20 tables, sha256 `6ec9b576795c21fdb7eccfd35341ad34f8e3c3daeb1a51576c5dbe1c7b4fce70`; claims C01-C50 (50 rows; original 39
preserved), experiment database 135 lines (123 original + 12 P514 preserved prefix); revised
research repo copy sanitized (0 private paths/IPs/hostnames/pycache) with manifest.

**Owner gates:** REL-F1 disposition (accept staged root/inference NOTICE as authoritative with
errata, or rebuild wheel/sdist and revalidate hashes/tests); legal/licensing review of upstream
card, dataset terms (VoxForge GPL-3.0 evaluation-only, SAA CC BY-NC-SA) and research-repo
Apache-2.0 proposal; author affiliation/funding/conflict/proofread and AI-disclosure human
verification; explicit owner authorization for any upload/publication. No uploads/submissions
were performed. Do not submit as new-method main track without genuinely new technical
contribution; workshop/applied-systems/measurement framing is appropriate.

## Phase 5.17 final addendum (2026-12-16)

- **Final research decision:** **B — retain frozen H5-Final and close quantization training.** Training classification **T4** (0.0 GPU-h, 0 optimizer steps, 0 candidate checkpoints); at that stage no public upload, push, submission, or staging change had occurred.
- **Final classifications:** N2 (partial emulator; full 24-block unresolved), G2 (G4 numerical-fidelity gain without recognition benefit; not promoted), T4 (no training justified), C3 (S438 only; S256 fails 90 % exact-token criterion at 56.92 % despite passing margins), D2 (Extended recommended optional performance profile; Basic canonical default; Tier B208 desktop regression and token inequivalence prevent D1), H1 (65-min sustained prerecorded 1× whole-clip stream; effective 0.970324× incl 0.25 s gaps; tokens457/457 baseline-identical; max all-zone70.558 °C; exact-1× no-gap confirmatory run reported separately), Final B.
- **Key new numbers:** WP6 desktop1200 ΔWER −0.0097 pp CI [−0.1374,+0.1040], ΔGreek +0.0655 pp CI [−0.0979,+0.2251], but Tier B208 regresses ΔWER +0.3281 pp CI [+0.0319,+0.6518], Greek +0.4037 pp CI [+0.0686,+0.7846]. Physical272 Extended−Basic ΔWER −0.1907 pp CI [−0.4801,+0.0872], Greek +0.0269 pp CI [−0.3195,+0.3973], token exact78.68 %, EOS272/0/0. WP7 S256−S438 eligible n383 ΔWER −0.1576 pp CI [−0.5437,+0.2155], Greek −0.0855 pp CI [−0.6111,+0.3774], tokens56.92 %. G4 raw vs desktop MAE7.757→6.721 (−13.4 %), bias−1.594→−0.487, hidden relL2 .4295→.3921; recognition frozen7.3024 % vs G4 7.2420 % Δ−0.0604 pp CI [−0.7857,+0.6386] p=1.0. Emulator E6 C64 final MAE7.144 (−7.4 % vs E0; below ≥20 %) and D42 7.664 (−10.1 %), no recognition gain.
- **Pre-publication release gate (superseded 2026-12-17):** at Phase 5.17 close, public v1.0.0 was pristine 95 files/94 sums `09700bbb…bdb8`; staging v1.1.0 was 130/129 sums `6e750cdd…fcba`; REL-F1 bundled NOTICE mismatch was open. These gates were subsequently resolved: clean rebuild fixed NOTICE/LICENSE consistency, the toolkit 1.2.0 long-form defect was fixed, and the owner-authorized public release was published on 2026-12-17 (model repository v1.1.0; research repository v1.0.0; technical report/preprint, not peer-reviewed).
- **Scope of claims:** applied systems measurement, reproducible numerical/thermal evidence and negative results; no new quantization/rotation method novelty claim. Raw tensors, private audio, candidate graphs and proprietary QNN runtime remain local/private and excluded from review/public archives.
