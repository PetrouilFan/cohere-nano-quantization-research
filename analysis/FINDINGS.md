# Do numerical fidelity metrics predict recognition quality?

**Answer in one sentence:** Within the examined 96-recording, 4-runtime-setting dataset,
per-recording intermediate numerical error shows no clear monotone association with WER
(confidence intervals remain compatible with weak positive or negative associations), and a
deterministic correction that improved full-tensor numerical fidelity—**94.19% of that
improvement from padded positions excluded before decoding; 7.76% valid-frame MAE reduction
recording-equal**—did not demonstrate a recognition benefit; pooled ΔWER is -0.060 pp while
recording-equal weighting is +0.439 pp, so neither benefit nor harm is established.

## 1. Within fixed runtime: per-recording numerical error vs WER (n=96)

Spearman rank correlations; cluster bootstrap 95% CIs over 38 speaker clusters in brackets;
10,000-permutation p-values are similar to the rank p-values. MAE uses the full padded encoder
tensor; valid-frame MAE and hidden relative L2 are sensitivity metrics. Full-tensor values are
padding-weighted (78.3% padded positions; see `padding/PUBLIC_RESULTS.md`). WER has many exact zeros (54/96 recordings have zero word edits) and extreme short-clip
values to 50%, so ordinary linear correlation is not sufficient.

| Fixed runtime | Metric vs WER | Spearman rho | Cluster-bootstrap 95% CI | Pearson r | Kendall tau-b |
|---|---|---:|---|---:|---:|
| Frozen physical | Raw MAE | -0.016 | [-0.228, +0.249] | 0.147 | -0.010 |
| Frozen physical | Valid-frame MAE | +0.085 | [-0.112, +0.259] | 0.134 | +0.063 |
| Frozen physical | Hidden rel-L2 | +0.104 | [-0.080, +0.261] | 0.199 | +0.080 |
| Frozen physical | Centered rel-L2 | -0.047 | [-0.241, +0.210] | 0.043 | -0.032 |
| Frozen physical | Exact-code fraction | +0.053 | [-0.214, +0.269] | -0.114 | +0.029 |
| G2 physical | Raw MAE | +0.036 | [-0.172, +0.289] | 0.171 | +0.034 |
| G2 physical | Valid-frame MAE | +0.142 | [-0.044, +0.300] | 0.262 | +0.099 |
| G2 physical | Hidden rel-L2 | +0.177 | [+0.016, +0.337] | 0.237 | +0.134 |
| G4 physical | Raw MAE | -0.003 | [-0.223, +0.214] | 0.146 | +0.008 |
| G4 physical | Valid-frame MAE | +0.098 | [-0.148, +0.317] | 0.076 | +0.070 |
| G4 physical | Hidden rel-L2 | +0.143 | [-0.110, +0.324] | 0.148 | +0.097 |

- Raw MAE, valid-frame MAE, centered rel-L2, exact-code fraction and hidden relative L2 show no
  consistent positive association with WER within any fixed runtime; point estimates are near
  zero and every cluster-bootstrap CI includes or nearly includes zero. The single cluster-CI
  lower bound above zero (G2 hidden rel-L2 0.177) is not replicated in frozen or G4 and is
  exploratory; we do not treat it as a finding.
- Within each language separately (exploratory, small English n=24): frozen raw MAE vs WER
  Spearman rho = -0.184 (Greek n=72) and -0.195 (English); direction is not positive.
- **Adjusted analyses:** a cluster-robust Poisson count model with log reference-word offset and
  covariates log duration and language gave IRR 1.22 (95% CI 0.87–1.71, p=.245) for frozen,
  1.28 (0.89–1.84, p=.190) for G2 and 1.11 (0.80–1.53, p=.541) for G4 per 1 SD higher MAE —
  compatible with weak positive association but uncertain and not statistically distinguishable
  from 1. The exploratory partial Spearman controlling log duration and log reference words was
  +0.535 (permutation p=.0005), while controlling also for desktop WER reduced it to +0.113
  (p=.275). This instability is a suppression effect from the strong inverse relation between
  recording length/reference-word count and full-padded MAE (rho about -0.7 to -0.8), plus the
  zero-inflated WER; it should not be interpreted as evidence of a strong positive relationship.
- `frozen vs desktop` per-recording WER gap did not correlate with frozen MAE (rho=+0.140,
  cluster CI [-0.069,+0.291]) or hidden rel-L2 (rho=+0.035, [-0.128,+0.244]).

## 2. Between candidates: aggregate numerical quality vs recognition

All four systems scored on the same 96 recordings; desktop is the numerical reference by
definition (zero numerical distance) but is **not** task ground truth. Its WER is higher than
every physical/quasi-physical candidate:

| System (96 recordings, 1,657 reference words) | Raw MAE | Hidden rel-L2 | Centered rel-L2 | Exact-code fraction | WER % | CER % | Greek3 macro % |
|---|---:|---:|---:|---:|---:|---:|---:|
| Desktop x86 CPU reference | 0 | 0 | 0 | 1.000 | 7.6041 | 2.9942 | 10.2916 |
| Frozen physical QNN/HTP | 7.7570 | 0.4295 | 0.3919 | 0.0578 | 7.3024 | 2.8993 | 10.1058 |
| G2 physical | 7.7271 | 0.4354 | 0.3925 | 0.0580 | 7.2420 | 2.8677 | 10.6656 |
| G4 physical | 6.7210 | 0.3920 | 0.3534 | 0.0661 | 7.2420 | 2.7939 | 10.0390 |

The three physical systems' numerical distances do not rank-order their recognition WER
(G2 and G4 tie at 7.2420% WER despite different MAE; frozen has lower MAE than G2 but similar
WER 7.3024%). A Spearman coefficient across three systems (0.866) is not interpretable with
n=3 and is deliberately not treated as evidence. Candidate-level comparison is **descriptive
only**; candidate histories/selection prevent treating them as independent unselected draws.

## 3. Interpretation and scope
- **Does lower numerical error track better recognition?** No clear monotone association is
  detected at the per-recording level in these data (wide cluster CIs); improving aggregate
  full-tensor numerical fidelity by G4 did not demonstrate recognition improvement (pooled
  ΔWER -0.060 pp, pair-bootstrap 95% CI [-0.786,+0.639]; recording-equal +0.439 pp). This does
  not prove numerical error is irrelevant: the intervention changed outputs on 34/96
  recordings, the CI is compatible with modest benefit (~0.79 pp) or worsening (~0.64 pp), and
  the sample is underpowered for sub-percentage-point effects. G4's full-tensor gain is
  dominated by padded positions; valid-frame improvement is real but smaller (7.76%).
- The failure to detect per-recording association is not evidence of a universal absence of
  relationship or equivalence. Recognition errors are discrete edit outcomes driven by
  language/context/decoder behavior, whereas intermediate metrics average tensor positions and
  weights; the mapping is non-linear, padded, small-n and heterogeneous.
- This is a **case study** of one quantized Conformer deployment family and specific runtimes,
  not a universal quantization law.
