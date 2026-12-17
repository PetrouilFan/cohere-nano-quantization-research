# Academic preprint and comprehensive technical report

This directory contains two distinct public documents and their reproducible sources:

| document | files | status |
|---|---|---|
| **Focused academic preprint** — *Padding-Aware Audit of a Deterministic W8A8 Conformer Correction on an Embedded NPU* | `preprint.pdf` (20 pages), `preprint_source/` (LaTeX, bibliography and figure PDFs), `preprint_figures/` (7 PDF figures) | Public preprint released with research repository v1.1.1 (2026-12-17); **not peer-reviewed**. |
| **Comprehensive technical report** — *From Quantization Fidelity to Recognition Quality: An Empirical Study of W8A8 Conformer Deployment on Embedded Accelerators* (Greek-adapted Cohere Transcribe 2.0 Nano case study) | `technical_report.pdf` (85 pages), `main.tex`, `sections/`, `appendices/`, `tables/`, `figures/`, `references.bib` | Public technical report/preprint revised for repository v1.0.1 and carried unchanged into v1.1.1; **not peer-reviewed**. |

**Author:** Petros Fanioudakis. No DOI, venue acceptance or peer review is claimed for either
document.

## Build the focused preprint

Requirements: Tectonic 0.17.0 and network access (for the TeX bundle on first use); no other
LaTeX installation is required.

```bash
cd paper/preprint_source
SOURCE_DATE_EPOCH=1797465600 tectonic main.tex
```

The source archive/folder contains `main.tex`, `references_base.bib`, `references_additions.bib`,
the seven required figure PDFs in `figures/`, `BUILD.md` and `README.md`. The build is
deterministic under the fixed epoch and produces `main.pdf`; the released `paper/preprint.pdf`
is that built PDF. See `preprint_source/BUILD.md` for details and dependency notes.

## Build the comprehensive technical report

```bash
# from a fresh copy of paper/ with the project's deterministic settings
SOURCE_DATE_EPOCH=1797465600 tectonic main.tex
cp main.pdf technical_report.pdf
```

Built with Tectonic 0.17.0; fresh builds are byte-identical under the fixed epoch. The report
predates the focused preprint and is not rewritten by v1.1.1; the padding-aware audit and
corrected limitations are presented in the preprint and `analysis/padding/`.

## Navigation and provenance

- `preprint_source/` — editable LaTeX source of the focused preprint only.
- `preprint_figures/` — the seven preprint figure PDFs (same bytes as
  `analysis/padding/figures/*.pdf`); SVG and 300-dpi PNG versions are in
  `analysis/padding/figures/`.
- `technical_report.pdf` and its source files — comprehensive engineering report.
- `DATA_AVAILABILITY.md` — data and code availability for the public research release.
- `CLAIM_EVIDENCE_MATRIX.csv` — claim–evidence mapping for the comprehensive report.
- `TYPOGRAPHY_AUDIT.md`, `VERSION_HISTORY.md` — technical-report typography and revision record.
