# Comprehensive technical report (revised for research release v1.0.1, 2026-12-17)

**Title:** *From Quantization Fidelity to Recognition Quality: An Empirical Study of W8A8 Conformer Deployment on Embedded Accelerators* — with the Greek-adapted Cohere Transcribe 2.0 Nano case study and negative adaptation results.

**Author:** Petros Fanioudakis. No institutional affiliation, funding, DOI or peer review is claimed. This is a public technical report/reference document released with research release v1.0.1; it has not been peer-reviewed or accepted at a venue.

## Deliverables in this directory

| file | contents |
|---|---|
| `main.tex` | LaTeX master (10 pt article, natbib; abstract, sections, appendices) |
| `technical_report.pdf` | Revised compiled report: **85 pages**, deterministic two-build verification, tables/captions at 8 pt minimum, 0 unresolved references |
| `sections/`, `appendices/`, `tables/`, `figures/` | Editable LaTeX sections, appendices, tables and figure sources |
| `references.bib` | Bibliography (citations resolve in the build) |
| `ABSTRACT.txt` | Revised abstract text (200–250 word target) |
| `TYPOGRAPHY_AUDIT.md` | Typography measurements, table redesign and inherited figure exception |
| `VERSION_HISTORY.md` | Version 1.0.0 (74 pp) to v1.0.1 (85 pp) changes |
| `DATA_AVAILABILITY.md`, `REPRODUCTION.md`, `BUILD.md` | Data availability, reproduction levels and deterministic build instructions |
| `CLAIM_EVIDENCE_MATRIX.csv` | Claim–evidence mapping |

## What changed in the revision

- New 232-word abstract and removal of internal project-management/agent terminology from the scientific narrative.
- New chapter on retrospective secondary analyses using existing G4/frozen paired measurements (96 recordings, 38 speaker clusters): paired outcome table, within-runtime multidimensional correlations, precision/detectable-effect analysis, error decomposition and a clearly labelled subsequent 180-minute packaged-service validation.
- G4 hidden-state relative L2 corrected to **0.3920** (from a 4-decimal rounding slip 0.3921 in v1.0.0).
- Tables redesigned (landscape/tabularx/split columns, 8 pt minimum table/caption text; no resizebox); body text 10 pt. Multi-panel inherited figures still contain small embedded labels and are listed as an explicit exception in `TYPOGRAPHY_AUDIT.md`.
- Claims narrowed where the evidence does not establish non-inferiority, causal operator localization or universal numerical behaviour.
- Transparent AI-assistance disclosure and explicit limitations/data availability.

## Build

```bash
# from a fresh copy of paper/ with the project's deterministic settings
SOURCE_DATE_EPOCH=1797465600 tectonic main.tex
cp main.pdf technical_report.pdf
```

Built with Tectonic 0.17.0; fresh builds are byte-identical under the fixed epoch. The full public repository root is the parent directory; the revised report is also released as a GitHub release asset with its source archive and SHA-256 checksums.
