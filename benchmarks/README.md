# Benchmarks and results regeneration

This directory contains reproducible aggregate tooling; no audio, transcripts or raw predictions.

| script | purpose |
|---|---|
| `build_tables.py` | writes CSV tables under `results/tables/` from `results/measurements/verified_benchmark_records.json` |
| `verify_records.py` | checks 39 internal consistency/arithmetic checks on verified benchmark records |
| `regenerate_figures.py` | regenerates the eight public-facing figures (PNG+SVG) from verified records into `results/figures/` |

```bash
python benchmarks/build_tables.py
python benchmarks/verify_records.py
python benchmarks/regenerate_figures.py --out-dir results/figures
```

Definitions: conventional corpus WER (NFC, lowercase, punctuation removed, accents/final sigma
preserved); Greek macro is the unweighted mean of per-domain WER on Greek-only sets; pooled is
total edits / total reference words; they are not interchangeable. Matched450 cohort is 450 clips
(150 each VoxForge, Common Voice 17, FLEURS; 3,788.53 s = 1.0524 h). Historical W8A8 reference
11.5430% is clearly labelled not distributed, as is the matched450 rotated W8A8 research
derivative (12.0642% Greek mean / 11.4683% pooled / CER 3.6139%; excluded from public v1.1.0).
Full tables and caveats: `docs/ENVIRONMENT.md`, `METHODOLOGY.md`, `LIMITATIONS.md`.
