# Quantization Fidelity and Recognition Quality in W8A8 Conformer Deployment

Research companion for a Greek-adapted 456M-parameter FastConformer speech recognizer
(Cohere Transcribe 2.0 Nano), studying what survives quantization, compilation onto an
embedded accelerator and deployment. This repository contains the reproducible code,
configurations, aggregate measurements, figures and technical report. It does not
redistribute model weights, raw audio, transcripts, replay tensors or private accelerator
deployment artifacts.

**Links:** [Hugging Face model](https://huggingface.co/Petrouil/cohere-transcribe-2.0-nano-greek) ·
[Technical report (PDF)](paper/technical_report.pdf) ·
[Engineering article](docs/ENGINEERING_ARTICLE.md) ·
[Reproducibility guide](REPRODUCIBILITY.md) ·
[Versioned release v1.0.1](https://github.com/PetrouilFan/cohere-nano-quantization-research/releases/tag/v1.0.1)

**Author:** Petros Fanioudakis · **Release:** v1.0.1 (2026-12-17) · **License:** Apache-2.0
**Report status:** public technical report/preprint; not peer-reviewed, accepted or submitted to
a venue. No institutional affiliation, funding, DOI or external endorsement is claimed.

## Key findings

- **Greek adaptation helps, within narrow evaluation conditions.** On the full historical
  10,062-clip cohort (19.04 h; Greek and English recordings), four-family Greek macro WER
  falls from **9.2901% to 8.4378%** (no-STOMA Greek macro 10.1088% → 9.4402%). On the matched
  450-clip Greek cohort, three-family Greek macro WER is **9.3152%** versus 10.4385% for the
  original Nano and 6.0624% for a larger 2B model. English test-other regresses slightly
  (4.2489% → 4.4056%). These are reused historical evaluation cohorts, not a blind test.
- **Exact rotation compiles; strict numerical equivalence still fails.** A block-Hadamard
  residual rotation is exact on the active FP32 network (~1.2–1.5×10⁻⁶ relative L2) and
  compiles into one fallback-free accelerator partition. Physical recognition is functional
  (matched450 Basic: 11.8465% pooled WER, 12.3851% Greek macro, 3.6955% CER), but quantized
  outputs diverge from the CPU QDQ reference from inside the first block; this is an
  engineering case study, not an accuracy upgrade.
- **Better numerical fidelity did not demonstrate better recognition.** On 96 paired
  recordings, a deterministic arithmetic correction reduced raw-code MAE by **13.4%**
  (7.757 → 6.721), signed bias by **69%** (−1.594 → −0.487) and hidden relative L2 by 8.7%
  (0.4295 → 0.3920), yet WER changed from 7.3024% to 7.2420% (Δ **−0.0604 pp**, 95% CI
  **[−0.7857, +0.6386]**; 62/96 exact-token pairs). The experiment did not demonstrate a
  task-level benefit; the interval also does not establish equivalence or exclude a
  meaningful gain or regression.
- **Hardware-specific limits remain decisive.** Continuous full-throughput decoding stops at
  the 88 °C safety limit after **6.96 min**. A prerecorded 1× whole-clip prototype stream
  sustains **65.109 min** (457/457 jobs; confirmatory 65.064 min, 470/470), and a subsequent
  packaged-service validation ran **180.08 min** with 1,288/1,288 jobs from 528 looped
  recordings. These are loopback, prerecorded, whole-clip prototype results — not live
  microphone, native streaming or production-service qualification.

![Matched 450-clip Greek recognition: public baselines and research variants](results/figures/fig01_matched450_greek_recognition.svg)

*Figure 1. Recognition on the matched 450-clip Greek cohort (three families; STOMA excluded).
The ONNX INT4 path is a quantized CPU representation; the rotated W8A8 encoder is a research
derivative that is not distributed. Numeric values and cohort definitions are in
[`results/tables/matched450_recognition.csv`](results/tables/matched450_recognition.csv) and
[`results/measurements/PUBLIC_EVIDENCE_INDEX.csv`](results/measurements/PUBLIC_EVIDENCE_INDEX.csv).*

## Research question

When a compact multilingual ASR model is adapted to Greek, quantized to 8-bit integer
arithmetic and deployed across desktop and embedded runtimes, to what extent do intermediate
numerical-fidelity metrics predict downstream recognition quality — and which engineering
optimizations actually help? We evaluate the question at three distinct levels: per-recording
numerical versus recognition error, paired changes under a deterministic correction, and
candidate- or operator-level sensitivity versus downstream degradation. These questions are
related but not interchangeable.

## What this repository contains

| area | contents |
|---|---|
| `src/` | Reusable NumPy utilities for QDQ arithmetic, Hadamard rotation, weight quantization, calibration scales, adaptation and evaluation metrics |
| `examples/` | Minimal deterministic fixture and runnable quickstart (no weights or audio required) |
| `tests/` | Unit and release-integrity tests; offline by default |
| `benchmarks/` | Aggregate verifiers, table/figure regeneration and published-artifact provenance checker |
| `experiments/` | Experiment registry and representative QDQ/rotation reproduction workflow |
| `configs/` | Evaluation protocol, precision matrix, adaptation and generic hardware examples |
| `results/published_artifacts.json` | Machine-readable identity of every final published model/toolkit artifact |
| `results/measurements/` | Verified aggregate records, evidence index, errata and claim–evidence matrix |
| `results/tables/`, `results/figures/` | Regenerable CSV tables and publication figures |
| `paper/` | Complete LaTeX source, bibliography, 29 figure pairs and the compiled technical report PDF |
| `docs/` | Engineering article, artifact provenance, evidence index/errata, historical ID map, methodology notes and dataset/licence information |
| `historical/` | Preserved dated status snapshots and decision/terminology records for audit traceability |

No model weights, audio, transcripts, raw predictions or private deployment artifacts are
included. The companion model repository distributes the public Greek-adapted checkpoint,
FastDecoder path and ONNX INT4 bundle.

## Quickstart (no model or audio downloads)

The quickstart runs in seconds with Python ≥ 3.10 and NumPy:

```bash
python examples/quickstart.py --output /tmp/quickstart_result.json
# expected final line: Quickstart OK
```

It checks QDQ integer arithmetic, Hadamard/FWHT rotation equivalence, symmetric INT8 weight
quantization, a merged rank-4 code correction, Greek macro versus pooled metrics and one
published table value using a synthetic fixture. For the full offline verification:

```bash
python -m pip install -e ".[test]"
pytest -q
python examples/quickstart.py --output /tmp/quickstart_result.json
python experiments/reproduce_qdq_rotation_fixture.py --output /tmp/reproduction_workflow_result.json
python benchmarks/verify_records.py
python benchmarks/verify_phase517_aggregates.py
python benchmarks/verify_published_artifacts.py
python benchmarks/regenerate_figures.py --out-dir /tmp/cohere_nano_figures
bash scripts/check_all.sh
```

Everything above is CPU-only and offline. To include live validation of the published model
artifacts, run `python benchmarks/verify_published_artifacts.py --remote` (network required;
not part of pytest).

## Reproducibility levels

**Level 1 — self-contained reproduction.** Deterministic synthetic fixtures and unit tests
reproduce QDQ rounding behaviour, residual rotation identity, quantization, correction
seeding, metric aggregation and example workflows without external files. These are
redistributable numerical demonstrations, not empirical model evaluations.

**Level 2 — aggregate-result reproduction.** Scripts regenerate the published CSV tables and
figures from machine-readable aggregate records and verify arithmetic, labels, cohort
definitions and provenance. This confirms internal consistency and reproducibility of the
reported aggregates; it is **not** independent replication of the original inference or
hardware runs, and aggregate-only inputs cannot recreate per-recording confidence intervals
or randomization tests from scratch.

**Level 3 — full original experiment reconstruction.** Requires the base model, authorized
datasets, model weights, compilation toolchain, embedded hardware and historical raw
prediction/replay artifacts. Some components are publicly obtainable (the released model and
toolkit, datasets under their own terms, standard CPU runtimes); the original internal data,
private deployment bundle, vendor compiler/runtime context and raw replay tensors are not
redistributed. Exact original hard- and software conditions would be difficult to reconstruct
independently. See [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) for commands, dependencies and
known limits.

## Main recognition results

Values are percentage WER. Greek macro is the unweighted mean of Greek family WERs; pooled WER
uses total edits divided by total reference words. The two cohorts below use **different family
definitions** and are not interchangeable.

| configuration | matched450 Greek3 macro (450 clips) | matched450 pooled | full historical Greek4 macro (10,062 clips) | timestamps |
|---|---:|---:|---:|---|
| Original Cohere Nano | 10.4385 | 9.2935 | 9.2901 | yes |
| Greek Enhanced — standard | **9.3152** | **8.7397** | **8.4378** | yes |
| Greek Enhanced — FastDecoder | 9.3152 | 8.7397 | 8.4747 | via standard path |
| Greek Enhanced — ONNX INT4 | 9.7599 | 9.0774 | 8.6268 | no |
| Cohere 2B (reference) | 6.0624 | 5.5923 | — | — |

Matched450 covers 150 clips each of VoxForge, Common Voice 17 and FLEURS Greek (1.0524 h;
STOMA excluded; Greek3 macro). The full historical cohort spans 10,062 clips / 19.04 h and
includes STOMA (Greek4 macro), Greek and English sets; it is not a 10,062-clip Greek-only
evaluation. Public Greek Enhanced improves the full historical Greek4 macro from 9.2901% to
8.4378% (no-STOMA macro 10.1088% → 9.4402%), while English LibriSpeech test-other moves from
4.2489% to 4.4056% (+0.16 pp). STOMA evaluation shares speakers with adaptation, FLEURS speaker
labels are synthetic, and historical cohorts were reused for regression/qualification.

## Quantization, numerical fidelity and hardware findings

- **Public options are separate.** The standard checkpoint stores FP16 weights and executes in
  FP32; it is not a BF16-native model. FastDecoder reuses the same weights with an optimized
  CUDA decoding path. The self-contained ONNX INT4 bundle is ~465 MiB (almost entirely 4-bit
  weights, with INT4 quantization applied to the covered graphs); it is CPU-oriented, has
  partial quantization coverage, and does not produce word timestamps. It is about 46.7%
  smaller than the ~873 MiB standard representation.
- **Embedded W8A8 encoder.** The research encoder applies an exact 24-block orthogonal residual
  rotation and runtime attention/convolution masks, then compiles fallback-free for the target
  accelerator. On the physical matched450 cohort, the canonical Basic decoder gives 11.8465%
  pooled WER / 12.3851% Greek3 macro / 3.6955% CER; Extended=All gives 11.9546% / 12.5315% /
  3.6955%. Prompt non-inferiority margins were not established, and strict numerical parity
  fails; no production-readiness claim is made.
- **What improved numerically did not improve recognition.** The 96-recording deterministic
  correction (re-encoding softmax output plus folding a measured projection-bias offset)
  lowered raw MAE from 7.757 to 6.721 codes, signed bias from −1.594 to −0.487 codes and
  hidden relative L2 from 0.4295 to 0.3920. WER moved from 7.3024% to 7.2420% (Δ−0.0604 pp,
  95% CI [−0.7857, +0.6386], 62/96 exact tokens), so the correction was not promoted. A
  configurable arithmetic emulator reduced whole-encoder MAE by only 7.4% (C64, 7.718→7.144)
  and 10.1% (D42, 8.525→7.664), below a predeclared 20% usefulness threshold.
- **Training was not justified by this evidence.** No hardware-aware training was run in the
  focused investigation (0 GPU-hours, 0 optimizer steps, 0 checkpoints). Prior adaptation
  campaigns (34 training runs, 1.7455 GPU-h) did not produce a candidate that robustly beat
  the frozen encoder; small code perturbations could sharply worsen recognition. This is a
  decision not to launch unsupported training, not an experimental disproof of all
  hardware-aware training.
- **Other limits.** Current quantized invalid-attention probability mass is zero in the
  tested probes (the historical 15.77% figure belongs to an earlier configuration). Shorter
  context S256 passes aggregate WER margins but has only 218/383 = 56.92% exact-token pairs,
  below the ≥90% requirement, so the 438-frame context remains the only default. The faster
  Extended decoder profile is optional: desktop Tier B rows regressed (ΔWER +0.3281 pp, 95%
  CI [+0.0319, +0.6518]) and physical confirmation covers Tier A rows only.
- **Latency measures answer different questions.** On the board-set comparison, one encoder
  stack partition (frontend + encoder stack + restoration, excluding host decoding) took
  0.658 s on the accelerator versus 5.870 s on an ARM CPU-split, an **8.91×** speedup. On
  paired same-item isolated sweeps, Extended end-to-end took 1353.1 ms versus 5054.6 ms for
  Basic (**3.74×** total; decode 5.87×); the separate 21-item Extended median was 1457.7 ms.
  These numbers should not be divided into one another.
- **Sustained workloads are distinct.** The unrestricted full-throughput ceiling remains
  6.96 min at 88 °C. The prerecorded 1× prototype stream qualified 65.109 min (457/457 jobs,
  0 failures; exact-1.0× confirmatory 65.064 min, 470/470, hottest sensor 77.570 °C UFS thermal
  / SoC max 70.9 °C). A subsequent packaged-runtime validation completed 180.08 min with
  1288/1288 jobs, 0 failures/drops, 68.077 °C UFS / 63.90 °C SoC and 760/760 revisit pairs
  exact; it looped 528 unique recordings, so the 1,288 jobs were not unique clips. A client
  omitted the optional per-request language hint for four English clips; follow-up CLI checks
  reproduced both the primary (`el`) and reference (`en`) outputs. All are loopback,
  prerecorded, whole-clip prototype runs, not live-microphone or production-service tests.

Detailed methodology, historical corrections, per-cohort tables and uncertainty intervals are
in the [technical report](paper/technical_report.pdf), [`METHODOLOGY.md`](METHODOLOGY.md),
[`docs/EVIDENCE_INDEX.md`](docs/EVIDENCE_INDEX.md), [`docs/EVIDENCE_ERRATA.md`](docs/EVIDENCE_ERRATA.md)
and [`docs/ARTIFACT_PROVENANCE.md`](docs/ARTIFACT_PROVENANCE.md).

## Limitations

- Historical and reused evaluation cohorts: matched450, the full historical set and focused
  replay fixtures were previously exposed and are not a virgin external benchmark. STOMA
  shares speakers with adaptation; FLEURS speaker IDs are synthetic; there is no annotated
  real meeting/lecture long-form corpus.
- Small qualification subsets and coarse speaker clusters widen uncertainty. Aggregate
  bootstrap intervals and valid paired sign-flip tests are reported where appropriate; a
  non-significant difference is not evidence of equivalence.
- Hardware conditions (compiler, runtime, device and operator instrumentation) differ across
  cohorts. Latency and thermal findings are specific to the tested device/runtime and prototype
  service; clean blank-host deployment and off-site/indefinite operation were not demonstrated.
- Long-form validation used constructed concatenations; observed GPU memory peaks around
  2.0–2.1 GB allocated during bounded long-form runs. Output text memory grows with text
  length. No fixed memory-footprint promise is made.
- Third-party datasets, model weights and vendor libraries retain their own terms and are not
  redistributed here. See [`LIMITATIONS.md`](LIMITATIONS.md) and
  [`docs/EVIDENCE_ERRATA.md`](docs/EVIDENCE_ERRATA.md); the historical v1.0.0 scientific
  limitations note is preserved at
  [`historical/paper_v1.0.0/SCIENTIFIC_LIMITATIONS.md`](historical/paper_v1.0.0/SCIENTIFIC_LIMITATIONS.md).

## Repository navigation

| path | purpose |
|---|---|
| [`paper/technical_report.pdf`](paper/technical_report.pdf), [`paper/main.tex`](paper/main.tex) | Revised comprehensive technical report and complete editable source |
| [`docs/ENGINEERING_ARTICLE.md`](docs/ENGINEERING_ARTICLE.md) | Practitioner-facing engineering field guide |
| [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md), [`METHODOLOGY.md`](METHODOLOGY.md), [`EXPERIMENTS.md`](EXPERIMENTS.md), [`LIMITATIONS.md`](LIMITATIONS.md) | Commands, methods, experiment map and limitations |
| [`CHANGELOG.md`](CHANGELOG.md) | Release history (v1.0.1 corrections; v1.0.0 original publication) |
| [`docs/ARTIFACT_PROVENANCE.md`](docs/ARTIFACT_PROVENANCE.md), [`results/published_artifacts.json`](results/published_artifacts.json) | Why historical/staging/final artifact sizes differ; canonical published artifact hashes |
| [`docs/EVIDENCE_INDEX.md`](docs/EVIDENCE_INDEX.md), [`docs/EVIDENCE_ERRATA.md`](docs/EVIDENCE_ERRATA.md), [`docs/HISTORICAL_IDS.md`](docs/HISTORICAL_IDS.md), [`docs/CHRONOLOGY.md`](docs/CHRONOLOGY.md) | Evidence map, corrections, plain-name/ID mapping and chronology |
| [`historical/`](historical/README.md) | Dated status snapshots and historical decision/terminology records |
| [`results/`](results/), [`benchmarks/`](benchmarks/), [`tests/`](tests/), [`examples/`](examples/), [`experiments/`](experiments/), [`src/`](src/), [`configs/`](configs/) | Aggregate evidence, regeneration/verification tools, tests, examples, reusable code and configurations |
| [`CITATION.cff`](CITATION.cff), [`LICENSE`](LICENSE), [`NOTICE`](NOTICE) | Citation metadata, Apache-2.0 license and third-party attribution |

## Citation

If you use these research utilities or results, cite this repository via
[`CITATION.cff`](CITATION.cff) and the companion model release:

> Fanioudakis, P. (2026). *From Quantization Fidelity to Recognition Quality: An Empirical
> Study of W8A8 Conformer Deployment on Embedded Accelerators* [Technical report/preprint,
> research repository v1.0.1]. GitHub. https://github.com/PetrouilFan/cohere-nano-quantization-research

> Fanioudakis, P. (2026). *Cohere Transcribe 2.0 Nano — Greek Enhanced* (v1.1.0) [Model].
> Hugging Face. https://huggingface.co/Petrouil/cohere-transcribe-2.0-nano-greek

The unpublished focused academic manuscript is not part of this repository and should not be
cited as published. No DOI is claimed.

## License and acknowledgements

Original code and documentation in this repository are licensed under Apache-2.0 (`LICENSE`);
third-party components and datasets retain their own licenses and attribution (`NOTICE`,
[`docs/DATASETS.md`](docs/DATASETS.md)). This is an independent research derivative and not an
official Cohere release. We thank the maintainers of the upstream model, datasets, ONNX
Runtime/onnx-melser and open-source numerical tooling whose work made this study possible.
