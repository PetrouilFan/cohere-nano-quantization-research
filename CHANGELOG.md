# Changelog

## [1.3.1] — 2026-12-18
### Corrective final revision and public release
- **Restored evaluation-only failure-excluded selection sensitivity** with original calibration
  decisions preserved (no recalibration). At B=128 hidden relative L2 is the lowest point estimate
  (5.5364%), versus 5.557% for teacher-forced KL, 5.581% top-1/pseudo-WER, 5.616% labelled WER and
  5.745% Frozen; paired predictive intervals include zero against other reference-free methods
  except Frozen. Statistical superiority of hidden relative L2 is not claimed; complete cohort
  remains primary.
- **Added exploratory post hoc failure-aware hidden-relative-L2 baseline (F1)** using stored
  calibration-subset generation-limit (`hit_limit`) counts and existing M3 metric means. At B=128
  it changed 5.92% of decisions and did not improve WER (+0.0024 pp, 95% predictive interval
  [−0.0457,+0.0831]); 17.78% of calibration draws contained an observable generation-limit event.
  Actual campaign cost is 65.20 s/recording (encoder analysis + 12 candidate free-running decodes;
  ~27.7× encoder-only), distinct from 1.35 s replay of stored decisions. All budgets B=8–500
  evaluated; no threshold tuning.
- **Improved dataset-specific interpretation:** no candidate is lowest on every dataset; Orig
  +0.06 vs Corr +0.06 gap (+123 edits) decomposes to VoxForge +132 (+0.399 pp), Common Voice −2 and
  LibriSpeech −7; VF-A contributes 113/123 net edits; +5 edits after common failure exclusion.
  Failures are legitimate decoding failures, not measurement artifacts.
- **Clarified failure mechanism and restored safeguard evidence:** primary-cohort three
  generation-limit recordings (all VoxForge) distinguished from three historical replay trajectories
  (two VoxForge primary, one LibriSpeech outside primary); X01146 memory-swap counterexample
  preserved. Offline repetition filter (3/18,156 triggers, all baseline generation-limit cases)
  restored as bounded practical observation; not deployed or prospectively validated and not a
  failure detector.
- **Editorial and presentation corrections:** focused related-work discussion; bibliography process
  notes removed; 50.5% versus 55.35% bootstrap distinction explained; total (456M) versus encoder
  (~358M) parameter counts clarified; cost figure uses explicit symlog axis; Gaussian design
  illustration demoted to supplement; abstract/conclusion updated for both complete and
  failure-excluded evidence. Main manuscript 10 pages including references (3 figures, 3 tables);
  supplement 6 pages.
- **Public artifacts:** Phase 5.27 aggregates, selector code, verifier, figure-regeneration script
  and tests; updated README, citation metadata, reproducibility guide, limitations and phase
  summary. Historical releases/tags v1.0.0–v1.3.0 and all model artifacts remain preserved.

## [1.3.0] — 2026-12-18
### Final scientific revision and public release
- Repositioned the manuscript as *Rare Decoder Failures and Numerical Fidelity in Quantized ASR
  Deployment: A Physical NPU Case Study* and shortened it from 18 to 10 pages (8 scientific-body
  pages; 4 figures, 3 principal tables), with extended analyses moved to a 5-page supplement.
- Added candidate-distinguishability and selection-power analysis: 20/66 nominal WER intervals,
  9/66 Holm-significant and 15/66 BH-significant; 9/12 configurations unresolved from empirical
  best under the 11-contrast Holm family; empirical winner bootstrap probability 50.5%; winner
  uncertainty and distinguishability reported before and after failure exclusion.
- Added failure synthesis centered on 5/24,576 generation-limit outputs across 3/2,048 recordings;
  verified 123→5 word-edit gap decomposition (VF-A 113 edits), exact 12/12 historical replay,
  forced-token/encoder-memory interventions and bounded mechanistic claims; added Figure 2.
- Retained prespecified S5 teacher-forced KL vs S4 hidden relative L2 comparison (−0.1101 pp,
  95% predictive interval [−0.8756,+0.1765]), secondary optimistic oracles, computational cost
  and human-label requirements; added calibration-budget and hierarchical design illustration.
