# Measurements and aggregate evidence

No audio, raw predictions, cohort manifests, private paths, hostnames or IP addresses are
included. All files are sanitized aggregate records or public verification metadata.

| file | purpose |
|---|---|
| `verified_benchmark_records.json` | schema-2 verified aggregate record (matched450, full historical, precision, performance, storage, multilingual, historical W8A8 reference, sanitized `research_evaluations`) with explicit `artifact_provenance` separating original benchmark artifacts, unpublished staging builds and final published artifacts |
| `../published_artifacts.json` | canonical registry of final public v1.1.0 model/toolkit artifact identity (paths, bytes, full SHA-256, URLs, measurement relationship); see `docs/ARTIFACT_PROVENANCE.md` |
| `verification.json` | 100-check verification output for the historical benchmark record (arithmetic, definitions, cohort duration, source hashes, matched450 W8A8 research values, decoder-profile qualification) |
| `historical_w8a8_hardware.json` | sanitized historical aggregate measurements for calibrated/rotated W8A8 research, KD5 rejection, mask fix, and historical accelerator methodology (no binaries/contexts/private paths) |
| `reproduction_workflow_result.json` | output of `experiments/reproduce_qdq_rotation_fixture.py` from the 2026-12-17 curated-tree clean run (Python 3.12.14; QDQ 0 mismatches / 50,180 values) |
| `curated_clean_verification.json` | **historical v1.0.0 (2026-12-17) curated-tree verification**: fresh extraction/venv, Python 3.12.14, numpy 2.5.5, onnx 1.23.2, onnxruntime 1.32.0, matplotlib 3.11.2, pytest 9.2.0, package 1.1.0; **32 tests passed**, quickstart/workflow OK, verifiers 39 + 70 checks, 8 figures regenerated |
| `clean_env_verification.json` | **historical Phase 5.17 snapshot (2026-12-16 00:13)** of the earlier 232-file/28-test tree; retained as dated history, not the current test count |
| `PUBLIC_EVIDENCE_INDEX.csv` | sanitized 18-claim public index (values, uncertainty, evidence level, current/historical flag, repository evidence path) |
| `CLAIM_EVIDENCE_MATRIX.csv` | curated 67-claim matrix (C01–C67; 9 columns); public curation removes invalid ordinary-bootstrap p-values from current claims and marks C13 historical; historical raw artifacts unchanged |
| `phase5_17_claims.json` | 67 claims in JSON form regenerated from the curated CSV; every field of all 9 columns equals `CLAIM_EVIDENCE_MATRIX.csv` (asserted by tests) |
| `claim_evidence_matrix_changelog.json` | provenance/changelog for the curated claim matrix (SHA-256 values and curation notes) |
| `phase5_14_physical_summary.json` | **final consolidated** Phase 5.14 physical replication aggregates (preflight, baseline exact reproduction, short contexts final C-C, numerical localization final N-C, matched450 final Q-B, performance/thermal final D-B, long-form L-C; historical Phase 5.12 values labelled where retained) |
| `phase5_17_summary.json` | machine-readable Phase 5.17 final summary (classifications N2/G2/T4/C3/D2/H1/Final B, WP0–WP12 metrics, zero training accounting, final candidate map) |
| `phase5_17_exact1x_addendum.json` | sanitized Phase 5.17 WP8 exact-1.0x no-gap confirmatory addendum (470/470 jobs, 65.064 min, 0.999498x, 77.57 °C UFS hottest sensor / 70.9 °C SoC, tokens 470/470 baseline, WER 11.5234%/CER 3.6167%) |
| `phase5_17_experiment_database.jsonl` | 161-entry experiment database (123 historical + 12 Phase 5.14 + 26 Phase 5.17); local workdir strings sanitized; P512-06/P512-12 historical entries carry an inline `public_curation_note` pointing to withdrawn old p-values/CI (historical numbers unchanged) |
| `phase5_17_experiment_summary.csv` | flat 161-row summary of the same database |

## Notes on corrections

For artifact-provenance corrections see `docs/ARTIFACT_PROVENANCE.md` and run
`python benchmarks/verify_published_artifacts.py` (offline; add `--remote` for live
verification). The old ambiguous `v1_1_artifacts` key and `storage.toolkit_wheel_bytes`
field are replaced; historical staging measurements are retained under
`artifact_provenance.intermediate_staging_artifacts` with `published: false`.

See `docs/EVIDENCE_ERRATA.md` for the complete errata record (invalid centered
ordinary-bootstrap p-values, corrected 992 H5/KD5 labels and valid paired sign-flip
inference, historical 4-family CI supersession, old Phase 5.12 performance/thermal figures vs
final Phase 5.14/5.17 values, historical labeling notes). Aggregate-only checks do not recreate
per-recording CIs or randomization p-values.
