# Final statistical and methodological corrections (Phase 5.25)

Scope: independent verification and correction of the Phase 5.24 primary analysis using existing per-recording measurements. No new model inference, board execution, or primary hypothesis was introduced. Phase 5.24 confirmatory estimands remain unchanged; the new rank-correlation and Softmax analyses are post-hoc exploratory analyses of the same fixed 12-configuration family.

## 1. Primary selection contrast (B = 128 recordings)

Verified from archived per-recording selection decisions, calibration draws and evaluation outcomes (private, not redistributed); aggregate numerical verification is in `STATISTICAL_CORRECTIONS_VERIFIED.json`, with public summaries/figure data in this directory and `analysis/phase5_25/README.md`.

| Quantity | Value |
|---|---:|
| S5 (M6 teacher-forced KL) minus S4 (M3 hidden relative L2), mean across 1,000 paired calibration draws | **−0.1101 pp WER** |
| Calibration-draw SD of the paired difference | 0.2041 pp |
| 2.5th–97.5th percentile of the 1,000 draw-level differences | [−0.4388, +0.1423] pp |
| Fraction of the 1,000 calibration draws with S5 lower WER than S4 | 558/1,000 (55.8%) |
| Frozen-protocol predictive Monte Carlo interval: one uniformly sampled calibration draw + evaluation speaker-cluster bootstrap (2,000 draws, seed 52430) | **[−0.8756, +0.1765] pp** |
| Mean-over-draws sensitivity interval, fold×dataset evaluation bootstrap (2,000 draws, seed 52430) | **[−0.3725, +0.0449] pp** |
| Mean-over-draws sensitivity interval, dataset-stratified evaluation bootstrap (2,000 draws, seed 52430) | **[−0.3991, +0.0531] pp** |

Interpretation: the point estimate averages over calibration draws; the prespecified MC interval is **predictive for one calibration draw plus evaluation resampling**, not a confidence interval for the 1,000-draw mean. The mean-over-draws sensitivity interval is narrower and still spans zero. Non-significance is not equivalence. S5−S7 = −0.0170 pp [−0.7799, +0.7575]; S4−S7 = +0.0931 pp [−0.2245, +0.8311]; S7−S8 = +0.0290 pp [−0.7370, +0.7712] (all predictive MC, seed 52430).

## 2. Oracle definitions and uncertainty

Two comparators are now reported with equal visibility:

- **Per-fold oracle:** 5.4920% pooled WER (CER 1.7140%): selects the empirical best candidate separately in each evaluation fold (fold 0 S0_bp02; fold 1 S1_bp06; fold 2 S0_bp06; fold 3 S1_bp08; fold 4 S1_bp06). It is an optimistic, non-deployable upper bound.
- **Global fixed empirical oracle:** **S1_bp06, 5.6100% WER** (CER 1.7600%), the best single fixed configuration. A deployment normally selects one fixed configuration, so this is the more practical empirical comparator. Frozen S0_b00 is 6.1335%.

Observed selected WER and both regrets at B=128 (percentage points; predictive MC intervals in `ORACLE_COMPARISON.csv`):

| Method | Selected WER % | Regret vs per-fold oracle | Regret vs global fixed oracle | Δ vs Frozen | Δ vs random |
|---|---:|---:|---:|---:|---:|
| S0 retain Frozen | 6.1335 | 0.6415 | 0.5235 | 0.0000 | +0.2554 |
| S1 uniform random | 5.8781 | 0.3861 | 0.2681 | −0.2554 | 0.0000 |
| S2 min M1 full MAE | 5.9291 | 0.4370 | 0.3190 | −0.2044 | +0.0510 |
| S3 min M2 valid MAE | 5.9651 | 0.4731 | 0.3551 | −0.1684 | +0.0870 |
| S4 min M3 hidden rel-L2 | 5.9760 | 0.4840 | 0.3660 | −0.1575 | +0.0979 |
| S5 min M6 teacher-forced KL | 5.8660 | 0.3740 | 0.2560 | −0.2675 | −0.0121 |
| S6 min M8 top-1 disagreement | 5.8486 | 0.3566 | 0.2386 | −0.2849 | −0.0295 |
| S7 min M12 pseudo-transcript | 5.8830 | 0.3909 | 0.2729 | −0.2506 | +0.0049 |
| S8 human-labelled calibration WER | 5.8540 | 0.3620 | 0.2440 | −0.2795 | −0.0241 |

