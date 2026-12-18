# Phase 5.25 public analysis package

This directory contains public-safe aggregate evidence and reproduction tooling for the final
manuscript release (v1.2.0). It adds paired Softmax intervention aggregates, failure-sensitive
rank-correlation aggregates, oracle/uncertainty audit tables, and public-safe figure data to the
existing Phase 5.24 public package. No raw audio, transcripts, tokens, private speaker mappings,
private quantized weights, compiled accelerator contexts or proprietary binaries are present.

## Commands

From the repository root (CPU-only, no private inputs):

```bash
python analysis/phase5_25/scripts/verify_public_evidence.py
python analysis/phase5_25/scripts/regenerate_public_figures.py --out-dir /tmp/cohere_nano_p525_figures
```

The verifier checks manifest SHA-256 hashes, numeric aggregates, uncertainty flags and privacy
constraints. The figure script regenerates the public data figures (Figures 2-7, S1, S2 of the
manuscript/supplement) from CSV data in `results/phase5_25/figure_data/`. Figure 1 is a static
system/workflow schematic and is not regenerated from numerical data. The full measured
experiment (Level 3) requires external datasets, private quantized artifacts, proprietary
QAIRT/QNN tooling and a physical board.