- Added dataset-specific reporting and equal-dataset-weight sensitivity; language/dataset
  confounding stated; attention-distribution diagnostics documented as not cheaply obtainable
  (no saved attention tensors).
- Published public-safe Phase 5.26 aggregates, figure data, verifier, figure-regeneration script
  and tests; updated README, CITATION.cff, reproducibility guide, limitations, phase summary and
  claim-evidence matrix. Historical releases/tags v1.0.0–v1.2.2 and model artifacts remain unchanged.


## [1.2.2] — 2026-12-18
### Editorial patch to the final preprint
- Removed the peer-review disclaimer line from the title page and supplement, the study-scope/no-training sentence from declarations, and the protocol/archive provenance sentences from the AI-assistance disclosure.
- Updated the public preprint/supplementary PDFs, source, release links and version metadata to v1.2.2. No scientific content, measurements, figures, data, model weights, tokenizer, ONNX files or toolkit binaries changed.
- Historical releases and tags (including v1.2.0 and v1.2.1) remain preserved and unchanged.

## [1.2.1] — 2026-12-18
### Editorial patch to the final preprint
- Streamlined the AI-assistance disclosure, removed prior-dissemination text from the
  manuscript, and condensed the funding, competing-interest and study-scope paragraph to
  standard academic wording.
- Updated the public preprint PDF/source and version links to v1.2.1. No measurements, analyses,
  figures, tables, conclusions, model weights, tokenizer, ONNX files or toolkit binaries changed.
- Historical release v1.2.0 and all earlier tags/assets remain preserved and unchanged.

## [1.2.0] — 2026-12-18
### Final academic preprint and public research release
- Published the final preprint *Can Numerical Fidelity Guide Quantized ASR Deployment? A
  Controlled 12-Candidate Study on an Embedded NPU* with supplementary material, complete LaTeX
  source, figures and claim-evidence matrix.
- Retained the controlled 12-candidate physical W8A8 embedded-NPU cohort on 2,048 Greek/English
  recordings (99 metadata clusters, 3.82 h, 33,048 scoring-normalized words; eight new candidates,
  16,384 new outputs, 128/128 cells verified, all 12 effectively distinct) and the decoder
  equivalence audit (178 paired free-running executions and 24 teacher-forced validations exact).
- Retained the metadata-cluster-grouped five-fold selection experiment (1,000 paired draws, budgets
  8–500): no reliable reference-transcript-free proxy emerged; teacher-forced KL vs hidden
  relative L2 at B=128 was −0.110 pp WER (predictive 95% interval [−0.876, +0.176]; mean-over-draw
  sensitivity [−0.373, +0.045]), with no resolved advantage over simple/random baselines.
- Added final statistical corrections and uncertainty audit: predictive vs mean-over-draw
  intervals, per-fold and global fixed empirical oracle comparisons with bootstrap recomputation,
  exact zero-exclusion accounting, corrected CER reporting, transparent cost accounting, and
  provenance/label-path separation disclosure.
- Added exploratory matched failure-sensitive rank analysis across the 12 related configurations:
  point Spearman correlations rise from 0.25–0.55 to 0.69–0.88 after common exclusion of three
  limit recordings, but all paired change intervals include zero and VF-A/dataset composition
  strongly influence the association.
- Added exploratory paired Softmax intervention analysis: Corr (1/256-lattice encoding,
  historically labelled "corrected") vs Orig Softmax worsens encoder numerical agreement with the
  frozen Orig-Softmax QDQ reference on point estimate at all six bias levels (mean valid-frame MAE
  +0.121 codes [0.094, 0.150]) while lowering complete-cohort WER point estimates (mean −0.254 pp
  [−0.760, +0.021]); the WER difference shrinks to −0.037 pp [−0.094, +0.021] after excluding
  three failure recordings.
- Added public-safe Phase 5.25 aggregate results, figure data, verifier and figure-regeneration
  script, tests and updated README/reproducibility/limitations/errata documentation. Desktop
  reference `R_QDQ` is the frozen W8A8 QDQ CPU graph, not FP32; historical 96 recordings are
  retrospective; primary/expanded cohorts are not certified upstream-unseen.
- Released through normal commits and a new annotated v1.2.0 tag; historical tags/assets and the
  released Hugging Face model weights/toolkit binaries remain unchanged. Documentation-only model
  card links were synchronized to the final research release.