S5−S7 is −0.0170 pp.

**Oracle interval disclosure.** Existing intervals condition on the observed winners (fixed per-fold candidate identities and fixed global winner S1_bp06). Because those winners were selected on the same evaluation cohort, the intervals are optimistic and do not represent the true population optimum. A sensitivity analysis re-ran the oracle selection inside every evaluation bootstrap sample (`ORACLE_COMPARISON.csv`, columns `*_recomputed_ci95_*`):

- Per-fold oracle bootstrap mean 5.4344% WER (95% interval [4.9728, 5.9355]) versus observed-winner point 5.4920%; all method regrets vs the recomputed per-fold oracle still exclude zero (e.g. S0 0.3214–1.2963 pp; S2 0.0810–1.2582 pp; S5 0.0773–1.1984 pp).
- Global fixed oracle bootstrap mean 5.5926% [5.1293, 6.0953]; the observed winner S1_bp06 remains the winner in only **55.35%** of bootstrap samples. With recomputed global-oracle winners, S0 regret still excludes zero [0.1757, 1.1447], while S1–S8 global-oracle regret intervals include zero (e.g. S5 [−0.0841, +1.0364]).

The observed oracle values are not claimed as the true population optimum.

## 3. Correcting the blanket "all intervals span zero" statement

`UNCERTAINTY_AUDIT.md` and `METHOD_PAIRWISE_CONTRASTS_B128.csv` / `METHOD_PAIRWISE_MEAN_OVER_DRAWS_B128.csv` enumerate every comparison:

- **Competing selection methods at B=128, single-draw predictive MC:** all 36 pairwise method differences include zero (0/36 exclude zero). S4−S5 = +0.1101 pp [−0.1765, +0.8756]; S5−S6 = +0.0174 pp; S5−S8 = +0.0120 pp; S6−S8 = −0.0053 pp.
- **Regret vs per-fold oracle:** all nine methods have predictive 95% intervals strictly above zero (S0 [0.2301, 1.2386]; lowest S5 [0.0089, 1.1605]); recomputed-oracle intervals also exclude zero for all nine.
- **Regret vs global fixed oracle:** only S0 Frozen excludes zero [0.1293, 1.1271] predictively (recomputed [0.1757, 1.1447]); S1–S8 include zero predictively.
- **Method vs Frozen (single-draw predictive):** all differences include zero. In the mean-over-draws dataset-stratified sensitivity, S2, S3, S5, S6, S7 and S8 beat Frozen with intervals excluding zero (e.g. S0−S5 = +0.2714 pp [0.0909, 0.5005]; S0−S8 = +0.2854 [0.0328, 0.6774]); S0 vs S1 and S0 vs S4 still include zero. These are exploratory sensitivities averaged over draws, not new confirmatory tests.
- **Method vs random:** all single-draw predictive differences include zero.
- **Candidate-level pairwise WER contrasts (full 2,048 cohort, 20,000 cluster bootstrap, seed 52420):** **20 of 66** pairs exclude zero (`CANDIDATE_PAIRWISE_CONTRASTS.csv`). These include S1_bp06−Frozen = −0.5235 pp [−1.2219, −0.1107], S0_bp02−Frozen = −0.4297 [−1.1294, −0.0091], and several weak negative-control pairs. Among near-optimal candidates, all contrasts still include zero (S1_bp06−S1_bp02 −0.0363 [−0.0912, +0.1649]; S1_bp06−S1_bp04 −0.0635 [−0.0788, +0.2085]; S1_bp06−S0_bp02 +0.0938 [−0.0585, +0.2451]; S1_bp06−S0_bp06 +0.3722 [−0.0887, +1.1812]).
- **Candidate endpoint intervals:** all 12 candidate WER 95% intervals overlap broadly; no universal-best claim. Candidate-level intervals are descriptive and not multiplicity-adjusted.

