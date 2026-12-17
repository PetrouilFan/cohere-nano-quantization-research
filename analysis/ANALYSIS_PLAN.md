# Retrospective secondary analysis plan (written before new analyses)

**Status:** retrospective, analysis-only secondary study of existing measurements. No new model
inference, training, calibration, quantization or hardware experiments. Existing aggregate and
raw research records are read-only. No element was preregistered; all analyses are exploratory
unless a previously fixed evaluation criterion is being re-described.

## Research questions (kept separate; not collapsed into one correlation)
1. **Within fixed runtime, per-recording numerical error vs recognition error:** where paired
   per-recording integer/numerical and WER/CER records exist, how strongly is numerical error
   associated with task error, with sensitivity to duration, reference length, language/domain,
   baseline difficulty and discrete counts?
2. **Paired intervention change:** under the deterministic arithmetic correction (G4) on 96
   recordings, does reducing numerical error predict reducing recognition error? Describe paired
   outcomes, contingency tables, influence/leave-one-out sensitivity, subgroups, and uncertainty.
3. **Between-candidate numerical quality vs recognition:** among frozen/emulator/correction
   candidates with aggregate metrics, is lower average numerical error associated with lower WER
   across candidates? Acknowledge small candidate count and selection/exposure; no naive claim of
   independent candidate units if repeated rows/cohorts overlap.
4. **Operator/block sensitivity:** do localized numerical perturbations or modulation
   improvements translate into downstream degradation/recovery across frozen, emulator and
   physical measurements? Only analyze existing paired local/operator records; no new inference.
5. **Precision and detectable effects:** using paired G4/frozen data variability, how precisely
   is the WER difference estimated, what absolute improvements could the design detect, and what
   sample sizes would be needed under explicit assumptions?
6. **Error decomposition:** for paired reference/prediction records, describe substitutions,
   insertions, deletions, empty/limit outputs, token changes without WER changes, and subgroup
   differences where data permit. Avoid subgroup fishing.
7. **Cross-runtime behavior:** compare matched numerical/recognition aggregates across desktop
   CPU ONNX Runtime, ARM CPU ONNX Runtime, physical HTP and emulator; distinguish repeatability,
   agreement with reference, and task accuracy. x86 ONNX Runtime is a reference implementation,
   not mathematical ground truth. Vendor arithmetic details are not inferred beyond evidence.

## Data eligibility and pairing rules
- Use existing files only; record path and SHA-256 for every input.
- Pair by identical fixture/recording identity and the same reference/config context required
  for the question. Never pair aggregate counts as independent recordings.
- Compare rotated representations only in the same coordinate system/restoration basis.
- Require matched audio preprocessing, language, reference text, valid-vs-padded positions,
  decoder configuration where relevant, and verified artifact/provenance hashes.
- Identify recording-level vs fixture-level vs tensor-element units. Tensor elements are not
  independent recordings. Multiple fixtures from one recording or repeated looped clips share a
  cluster and are handled/reported as such; subgroup clustering is disclosed where metadata allow.
- Exclude unpaired rows and report exact `n`; do not impute recordings or fabricate missing
  per-recording rows from aggregates. If numerical distances exist only as intervals/aggregates,
  state that per-recording correlation is not computable.

## Statistical approach
- Descriptive paired differences (candidate/reference or intervention change), with exact counts
  improved/tied/worsened. For the existing G4/frozen canonical evaluation, the stored protocol
  is 2,000 recording-level bootstrap replicates with seeds 5124/5125/5126 for pooled WER, Greek
  macro and CER; secondary correlation/permutation procedures use 2,000 bootstrap and 10,000
  permutation replications with seeds in `seeds.json`.
- For WER/CER (discrete counts with reference-length offsets), report edit-count based pooled
  and macro summaries; binomial/Wilson intervals for simple proportions; paired sign-flip
  randomization tests as secondary to CIs where appropriate. Avoid ordinary-bootstrap p-values
  centered on the observed difference (withdrawn historical defect).
- Correlations: Spearman rank, Pearson on raw/log or suitable transforms only after checking
  skew/ties, Kendall where small n; permutation tests and bootstrap CIs; partial/stratified checks
  only if sample size supports them. Report ties/zeros; no p-hacking across dozens of metrics.
  Multiple exploratory metrics are labelled descriptive/exploratory; multiplicity adjustments are
  reported when a family is tested (Holm or Benjamini-Hochberg; clearly labelled).
- Binary/paired outcome tests: exact McNemar/binomial where paired, reporting discordant counts.
- Detectable effects: paired simulation/multiplier bootstrap under observed paired differences
  and normal approximation; report assumption-dependent power/sample-size and minimum detectable
  effects, never post-hoc observed power as evidence for the null.
- Influence: leave-one-out range, top influential recordings, trimmed sensitivity; report if
  conclusions depend on one/few rows.
- Subgroups: only prespecified descriptive splits by language, fixture set (e.g., C64/D42),
  duration/reference length when reliably available; flag low n; no causal claims.
- Equivalence vs non-significance: explicitly distinguish failure to demonstrate benefit,
  evidence of negligible benefit, demonstrated equivalence, and insufficient precision.

## Planned deliverables
`ANALYSIS_PLAN.md`, `DATA_AVAILABILITY.md`, `PAIRING_AUDIT.md`, `STATISTICAL_METHODS.md`,
`NUMERICAL_RECOGNITION_RELATIONSHIP.md`, `G4_PAIRED_ANALYSIS.md`, `DETECTABLE_EFFECTS.md`,
`ERROR_DECOMPOSITION.md`, `CROSS_RUNTIME_ANALYSIS.md`, `LIMITATIONS.md`, plus scripts,
config (seeds), machine-readable JSON/CSV results and figures. Sanitized aggregate public
derivatives may be copied to the research repository; raw audio/text/tensors remain private.
