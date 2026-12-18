# Reproducibility guide (v1.3.1)

This repository distinguishes three reproduction levels.

## Level 1 — CPU-only, no private artifacts

Run the synthetic quickstart and full public test suite from a clean clone:

```bash
python -m pip install -e ".[test]"
python -m pytest -q
python examples/quickstart.py
bash scripts/check_all.sh
```

These checks exercise synthetic QDQ/rotation/quantization fixtures, public aggregate verifiers,
privacy constraints, failure-aware selector logic and selection label-separation tests. They
require no speech data, private weights, compiled accelerator contexts or proprietary SDKs.

## Level 2 — Public aggregate and figure verification

Public-safe aggregates live in `results/phase5_24/`, `results/phase5_25/`,
`results/phase5_26/` and `results/phase5_27/`:

- Phase 5.24 package: 12-candidate numerical/recognition endpoints, runtime and effective
  distinctness, selection results/stability/frequencies/costs/sensitivity/duration, sanitized
  failure-influence table, regret summary, figure data, manifest/checksums.
- Phase 5.25 package: paired Softmax intervention aggregates, matched failure-sensitive rank
  correlations and bootstrap uncertainty, influence summaries, oracle/pairwise uncertainty audits,
  cost accounting, CER audit, claim matrix, figure data, manifest/checksums.
- Phase 5.26 package: all 66 paired candidate WER contrasts, cluster-bootstrap and multiplicity
  summaries, bootstrap winner frequencies, dataset-specific and dataset-balanced aggregates,
  failure-exclusion sensitivity, failure synthesis with opaque case labels, calibration-budget
  summaries, historical selection-power design-illustration tables, figure data, manifest/checksums.
- Phase 5.27 package: restored evaluation-only failure-excluded selection sensitivity, exploratory
  failure-aware hidden-relative-L2 baseline aggregates and calibration-event exposure, dataset-level
  decomposition, restored offline repetition-safeguard summary, corrected Figure 3 data,
  manifest/checksums and CPU-only verifier/figure-regeneration scripts.

Run the verifiers and regenerate public data figures:

```bash
python analysis/phase5_24/scripts/verify_public_evidence.py
python analysis/phase5_25/scripts/verify_public_evidence.py
python analysis/phase5_25/scripts/regenerate_public_figures.py --out-dir /tmp/cohere_nano_p525_figures
python analysis/phase5_26/scripts/verify_public_evidence.py
python analysis/phase5_26/scripts/regenerate_public_figures.py --out-dir /tmp/cohere_nano_p526_figures
python analysis/phase5_27/scripts/verify_public_evidence.py
python analysis/phase5_27/scripts/regenerate_public_figure.py --out-dir /tmp/cohere_nano_p527_figures
bash scripts/check_all.sh
```

Level 2 checks aggregate numbers, manifest hashes and public figure data; it cannot recreate
recording-level confidence intervals, bootstrap replicates or physical measurements without private
records. Public figure-regeneration scripts produce data-equivalent plots, not byte-identical
manuscript vectors. The preprint source can be rebuilt with Tectonic and
`SOURCE_DATE_EPOCH=1797580311` using `paper/main.tex` and `paper/supplementary.tex`.

## Level 3 — Full measured physical replay (not public)

Requires external speech datasets (Common Voice 17 Greek, VoxForge Greek, LibriSpeech dev-clean),
the adapted model and private quantized artifacts, proprietary Qualcomm QAIRT 2.52 / QNN 2.8
tooling and a physical Dragon Q6A board. Raw audio, human transcripts, private speaker mappings,
recording-linked token trajectories, private weights, compiled contexts, credentials and private
absolute paths are withheld. Full private scripts/logs/evidence are preserved in the private
research archive. See `analysis/phase5_24/README.md`, `analysis/phase5_25/README.md`,
`analysis/phase5_26/README.md`, `analysis/phase5_27/README.md` and `paper/preprint.pdf`.
