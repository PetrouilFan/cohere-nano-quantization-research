# Final preprint and supplementary material (v1.3.1)

This directory contains the final corrected manuscript (`preprint.pdf`; 10 pages total
including references), supplementary material (`supplementary.pdf`; 6 pages), complete LaTeX
source (`main.tex`, `sections/`, `supplementary.tex`), `references.bib`, final figures and the
claim-evidence matrices (`CLAIM_EVIDENCE_MATRIX_v1_3_1.csv`, with v1.3.0 preserved). Earlier
matrices and the historical 85-page technical report (`technical_report.pdf`) remain preserved
for provenance. The earlier v1.1.1 manuscript is under `../historical/preprint_v1_1_1/`.

Title: *Rare Decoder Failures and Numerical Fidelity in Quantized ASR Deployment: A Physical NPU
Case Study*. Author: Petros Fanioudakis.

The v1.3.1 correction restores the evaluation-only failure-excluded selection analysis, adds an
exploratory post hoc failure-aware hidden-relative-L2 baseline, improves dataset-specific and
mechanistic interpretation, restores bounded repetition-safeguard evidence, adds focused related
work, removes process notes from bibliography entries, explains the 50.5% versus 55.35% bootstrap
distinction, demotes the Gaussian design illustration to the supplement, and corrects the cost
figure to an explicit symlog axis. The main manuscript remains 10 pages including references with
3 figures and 3 tables.

Build from this directory with Tectonic and `SOURCE_DATE_EPOCH=1797580311`:

```bash
SOURCE_DATE_EPOCH=1797580311 tectonic main.tex
SOURCE_DATE_EPOCH=1797580311 tectonic supplementary.tex
```

Figures use relative paths under `figures/`. Public aggregates and figure data are in
`../results/phase5_27/`, `../results/phase5_26/`, `../results/phase5_25/` and
`../results/phase5_24/`; public tests and verifiers are in `../tests/`,
`../analysis/phase5_27/`, `../analysis/phase5_26/`, `../analysis/phase5_25/` and
`../analysis/phase5_24/`.
