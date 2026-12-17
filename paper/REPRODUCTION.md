# Reproduction guide (public part)

1. Clone `PetrouilFan/cohere-nano-quantization-research` at tag `v1.0.1`.
2. Build this report from `paper/` with Tectonic as in `BUILD.md`.
3. Run `python -m pytest` (public unit tests) and `scripts/check_all.sh` (record, aggregate,
   table and figure regeneration checks).
4. Run `python analysis/reproduce_secondary_analysis.py` to reproduce the retrospective
   aggregate tables/correlations from the sanitized per-recording numeric CSV; output is written
   under `analysis/reproduced/` and compared with checked-in aggregate results.
5. Generate figures/tables with `benchmarks/build_tables.py` and the analysis script as
   documented. No network access is required for ordinary tests; the provenance verifier has an
   optional `--remote` flag for live Hugging Face metadata checks.
6. Level 3 reproduction of the original physical hardware measurements is not possible from
   public artifacts because raw private deployment/board evidence is not redistributed.