## [1.1.1] — 2026-12-17 (patch release)

Editorial, numerical-description and bibliography correction patch to v1.1.0. **No
measurements, conclusions, model weights, tokenizer, ONNX graphs, toolkit binaries or
release v1.1.0 assets/tags changed; no new inference, training, quantization, compilation or
hardware experiment was performed.** Release v1.1.0 remains available and unchanged; this
patch supersedes its manuscript PDF/source with a corrected public preprint.

### Corrected in the preprint and source
- Corrected the description of G2's Softmax scale change: 18/24 frozen scales were above
  1/256, so G2 refines (not coarsens) those blocks and coarsens the six blocks with finer
  frozen scales; the valid-frame regression is not attributed to coarse resolution on most
  blocks.
- Corrected G1 μ=0.45 proxy MAE reporting (1.6189 vs 1.6269 at μ=0.42 and 1.6048 baseline),
  G4 per-channel MAE range (3.68–7.42 codes), duration-weighted G4 reduction (0.767 codes),
  G4 mean-excluding-last-frame wording, and per-channel improvement count (690/768 channels).
- Corrected permutation p-values for ΔMAE-vs-ΔWER associations to match the statistical
  record and table: $p=0.39$ for valid-frame ΔMAE, and $p=0.67, 0.39, 0.79$ for full/valid/
  padded Δ metrics.
- Corrected leave-one-recording sensitivity wording: three single recordings (one B32, two
  C64) flip the pooled ΔWER sign; two clusters flip it (unchanged). The sensitivity table note
  was shortened to keep the table within margins.
- Clarified attention-mask tensor notation (`qsm`/`qs`), replaced unexplained internal fixture
  labels with descriptive wording, added the missing Figure 1 callout, softened attention
  distortion wording to the largest measured attention-probability distortion with downstream
  relevance not isolated, clarified learned attention projection weights versus encoded
  probabilities, replaced “largely irrelevant to decoding” with “does not directly enter the
  decoding path”, renamed the recognition-results subsection, and refined conclusion wording
  from “rule out” to “reliably detect” for effects near/above ~1 pp.
- Added a public-safe `analysis/padding/results/intervention_provenance.json` with full graph
  and compiled-context SHA-256 hashes and initializer edit summary; the manuscript now cites
  it and `initializer_diff_summary.csv` directly.
- Removed internal bibliography header comments and verification notes embedded in journal/
  booktitle fields; corrected the malformed page-range field for `ye2026gha`; corrected the
  description of the `dewage2026component` finding to “component type, not reconstruction
  error, is the stronger predictor”. All 58 citations and bibliography metadata otherwise
  retained as verified.
- Added a concise `AI Assistance Disclosure` section before the references, stating the tools
  used (OpenCode with DeepSeek V4.1 Flash) and the author's responsibility for the manuscript.
- Updated version metadata (`pyproject.toml`, `CITATION.cff`, README, `paper/README.md`,
  `paper/DATA_AVAILABILITY.md`, `REPRODUCIBILITY.md`, docs, preprint source README) to 1.1.1
  and updated the manuscript data-availability/prior-dissemination links to the patch release;
  model release references remain v1.1.0.

### Verification
- Rebuilt manuscript (20 pages, 7 figures, 6 tables, 58 references, 389,689 bytes, SHA-256
  `3eeba1c441bcbab0a4b12fc20305f894b3020a2842fc3eff44b8249b1863b7cf`), no TeX warnings, source rebuild byte-identical, all 20 pages visually inspected, numerical verification
  144 checks / 0 failed, publisher tests 44/44. Removed the title-page "Preprint..." status line at owner request; added the concise AI Assistance Disclosure.
- v1.1.1 release assets were updated in place to the new commit/tag build for the disclosure addition; the signed v1.1.1 tag was recreated at the new commit while v1.1.0 and v1.0.0–v1.0.2 remained unchanged.
- Preserved: research tags/releases v1.0.0, v1.0.1, v1.0.2 and v1.1.0 and their assets;
  Hugging Face model tags v1.0.0/v1.1.0 and frozen model/ONNX/toolkit hashes unchanged.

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
