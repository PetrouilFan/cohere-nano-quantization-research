# Final preprint and supplementary material (v1.2.1)

This directory contains the final manuscript (`preprint.pdf`), supplementary material
(`supplementary.pdf`), complete LaTeX source (`main.tex`, `sections/`, `supplementary.tex`),
references, figure files and the final claim-evidence matrix (`CLAIM_EVIDENCE_MATRIX_FINAL.csv`;
`CLAIM_EVIDENCE_MATRIX.csv` is the preserved earlier phase matrix referenced by historical tests). The previous v1.1.1 manuscript is preserved under `../historical/preprint_v1_1_1/`; the
comprehensive 85-page historical engineering report (v1.1.1) remains `technical_report.pdf` for
provenance and should be read with `../docs/EVIDENCE_ERRATA.md` where earlier framing is superseded
by this final preprint.

The preprint is a public academic preprint and has not undergone formal peer review. Its final
analyses include:
- the controlled 12-candidate physical W8A8 embedded-NPU cohort on 2,048 Greek/English recordings;
- the reference-transcript-free configuration-selection experiment with paired speaker-clustered
  uncertainty, predictive vs mean-over-draw intervals and per-fold plus fixed global oracle
  comparators;
- failure-sensitive configuration-level rank agreement across 12 related conditions, with
  matched exclusion, bootstrap uncertainty and influence analysis;
- the paired Softmax intervention analysis showing that Corr (1/256-lattice encoding, historically
  labelled "corrected") changes can worsen agreement with the frozen Orig-Softmax QDQ reference
  while complete-cohort recognition point estimates improve slightly, with the gain shrinking after
  common failure exclusion;
- corrected cost accounting, CER reporting, provenance/label-path separation disclosure and
  failure-sensitivity qualifications.

Build from this directory with a LaTeX/BibTeX toolchain (for example
`tectonic -X compile main.tex` and `tectonic -X compile supplementary.tex`). Figures use relative
paths under `figures/`. Public aggregate tables and figure data supporting the manuscript are in
`../results/phase5_25/` and `../results/phase5_24/`. Public tests and verifiers are in `../tests/`
and `../analysis/phase5_25/`.
