# Cohere Transcribe 2.0 Nano — W8A8 Quantization, Embedded Deployment and Greek Adaptation Research

[![Model on Hugging Face](https://img.shields.io/badge/Model-Hugging%20Face-yellow)](https://huggingface.co/Petrouil/cohere-transcribe-2.0-nano-greek)
[![Release v1.0.0](https://img.shields.io/badge/Release-v1.0.0-blue)](https://github.com/PetrouilFan/cohere-nano-quantization-research/releases/tag/v1.0.0)
[![License Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-green)](LICENSE)

**Published:** 2026-12-17 · **Author:** Petros Fanioudakis · **Research release:** v1.0.0
**Companion model repository:** [Petrouil/cohere-transcribe-2.0-nano-greek](https://huggingface.co/Petrouil/cohere-transcribe-2.0-nano-greek) (model release v1.1.0)
**Manuscript (public technical report/preprint, not peer-reviewed):** [paper/technical_report.pdf](paper/technical_report.pdf)

**Research question.** When a 456M-parameter multilingual FastConformer ASR model (Cohere
Transcribe 2.0 Nano) is adapted to Greek, quantized to strict 8-bit integer (W8A8) arithmetic,
and compiled into a single fallback-free context for an embedded Hexagon v68 HTP, what is the
relationship between **numerical/arithmetic fidelity** and **task-level recognition quality** —
and which hardware-aware optimizations actually help?

This is a curated, sanitized public research repository: **code, configurations, methodology,
verified aggregate results, tests and the manuscript** — not model weights, audio, raw
transcripts, replay tensors, dataset manifests, proprietary SDKs or compiled accelerator
contexts. No new experiments were run for the 2026-12-17 publication curation; all measurements
are prior evidence (overnight evaluation, physical replication and focused investigation), with
origins and limits labelled throughout. The companion Hugging Face repository distributes the
public Greek-adapted model and inference toolkit; this repository documents the wider
quantization and embedded-deployment study. No institutional affiliation, funding, external
endorsement, DOI or peer-reviewed venue is claimed.

![Matched450 Greek recognition: public baselines and research variants](results/figures/fig01_matched450_greek_recognition.svg)

*Figure 1 (SVG; PNG also in `results/figures/`): matched450 Greek recognition, including the
public variants and the non-distributed W8A8 research derivatives. Exact numbers are in
`results/tables/matched450_recognition.csv` and `docs/EVIDENCE_INDEX.md`.*

## How to read the result names

Plain-language descriptions come first; experiment labels are retained only for traceability.

| Plain description | Short label used below | Meaning |
|---|---|---|
| Public Greek-adapted model (Standard) | Greek Enhanced / Standard | FP16 storage, FP32 execution; distributed on Hugging Face as model release v1.1.0 |
| Public FastDecoder option | FastDecoder | Compatible faster decoder path for the same public model |
| Public ONNX INT4 option | ONNX INT4 / INT4 | Self-contained 4-bit ONNX encoder bundle for CPU inference |
| Research rotated W8A8 encoder | frozen H5-Final, context S438 | 8-bit integer research derivative; **not distributed** as weights or compiled context |
| Canonical decoder profile | Basic | Default validated decoder profile for the research encoder |
| Optional faster decoder profile | Extended (and All) | Faster profile with observable token drift; not the default |
| Quantization decision | Final B | Retain the frozen research encoder, close quantization training, promote no new candidate |
| Study findings | N2, G2, T4, C3, D2, H1 | Partial numerical emulator, no promoted deterministic correction, no training, S438 only, optional Extended profile, 65-minute prototype sustained operation |

See [CURRENT_DECISIONS.md](CURRENT_DECISIONS.md) and [STATUS_TERMINOLOGY.md](STATUS_TERMINOLOGY.md)
for the authoritative decision table and definitions.

## Main verified results

**Public Greek adaptation and public variants (historical baselines).**
- On the matched 450-clip Greek cohort (150 each VoxForge, Common Voice 17, FLEURS; 1.0524 h;
  STOMA excluded), Greek3 macro WER / pooled WER: Greek Enhanced Nano and FastDecoder
  **9.3152% / 8.7397%**, ONNX INT4 **9.7599% / 9.0774%**, Original Cohere Nano **10.4385% /
  9.2935%**, Cohere 2B **6.0624% / 5.5923%**, Parakeet Greek Balanced 10.4794% / 11.4953%,
  Whisper large-v3-turbo 16.5410% / 14.3590%.
- On the full historical cohort (10,062 clips / 19.04 h, **four-family** Greek macro including
  STOMA), Greek Enhanced improves Greek4 macro from **9.2901% to 8.4378%** (no-STOMA 10.1088%
  to 9.4402%; pooled Greek4 8.8587% to 7.9954%); ONNX INT4 is 8.6268%. English LibriSpeech
  test-other regresses slightly (4.2489% to 4.4056%, +0.16 pp). Do not interchange Greek4
  (full historical) and Greek3 (matched450) macros.

**Rotated W8A8 encoder and physical deployment (frozen H5-Final; physical replication and focused investigation).**
- Residual rotation is exact on the active FP32 network (~1.2–1.5e-6 relative L2) and compiles
  fallback-free to one EPContext partition on the target HTP, but **strict numerical parity with
  the CPU QDQ reference fails** (E4 not met; material operator-level localization N-C; exact
  fixed-point kernel unresolved).
- **Physical matched450** (historical exposure; 450×3 complete, EOS 450/0/0): Basic S438
  **11.8465% pooled / 12.3851% Greek3 macro / 3.6955% CER** (families: CommonVoice 13.8568%,
  FLEURS 10.7447%, VoxForge 12.5538%); Extended=All **11.9546% / 12.5315% / 3.6955%**.
  Classification **Q-B**: no material regression, but prompt non-inferiority margins
  (+0.30 pp pooled / +0.50 pp Greek macro) are not established. Physical H5 remains behind
  public desktop baselines (Enhanced 9.3152%, INT4 9.7599%, Cohere 2B 6.0624% Greek3 macro).
- **Sustained operation:** unrestricted full-throughput decoding stops safely at the 88 °C limit
  in **6.96 min** (290/290 ok; D-B). A prerecorded source-boundary-aligned 1× stream qualifies
  **H1** for a prototype envelope: primary **65.109 min** (457/457 jobs, 0 failures/drops,
  effective 0.970324× including 0.25 s gaps, 18.23% duty, max all-zone 70.558 °C UFS / SoC
  66.2 °C, tokens 457/457 identical baseline, canonical WER 11.5493% / CER 3.6252%) and
  predeclared exact-1.0× no-gap confirmatory **65.064 min** (470/470 jobs, 0.999498×
  processed/wall, tokens 470/470 identical baseline, canonical WER 11.5234% / CER 3.6167%,
  **hottest sensor 77.570 °C UFS-thermal / SoC max 70.9 °C**). Production readiness (E5) is not
  claimed; loopback prototype only.
- **Speedups are distinct quantities:** one encoder stack partition (board_set, n=8) runs
  **8.91×** faster on QNN vs ARM CPU-split (0.658 s vs 5.870 s; excludes host decoder). On paired
  12-item isolated sweeps, Extended end-to-end is **3.74×** faster than Basic (1353.1 ms vs
  5054.6 ms) and decode **5.87×** faster (742.8 ms vs 4356.8 ms). The separate 21-item Extended
  sweep median is 1457.7 ms (RTF 0.174, TTFT 721.6 ms). Do not conflate these.

**What did not work (focused investigation; Final B).**
- **Arithmetic emulator N2:** E6 reduces whole-encoder MAE by only 7.4% (independent C64:
  7.718→7.144 codes) and 10.1% (D42: 8.525→7.664), below the predeclared 20% usefulness
  threshold; no recognition/ranking gain. Observed floor-like RMSNorm rounding, natural-uint8
  softmax and projection bias are empirical approximations, not documented vendor specifications.
- **Deterministic G4 correction G2:** on 96 physical replay recordings G4 reduces raw-code MAE
  vs desktop by **13.4%** (7.757→6.721), signed bias by **69%** (−1.594→−0.487) and hidden
  rel-L2 0.4295→0.3921, but recognition is unchanged: WER 7.2420% vs frozen 7.3024%, Δ −0.0604
  pp, 95% CI [−0.7857,+0.6386], p=1.0, token exact 62/96. Not promoted.
- **Training T4:** no training was justified or run (0 GPU-h, 0 optimizer steps, 0 checkpoints);
  hardware-aware training was judged unjustified by predeclared gates, **not experimentally
  disproved**. Prior 34 training runs (1.7455 GPU-h) were negative.
- **H6-KD5:** screening/selection gains did not replicate. Corrected combined 992 pooled WER:
  H5 Basic **8.3227%**, KD5 **8.2648%** (KD5−H5 −0.0579 pp, 95% CI [−0.3672,+0.2684], valid
  paired sign-flip p=.756); Greek4 macro favours H5 (10.8304% vs 10.9773%, p=.569).
- **Attention mask M0 retained:** current H5 quantized invalid probability mass is **exactly 0**
  on 32,640 desktop probe rows and 71/71 physical block-0 probes. The historical 15.77%
  invalid-mass figure belongs to an earlier pre-fix configuration. Softmax output encoding
  clipping dominates the remaining attention distortion.
- **Short context C3:** S256 passes aggregate WER margins on 383 eligible physical rows but exact
  token agreement is only **218/383 = 56.92% < 90%** (9 explicit capacity rejects, no
  truncation). S438 remains the only qualified default.
- **Decoder D2:** Extended passes aggregate desktop 1,200 margins (ΔWER −0.0097 pp, 95% CI
  [−0.1374,+0.1040]; macro +0.0655 pp) but Tier B 208 rows regress (ΔWER +0.3281 pp, 95% CI
  [+0.0319,+0.6518]; macro +0.4037 pp; tokens 166/208 = 79.81%). Tier A used a cached graphout
  encoder path; Tier B used a fresh stack24 CPU-split path; physical confirmation (272 rows)
  covers Tier A only and cannot arbitrate Tier B. Basic stays canonical; Extended is an explicit
  optional faster profile.

## Five-minute runnable example (CPU-only)

```bash
# from an extracted tree (only NumPy needed for the quickstart)
python examples/quickstart.py
# expected final line: Quickstart OK
```

`examples/quickstart.py` runs in seconds on a deterministic, redistributable synthetic fixture
(`examples/fixtures/quickstart_fixture.json`, no audio/weights/private data) and checks QDQ
arithmetic, Hadamard/FWHT restoration equivalence, symmetric INT8 weight quantization, merged
rank-4 code correction, Greek-only macro vs pooled metric aggregation, and one published table
row. See `examples/README.md`.

For the full CPU test suite and optional ONNX Runtime QDQ parity workflow:

```bash
python -m pip install -e ".[test]"    # numpy, onnx, onnxruntime, matplotlib, pytest
pytest -q
python experiments/reproduce_qdq_rotation_fixture.py
python benchmarks/verify_records.py
python benchmarks/verify_phase517_aggregates.py
python benchmarks/build_tables.py
python benchmarks/regenerate_figures.py --out-dir /tmp/cohere_nano_figures
```

Without installation, run tests from the source tree with `PYTHONPATH=src pytest -q` (also
configured in `pyproject.toml`). `bash scripts/check_all.sh` runs the local no-secrets CPU CI
checks. Exact commands, dependency matrix and observed results are in `REPRODUCIBILITY.md`.

## Repository navigation

| path | contents |
|---|---|
| `CURRENT_DECISIONS.md` | **Single authoritative current decision/classification table.** |
| `README.md` | Research question, verified results, quickstart, navigation. |
| `METHODOLOGY.md`, `EXPERIMENTS.md`, `LIMITATIONS.md`, `STATUS_TERMINOLOGY.md` | Methods, experiment-ID map, limitations, evidence-category terminology. |
| `REPRODUCIBILITY.md` | Three reproducibility levels, clean-tree verification, dependency matrix, unavailable inputs. |
| `docs/CHRONOLOGY.md` | Dated phase chronology and evidence-origin labels (including separate overnight evidence). |
| `docs/HISTORICAL_IDS.md` | Compact map of plain names to historical IDs. |
| `docs/EVIDENCE_INDEX.md`, `docs/EVIDENCE_ERRATA.md` | Public evidence index and historical corrections/conflict resolutions. |
| `docs/ENGINEERING_ARTICLE.md` | Developer-facing engineering field guide (problem, failed assumptions, decisive experiments, recommendations, limitations). |
| `docs/DATASETS.md`, `docs/MODEL_ACQUISITION.md`, `docs/ENVIRONMENT.md` | Dataset licences (not redistributed), model provenance, verified environment. |
| `docs/HARDWARE_METHODOLOGY.md`, `docs/NUMERICAL_FINDINGS.md` | Sanitized accelerator methodology and numerical lessons. |
| `src/quantization/`, `src/rotation/`, `src/calibration/`, `src/adaptation/`, `src/distillation/`, `src/inference/`, `src/evaluation/` | Reusable NumPy research utilities. |
| `tests/` | Unit tests incl. ONNX Runtime QDQ parity, Hadamard/FWHT equivalence, metrics, cohorts, contracts, curated-artifact checks. |
| `examples/` | Five-minute CPU-only quickstart and synthetic fixture. |
| `benchmarks/` | Table builder, figure regenerator, benchmark-record verifier, Phase 5.14/5.17 aggregate verifier. |
| `experiments/` | Experiment-ID registry and representative numerical workflow. |
| `configs/` | Adaptation, quantization/rotation, precision, evaluation and generic hardware configs. |
| `results/tables/`, `results/figures/`, `results/measurements/` | Generated tables/figures and verified aggregate records (no raw data). |
| `paper/` | Manuscript LaTeX source, figures/tables, bibliography, `technical_report.pdf`, claim matrix, limitations/publication notes. |
| `PHASE_5_14_STATUS.md`, `PHASE_5_17_STATUS.md` | Clearly dated historical status snapshots (superseded by `CURRENT_DECISIONS.md`). |
| `LICENSE`, `NOTICE`, `CITATION.cff`, `pyproject.toml` | Apache-2.0 licence, attribution/provenance, citation metadata, package configuration. |

## Scope, limitations and licence

- Historical evaluation cohorts are reused regression data, not a virgin external benchmark;
  matched450, 992, expanded 1,200 and the new128 replay fixtures are historically exposed
  (119/128 replay fixtures appeared in the earlier adaptation inventory). STOMA evaluation
  shares speakers with adaptation; FLEURS speaker IDs are synthetic; no human Greek–English
  code-switch or real meeting corpus exists locally. Small CIs/wide intervals,
  single-board/operator-instrumentation and device/toolchain-version specificity all limit
  generalization; see `LIMITATIONS.md`.
- No model weights, audio, transcripts, raw predictions, cohort manifests, private paths,
  board credentials, proprietary runtime binaries or compiled accelerator contexts are included.
  Research W8A8 graphs and candidate checkpoints are not redistributed; aggregate evidence and
  methodology are. The public Greek-adapted model and inference toolkit are distributed only
  through the [companion Hugging Face repository](https://huggingface.co/Petrouil/cohere-transcribe-2.0-nano-greek).
- Original code and documentation in this repository are licensed under Apache-2.0 (`LICENSE`,
  `NOTICE`); third-party datasets and dependencies keep their own licences. This is not legal
  advice, not an official Cohere release and not a production-readiness claim. The manuscript
  is a public technical report/preprint, **not peer-reviewed or accepted at a venue**.
- See `paper/technical_report.pdf` and `paper/SCIENTIFIC_LIMITATIONS.md` for full threats to
  validity, negative evidence and prior-art attribution.

## Citation

If you use these research utilities, aggregates or results, please cite this repository
(`CITATION.cff`) and the upstream Cohere Transcribe 2 report. The companion model repository is
cited as version 1.1.0. BibTeX metadata for the manuscript's referenced works is in
`paper/references.bib`. No DOI is claimed for this repository, and no affiliation, funding,
endorsement or peer-reviewed venue is asserted.
