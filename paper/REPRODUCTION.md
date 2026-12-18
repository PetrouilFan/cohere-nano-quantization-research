# Reproducing the manuscript and supporting aggregates

Build from `paper/` with a LaTeX/BibTeX toolchain supporting `natbib` and
`\graphicspath{{figures/}}` (publicly built with Tectonic):

```bash
tectonic -X compile main.tex
tectonic -X compile supplementary.tex
```

Both sources use relative figure paths. Public-safe aggregate tables are under
`../results/phase5_24/` and `../results/phase5_25/`; regenerate public data figures with:

```bash
python ../analysis/phase5_25/scripts/regenerate_public_figures.py --out-dir /tmp/cohere_nano_p525_figures
```

Figure 1 is a static schematic. Full physical replay (Level 3) requires datasets, private
quantized artifacts, proprietary QAIRT/QNN tooling and a physical board; see
`../REPRODUCIBILITY.md`.
