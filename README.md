# Padding-Aware Quantization Fidelity and Recognition Quality in W8A8 Conformer Deployment

Research companion for a Greek-adapted ~456M-parameter FastConformer speech recognizer
(Cohere Transcribe 2.0 Nano) and a retrospective audit of what survives quantization,
compilation and deployment on an embedded accelerator. The repository contains reproducible
code, configurations, aggregate measurements, public derived statistics, figures, tests, the
focused academic preprint and the comprehensive technical report. It does not redistribute
model weights, raw audio, transcripts, replay tensors, private graph binaries or proprietary
accelerator artifacts.

**Focused preprint:** *Padding-Aware Audit of a Deterministic W8A8 Conformer Correction on an
Embedded NPU* — [PDF](paper/preprint.pdf) · [LaTeX source](paper/preprint_source/) ·
release v1.1.0. This is a public preprint and has not undergone formal peer review.

**Links:** [Hugging Face model](https://huggingface.co/Petrouil/cohere-transcribe-2.0-nano-greek) ·
[Preprint PDF](https://github.com/PetrouilFan/cohere-nano-quantization-research/releases/download/v1.1.0/cohere_nano_preprint.pdf) ·
[Technical report](paper/technical_report.pdf) ·
[Engineering article](docs/ENGINEERING_ARTICLE.md) ·
[Padding-aware analysis](analysis/padding/README.md) ·
[Reproducibility guide](REPRODUCIBILITY.md) ·
[Release v1.1.0](https://github.com/PetrouilFan/cohere-nano-quantization-research/releases/tag/v1.1.0)

**Author:** Petros Fanioudakis · **Research repository version:** v1.1.0 (2026-12-17) ·
**Model release:** v1.1.0 · **Code license:** Apache-2.0

## Why this matters

When a quantized speech model is deployed, intermediate numerical distance to a desktop
reference is often used to rank corrections. That metric can mislead if it is averaged over a
fixed-shape tensor whose padded tail frames are computed by the encoder but discarded before
decoding. Recognition quality is the shipped outcome, and it must be evaluated separately with
paired, cluster-aware uncertainty. This repository documents one controlled embedded W8A8
case study, its physical hardware evidence and the resulting evaluation-methodology diagnostic.

## Principal results

The paired audit uses 96 recordings (72 Greek, 24 English; 1,657 reference words; 32 B32 and 64
C64; 38 speaker clusters) and a fixed `438 × 768` encoder output tensor. Of its 42,048 positions,
9,113 (21.67%) are valid and 32,935 (78.33%) are computed padded-tail positions excluded before
decoding. All values below are recording-equal unless noted.

| System (physical NPU unless noted) | Full MAE | Valid MAE | Padded MAE | Valid hidden rel-L2 | WER % | CER % | Greek macro WER % |
|---|---:|---:|---:|---:|---:|---:|---:|
| Desktop x86 reference | 0 | 0 | 0 | 0 | 7.6041 | 2.9942 | 10.2916 |
| Frozen physical | 7.757 | 6.067 | 8.028 | 0.4295 | 7.3024 | 2.8993 | 10.1058 |
| G2 (Softmax encoding alignment) | 7.727 | 6.223 | 7.962 | 0.4354 | 7.2420 | 2.8677 | 10.6656 |
| G4 (G2 + convolution-bias shift) | **6.721** | **5.596** | **6.839** | **0.3920** | 7.2420 | 2.7939 | 10.0390 |

- **Finding A — the full-tensor gain overstates the valid-frame gain.** G4 lowers full-tensor
  raw-code MAE from 7.757 to 6.721 codes (13.35%). Exactly **94.19%** of that reduction
  (0.97576 codes) comes from padded positions and **5.81%** (0.06018 codes) from valid frames.
  On valid frames, MAE falls from 6.067 to 5.596 (**7.76%**; 67/96 recordings improve, 29/96
  worsen; pooled valid-frame improvement 4.68%, speaker-cluster-equal 4.49%). The per-recording
  decomposition is an exact algebraic identity.
- **Finding B — G2 shows the full-tensor and valid-frame metrics recommending opposite
  decisions.** G2 appears to improve full-tensor MAE slightly (7.757 → 7.727; 45/96 improved),
  but this is a cancellation: padded MAE improves by 0.0658 codes while valid MAE **worsens**
  by 0.1553 codes (6.067 → 6.223; 52/96 worsen; 30/96 improve in the padded tail while
  worsening on valid frames).
- **Recognition shows no demonstrated benefit and is weighting-dependent.** G4 changes pooled
  WER from 7.3024% to 7.2420% (Δ **−0.0604 pp**, one net word edit; canonical 95% CI
  [−0.7857, +0.6386]; speaker-cluster bootstrap CI [−0.8707, +0.8422]; 9 improved / 77 tied /
  10 regressed). The recording-equal mean moves **+0.439 pp against G4**. Exact sign-flip
  `p = 1.0` follows odd parity (25 total absolute edit changes; observed net −1). The study
  demonstrates neither benefit nor equivalence; leave-one-recording and leave-one-cluster
  deletions can reverse the pooled sign, and the 80% minimum detectable effect is about
  1.04 pp (recording) / 1.27 pp (cluster).
- **Attention mask.** The final frozen graph yields zero quantized invalid-key probability
  across all 32,640 desktop probe rows and all 71 physical block-0 fixtures. The larger measured
  attention distortion is the lossy Softmax output encoding (mean total variation 0.056;
  mean clipped mass 2.54%), which motivates G2; padded-tail error is not mask leakage. Full
  24-block physical attention internals were not collected.
- **Interventions are initializer-only.** The frozen graph has 4,801 nodes and 4,634
  initializers. G2 changes 48 Softmax quantizer initializers; G3 changes 312 convolution
  biases; G4 changes 360 initializers total. Nodes, topology, weights, masks, rotation and the
  final output quantizer are unchanged. G3 was not physically evaluated standalone.

![Decomposition of the full-tensor MAE reduction into valid-frame and padded contributions](analysis/padding/figures/fig4_decomposition.png)

*Figure. Left: decomposition of full-tensor MAE reduction for frozen→G2, frozen→G4 and G2→G4;
positive values are reductions. G2 cancels (+0.061 padded, −0.031 valid). Right: padded share
of the frozen→G4 reduction under alternative weighting and leave-one-cluster sensitivity. Full
vector PDF/SVG/PNG figures are in [`analysis/padding/figures/`](analysis/padding/figures/) and
[`paper/preprint_figures/`](paper/preprint_figures/).*

The broader engineering study also evaluates Greek adaptation, ONNX INT4 storage, physical
hardware qualification and sustained operation. Key context:

- **Greek adaptation helps within narrow evaluation conditions.** On the full historical
  10,062-clip cohort (19.04 h), four-family Greek macro WER falls from 9.2901% to 8.4378%;
  on the matched 450-clip Greek cohort, three-family Greek macro WER is 9.3152% versus 10.4385%
  for the original Nano and 6.0624% for a larger 2B model. English test-other regresses slightly
  (4.2489% → 4.4056%). These are reused historical evaluation cohorts, not a blind test.
- **Exact rotation compiles; strict numerical equivalence still fails.** A block-Hadamard
  residual rotation is exact on the active FP32 network (~1.2–1.5×10⁻⁶ relative L2) and
  compiles into one fallback-free accelerator partition. Physical recognition is functional
  (matched450 Basic: 11.8465% pooled WER, 12.3851% Greek macro, 3.6955% CER), but quantized
  outputs diverge from the CPU QDQ reference from inside the first block.
- **Hardware limits are part of the result.** Continuous full-throughput decoding stops at the
  88 °C safety limit after 6.96 min; prerecorded 1× whole-clip prototype runs sustained 65.109
  min (457/457 jobs) and a packaged-service validation 180.08 min (1,288/1,288 jobs). These are
  loopback prototype results, not live-microphone, streaming or production qualification.
- **Latency claims are bounded.** Encoder timing logs for frozen versus candidate runs differed
  in item count and output heads and are not a controlled latency comparison; no latency
  overhead claim is made. Deterministic physical execution (96/96), single-partition,
  fallback-free execution and short-run thermal notes are documented in the preprint and
  technical report.

## Physical hardware and model context

The physical target was an embedded aarch64 board with a Qualcomm Hexagon HTP v68 NPU
(8 cores, ~7.4 GB RAM), QAIRT/QNN 2.52.0, ONNX Runtime 1.32.0, onnxruntime-qnn 2.8.0, compiled
for htp_arch 68, 2 MB VTCM with fallback disabled. Full device/runtime identifiers are in the
preprint and technical report. The desktop reference
is an x86 ONNX Runtime FP32 convention, not task ground truth. The companion Hugging Face model
repository distributes the Greek-adapted checkpoint, FastDecoder path and ONNX INT4 CPU bundle;
it does not distribute the private W8A8 encoder graphs, QNN contexts or vendor runtimes.

## What is publicly reproducible, and what is private

The public release separates four levels of reproducibility:

1. **Fully reproducible from public numerical evidence.** Using the previously published
   sanitized per-recording table (release v1.0.2; 96 rows, no speaker-cluster labels), the
   public scripts recompute region MAE, paired outcome counts, the exact full/valid/padded
   decomposition, recording/language/duration/valid-frame weighting shares, leave-one-recording
   and leave-one-dataset shares, canonical WER and Greek-macro bootstrap intervals and the exact
   sign-flip statistic. See [`analysis/padding/README.md`](analysis/padding/README.md).
2. **Reproducible from public aggregate statistics.** Speaker-equal weighting, the real-cohort
   cluster-bootstrap CI and leave-one-speaker-cluster-out ranges are reported as verified
   aggregates. They cannot be recomputed from public rows because per-recording speaker-cluster
   labels are withheld.
3. **Demonstrated by public synthetic fixtures.** A fully synthetic 24-row, 11-cluster fixture
   validates the cluster-bootstrap and leave-one-cluster-out implementation. It contains no
   real recordings or derived experimental measurements.
4. **Dependent on private measurement records.** Raw audio, transcripts, serialized tensors,
   replay data, private graph binaries/QNN contexts, vendor runtimes, private W8A8 weights, the
   original-to-opaque speaker-cluster mapping, per-cluster labels and detailed per-recording
   cluster-labelled records are not redistributed. Exact reconstruction of the original physical
   inference campaign requires those private artifacts, authorized datasets, the model and the
   vendor toolchain.

**Data-availability note.** The new detailed per-recording table with opaque speaker-cluster
labels prepared during the padding-aware audit is **withheld** to limit residual
speaker-linkage risk; it is not present in this repository or its releases. The original-to-
anonymous mapping is private and is never published. The previously published v1.0.2 derived
table remains available in [`analysis/data/`](analysis/data/) unchanged; see the preprint for
the full data-availability statement.

## Quickstart and verification

The checks are CPU-only and offline, requiring Python ≥ 3.10. The quickstart needs NumPy only;
the full test and figure extras need `pytest`, `onnx`, `onnxruntime` and `matplotlib`.

```bash
# Clean environment
python -m venv .venv && . .venv/bin/activate
python -m pip install -e ".[test]"        # or: PYTHONPATH=src pytest -q

# Tests and example workflows
pytest -q
python examples/quickstart.py --output /tmp/quickstart_result.json
python experiments/reproduce_qdq_rotation_fixture.py --output /tmp/reproduction_workflow_result.json

# Aggregate verification and public padding-aware reproduction
python benchmarks/verify_records.py
python benchmarks/verify_phase517_aggregates.py
python analysis/scripts/reproduce_secondary_analysis.py
python analysis/padding/scripts/reproduce_padding_analysis.py --check
python analysis/padding/scripts/make_padding_figures.py --out-dir /tmp/cohere_padding_figures

# Public tables/figures regeneration and complete local check
python benchmarks/build_tables.py
python benchmarks/regenerate_figures.py --out-dir /tmp/cohere_nano_figures
bash scripts/check_all.sh
```

To build the focused preprint from source (Tectonic 0.17.0):

```bash
cd paper/preprint_source
SOURCE_DATE_EPOCH=1797465600 tectonic main.tex
```

`check_all.sh` runs the test suite, quickstart, workflow, aggregate verifiers, table/figure
regeneration, padding-aware aggregate reproduction/verification and preprint figure regeneration
into temporary directories; the source tree stays clean. See
[`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) for dependency versions, expected counts and the
three-level reproduction limits.

## Repository contents

| path | contents |
|---|---|
| `paper/preprint.pdf` | Focused academic preprint (20 pages; public preprint, not peer-reviewed) |
| `paper/preprint_source/` | LaTeX source, bibliography, figure PDFs and build instructions for the preprint |
| `paper/preprint_figures/` | Seven publication figures (PDF) used by the preprint |
| `paper/technical_report.pdf`, `paper/main.tex`, `paper/sections/`, `paper/appendices/`, `paper/tables/`, `paper/figures/` | Comprehensive 85-page technical report and editable source |
| `paper/README.md`, `paper/DATA_AVAILABILITY.md`, `paper/CLAIM_EVIDENCE_MATRIX.csv` | Report/preprint navigation, data availability and claim–evidence mapping |
| `analysis/padding/` | Public-safe padding-aware aggregate results, 7 figures (PDF/SVG/300-dpi PNG), offline reproduction script, synthetic cluster fixture and validation record |
| `analysis/data/` | Previously published sanitized per-recording derived table (v1.0.2; no speaker-cluster labels) used for public recomputation |
| `analysis/scripts/`, `analysis/results/`, `analysis/figures/` | Retrospective secondary analysis scripts, aggregate results and figures (v1.0.1) |
| `docs/ENGINEERING_ARTICLE.md` | Practitioner-facing engineering field guide (with v1.1.0 padding-aware note) |
| `docs/ARTIFACT_PROVENANCE.md`, `docs/EVIDENCE_INDEX.md`, `docs/EVIDENCE_ERRATA.md`, `docs/CHRONOLOGY.md`, `docs/DATASETS.md`, `docs/MODEL_ACQUISITION.md` | Provenance, evidence map, corrections, chronology, dataset and model acquisition notes |
| `results/published_artifacts.json`, `results/measurements/`, `results/tables/`, `results/figures/` | Canonical published artifact registry, verified aggregate records, regenerable tables and frozen historical campaign figures |
| `src/`, `configs/`, `examples/`, `experiments/`, `benchmarks/`, `tests/`, `scripts/` | Reusable numerical utilities, configurations, deterministic fixtures, verifiers, tests and local check driver |
| `historical/` | Preserved dated status snapshots and historical decision/terminology records; never rewritten |

## Citing this work

Cite the research repository/release and, for the focused study, the preprint:

> Fanioudakis, P. (2026). *Padding-Aware Audit of a Deterministic W8A8 Conformer Correction on
> an Embedded NPU* [Preprint]. GitHub release v1.1.0.
> https://github.com/PetrouilFan/cohere-nano-quantization-research/releases/tag/v1.1.0

> Fanioudakis, P. (2026). *From Quantization Fidelity to Recognition Quality: Research
> Companion for W8A8 Conformer Deployment* (v1.1.0) [Research software/repository].
> https://github.com/PetrouilFan/cohere-nano-quantization-research

> Fanioudakis, P. (2026). *Cohere Transcribe 2.0 Nano — Greek Enhanced* (v1.1.0) [Model].
> Hugging Face. https://huggingface.co/Petrouil/cohere-transcribe-2.0-nano-greek

`CITATION.cff` contains the machine-readable citation metadata. No DOI is claimed for this
preprint or repository.

## Licensing and attribution

Source code and repository documentation are licensed under Apache-2.0 (`LICENSE`, `NOTICE`);
third-party components, models and datasets retain their own licenses and attribution
([`docs/DATASETS.md`](docs/DATASETS.md)). The preprint manuscript and its figures/tables are
shared as a public preprint and research output; posting them in this repository does not
relicense third-party material or assert a DOI, venue acceptance or peer review. The companion
model repository is independently versioned. We thank the maintainers of the upstream model,
datasets, ONNX Runtime/onnx-melser and open-source numerical tooling whose work made this study
possible.
