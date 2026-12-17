# Reproducibility

This repository supports **three explicit reproducibility levels**. None of them implies that
aggregate-only results recreate per-recording CIs, randomization p-values or raw replay tensors:
those require the original prediction rows / raw artifacts, which are not redistributed.

## Level 1 — CPU-only example and tests (deterministic redistributable fixtures)

**Minimal dependencies:** Python >=3.10, NumPy >=1.24 (quickstart + core utilities); `pytest`
for tests. The ONNX Runtime `QuantizeLinear` boundary-parity tests and workflow step
additionally require `onnx` and `onnxruntime` (optional `onnx`/`test` extras); figure
regeneration requires `matplotlib` (optional `figures` extra). No GPU, audio, weights, network
or private files are needed.

From an extracted source tree:

```bash
# Option A: install the package (editable) with test extras
python -m pip install -e ".[test]"
pytest -q

# Option B: no installation (pyproject sets pytest pythonpath=src)
PYTHONPATH=src pytest -q

# Five-minute (in practice a few seconds) deterministic quickstart, NumPy only
python examples/quickstart.py --output /tmp/quickstart_result.json

# Representative numerical workflow (QDQ ORT parity, rotation, quantization, losses, metrics)
python experiments/reproduce_qdq_rotation_fixture.py --output /tmp/reproduction_workflow_result.json

# Local no-secrets CPU CI script (tests + quickstart + workflow + verifiers + figure/table regen)
bash scripts/check_all.sh
```

Expected results (2026-12-17 curation, Python 3.12.14, NumPy 2.5.5, ONNX 1.23.2, ONNX Runtime
1.32.0, matplotlib 3.11.2, pytest 9.2.0):

- `pytest -q`: **44 passed** (28 original repository tests, curated-release tests for the
  quickstart/public evidence/aggregate verifier/docs, provenance regression tests for
  historical versus published artifacts, retrospective secondary-analysis tests, and four
  public-safe padding-aware tests covering exclusion of cluster-labelled records/identifier
  scanning, reproduction against stored sanitized results and the synthetic cluster fixture,
  aggregate sanitization, and figure existence/regeneration).
- `examples/quickstart.py`: `ok: true` for QDQ codes/dequantization, rotation equivalence
  (linear rel-L2 ~3e-16, restore fast-vs-dense max-abs 0.0), weight quantization + merged
  rank-4 correction, metric aggregation, and published matched450 table cross-check.
- `experiments/reproduce_qdq_rotation_fixture.py`: `ok: true`; ORT `QuantizeLinear` parity
  0 mismatches on 50,180 values (180 near threshold); rotation equivalence <1e-10; weight
  int8 rel-L2 <0.02; identical-logit KL = 0; evaluation fixture ok.
- `benchmarks/verify_records.py`: **46 checks, 0 failed**.
- `benchmarks/verify_phase517_aggregates.py`: **70 checks, 0 failed**.

## Level 2 — Regeneration of tables/figures from permitted aggregate data

**Dependencies:** standard library for table/verifier scripts; NumPy + matplotlib for figure
regeneration. No raw predictions or private files.

```bash
python benchmarks/build_tables.py                  # writes results/tables/*.csv (7 core tables)
python benchmarks/verify_records.py                # 46 consistency checks
python benchmarks/verify_phase517_aggregates.py    # 70 checks on curated Phase 5.14/5.17 aggregates
python benchmarks/regenerate_figures.py --out-dir /tmp/cohere_nano_figures  # 8 figures PNG+SVG
python analysis/scripts/reproduce_secondary_analysis.py    # offline 96-recording secondary aggregates
python analysis/padding/scripts/reproduce_padding_analysis.py --check    # public-safe padding aggregates + synthetic cluster fixture
python analysis/padding/scripts/make_padding_figures.py --out-dir /tmp/cohere_padding_figures  # 21 figure files (PDF/SVG/PNG)
```

- `benchmarks/build_tables.py` regenerates the 7 public benchmark CSV tables from
  `results/measurements/verified_benchmark_records.json` and
  `results/measurements/historical_w8a8_hardware.json`.
- `benchmarks/regenerate_figures.py` regenerates the 8 public-facing figures from
  `results/measurements/verified_benchmark_records.json` only; it fails explicitly on
  inconsistent cohorts/missing fields. Regenerating into a temporary directory leaves the
  source tree clean; generated PNG/SVG bytes may include library-version metadata.
