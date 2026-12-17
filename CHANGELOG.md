# Changelog

## [1.0.1] — 2026-12-17

Documentation, reproducibility and scientific-presentation corrections to the 2026-12-17
public research release. **No model weights, tokenizer, processor configuration, ONNX graph,
external model data or toolkit binary changed. No new model inference, physical hardware
experiment, training or calibration was performed. Reported recognition/timing measurements
are unchanged; new retrospective secondary analyses are clearly labelled.**

### Added
- Canonical published-artifact registry (`results/published_artifacts.json`) with explicit
  separation of original benchmark artifacts, unpublished intermediate staging builds and
  final published v1.1.0 artifacts; offline and optional live validator
  (`benchmarks/verify_published_artifacts.py`).
- Plain-language artifact provenance explanation (`docs/ARTIFACT_PROVENANCE.md`) and
  provenance regression tests.
- Retrospective statistical analysis of existing measurements: paired outcome decomposition
  for the 96-recording deterministic-correction experiment, precision/detectable-effect
  analysis, error decomposition where per-recording records permit, and cross-runtime
  comparison limitations. See the analysis documents and reproduce from machine-readable
  aggregate/secondary outputs.
- `CHANGELOG.md`; expanded `REPRODUCIBILITY.md` with explicit self-contained, aggregate and
  full-reconstruction levels; clearer public repository navigation.
- Revised comprehensive technical report (new concise abstract, clarified narrative and
  limitations, redesigned tables, improved typography and revised figures). Full source and
  deterministic build instructions included.

### Changed
- Corrected historical artifact metadata in `results/measurements/verified_benchmark_records.json`:
  removed the ambiguous `v1_1_artifacts` key and ambiguous `storage.toolkit_wheel_bytes`
  field; retained historical measurements with explicit role/version/provenance labels.
  `results/tables/storage.csv` now distinguishes:
  - original public v1.0.0 toolkit 1.1.0 wheel: 1,983,714 B (`18acdb1a…`);
  - unpublished 2026-12-15 staging toolkit 1.2.0 builds: wheel 2,008,832 B (`5b7f18cb…`),
    sdist 2,003,713 B (`c20ae28d…`) — never published;
  - final published toolkit 1.2.0: wheel 2,028,460 B (`fa122f73…`), sdist 2,020,458 B
    (`fbc78246…`).
- Rewrote primary `README.md` in research-project order and plain-language terminology;
  moved dated Phase 5.14/5.17 status snapshots and historical decision/terminology records
  under `historical/`; preserved all historical evidence and links from amendment documents.
- Improved the practitioner-facing engineering article for non-ASR-specialist engineers.
- Added a private, owner-review-only focused academic manuscript and submission-readiness
  materials. These are **not** included in this public repository or release.

### Preserved
- Existing public tags: research `v1.0.0` (commit `ec5378c2…`) and Hugging Face model
  `v1.0.0` / `v1.1.0` remain untouched. No force-push or history rewrite.
- Frozen model/ONNX/toolkit binary bytes and existing release assets are unchanged.

## [1.0.0] — 2026-12-17

Initial public research release accompanying model repository v1.1.0 (toolkit 1.2.0):
curated code, configs, aggregate evidence, 32 tests, technical report and engineering
article. Published as a public technical report/preprint, not peer-reviewed.
