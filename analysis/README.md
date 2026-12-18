# Retrospective secondary analysis and padding-aware audit

This directory contains retrospective analyses built from existing measurements on 96 paired
recordings (32 B32 + 64 C64; 72 Greek, 24 English; 1,657 reference words; 38 speaker clusters).
No new model inference, training, calibration, quantization or hardware experiment was
performed for these analyses.

## Padding-aware audit (added in release v1.1.0)

See [`padding/README.md`](padding/README.md) for the public-safe package, main findings,
four-level reproducibility classification, data dictionary, figures, reproduction scripts and
synthetic cluster fixture. In brief:

- The fixed `438 × 768` encoder tensor is 78.33% padded tail positions excluded before decoding.
- **G4** reduces full-tensor MAE 7.757 → 6.721 codes (13.35%), but **94.19%** of that reduction
  is from padded positions; recording-equal valid-frame MAE improves **7.76%** (6.067 → 5.596;
  67/96 improved, 29/96 worsened; pooled 4.68%, cluster-equal 4.49%).
- **G2** shows a cancellation: full-tensor MAE slightly improves while valid-frame MAE worsens
  (6.067 → 6.223; 52/96 worsen).
- **Recognition:** pooled ΔWER −0.0604 pp; canonical CI [−0.7857, +0.6386]; cluster CI
  [−0.8707, +0.8422]; 9/77/10 improved/tied/regressed; recording-equal mean +0.439 pp against
  G4; exact sign-flip p = 1.0 by odd parity. No demonstrated benefit and no equivalence claim.
- The final attention mask has zero quantized invalid-key probability in 32,640 probe rows and
  71 physical block-0 fixtures; Softmax output encoding is the larger measured distortion.
- The detailed per-recording table with speaker-cluster labels is withheld to limit speaker-
  linkage risk. Public reproduction uses the previously published v1.0.2 sanitized table
  (no cluster labels), verified aggregate records and a synthetic cluster fixture.

## Companion retrospective analysis (release v1.0.1, qualified in v1.1.0)

| path | contents |
|---|---|
| `ANALYSIS_PLAN.md` | questions, pairing rules, eligibility and biases |
| `METHODS.md` | estimators, bootstrap/randomization protocol and seeds |
| `FINDINGS.md` | condensed findings and interpretation (read together with `padding/PUBLIC_RESULTS.md`) |
| `LIMITATIONS.md` | statistical and data limitations |
| `data/per_recording_derived_metrics_sanitized.csv` | 96-row previously published sanitized derived table (no audio, tensors, raw text, speaker or source ids) |
| `results/*.json` | machine-readable aggregate results and validation records |
| `figures/*` | four derived figures (SVG + PNG) |
| `scripts/reproduce_secondary_analysis.py` | offline reproduction of aggregates, paired counts, canonical bootstrap CI and within-runtime rank correlation |

```bash
python analysis/scripts/reproduce_secondary_analysis.py
pytest tests/test_secondary_analysis.py
python analysis/padding/scripts/reproduce_padding_analysis.py --check
```

## Scope

These are retrospective secondary analyses, not preregistered or independent confirmation; B32
and C64 are historical reused splits and C64 has prior exposure. Full-tensor MAE is a
padding-weighted hybrid and is qualified throughout by the padding-aware results. Pooled and
recording-equal WER point estimates have opposite signs. Non-significance is not equivalence,
and near-zero rank associations do not establish that numerical error is generally irrelevant.


## Phase 5.26 public analysis utilities (release v1.3.0)

See [`phase5_26/README.md`](phase5_26/README.md) and [`phase5_26/DATA_DICTIONARY.md`](phase5_26/DATA_DICTIONARY.md).
The CPU-only verifier validates public-safe aggregates and privacy constraints; the figure
regeneration script rebuilds the four main figures from public figure data. Full per-recording
bootstrap computation requires private evidence.

## Phase 5.27 public analysis utilities (release v1.3.1)

See [`phase5_27/README.md`](phase5_27/README.md) and [`phase5_27/DATA_DICTIONARY.md`](phase5_27/DATA_DICTIONARY.md).
The CPU-only verifier validates restored failure-excluded selection sensitivity, exploratory
failure-aware selector aggregates, dataset decomposition, repetition-safeguard summary and privacy;
the selector module provides the deterministic rule; the figure regeneration script rebuilds the
corrected Figure 3 from public figure data. Full per-recording replay requires private evidence.
