# Experiments

- `registry.json` maps historical experiment IDs and statuses to sanitized aggregate evidence in
  `results/` and docs.
- `reproduce_qdq_rotation_fixture.py` is the representative clean-environment workflow (QDQ ORT
  parity, Hadamard/FWHT equivalence, int8 quantization, merged rank-4 code correction,
  distillation sanity, metric aggregation).
- Candidate graphs, training scripts requiring private caches/data, and proprietary accelerator
  contexts are intentionally not included. See `EXPERIMENTS.md` and `LIMITATIONS.md`.
