# Shipping a quantized Conformer to an embedded NPU: an engineering field report

**Author:** Petros Fanioudakis · **Research release:** v1.1.1 (2026-12-17) · **Model release:** v1.1.0
**Companion technical report:** [`paper/technical_report.pdf`](../paper/technical_report.pdf) · **Model:** [Petrouil/cohere-transcribe-2.0-nano-greek](https://huggingface.co/Petrouil/cohere-transcribe-2.0-nano-greek)

> **Padding-aware qualification (v1.1.0/v1.1.1).** The fixed `438 × 768` encoder tensor is 78.33% padded
> tail positions excluded before decoding. The deterministic G4 correction's 13.35% full-tensor
> MAE gain is 94.19% attributable to padded positions; recording-equal valid-frame MAE improves
> 7.76% (6.067 → 5.596; 67/96 recordings improved, 29/96 worsened). The G2 candidate's slight
> full-tensor gain hides a valid-frame regression (6.067 → 6.223). Recognition findings below
> remain unchanged and show no demonstrated benefit. See the
> [focused preprint](../paper/preprint.pdf) and [`analysis/padding/`](../analysis/padding/README.md).

Most quantization papers stop when a graph compiles and accuracy looks close enough in
aggregate. This report is about the less tidy part: getting a W8A8 speech recognizer onto
an embedded neural accelerator, discovering that the compiled graph is not numerically
equivalent to the desktop model, and then testing whether making it numerically closer
actually makes the transcripts better. For an experienced ML or systems engineer who does
not specialize in speech recognition, the short answer is: **the graph ran reproducibly on
the device without CPU fallback, but better numerical fidelity did not translate into a
demonstrated recognition gain.** That negative result is the most useful engineering lesson
here.

## 1. Why we attempted embedded W8A8 deployment

We had a Greek-enhanced Cohere Transcribe 2.0 Nano checkpoint and a conventional 8-bit
weight/8-bit activation (W8A8) quantization target for an embedded accelerator. The model is
a Conformer encoder–decoder; the encoder dominates compute and memory. Standard floating-point
execution is straightforward on a desktop GPU or CPU but does not fit the latency, memory and
power envelope of a small edge board. Integer W8A8 promises smaller weights, lower memory
traffic and faster matrix multiply units. The engineering problem is that a neural accelerator
is not a generic CPU: its compiler fuses operations, selects kernels, and interprets
quantization scales in ways that can differ from a reference ONNX Runtime desktop run.

The project objective was therefore not merely "make it run", but characterise *where* the
device's arithmetic diverges, whether the divergence matters for recognition, and whether a
deterministic correction can recover fidelity and task quality.

## 2. What the original model and adaptation achieved

The Greek-adapted model improves over the original multilingual Nano on Greek evaluation
data while remaining a general-purpose multilingual recognizer. On the historical four-family
Greek macro benchmark, measured word error rate (WER) moves from **9.2901%** for the
original Nano to **8.4378%** for the standard adapted checkpoint, **8.4747%** for the
optimized FastDecoder path, and **8.6268%** for the CPU ONNX INT4 representation. On the
more recent matched450 three-family Greek comparison the corresponding values are
**10.4385%**, **9.3152%**, **9.3152%** and **9.7599%**, against **6.0624%** for the larger
Cohere 2B model. The two benchmark families are distinct and are never pooled into one
number. All of these evaluations reuse historical curated datasets; they are regression
evidence, not a fresh blind test.

The adaptation itself is frozen for this report. No new training, QAT, calibration or model
weights were produced during this engineering investigation. The model repository's standard
checkpoint is FP16 storage executed in FP32, approximately 456M parameters and ~873 MiB on
disk. FastDecoder is an optimized decoding implementation using the same weights, validated
on CUDA. The self-contained ONNX INT4 set is ~465 MiB, about 46.7% smaller than the standard
representation, and is CPU-oriented. It is **partially** quantized (matrix-multiply weights
and activations, with other operations kept in floating point or int8 kernels); it is not a
uniformly 4-bit model and does not carry a timestamps guarantee.

## 3. Why conventional quantization was difficult

Two things make Conformer quantization awkward. First, activation distributions contain
extreme outlier channels and occasional "massive" token activations. Naively clipping those
outliers to fit an 8-bit range destroys the signal in the bulk of channels; keeping them
shrinks the effective resolution everywhere else. Second, the encoder is deep: small
rounding or threshold differences at one block propagate and compound. In our measurements,
the earliest physical/desktop divergence appeared at the first block's RMSNorm output, and
error accumulated with depth. A third complication is architectural: attention masks,
positional encodings and dynamic decoding state create graph transformations where a
compiler's fused implementation can legitimately differ from the reference even when both
implement the same high-level operator.

The standard mitigation for activation outliers is a per-channel scale (SmoothQuant-style
smoothing) and a rotation that spreads outlier energy across channels. Because an orthogonal
transformation preserves inner products and norms, inserting it around a residual branch
is mathematically equivalent in exact arithmetic. In quantized arithmetic it changes the
distribution of values that hit the 8-bit grid. We used a Hadamard-based residual rotation
(the technique itself is established prior work, not an invention of this project). The
practical contribution was not the algebra but making the rotated graph compile to a single
accelerator partition with no CPU fallback and documenting the deployment boundary.

Graph-option experiments showed how fragile this can be: one alternative compilation option
produced slightly different numerical behavior on a small number of early operators and
changed queued replayed contexts; we did not promote it. The shipped configuration was the
one with deterministic repeatable physical runs on the held-out fixtures.

## 4. How residual rotation enabled compilation

The rotation moves the outlier-heavy residual stream into a basis where a shared 8-bit
quantizer can represent it with less clipping. On the desktop reference this produced a
quantized model whose numerical error against the float baseline was acceptable for
aggregate recognition. On the accelerator, it made the encoder compile as an EPContext
partition with zero encoder CPU fallback in our 96-fixture held-out replay; repeated physical
runs were deterministic. "It compiles and is deterministic", however, did not mean "it is
numerically identical". We kept the original frozen accelerated artifact (referred to in
the technical report as the frozen rotated W8A8 encoder) and used the desktop x86 ONNX
Runtime run as the comparison reference. That reference is a convention, not mathematical
ground truth: two CPUs can disagree with each other as well.

