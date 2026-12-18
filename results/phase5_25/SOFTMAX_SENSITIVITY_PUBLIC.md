# Softmax paired-effect sensitivity

## 1. Complete vs common failure-excluded cohort

Full-cohort average ΔWER = −0.2542 pp [−0.7602, +0.0210] vs failure-excluded −0.0369 pp [−0.0943, +0.0210]. The numerical worsening is essentially unchanged (valid MAE +0.1214 vs +0.1216 codes; hidden rel-L2 +0.00517 in both cohorts). The recognition point benefit is therefore largely driven by the same rare generation-limit recordings identified in the primary cohort (VF-A, VF-B, VF-C). Full cohort remains primary; exclusion is a decoder-outcome-defined sensitivity.

## 2. Excluding the directional negative-bias diagnostic control (bm02)

Averaging the five plausible levels δ∈{0.00,+0.02,+0.04,+0.06,+0.08}:

- Complete: ΔWER = −0.2887 pp [−0.8601, +0.0209]; valid MAE = +0.1267 [0.0969, 0.1586]; word edits −95.4 [−277.6, +6.8].
- Failure-excluded: ΔWER = −0.0279 pp [−0.0936, +0.0369]; valid MAE = +0.1272 [0.0975, 0.1591]; word edits −9.2 [−30.8, +12.2].

The conclusion is unchanged: numerical agreement worsens systematically; WER point estimates improve modestly but average intervals include zero, especially on the failure-excluded cohort. Full-cohort WER benefit without bm02 is −0.289 pp (P negative ~0.923), still driven by S0 limit events at b00/bp04/bp06/bp08.

## 3. Dataset breakdown (point estimates only; exploratory)

Per-dataset equal-weight averages over the six bias levels; no separate dataset-specific bootstrap inference/claims are made. `failure_excluded` removes the same three recordings within each dataset.

| Dataset | Cohort | n | Mean ΔWER pp | Mean Δvalid MAE | Mean Δhidden rel-L2 | Levels WER negative | Levels MAE positive |
|---|---|---:|---:|---:|---:|---:|---:|
| CommonVoice17 Greek | full | 688 | +0.0898 | +0.2090 | +0.00765 | 2/6 | 6/6 |
| CommonVoice17 Greek | failure_excluded | 688 | +0.0898 | +0.2090 | +0.00765 | 2/6 | 6/6 |
| LibriSpeech | full | 1120 | -0.0295 | +0.0866 | +0.00375 | 3/6 | 6/6 |
| LibriSpeech | failure_excluded | 1120 | -0.0295 | +0.0866 | +0.00375 | 3/6 | 6/6 |
| VoxForge Greek | full | 240 | -1.6653 | +0.0330 | +0.00467 | 5/6 | 5/6 |
| VoxForge Greek | failure_excluded | 237 | -0.1909 | +0.0334 | +0.00473 | 4/6 | 5/6 |

VoxForge Greek (n=240; contains the failure recordings) shows the largest full-cohort WER benefit; CommonVoice17 Greek (n=688) and LibriSpeech (n=1,120) show much smaller and less consistent WER differences, while valid MAE worsens consistently across datasets. Because language, dataset, channel, duration, and speaker exposure are confounded, these descriptive differences are not assigned a causal dataset or language effect.

## 4. Uncertainty interpretation

- Per-level WER 95% cluster-bootstrap intervals all include zero; full-cohort average interval [−0.7602, +0.0210] marginally includes zero. Failure-excluded average narrows to [−0.0943, +0.0210] with point −0.037 pp. The evidence supports a **small failure-sensitive point change**, not a resolved universal recognition improvement.
- Valid-MAE and hidden rel-L2 intervals exclude zero at six of six levels in point direction (only δ=0.00 valid-MAE level interval includes zero), establishing systematic worsening of agreement with the S0-implementing QDQ reference.
- Because the six levels share recordings, the encoder graphs share almost all weights, and the reference is fixed, the contrasts are correlated; no six-trial sign test or multiplicity-adjusted significance claim is made. All Softmax analyses are exploratory and unadjusted.
