# Final preprint and supplementary material (v1.3.0)

This directory contains the final manuscript (`preprint.pdf`; 10 pages total, 8 scientific-body
pages), supplementary material (`supplementary.pdf`; 5 pages), complete LaTeX source
(`main.tex`, `sections/`, `supplementary.tex`), `references.bib`, final figures and the
claim-evidence matrix (`CLAIM_EVIDENCE_MATRIX_v1_3_0.csv`). Earlier matrices and the historical
85-page technical report (`technical_report.pdf`) remain preserved for provenance. The earlier
v1.1.1 manuscript is under `../historical/preprint_v1_1_1/`.

Title: *Rare Decoder Failures and Numerical Fidelity in Quantized ASR Deployment: A Physical NPU
Case Study*. Author: Petros Fanioudakis.

The manuscript focuses on three contributions: candidate distinguishability under finite
cluster-aware uncertainty and multiplicity, rare deterministic decoder failures and their
aggregate influence, and selection cost versus evidence. The previous 18-page structure and
extended sensitivity analyses are preserved in the supplement, public results/technical records
and earlier releases.

Build from this directory with Tectonic and `SOURCE_DATE_EPOCH=1797580311`:

```bash
SOURCE_DATE_EPOCH=1797580311 tectonic main.tex
SOURCE_DATE_EPOCH=1797580311 tectonic supplementary.tex
```

Figures use relative paths under `figures/`. Public aggregates and figure data are in
`../results/phase5_26/`, `../results/phase5_25/` and `../results/phase5_24/`; public tests and
verifiers are in `../tests/`, `../analysis/phase5_26/`, `../analysis/phase5_25/` and
`../analysis/phase5_24/`.