## 5. Where desktop and physical execution diverged

On paired fixture replay using byte-identical serialized encoder inputs and masks, the
physical accelerator and desktop x86 CPU agreed on only about 5.8% of quantized codes.
Raw integer mean absolute error (MAE) was about **7.76** codes and signed bias about
**-1.59** codes; restored hidden-state relative L2 error was **0.4295**. The difference is
not a small drift around zero: it is a systematic shift plus broad per-element scatter.
A control comparing ARM CPU and x86 CPU on a small subset also showed nonzero code
differences, so architecture and runtime contribute; a physical-accelerator-versus-ARM split
comparison showed larger difference still. The honest attribution is therefore layered:
some divergence is ordinary cross-platform floating-point/rounding behaviour, and some
belongs to the accelerator stack; our operator-level evidence localizes the first
observable divergence, but it does not prove the internal arithmetic formula of a proprietary
kernel. We treat the accelerator's numerical path as empirically characterized, not
documented.

At the task level, the picture is more forgiving than the code-level picture in aggregate:
the frozen physical model's WER on the 96-fixture paired cohort was 7.3024% versus 7.6041%
for desktop x86, a difference whose confidence interval spans both directions. But token
sequences matched on only 62/96 recordings, and a larger historical matched450 comparison
did **not** establish non-inferiority: physical-minus-desktop WER was +0.3782 pp with a
95% CI of [-0.1609, +0.8921] pp, failing the pre-specified +0.30 pp pooled margin (and the
+0.50 pp Greek-macro margin). Aggregate similarity is not functional parity, and that
matched450 comparison also confounded runtime arithmetic with a different frontend library
version on the board. Later fixture-replay experiments removed that frontend confound by
fixing the serialized encoder input. Two non-equivalent comparisons should not be merged.

## 6. Why improving numerical fidelity did not necessarily improve recognition

The most instructive intervention was a deterministic arithmetic correction we call **G4**
(a combined correction for rounding/scale handling in the accelerator path). It was applied
to the same 96 paired recordings. G4 moved the physical model closer to the desktop x86
reference on almost every numerical metric:

- full-tensor raw-code MAE: **7.757 -> 6.721** codes (-13.4%; 94.19% of this reduction is padded);
- absolute signed bias: **1.594 -> 0.487** codes (-69.4%);
- restored hidden-state relative L2: **0.4295 -> 0.3920**;
- valid-frame MAE: **6.067 -> 5.596** codes (7.76% recording-equal);
- raw MAE improved on **91/96** recordings.

Recognition barely moved:

- WER: **7.3024% -> 7.2420%**, change **-0.0604 pp**;
- paired bootstrap 95% CI **[-0.7857, +0.6386] pp**; speaker-cluster bootstrap CI
  **[-0.8707, +0.8422] pp**; valid sign-flip randomization p = 1.0;
- **9** recordings improved, **77** tied, **10** regressed;
- **15** of the 34 recordings whose transcript changed had identical WER (tokens or
  normalization changed without changing edit distance);
- **10** recordings improved numerically but regressed in WER; **2** worsened numerically
  yet improved in WER;
- CER changed by -0.1054 pp (CI [-0.4598, +0.2182]); Greek macro WER changed by -0.0668 pp.

This is not evidence that numerical fidelity is useless. It is evidence that a scalar
distance to one runtime's reference is an incomplete predictor of transcript quality. When
recognition errors are few and mostly tied (77/96 recordings had zero WER difference), a
one-code-scale improvement in average error can be swamped by a handful of discrete token
changes. Within the frozen model, per-recording numerical distance to desktop x86 had
essentially zero rank correlation with per-recording WER (Spearman rho = -0.016, cluster
bootstrap CI [-0.228, +0.249]). Leave-one-out analysis showed the pooled WER difference is
fragile: removing one recording flips it positive. Split-specific effects also disagree
(B32 +0.169 pp worse, C64 -0.188 pp better). The design had a minimum detectable effect
around 1 pp at 80% power (recording-level; ~1.27 pp cluster approximation), so it can
neither demonstrate a benefit nor claim equivalence.

