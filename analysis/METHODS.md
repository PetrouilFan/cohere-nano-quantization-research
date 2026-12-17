# Statistical methods

All analyses are **retrospective, exploratory secondary analyses** of existing records. No
hypothesis or analysis margin was preregistered. Machine-readable code is
`analysis/secondary_analysis.py`; fixed seeds are in `analysis/seeds.json`. Inputs were read-only.

## Units and summaries
- Unit of paired inference is the **recording** (n=96; 38 speaker clusters), not tensor elements.
- Recognition error is scored from exact word/character edit counts with reference-length
  denominators. The canonical pooled WER is total word edits divided by total reference words
  (1,657), not an unweighted mean of per-recording WER percentages. Greek macro WER averages
  the three Greek family WERs (CommonVoice17/el, FLEURS/el_gr, STOMA); English is the separate
  LibriSpeech/train-clean-100 subset.
- Numerical summaries are arithmetic means over recordings of raw-code MAE, signed mean error,
  absolute bias, centered relative L2, hidden-state relative L2 and exact-code fraction.

## Uncertainty and tests
- **Canonical paired bootstrap:** 2,000 recording-level bootstrap resamples of the G4−frozen
  paired rows, seeds 5124 (pooled WER), 5125 (Greek macro) and 5126 (CER), reproducing the
  stored canonical intervals. Percentile 95% CIs. The observed paired difference is the pooled
  edit-rate difference. This is a paired bootstrap, not an unpaired or normal-approximation CI.
- **Sign-flip randomization:** 10,000 two-sided sign flips of per-record paired contributions
  (pooled WER/CER/Greek macro). Exact stored values: WER p=1.0, CER p=.5769, Greek macro
  p=.9432. Invalid bootstrap p-values from earlier drafts are not used.
- **Speaker-cluster sensitivity:** 2,000 cluster-bootstrap draws resampling the 38 speaker
  clusters with replacement (seed 20261218); cluster sign-flip randomization p=1.0 for WER.
- **Correlations:** Spearman rank correlation is primary (ties/zero-inflated discrete measures
  and skewed WER/CER); Pearson and Kendall tau-b are sensitivity summaries. Two-sided
  permutation p-values use 10,000 permutations of y ranks (`p=(1+#extreme)/(1+10,000)`) and
  2,000-resample percentile bootstrap CIs (seed 20261217). Speaker-cluster bootstrap CIs are
  reported alongside recording-level CIs for the primary within-runtime associations.
- **Partial correlation:** rank-residual partial Spearman controlling for log duration, log
  reference words and/or desktop WER, as an exploratory adjustment only. With n=96 and strong
  collinearity between length, padding and recognition difficulty, these are reported for
  transparency and are not causal estimates.
- **Error-count model:** exploratory Poisson GLM for word edit counts with log(reference words)
  offset and cluster-robust standard errors by anonymized speaker; predictors were standardized
  MAE, log duration and language. Reported as incidence-rate ratio (IRR) per 1 SD MAE, with
  cluster-robust 95% CI and p-value; labelled exploratory and not used for confirmation.
- **Paired binary outcomes:** exact two-sided McNemar/binomial test for discordant WER
  improved vs regressed recordings; Fisher exact test for transcript-changed vs WER-change
  association; descriptive 3×3 numerical × WER outcome contingency tables.
- **Paired outcome definitions:** numerical improved = lower error metric than frozen;
  recognition improved/regressed = lower/higher WER percentage points than frozen; ties are
  exact zero differences. Discrete edit-count changes are also shown as distributions.
- **Leave-one-out:** recompute pooled ΔWER omitting each recording in turn; report full range
  and the single most influential recordings; no deletion is used for the primary estimate.
- **Precision / detectable effects:** paired-bootstrap SE of the pooled ΔWER and normal
  approximation MDE at 80% power (two-sided α=.05): `(z.975+z.80)*SE`. Prospective n for a target
  improvement δ is `n*(MDE/δ)^2` under unchanged variability/design; cluster approximation uses
  the 38 cluster-bootstrap SE and cluster count. These are assumption-dependent prospective
  calculations, not post-hoc observed power or evidence for equivalence.
- **Multiplicity:** no family-wise significance claims are made. Within-runtime analyses cover
  several correlated numerical metrics and two recognition outcomes; all are flagged
  exploratory/descriptive. The only prior fixed confirmatory comparison is the existing G4
  canonical evaluation (reproduced exactly).

## Software and reproducibility
- Python 3.12.14 (`env_analysis`): numpy 2.5.5, scipy 1.18.1, pandas 2.x, statsmodels 0.15.0,
  matplotlib 3.11.2, PyMuPDF, jiwer 4.0.0, pytest, onnx/onnxruntime/huggingface_hub where needed.
- Script: `analysis/secondary_analysis.py`; config: `analysis/seeds.json`; outputs:
  `statistics/secondary/` and `figures/secondary/`.
- Checks: 28/28 aggregate recognition checks matched stored values; 7/7 per-recording cross-checks
  matched the independent audit CSV exactly; no NaNs/Infs in machine-readable JSON outputs.
