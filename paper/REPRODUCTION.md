# Reproducing the manuscript and supporting aggregates

Build from `paper/` with a LaTeX/BibTeX toolchain supporting `natbib` and
`\graphicspath{{figures/}}` (publicly built with Tectonic and
`SOURCE_DATE_EPOCH=1797580311`):

```bash
cd paper
SOURCE_DATE_EPOCH=1797580311 tectonic main.tex
SOURCE_DATE_EPOCH=1797580311 tectonic supplementary.tex
```

Both sources use relative figure paths. Public-safe aggregate tables are under
`../results/phase5_24/`, `../results/phase5_25/`, `../results/phase5_26/` and
`../results/phase5_27/`; verify and regenerate public data figures with:

```bash
python analysis/phase5_27/scripts/verify_public_evidence.py
python analysis/phase5_27/scripts/regenerate_public_figure.py --out-dir /tmp/cohere_nano_p527_figures
python analysis/phase5_26/scripts/verify_public_evidence.py
python analysis/phase5_26/scripts/regenerate_public_figures.py --out-dir /tmp/cohere_nano_p526_figures
```

Full physical replay (Level 3) requires datasets, private quantized artifacts, proprietary
QAIRT/QNN tooling and a physical board; see `../REPRODUCIBILITY.md`.
