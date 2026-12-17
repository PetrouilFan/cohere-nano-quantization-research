# Padding-aware numerical audit (public-safe package)

This directory contains the public-safe reproducibility package for a retrospective audit of
the existing 96 paired recordings (32 B32 + 64 C64; 72 Greek, 24 English; 1,657 reference
words; 38 speaker clusters). No new inference, training, quantization, compilation or physical
hardware experiment was performed for this package. Raw tensors, audio, transcripts, private
graphs and the original-to-opaque speaker-cluster mapping remain private.

## Main findings

The fixed `438 × 768` encoder tensor contains 42,048 positions across 96 recordings: 9,113
(21.67%) valid frames reach the decoder and 32,935 (78.33%) are computed padded-tail positions
discarded before decoding.

- **G4 full-tensor gain is mostly padding.** The combined deterministic correction G4 lowers
  full-tensor raw-code MAE from 7.757 to 6.721 codes (13.35%). Decomposing the exact identity,
  **94.19%** of the reduction comes from padded positions and **5.81%** from valid frames.
  On valid frames, G4 improves recording-equal MAE from 6.067 to 5.596 codes (**7.76%**;
  67/96 recordings improve, 29/96 worsen; pooled frame-weighted 4.68%, speaker-cluster-equal
  4.49%). Hidden valid relative L2 falls from 0.4295 to 0.3920.
- **G2 shows a metric sign reversal.** G2 appears to improve full-tensor MAE slightly
  (7.757 → 7.727; 45/96 improved), but its decomposition is a cancellation: padded contribution
  +0.0611 codes and valid contribution −0.0312 codes. Valid MAE worsens from 6.067 to 6.223
  (52/96 worsen) and hidden valid relative L2 worsens to 0.4354.
- **Recognition shows no demonstrated benefit.** G4 versus frozen physical changes pooled WER
  from 7.3024% to 7.2420% (Δ −0.0604 pp), with canonical paired-bootstrap 95% CI
  [−0.7857, +0.6386], speaker-cluster bootstrap CI [−0.8707, +0.8422], exact sign-flip
  p = 1.0 (odd parity; 25 total absolute edit changes, net −1) and 9 improved / 77 tied / 10
  regressed recordings. The unweighted recording-equal mean moves +0.439 pp against G4.
  Non-significance is not equivalence.
- **Attention mask scope.** The final mask yields zero quantized invalid-key probability across
  all 32,640 desktop probe rows and 71 physical block-0 fixtures. The larger valid-position
  distortion is the lossy Softmax output encoding (mean total variation 0.056; clipped mass
  2.54%), motivating G2. Full 24-block physical attention internals were not collected.

## What is public and what is withheld

