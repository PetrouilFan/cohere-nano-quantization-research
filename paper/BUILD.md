# Build instructions (comprehensive technical report)

Requirements: Tectonic 0.17.0 (project-local binary `control/tools/tectonic`) and network access
on first run for the TeX bundle; no other system TeX installation is required. Source uses only
standard LaTeX packages (article, geometry, fontenc, lmodern, amsmath, graphicx, booktabs,
longtable, array, tabularx, pdflscape, caption, natbib, xcolor, hyperref, microtype).

From a fresh copy of this `paper/` directory:

```bash
SOURCE_DATE_EPOCH=1797465600 /path/to/tectonic main.tex
# output: main.pdf; copy to technical_report.pdf
```

Two independent fresh builds with `SOURCE_DATE_EPOCH=1797465600` produce byte-identical PDFs
(SHA-256 `5cdae8ffc84b0845b0f9c53d39ef8a9d75d80ca238a93c80b94ec4bca61ce949`,
1,212,703 bytes, 85 pages). Without a fixed `SOURCE_DATE_EPOCH`, only PDF timestamp metadata may
differ. Build exits 0 with zero unresolved references and zero overfull boxes; benign underfull
hbox warnings remain in some narrow table cells.

Contents: `main.tex`, `sections/`, `appendices/`, `tables/`, `figures/` (including revised
secondary-analysis figures), `references.bib`, `CLAIM_EVIDENCE_MATRIX.csv`, `ABSTRACT.txt`,
`TYPOGRAPHY_AUDIT.md`, `VERSION_HISTORY.md`, `DATA_AVAILABILITY.md`, `REPRODUCTION.md`.
