# Focused preprint source — *Padding-Aware Audit of a Deterministic W8A8 Conformer Correction on an Embedded NPU*

Author: Petros Fanioudakis. Date: 17 December 2026. This is the LaTeX source of the public
preprint released with research repository v1.1.1 and GitHub release asset
`cohere_nano_preprint_source.zip`.

## Contents

- `main.tex` — complete manuscript source
- `references_base.bib`, `references_additions.bib` — bibliography databases
- `figures/` — seven vector PDF figures (figure numbers match the captions)
- `BUILD.md` — build requirements and deterministic command

## Build

```bash
SOURCE_DATE_EPOCH=1797465600 tectonic main.tex
```

Requires Tectonic 0.17.0. Output: `main.pdf` (20 pages), byte-identical to `paper/preprint.pdf`
and to the GitHub release asset `cohere_nano_preprint.pdf` under the same toolchain.

## Status and licensing

Public preprint; this manuscript has not undergone formal peer review. No DOI is claimed. The
source is provided for transparent inspection and reproduction of the PDF. The manuscript
includes a concise AI Assistance Disclosure and contains no author affiliation, contact, ORCID,
funding, competing-interest or ethics declarations. Third-party cited works and the companion
datasets retain their own terms; see the repository `LICENSE`, `NOTICE` and `docs/DATASETS.md`.