- The 12 Phase 5.17 figure PNGs and Phase 5.17 tables under `results/figures/phase5_17/` and
  `results/tables/phase5_17/` are **frozen extracts** of verified aggregate records; their key
  numbers and invariants are checked by `verify_phase517_aggregates.py`. They are not raw
  prediction tables and per-recording CIs/p-values cannot be recomputed from them.
- The padding-aware package (`analysis/padding/`) is **public-safe**: it publishes
  sanitized aggregate results, seven figures (PDF/SVG/300-dpi PNG), and an offline script
  (`scripts/reproduce_padding_analysis.py --check`) that reads the previously published v1.0.2
  sanitized per-recording table (`analysis/data/per_recording_derived_metrics_sanitized.csv`,
  96 rows × 81 columns, **no speaker-cluster labels**) and recomputes region MAE, paired
  counts, the exact full/valid/padded decomposition (frozen→G4 total 1.03594 codes = valid
  0.06018 + padded 0.97576; padded share 94.19%; G2 −0.0312 valid / +0.0611 padded), recording/
  language/duration/valid-frame weighting shares, leave-one-recording and leave-one-dataset
  shares, canonical WER/Greek-macro bootstrap intervals and the exact sign-flip statistic.
  Speaker-equal weighting, real-cohort cluster-bootstrap intervals and leave-one-cluster-out
  ranges are checked against stored aggregate outputs (no per-cluster labels); the cluster
  resampling procedure is exercised on a public synthetic 24-row fixture (`synthetic/`).
  The detailed per-recording table with opaque speaker-cluster labels is withheld to limit
  speaker-linkage risk and is not present in this repository. Full-tensor MAE values are
  qualified as padding-weighted; valid-frame MAE improves 7.76% recording-equal (4.68% pooled,
  4.49% cluster-equal). Raw tensors/transcripts remain private.
- The retrospective secondary analysis package (`analysis/`) additionally publishes a
  sanitized 96-row derived per-recording CSV and an offline NumPy script that recomputes
  aggregate WER, paired outcome counts, the canonical G4 paired bootstrap interval (seed 5124,
  2,000 replicates) and within-runtime rank correlations. Its `FINDINGS.md`/`README.md`
  wording is qualified by the padding-aware results: near-zero rank associations are
  compatible with weak effects and are not proof of absence; pooled vs recording-equal WER
  signs differ; the 13.4% full-tensor MAE gain is mostly padding. It does not redistribute raw
  transcripts/tensors and does not recompute per-recording edit counts from raw decoder text.
- **What Level 2 does not do:** it does not re-run recognition or physical hardware, or allow
  full raw-data re-scoring. The core Phase 5.17 figure/table extracts format and replot frozen
  verified aggregates and check arithmetic/consistency constraints; caveats/claims are bounded
  accordingly.

## Level 3 — Full measured experiments (external prerequisites; unavailable inputs identified)

**What is unavailable in this repository (and why):**

| input / prerequisite | status |
|---|---|
| Model weights (base Cohere Transcribe 2.0 Nano, Greek Enhanced model release v1.1.0, ONNX INT4, research W8A8 graphs H5/C3/H1/G2/G4/KD5) | research repository redistributes no weights; base and Greek Enhanced/INT4 obtainable from their public model repositories under their licences (public Greek release v1.1.0 retains the v1.0.0 weights/ONNX); W8A8/KD5 research graphs and candidate checkpoints remain private/not distributed |
| Datasets (STOMA, FLEURS el_gr, Common Voice 17 el, LibriSpeech, VoxForge, Speech Accent Archive, ILSP dialect) | not redistributed; obtain from distributors under their licences (see `docs/DATASETS.md`); VoxForge evaluation-only GPL-3.0-or-later, SAA evaluation-only CC BY-NC-SA 4.0 |
| Raw predictions, per-recording token/text rows, cohort manifests with IDs/files | private/local; excluded from public repository |
| Physical replay tensors, per-operator probe outputs, board logs | private/local; excluded |
| Target hardware (Dragon Q6A / Q6A-class Hexagon v68 HTP SoC, 7.4 GiB RAM) | required for physical claims; not available to external readers |
| QAIRT/QNN 2.52.0 + ORT 1.32.0 + onnxruntime_qnn 2.8.0 toolchain and compiled contexts | proprietary/third-party; not redistributed; licence review required |
| Desktop reference environment | AMD Ryzen 7 3700X 16 threads, 32 GB RAM, GTX 1080 Ti 11 GB; Python 3.12.14, PyTorch 2.9.1+cu126, ONNX 1.23.2, ORT 1.32.0, transformers 5.27.0, NumPy 2.5.5, matplotlib 3.11.2 (`docs/ENVIRONMENT.md`) |

