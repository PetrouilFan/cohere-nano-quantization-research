# Changelog

## [1.1.0] — 2026-12-17 (published)

Padding-aware scientific release and public preprint publication. **No model weights,
tokenizer, processor configuration, ONNX graph, external model data or toolkit binary
changed; no new inference, hardware experiment, training or calibration was performed.**
All reported measurements are retrospective analyses of existing records. Historical tags,
release assets and frozen model/toolkit artifacts remain untouched.

### Added
- Focused academic preprint `paper/preprint.pdf` (20 pages, 7 figures, 6 tables, 58
  references) with complete LaTeX source in `paper/preprint_source/` and figure PDFs in
  `paper/preprint_figures/`.
- Public-safe `analysis/padding/` package: sanitized aggregate results
  (`padding_decomposition.json`, `metric_aggregates.csv`, padding distribution/dependence/
  relevance and statistical-validation JSON/CSV, per-channel and boundary summaries),
  public-safe `initializer_diff_summary.csv` (48 G2 + 360 G4 initializer edits), seven
  publication figures as PDF/SVG/300-dpi PNG, `scripts/reproduce_padding_analysis.py --check`
  (reads the previously published v1.0.2 sanitized table, no speaker-cluster labels),
  `scripts/make_padding_figures.py`, `README.md`, `DATA_DICTIONARY.md`, `PUBLIC_RESULTS.md`
  and a labelled 24-row **synthetic** cluster fixture in `synthetic/` that validates the
  cluster-bootstrap/leave-one-cluster-out implementation.
- `tests/test_padding_analysis.py`: four public-safe tests covering exclusion of
  cluster-labelled records/no identifier leakage, reproduction against stored sanitized
  results and the synthetic fixture, aggregate sanitization, and figure existence/
  regeneration (full suite: 44 passed offline).
- Release documentation: rewritten README, updated `paper/README.md`,
  `paper/DATA_AVAILABILITY.md`, `REPRODUCIBILITY.md`, `analysis/README.md` and a v1.1.0
  padding-aware note in `docs/ENGINEERING_ARTICLE.md`.

### Changed
- **Version metadata:** `pyproject.toml` and `CITATION.cff` report **1.1.0** consistently
  (previously 1.0.1 at the v1.0.2 tag); `CITATION.cff` adds a preferred preprint citation.
- **Padding-aware qualification of full-tensor numerical results:** 94.19% of G4's apparent
  full-tensor MAE reduction comes from padded positions excluded before decoding; valid-frame
  MAE improves 7.76% recording-equal (4.68% pooled, 4.49% speaker-cluster-equal). G2's slight
  full-tensor gain is a cancellation with valid-frame worsening (6.067 → 6.223). Full-tensor
  results remain reported as full-tensor and are qualified in README, the preprint,
  `analysis/README.md`, `REPRODUCIBILITY.md` and `analysis/padding/PUBLIC_RESULTS.md`.
- **Recognition and uncertainty language:** pooled ΔWER −0.0604 pp and recording-equal
  +0.439 pp, cluster CI [−0.8707, +0.8422], leave-one-out/cluster sign sensitivity, parity
  explanation of exact sign-flip p = 1.0, and non-equivalence caution.
- **Attention-mask scope:** zero quantized invalid-key probability limited to the 32,640-row
  desktop probe and 71 physical block-0 fixtures; historical pre-fix 15.77% value explicitly
  not applicable; Softmax output encoding distortion documented.
- **Latency:** any 1.5% overhead claim based on non-equivalent run configurations removed.
- **Cohort/cluster accounting:** 38 clusters (25 singletons; non-singleton sizes 15, 9, 7, 6,
  6, 5, 5, 4, 4, 3, 3, 2, 2; 9 span B32/C64); FLEURS has two clusters (15 + 9), not one
  24-recording speaker; LibriSpeech `train-clean-100` and B32/C64 exposure roles disclosed.

### Privacy / withheld records
- The detailed per-recording table with opaque speaker-cluster labels prepared for the audit
  is **not published**; it was removed before release to limit residual speaker-linkage risk.
  The original-to-opaque cluster mapping is private and never published. Release v1.0.2
  remains available and its sanitized per-recording derived table (without cluster labels)
  is unchanged and used for public recomputation. Cluster-level intervals are reported as
  verified aggregates; the cluster procedure is demonstrated on a public synthetic fixture.
- No raw audio, transcripts, replay tensors, private W8A8 graphs, QNN contexts, vendor
  runtimes or speaker mappings are included.

### Preserved
- Public research tags/releases v1.0.0, v1.0.1 and v1.0.2 and their assets remain unchanged.
- Hugging Face model repository tags v1.0.0/v1.1.0 and all frozen model/ONNX/toolkit file
  hashes/sizes remain unchanged; no model or toolkit version bump was made.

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