## 4. CER correction

Raw counts: reference characters = 180,279. S0_bp02 has 3,172 character edits = **1.759495% CER**, marginally lower than S1_bp06's 3,173 edits = **1.760050% CER** (difference 1 character edit, 0.00055 pp). Earlier text that called S1_bp06 the lowest-CER candidate is corrected: **S0_bp02 is the lowest observed CER**; S1_bp06 remains the lowest observed WER (1,854 vs 1,885 word edits). The one-character difference has no practical significance and is not highlighted as a result.

## 5. Computational cost

Verified against per-recording timing fields and original scripts (`COST_ACCOUNTING_PUBLIC.md`): encoder M1–M5 **2.3547 worker-seconds per recording**; teacher-forced M6/M8 **65.6063** lockstep pass + reference free decode **4.5105** = **70.1168**; pseudo-transcript M12 = 12 candidate decodes 62.8528 + reference decode 4.5105 = **67.3633**; S8 = 12 candidate decodes **62.8528** + 128 human transcripts, annotation unmeasured. Reference encoder outputs pre-existed M1–M5 (reference encoder execution not included); reference decoder execution is included for M6–M11 via the 4.51 s reference free decode and for M12; S8 excludes the reference model. Common board encoder execution (~2.88 s/recording for all 12 candidates at ~0.24 s each) is excluded and shared by candidate-scoring methods. Values are sums of per-item worker wall durations divided by 2,048 (worker-wall per recording), not CPU time, with 1-thread ORT per worker and differing observed concurrency: encoder 2 workers, teacher-forced 8 workers, decoders 2+ workers. M6/M8 share one lockstep pass; M12 and S8 share the same candidate decode work conceptually; reported per-method costs are not additive independent work. The ~30× ratio of 70.12 to 2.35 is serial-equivalent worker-wall compute under those observed concurrency settings; the B=128 batch wall-time ratio at observed concurrency is ~9×, and adding common board encoder inference gives ~14×. It is implementation-specific, not an end-to-end wall-clock ratio or an algorithmic lower bound.

## 6. Candidate-selection separation and prior exposure

Verified `selection_core.py` whitelist and 19/19 separation tests: the core path never reads human transcripts, reference word lengths, or WER/edit fields; decisions were persisted before joining recognition outcomes. However, recognition/outcome tables already existed in the project before final persistence (four historical candidate outcomes were known before the phase; all recognition tables were scored before final selection execution). Therefore this is **software/data-path separation**, not an outcome-blind historical archive. The 2,048 cohort is not virgin/upstream-unseen. The strict novel-metadata-label intersection is n=308 recordings / 11 clusters, English-only LibriSpeech, 7,570 reference words; it is exploratory and too narrow (and language-confounded) to replace the primary cohort. Eight new candidate outcomes were unobserved at protocol freeze; the four reused candidate outcomes were previously known.

## 7. Reproducibility and multiplicity

- Phase 5.23 primary four-estimand family: only E1 (Frozen→G4 WER) has a valid protocol-defined cluster sign-flip p = 9.9995×10⁻⁵ = 2/20,001 (one step above the 1/20,001 resolution floor); conservative family-size-4 bound 4p = 0.00039998 is not a formal Holm adjustment; E2–E4 have bootstrap CIs only, and no p-value is invented.
- Phase 5.24 primary family: single prespecified S5 vs S4 contrast at B=128; all other method/budget/subset contrasts remain exploratory; no phase mixing.
- Phase 5.25 analyses (rank sensitivity, Softmax paired effects, mean-over-draw sensitivity, oracle recomputation) are explicitly post-hoc exploratory.
- The private and public analysis scripts recompute outputs deterministically from authoritative/public-safe aggregate records; public statistical regression fixtures check the final numbers. Public reproduction is Level 2 (aggregate/figure checks), not full per-recording bootstrap replay.