| reproducibility category | contents in this package |
|---|---|
| **1. Fully reproducible from public numerical evidence** | `analysis/data/per_recording_derived_metrics_sanitized.csv` (previously published in release v1.0.2; 96 rows × 81 columns, **no speaker-cluster labels**) supports recomputation of region MAE, paired recognition counts, the exact full/valid/padded decomposition (up to the CSV's 8-decimal rounding), recording/language/duration/valid-frame weighting shares, leave-one-recording and leave-one-dataset shares, canonical WER and Greek-macro bootstrap intervals, the exact sign-flip statistic and per-recording aggregate summaries. The script `scripts/reproduce_padding_analysis.py` performs these calculations. |
| **2. Reproducible from public aggregate statistics** | Speaker-equal weighting, the real-cohort speaker-cluster bootstrap CI and leave-one-speaker-cluster-out ranges are stored as verified aggregate outputs in `results/padding_decomposition.json` and `results/recognition_statistical_validation.json`. They cannot be recomputed from public rows because per-recording speaker-cluster labels are withheld. The aggregate files contain ranges and the largest-cluster size/removal delta without cluster labels or per-recording identifiers. |
| **3. Demonstrated by public synthetic fixtures** | `synthetic/cluster_bootstrap_fixture.csv` is a 24-row, 11-cluster **synthetic** table that validates the public cluster-bootstrap and leave-one-cluster-out implementation. `synthetic/EXPECTED_RESULTS.json` records the deterministic expected result. It contains no real data and is not experimental evidence. |
| **4. Dependent on private measurement records** | Raw audio/transcripts/tensors, serialized encoder inputs, private graph binaries and QNN contexts, vendor runtimes, private W8A8 weights, the original-to-opaque speaker mapping, the detailed cluster-labelled per-recording table (`valid_frame_metrics.csv`, withheld), per-cluster identifiers and pooled reference-character totals for CER are not redistributed. Exact physical inference and cluster-specific statistics cannot be reconstructed from this repository alone. |

The detailed per-recording table with opaque speaker-cluster labels prepared during the audit
is **not published** to avoid material speaker-linkage risk. The original-to-anonymous mapping
is never published. Existing public v1.0.2 records are not removed or rewritten.

## Files

| path | contents |
|---|---|
| `results/padding_decomposition.json` | Exact decomposition by weighting, metric and pair; sensitivity ranges; cancellation summary; public-release note |
| `results/metric_aggregates.csv` | Recording-equal region aggregates for every system, region and metric |
| `results/padding_distribution.json`, `results/padding_distribution_groups.csv` | Padding geometry and dataset/language/split summaries |
| `results/padding_dependence.json`, `results/correlation_summary.csv` | Padding-vs-error and region-dependence rank associations |
| `results/recognition_relevance.json` | Within-runtime numerical-vs-recognition associations and region correlations |
| `results/recognition_statistical_validation.json` | Canonical/high-replication/cluster bootstrap, exact sign-flip, range-only sensitivity, partial correlations, exploratory models, precision |
| `results/per_channel_summary.json`, `results/boundary_summary.json` | Channel profile and valid/padded boundary profiles |
| `results/initializer_diff_summary.csv` | Public-safe initializer-level diff summary: 48 G2 rows (24 softmax scale + 24 zero-point) and 360 G4 rows (312 convolution biases + 48 softmax quantizer edits) |
| `results/intervention_provenance.json` | Public-safe full graph and compiled-context SHA-256 hashes, initializer edit counts and unchanged-contract summary for frozen/G2/G4 |
| `figures/` | Seven figures in vector PDF, SVG and 300-dpi PNG (`fig1`–`fig7`); figure numbers match the preprint captions |
| `scripts/reproduce_padding_analysis.py` | Offline reproduction script for public aggregates, exact sign-flip and canonical bootstraps, plus synthetic cluster-fixture validation |
| `scripts/make_padding_figures.py` | Reproducible plotting script using only the public v1.0.2 derived table and sanitized aggregate results; writes PDF/SVG/300-dpi PNG |
| `synthetic/` | Synthetic 24-row cluster fixture, expected results and README (validation only, not evidence) |
| `DATA_DICTIONARY.md` | Column and JSON schema notes for the public inputs and outputs |

## Reproduce offline

From the repository root (Python ≥ 3.10, NumPy; figure regeneration additionally needs
pandas and matplotlib):

```bash
python analysis/padding/scripts/reproduce_padding_analysis.py --check
python analysis/padding/scripts/make_padding_figures.py --out-dir /tmp/cohere_padding_figures
pytest -q tests/test_padding_analysis.py
```

`--check` recomputes the public aggregates and compares them with the stored sanitized results
and the synthetic fixture; expected final line:
`padding reproduction OK (public-safe inputs + synthetic cluster fixture)`.

## Scope and limitations

These are retrospective secondary analyses on reused historical splits (C64 has prior exposure;
STOMA shares speakers with adaptation). The cohort has 96 recordings from 38 speaker clusters:
25 singletons, 13 non-singleton clusters of sizes 15, 9, 7, 6, 6, 5, 5, 4, 4, 3, 3, 2 and 2,
and 9 clusters spanning B32/C64. Leave-one-recording and leave-one-cluster analyses can change
the sign of the small WER point estimate. The study is underpowered for sub-percentage-point
effects (80% minimum detectable effect approximately 1.0–1.3 pp). The regional decomposition is
algebraic and exact; it does not by itself establish a causal mechanism for the correction.
This is an applied evaluation audit with a practical methodological diagnostic, not a new
quantization method or a universal quantization theorem.
