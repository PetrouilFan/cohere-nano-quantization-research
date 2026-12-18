# Cohere Nano Quantization Research

**Can Numerical Fidelity Guide Quantized ASR Deployment? A Controlled 12-Candidate Study on an Embedded NPU**  
Author: Petros Fanioudakis · Release: **v1.2.2** · Model: [Petrouil/cohere-transcribe-2.0-nano-greek](https://huggingface.co/Petrouil/cohere-transcribe-2.0-nano-greek) · License: Apache-2.0

[**Read the final preprint PDF**](paper/preprint.pdf) · [Supplementary material](paper/supplementary.pdf) · [Release v1.2.2](https://github.com/PetrouilFan/cohere-nano-quantization-research/releases/tag/v1.2.2) · [LaTeX source and figures](paper/)

This repository is the public research companion to the final preprint. It documents a controlled
12-configuration study of physically compiled W8A8 FastConformer encoders for quantized automatic
speech recognition (ASR) on an embedded NPU, and asks whether inexpensive numerical fidelity or
decoder-aware measurements to a frozen desktop reference can guide deployment configuration
selection without human reference transcripts.

## Study at a glance

- **Physical evidence:** 12 effectively distinct compiled W8A8 configurations crossing two Softmax output
  encodings (Orig original; Corr 1/256-lattice, historically labelled "corrected") with six
  projection-bias compensation levels, executed on an embedded
  NPU (one accelerator partition, zero CPU encoder nodes) over 2,048 Greek/English recordings
  (99 metadata clusters, 3.82 h, 33,048 scoring-normalized words). Eight configurations were newly
  compiled and executed (128/128 new cells, 16,384 new outputs verified); four were reused after
  hash/contract checks. All 66 candidate pairs differed on 100% of recordings.
- **Reference systems:** the primary desktop reference is a frozen W8A8 QDQ CPU ONNX graph, not
  FP32, and implements the Orig Softmax encoding; an original adapted FP32 model is used only in a
  retrospective 96-recording diagnostic. "Corr" is a neutral 1/256-lattice label and does not imply
  improved physical arithmetic.
- **Selection experiment:** metadata-cluster-grouped five-fold cross-fitting, 1,000 paired calibration
  draws per budget (8–500 recordings), reference-transcript-free metrics vs simple/random baselines and a
  128-label human calibration baseline. Primary contrast at 128 recordings: teacher-forced KL vs
  hidden relative L2 = **−0.110 pp WER** (95% predictive Monte Carlo interval [−0.876, +0.176];
  mean-over-draw sensitivity [−0.373, +0.045]). No reference-transcript-free method showed a
  reliable selection advantage; equivalence is not established.
- **Rare failures and failure-sensitive ranking:** excluding three common generation-limit
  recordings (N=2,045) raises point Spearman correlations between numerical metrics and WER from
  0.25–0.55 to 0.69–0.88, but every paired bootstrap change interval includes zero, one recording
  (VF-A) drives a large increase, and dataset composition strongly modulates the association.
- **Paired Softmax intervention:** Corr (1/256-lattice) vs Orig Softmax degrades agreement with the frozen
  original-Softmax reference at all six bias levels (equal-weight mean valid-frame MAE +0.121 codes,
  95% CI [0.094, 0.150]) while lowering complete-cohort WER point estimates at all six levels
  (mean −0.254 pp [−0.760, +0.021]); the WER gain shrinks to −0.037 pp [−0.094, +0.021] after
  excluding the three failure recordings. Reference agreement is not task quality; because the reference implements Orig, an intentional
  Corr intervention can disagree more with it. The complete-cohort WER interval includes zero and
  the point gain is not failure-robust.
- **Measurement cost:** desktop metric-analysis worker-wall time per recording across all 12
  candidates is 2.35 s for encoder metrics and about 70 s for teacher-forced analysis. That
  serial-equivalent worker-wall ratio of roughly 30× corresponds to roughly 9× B=128 batch wall
  time under observed worker concurrency (2 vs 8 workers) and roughly 14× if common board encoder
  inference (~2.88 s/recording) is added; annotation is excluded. This is an implementation-specific
  measured ratio, not an end-to-end wall-clock ratio or algorithmic lower bound.

### Principal results (primary 2,048-recording cohort)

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
not practically meaningful). No universal best is claimed: intervals overlap and the numerical vs
recognition optima differ at the same bias magnitude.

![Numerical and recognition response curves](paper/figures/figure2_candidate_response.png)

![Failure-sensitive rank agreement](paper/figures/figure6_rank_correlation.png)

## Repository layout

- `paper/` — final preprint `preprint.pdf`, `supplementary.pdf`, LaTeX source, figures, claim
  evidence matrix and version history.
- `results/phase5_25/` — public-safe aggregate evidence for the final analyses: paired Softmax
  effects, matched failure-sensitive rank correlations and bootstrap uncertainty, oracle and
  pairwise uncertainty audits, cost accounting, claim matrix, figure data, manifest and checksums.
- `analysis/phase5_25/` — sanitized verifier and public figure-regeneration script for the final
  aggregates, with README and data dictionary.
- `results/phase5_24/`, `analysis/phase5_24/` — public-safe 12-candidate physical cohort and
  selection experiment aggregates, figure data, selection core code and verifier.
- `historical/preprint_v1_1_1/` — preserved previous public manuscript and source.
- `docs/` — comprehensive engineering article (`docs/ENGINEERING_ARTICLE.md`), methodology,
  evidence errata, dataset and environment provenance, release summaries.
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
bash scripts/check_all.sh
```

The public verifiers check aggregate values, SHA-256 manifests, uncertainty flags and privacy
constraints; synthetic fixtures exercise selection label separation and rotation/quantization
workflows. To rebuild the manuscript from source, compile `paper/main.tex` with a LaTeX toolchain
that supports BibTeX/natbib (the public PDF was built with Tectonic; source uses relative figure
paths under `paper/figures/`). Full measured replay (Level 3) requires external datasets, private
quantized artifacts, proprietary QAIRT/QNN tooling and a physical embedded board; raw audio,
transcripts, tokens, speaker mappings, weights and compiled contexts are withheld. See
`REPRODUCIBILITY.md` and the manuscript's Data and Code Availability section.

## Data, licenses and citation

All audio and human references derive from public research datasets under their original licenses
and are not redistributed. Public artifacts are aggregate or synthetic and exclude raw speech,
raw transcripts, recording-linked trajectories, private speaker mappings, board access details,
credentials, private quantized weights and compiled accelerator contexts. Repository software is
Apache-2.0 (`LICENSE`, `NOTICE`); public aggregate tables and figures are provided for scholarly
reuse with attribution. Citation metadata are in `CITATION.cff`; cite the preprint and repository
release v1.2.2. The companion model repository is
[Petrouil/cohere-transcribe-2.0-nano-greek](https://huggingface.co/Petrouil/cohere-transcribe-2.0-nano-greek).

## Release history

- **v1.2.2** — Editorial patch to the final preprint: removed the residual peer-review disclaimer, the study-scope/no-training sentence, and the protocol/archive provenance sentences from the disclosure. No measurements, results, figures, model files or toolkit changed.
- **v1.2.1** — Text-only editorial patch to the final preprint: streamlined the AI-assistance disclosure, removed prior-dissemination text, and condensed the funding/competing-interest/study-scope declaration. No measurements, results, figures, model files or toolkit changed.
- **v1.2.0** — Final preprint: 12-candidate physical study, label-separated selection experiment,
  failure-sensitive ranking and paired Softmax analyses, uncertainty/cost audit, public-safe
  aggregate package and tests.
- **v1.1.1** — Editorial/numerical-description correction patch; no model or hardware experiment
  changes.
- **v1.1.0** — Padding-aware audit, public preprint and expanded public-safe reproducibility package.
- **v1.0.0–v1.0.2** — Initial public research releases and corrections. Historical tags and
  assets remain preserved.
