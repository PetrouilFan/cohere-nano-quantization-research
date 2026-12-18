# Cohere Nano Quantization Research

**Rare Decoder Failures and Numerical Fidelity in Quantized ASR Deployment: A Physical NPU Case Study**  
Author: Petros Fanioudakis · Release: **v1.3.0** · Model: [Petrouil/cohere-transcribe-2.0-nano-greek](https://huggingface.co/Petrouil/cohere-transcribe-2.0-nano-greek) · License: Apache-2.0

[**Read the final preprint PDF**](paper/preprint.pdf) · [Supplementary material](paper/supplementary.pdf) · [Release v1.3.0](https://github.com/PetrouilFan/cohere-nano-quantization-research/releases/tag/v1.3.0) · [LaTeX source and figures](paper/)

This repository is the public research companion to the final preprint. It documents a controlled
12-configuration physical study of quantized W8A8 FastConformer encoders on an embedded NPU and
asks whether inexpensive numerical fidelity to a frozen desktop quantized reference can guide
deployment configuration selection when recognition differences are small and rare decoder
failures occur.

## Contributions

1. **Candidate distinguishability.** A controlled physical evaluation of twelve related W8A8
   configurations on 2,048 recordings (three datasets; 99 metadata speaker clusters; 33,048 words),
   quantifying how much of the ranking is resolved under cluster-aware uncertainty and multiplicity
   adjustment. Across 66 paired WER comparisons, 20 nominal intervals excluded zero but only 9
   survived Holm adjustment; 9 of 12 configurations were not resolved from the empirical best, and
   the empirical best had 50.5% bootstrap probability of remaining the winner.
2. **Rare decoder failure sensitivity.** A reproducible investigation of deterministic
   256-token generation-limit failures: 5 of 24,576 candidate outputs on 3 of 2,048 recordings.
   Excluding those three recordings changed the word-edit gap between the numerical-fidelity
   optimum (Orig +0.06) and the WER best (Corr +0.06) from 123 to 5 edits; one recording contributed
   113 of the 123 edits. Historical failures replayed exactly (12/12 cells), with controlled
   forced-token and encoder-memory interventions and bounded mechanistic claims.
3. **Selection cost versus evidence.** A prespecified comparison of teacher-forced decoder KL
   versus encoder hidden relative L2 for configuration selection. At 128 calibration recordings,
   S5−S4 was −0.1101 pp WER (95% predictive interval [−0.8756, +0.1765]); no
   reference-transcript-free method showed a resolved advantage over random or simple baselines
   (equivalence not established). Measured desktop metric-analysis cost is 2.35 s/recording for
   encoder metrics versus about 70 s for teacher-forced analysis; human-labelled calibration also
   required 128 transcripts and unmeasured annotation time.

## Study at a glance

- **Physical system:** 12 related W8A8 configurations crossing two Softmax output encodings
  (Orig original; Corr 1/256-lattice, a neutral historical label) with six projection-bias
  compensation levels; 456M-parameter Greek-adapted FastConformer encoder on a Radxa Dragon Q6A
  board via QAIRT 2.52/QNN 2.8 (HTP v68; one EPContext partition, zero CPU encoder nodes).
- **Reference:** the primary desktop reference R_QDQ is a frozen W8A8 QDQ CPU ONNX Runtime graph
  implementing original S0 Softmax, **not FP32**. Reference agreement, mathematical Softmax
  accuracy and downstream recognition are distinct quantities.
- **Datasets:** Common Voice 17 Greek, VoxForge Greek and LibriSpeech dev-clean; pooled WER is
  word-weighted (LibriSpeech 71.8% of words, VoxForge 14.7%, Common Voice 13.5%). Dataset-specific
  and equal-dataset-weight sensitivity analyses are reported; language is confounded with
  dataset, channel, duration and difficulty.
- **Selection protocol:** five speaker-cluster-grouped folds, 1,000 paired calibration draws per
  budget B=8–500, reference-transcript-free metrics versus simple/random and human-labelled
  baselines. The core path is software-separated from transcripts; four historical candidate
  outcomes were known and eight new outcomes were prospective, so this is not a claim of
  historical outcome blindness.
- **Attention diagnostics:** not completed; stored board outputs contain only the final hidden
  state and attention instrumentation would require graph modification and recompilation. No
  attention-level mechanism is claimed.
- **Primary cohort remains complete:** failure-excluded analyses (N=2,045) are sensitivity
  analyses only; generation-limit failures are genuine deployment failures.

## Principal results (complete 2,048-recording cohort)

| Configuration | Valid MAE | Hidden rel-L2 | TF KL | WER % [95% CI] |
|---|---:|---:|---:|---:|
| Orig δ = −0.02 | 6.5854 | 0.4594 | 0.02731 | 6.124 [5.534, 6.762] |
| Orig δ = 0.00 (Frozen) | 6.1046 | 0.4249 | 0.02164 | 6.134 [5.390, 7.058] |
| Orig δ = +0.02 | 5.6604 | 0.3964 | 0.01757 | 5.704 [5.147, 6.287] |
| Orig δ = +0.04 | 5.3781 | 0.3783 | 0.01579 | 6.009 [5.222, 6.991] |
| **Orig δ = +0.06** | **5.3052** | **0.3740** | **0.01403** | 5.982 [5.172, 7.020] |
| Orig δ = +0.08 | 5.4105 | 0.3832 | 0.01486 | 6.088 [5.287, 7.104] |
| Corr δ = −0.02 | 6.6806 | 0.4635 | 0.02721 | 6.043 [5.450, 6.692] |
| Corr δ = 0.00 | 6.1680 | 0.4286 | 0.02155 | 5.825 [5.274, 6.407] |
| Corr δ = +0.02 | 5.7783 | 0.4018 | 0.01787 | 5.646 [5.098, 6.232] |
| Corr δ = +0.04 | 5.5286 | 0.3847 | 0.01558 | 5.674 [5.105, 6.274] |
| **Corr δ = +0.06** | 5.4410 | 0.3796 | 0.01477 | **5.610 [5.091, 6.170]** |
| Corr δ = +0.08 | 5.5765 | 0.3890 | 0.01564 | 5.719 [5.167, 6.303] |

Best point CER is Orig δ = +0.02 at 1.7595% versus Corr δ = +0.06 at 1.7600% (one character edit;
not practically meaningful). No universal best is claimed: intervals overlap, the numerical and
recognition optima differ, and the complete-cohort gap is dominated by one rare failure.

![Candidate distinguishability](paper/figures/figure1_candidate_distinguishability.png)

![Influence of rare decoder failures](paper/figures/figure2_failure_influence.png)

## Repository layout

- `paper/` — final preprint `preprint.pdf`, `supplementary.pdf`, complete LaTeX source,
  final figures, claim-evidence matrix and version history; the 85-page historical technical report
  remains preserved for provenance.
- `results/phase5_26/` — public-safe final aggregates for candidate distinguishability, paired
  contrasts, failure synthesis, selection-power design illustration, figure data, manifest and
  checksums.
- `analysis/phase5_26/` — CPU-only verifier and public figure-regeneration script for the final
  aggregates, with README and data dictionary.
- `results/phase5_25/`, `analysis/phase5_25/` — public-safe paired Softmax, matched rank,
  oracle/uncertainty and cost aggregates from the preceding analysis phase.
- `results/phase5_24/`, `analysis/phase5_24/` — public-safe 12-candidate physical cohort and
  selection experiment aggregates, selection core code and verifier.
- `historical/preprint_v1_1_1/` — preserved earlier public manuscript and source.
- `docs/` — engineering article, methodology, evidence errata, dataset/environment provenance,
  phase summaries and limitations.
- `benchmarks/`, `examples/`, `src/`, `tests/`, `scripts/` — preserved research utilities,
  synthetic quickstart, public checks and tests.

## Reproduce public checks

CPU-only, from a clean clone (no private data, weights, or proprietary tooling needed):

```bash
python -m pip install -e ".[test]"
python -m pytest -q
python examples/quickstart.py
python analysis/phase5_24/scripts/verify_public_evidence.py
python analysis/phase5_25/scripts/verify_public_evidence.py
python analysis/phase5_25/scripts/regenerate_public_figures.py --out-dir /tmp/cohere_nano_p525_figures
python analysis/phase5_26/scripts/verify_public_evidence.py
python analysis/phase5_26/scripts/regenerate_public_figures.py --out-dir /tmp/cohere_nano_p526_figures
bash scripts/check_all.sh
```

The public verifiers check aggregate values, SHA-256 manifests, uncertainty flags and privacy
constraints; synthetic fixtures exercise selection label separation and rotation/quantization
workflows. To rebuild the manuscript from source, compile `paper/main.tex` with a LaTeX toolchain
that supports BibTeX/natbib (the public PDF was built with Tectonic and
`SOURCE_DATE_EPOCH=1797580311`; source uses relative figure paths under `paper/figures/`). Full
measured replay (Level 3) requires external datasets, private quantized artifacts, proprietary
QAIRT/QNN tooling and a physical embedded board; raw audio, transcripts, tokens, speaker mappings,
weights and compiled contexts are withheld. See `REPRODUCIBILITY.md` and the manuscript's Data and
Code Availability section.

## Data, licenses and citation

All audio and human references derive from public research datasets under their original licenses
and are not redistributed. Public artifacts are aggregate or synthetic and exclude raw speech,
raw transcripts, recording-linked trajectories, private speaker mappings, board access details,
credentials, private quantized weights and compiled accelerator contexts. Repository software is
Apache-2.0 (`LICENSE`, `NOTICE`); public aggregate tables and figures are provided for scholarly
reuse with attribution. Citation metadata are in `CITATION.cff`; cite the preprint and repository
release v1.3.0. The companion model repository is
[Petrouil/cohere-transcribe-2.0-nano-greek](https://huggingface.co/Petrouil/cohere-transcribe-2.0-nano-greek).

## Release history

- **v1.3.0** — Final scientific revision: candidate distinguishability/multiplicity analysis, rare-failure synthesis, selection-cost/budget analysis, 10-page preprint with 4 figures and 3 tables, 5-page supplement, public-safe Phase 5.26 aggregates/verifier/figure regeneration, updated metadata and docs. Historical releases/tags v1.0.0–v1.2.2 remain preserved.
- **v1.2.2** — Editorial patch to the previous preprint: removed residual peer-review disclaimer, study-scope/no-training sentence and protocol/archive provenance sentences.
- **v1.2.1** — Text-only editorial patch: streamlined AI-assistance disclosure and declarations.
- **v1.2.0** — Earlier final preprint: 12-candidate physical study, selection experiment, failure-sensitive ranking and paired Softmax analyses.
- **v1.1.1** — Editorial/numerical-description correction patch; no model or hardware experiment changes.
- **v1.1.0** — Padding-aware audit, public preprint and expanded public-safe reproducibility package.
- **v1.0.0–v1.0.2** — Initial public research releases and corrections. Historical tags and assets remain preserved.