**Exact high-level protocol for full measured experiments (for authorized holders):**

1. Acquire external datasets/models under licences; keep local audio/weights outside the
   repository (see `docs/DATASETS.md`, `docs/MODEL_ACQUISITION.md`).
2. Reconstruct/obtain the frozen H5 encoder: residual block-Hadamard rotation
   (`src/rotation/`), symmetric INT8 weights + UINT8 residual ramp/masks and merged rank-4
   correction (`configs/merged_rank4_w8a8.json`), verify active-network FP32 equivalence
   (~1e-6) and graph contract (3 inputs / 1 output, 438 frames).
3. Compile with QAIRT 2.52 targeting soc93/htp68/vtcm2, fallback disabled; verify 1 EPContext
   partition / 0 CPU nodes; run the canonical exported ONNX recognition path
   (ORT_DISABLE_ALL encoder CPU reference; ORT_ENABLE_BASIC frozen cached decoder; greedy,
   EOS-aware, max_new=256, no penalties).
4. Evaluate on the defined cohorts with conventional WER/CER normalization; report pooled and
   Greek-only macro separately with paired 2,000-replicate bootstrap CIs (seeds 5124/5125/5126)
   and valid 10,000-swap paired sign-flip p-values (seeds 6124/6125/6126).
5. For physical claims, run the serialized board protocol (exclusive lock, one board process,
   strict QNN refusal/no CPU fallback, thermal 88 C safety ceiling, no live microphones);
   record raw tensors privately; publish only sanitized aggregates.
6. **Expected results to check against** are in `docs/EVIDENCE_INDEX.md` and
   `results/measurements/PUBLIC_EVIDENCE_INDEX.csv` (e.g. matched450 physical Basic
   11.8465/12.3851/3.6955%; G4 WER delta -0.0604 pp CI [-0.7857,+0.6386]; S256 tokens
   218/383; WP8 65.064 min 470/470). Exact reproduction requires identical artifacts, data
   splits, runtimes and board state; deviations must be reported, not tuned away.

## Clean extracted-tree verification

Recorded 2026-12-17 from a fresh extraction of `cohere_nano_public_research.zip` (release
v1.1.0) outside the source tree, using a fresh Python 3.12 virtual environment (details in the
private Phase 5.22 verification record; an external reader needs no private files):

- package installed offline (`--no-deps --no-build-isolation`) or run with `PYTHONPATH=src`;
  **44/44 tests passed**; `examples/quickstart.py` `ok`; representative workflow `ok`;
  `verify_records.py` 46 checks / 0 failed; `verify_phase517_aggregates.py` 70 checks / 0 failed;
  secondary analysis and `analysis/padding/scripts/reproduce_padding_analysis.py --check`
  passed (including the synthetic cluster fixture); 7 public tables, 8 benchmark figures and
  21 padding figure files regenerated into temporary directories; `bash scripts/check_all.sh`
  passed; the preprint source extracted from `paper/preprint_source/` rebuilt the PDF
  byte-identically with Tectonic 0.17.0 under `SOURCE_DATE_EPOCH=1797465600`; version metadata
  reported 1.1.0;
- no audio, model weights, raw predictions, private paths, credentials, proprietary binaries
  or speaker-cluster labels are present; privacy scans of text/JSON/CSV and PDF metadata find
  no private home/mount/temp paths, hostnames/IPs or secrets.

## Historical recorded clean-env evidence (Phase 5.17 snapshot)

`results/measurements/clean_env_verification.json` records the earlier Phase 5.17 clean-env
check for the 232-file snapshot (28 tests, workflow, verify_records 39 checks, 8 figures
regenerated) and has been retained as history; the current curated tree has additional files
and tests as described above. `results/measurements/reproduction_workflow_result.json` is the
saved output of the representative workflow.