The engineering conclusion is deliberately narrow: **optimize numerical fidelity because
it makes behavior predictable and debuggable, but validate every candidate against task
error on paired recordings; do not assume lower MAE means better transcripts.**

## 7. What worked in actual deployment

What did work was the deployment discipline around the model:

1. **Single-partition execution.** The accepted graph ran entirely on the accelerator for
   the encoder, with deterministic repeatable outputs across runs.
2. **Strict runtime boundaries.** No silent CPU fallback was allowed; a candidate that
   failed to compile or needed fallback was rejected rather than hidden.
3. **Bounded desktop long-form processing.** The public toolkit uses bounded windows,
   streaming and capacity guards; a reproduced single-call out-of-memory case was fixed.
   Observed desktop GPU peaks remain ~2.0–2.1 GB allocated (up to ~2.85 GB reserved), so no
   fixed 1.9 GB promise is made. Long-form validation used constructed desktop audio, not
   live field recordings.
4. **Thermal and duty-cycle qualification kept separate.** An unrestricted full-throughput
   board run hit its safe thermal ceiling at about 6.96 minutes. A prerecorded low-duty-cycle
   real-time stream qualified for 65 minutes (two separate runs: 65.109 min at 457/457 and a
   confirmatory 65.064 min, 470/470 baseline tokens; hottest sensor 77.57 °C on the board's
   storage thermal sensor versus 70.9 °C SoC). A later packaged loopback service validation
   ran 180 minutes (1288/1288 scheduled jobs; 528 unique clips looped; revisit outputs
   760/760 exact; max 68.08 °C storage/63.90 °C SoC). In that 180-minute validation a client
   language-selection issue caused 4 English clips to be decoded with the default Greek
   language hint (466/470 exact vs primary); a follow-up explicit-language regression
   passed 21/21 and confirmed the mechanism. These are prerecorded, loopback-only prototype
   results, not live microphone or production-service qualification. The 180-minute workload
   reused 528 unique clips, so 1288 jobs are not 1288 unique recordings.
5. **Honest packaging.** The toolkit was rebuilt as v1.2.0 with corrected NOTICE/LICENSE
   across wheel, sdist and installed environments. The model repository distinguishes the
   standard checkpoint, FastDecoder (same weights, CUDA-validated, no timestamps), and the
   partially quantized CPU INT4 set. Historical benchmark artifact hashes are now separated
   from final published artifact hashes in `results/published_artifacts.json` and
   `docs/ARTIFACT_PROVENANCE.md`.

## 8. Lessons for other engineering teams

- **Separate the compiler question from the accuracy question.** First prove the graph is
  fully on-device and deterministic; then measure numerical divergence against a fixed
  reference boundary; then measure task quality on paired items. Do not collapse these into
  one "works on device" checkbox.
- **Never call the desktop runtime ground truth.** Compare runtime-to-runtime and, if
  possible, include an ARM CPU or simulator control. Report the boundary precisely:
  full-pipeline board runs can confound frontend library versions; fixed serialized-input
  replay isolates the encoder graph.
- **Do not use numerical MAE as a proxy for WER without a calibration study.** It can move
  in the right direction while transcripts do not, and it can even fail to rank systems
  whose aggregate WER differs.
- **Report negative results plainly.** Rejecting a correction that improves fidelity but
  not recognition is a successful engineering outcome; shipping it as an "accuracy fix"
  would have been misleading.
- **Watch the statistical unit.** 96 recordings came from only 38 speaker clusters; some
  splits share speakers, and a few isolated fixtures drive leave-one-out conclusions.
  Publish paired outcome tables, not only a single p-value.
- **Keep question-specific hardware results local.** A result on one model, one graph family
  and one physical accelerator is a case study. It does not imply a universal quantization
  law or hardware-independent behavior.

## 9. Limitations and reproducibility

The physical accelerator SDK/runtime and contexts are proprietary and not redistributed;
the board was a loopback-only prerecorded prototype; clean blank-host installation and
off-site disaster recovery were not tested. Raw tensors, raw audio/transcripts and private
deployment bundle material remain private. Public readers can reproduce the numerical
algebra, synthetic quantization demonstrations, all published tables and figures, and the
retrospective statistics from sanitized aggregate/derived records. Levels 1 and 2 are
self-contained or aggregate-reproducible; full original physical experiment reconstruction
is not publicly obtainable. The public repository's tests, `scripts/check_all.sh` and
`analysis/scripts/reproduce_secondary_analysis.py` are the reproducibility entry points.
The retrospective analyses reuse historical measurements; they were not preregistered and
do not constitute a new blind evaluation or independent confirmation.

**Cite this work and the technical report for full methods, tables, uncertainty and
historical provenance.**
