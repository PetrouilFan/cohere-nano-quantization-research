# Uncertainty audit: what each interval means and whether it includes zero

All intervals below are 95% intervals unless stated. "Predictive MC" is the frozen Phase 5.24 single-draw predictive Monte Carlo recipe: sample one of 1,000 stored calibration draws uniformly, then resample evaluation speaker clusters within fold×dataset strata (2,000 draws, seed 52430), sharing cluster and calibration-draw weights across methods. It describes one calibration draw plus evaluation sampling, not the mean over calibration draws. "Mean-over-draws" averages all 1,000 stored calibration draws inside each of 2,000 evaluation-bootstrap draws (seed 52430); it is a sensitivity analysis for average selection performance, not the prespecified predictive interval.

## 1. Selection-method differences at B=128

- Predictive MC: all 36 method-vs-method differences include zero (`METHOD_PAIRWISE_CONTRASTS_B128.csv`). No pair is resolved. This includes the primary S5−S4 = −0.1101 pp [−0.8756, +0.1765].
- Mean-over-draws, dataset-stratified evaluation bootstrap (`METHOD_PAIRWISE_MEAN_OVER_DRAWS_B128.csv`): 6 of 36 pairwise intervals exclude zero, all of the form Frozen minus another method with positive difference: S0−S2 +0.2065 [0.0747, 0.3324]; S0−S3 +0.1696 [0.0404, 0.2892]; S0−S5 +0.2714 [0.0909, 0.5005]; S0−S6 +0.2895 [0.0669, 0.6085]; S0−S7 +0.2545 [0.0647, 0.5047]; S0−S8 +0.2854 [0.0328, 0.6774]. S0−S1 and S0−S4 include zero, as do all contrasts among S1–S8. These are exploratory sensitivity results; the single-draw predictive intervals do not resolve them.
- Primary S5−S4 mean-over-draws: fold×dataset [−0.3725, +0.0449]; dataset-stratified [−0.3991, +0.0531]; both include zero.
- S5−S7 = −0.0170 pp [−0.7799, +0.7575]; S4−S7 = +0.0931 [−0.2245, +0.8311]; S7−S8 = +0.0290 [−0.7370, +0.7712]; all predictive intervals include zero.

## 2. Regret relative to oracle

- Per-fold oracle (5.4920% WER observed): all nine methods have predictive regret intervals strictly above zero (0/9 include zero): S0 [0.2301, 1.2386]; S1 [0.0717, 1.0805]; S2 [0.0122, 1.2066]; S3 [0.0326, 1.2010]; S4 [0.0457, 1.2123]; S5 [0.0089, 1.1605]; S6 [0.0354, 1.1664]; S7 [0.0358, 1.1355]; S8 [0.0540, 1.1018]. All also exclude zero when the per-fold oracle is recomputed in every bootstrap sample.
- Global fixed oracle (S1_bp06, 5.6100% observed): only S0 Frozen has a predictive regret interval above zero [0.1293, 1.1271] (recomputed-winner [0.1757, 1.1447]); S1–S8 include zero (e.g. S5 [−0.1069, 1.0278], recomputed [−0.0841, 1.0364]). The observed global winner remains winner in 55.35% of bootstrap samples; recomputed global oracle mean is 5.5926% [5.1293, 6.0953].
- Oracle intervals conditioned on observed winners are optimistic and do not represent a population optimum. Recomputed-winner columns are a sensitivity analysis over winner selection uncertainty.

## 3. Candidate-level recognition contrasts and endpoints

- Candidate endpoint WER 95% cluster bootstrap intervals (20,000 draws, seed 52420) all overlap broadly; no universal-best claim. S1_bp06 5.6100% [5.0913, 6.1704]; S0_bp02 5.7038% [5.1471, 6.2866]; Frozen 6.1335% [5.3896, 7.0577].
- Paired candidate contrasts: 20 of 66 exclude zero (`CANDIDATE_PAIRWISE_CONTRASTS.csv`). Examples: S1_bp06−Frozen = −0.5235 pp [−1.2219, −0.1107]; S0_bp02−Frozen = −0.4297 [−1.1294, −0.0091]. These candidate-vs-Frozen contrasts are exploratory and come from 11 correlated comparisons. Near-optimal pairwise contrasts all include zero (S1_bp06 vs S1_bp02, S1_bp04, S0_bp02, S0_bp06).
- CER: S0_bp02 1.759495% (3,172/180,279) is marginally lower than S1_bp06 1.760050% (3,173/180,279); difference one character edit, not practically meaningful.

## 4. Candidate-level numerical-to-recognition rank correlations

- Point correlations and 95% cluster-bootstrap intervals are in `RANKING_BOOTSTRAP_RESULTS_PUBLIC.json` and `MATCHED_RANK_CORRELATIONS.csv`. Full-cohort bootstrap percentile intervals are wide and include zero for 11 of 12 metrics; M12 pseudo-transcript disagreement has a positive full-cohort interval but the smallest gain after exclusion. Failure-excluded increases are large in point estimates, but for every metric the paired bootstrap interval for the change includes zero (e.g. M3 +0.415 [−0.010, +0.918]; M1 +0.319 [−0.056, +0.769]).
- These intervals describe recording/speaker resampling conditional on this fixed 12-configuration family, not uncertainty over independent ASR architectures. The 12 configurations are related conditions, not 12 independent models.

## 5. Softmax paired effects

- Equal-weight average over six bias levels (shared cluster bootstrap, 20,000 draws, seed 52501; exploratory): valid MAE +0.1214 codes [0.0943, 0.1503] (all six levels worse; average interval excludes zero), hidden rel-L2 +0.00517 [0.00421, 0.00623], WER −0.2542 pp [−0.7602, +0.0210] (all six point estimates negative; average interval marginally includes zero), failure-excluded WER −0.0369 pp [−0.0943, +0.0210] (5/6 negative; includes zero). CER −0.1565 pp [−0.5347, +0.0528]; word edits −84.0 [−245.8, +7.0] full, −12.2 [−31.2, +7.0] excluded.
- No naive six-independent-trial binomial test is used; levels share recordings and related models. Individual level intervals are exploratory and unadjusted.

## 6. Summary of corrected statements

1. Do not state that "all Monte Carlo intervals span zero." Per-fold regret intervals exclude zero for all methods; candidate-vs-Frozen and candidate-pair contrasts include 20/66 resolved pairs; mean-over-draws sensitivity resolves several Frozen comparisons; global-oracle regret resolves only S0 predictively.
2. Distinguish single-draw predictive intervals from mean-over-draws sensitivity intervals, and selection-method contrasts from regret and candidate-level intervals.
3. Do not interpret non-significance as equivalence, or oracle point values as population optima.
