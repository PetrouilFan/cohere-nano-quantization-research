# Retrospective secondary analysis (existing measurements only)

This directory contains the **retrospective secondary analyses** added in research
release v1.0.1 (2026-12-17). They reuse existing Phase 5.17 paired measurements on 96
recordings (32 B32 + 64 C64; 72 Greek, 24 English; 38 speaker clusters). No new model
inference, training, calibration, quantization or hardware experiment was performed.

## What is here

| path | contents |
|---|---|
| `ANALYSIS_PLAN.md` | questions, pairing rules, eligibility and biases |
| `METHODS.md` | estimators, bootstrap/randomization protocol and seeds |
| `FINDINGS.md` | condensed findings and interpretation |
| `LIMITATIONS.md` | statistical and data limitations |
| `data/per_recording_derived_metrics_sanitized.csv` | 96-row sanitized derived table (no audio, tensors, raw text, speaker or source ids) |
| `results/*.json` | machine-readable aggregate results and validation records |
| `figures/*` | four derived figures (SVG + PNG) |
| `scripts/reproduce_secondary_analysis.py` | offline reproduction of aggregates, paired counts, canonical bootstrap CI and within-runtime rank correlation |

## Reproduce offline

```bash
python analysis/scripts/reproduce_secondary_analysis.py
pytest tests/test_secondary_analysis.py
```

The script requires only `numpy` and reads only the sanitized CSV. It does not access the
network. The private campaign scripts that recomputed per-recording edit counts from cached
decoder outputs are not needed to regenerate the aggregate tables; their source arrays and
raw transcripts remain private.

## Core findings

- Within a fixed runtime, per-recording numerical distance to the desktop x86 reference
  does **not** predict recognition WER: Spearman rho = -0.016 (cluster bootstrap CI
  [-0.228, +0.249], permutation p = 0.88) for frozen physical, and near zero for the G4
  and G2 variants. Exploratory measurements on one family of algorithms do not establish a
  universal law.
- Deterministic G4 improves numerical fidelity (raw-code MAE 7.757 -> 6.721, -13.4%;
  |bias| -69.4%; hidden rel-L2 0.4295 -> 0.3920) and improved numerical proximity on
  91/96 recordings, but WER changed by -0.0604 pp (paired bootstrap CI [-0.7857, +0.6386],
  sign-flip p = 1.0; speaker-cluster bootstrap CI [-0.8707, +0.8422]). 9 improved, 77 tied,
  10 regressed; 10 numerically improved recordings regressed in WER and 2 numerically
  worsened recordings improved. The experiment did not demonstrate recognition benefit.
- Non-significance is not equivalence: with n = 96 and observed paired SD = 3.65 pp, the
  design has an 80% minimum detectable effect near 1.0 pp (recording-level; ~1.27 pp
  speaker-cluster approximation), and only ~27% power for a true 0.50 pp gain.
- These are retrospective secondary analyses, not preregistered or independent
  confirmation; B32/C64 splits are historical and C64 fixtures have prior exposure.
