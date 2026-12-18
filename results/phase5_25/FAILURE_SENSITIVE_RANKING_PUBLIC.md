# Failure-sensitive configuration ranking (exploratory post-hoc analysis)

**Status:** exploratory analysis of existing 2,048-recording measurements after independent review; not a prespecified confirmatory hypothesis. The complete 2,048 cohort remains primary. The common failure-excluded cohort is a sensitivity analysis defined by observed decoder outcomes, not an unbiased estimate of a hypothetical failure-free deployment population. The 12 configurations are related conditions, not 12 independent models.

## 1. Data and methods

- Sources: private archived per-recording records (not redistributed) containing M1–M12 for 12 configurations, per-recording word edits/reference counts and failure flags, and 99 metadata speaker clusters across three datasets; public aggregate outputs are in this directory.
- Aggregate numerical score = recording-equal mean across recordings; corpus WER = total word edits / total reference words × 100. Both were recomputed from per-recording records, not inferred from published candidate means.
- Failure union recovered exactly from candidate `hit_limit` flags: **VF-A, VF-B, VF-C**; common excluded N = **2,045** (same 99 clusters; reference words 33,048 → **32,986**, characters 180,279 → 179,904; excluded recordings contain 62 reference words). All candidates lose the same three recordings.
- Bootstrap: 20,000 replicates, seed 52500, dataset-stratified speaker-cluster resampling (99 clusters; sample clusters with replacement within each dataset, preserve all recordings and all 12 candidate metrics; cluster multiplicities multinomial-equivalent). Shared weights across all candidates, metrics, and paired cohorts; aggregate metrics, paired WER, rankings, Spearman/Kendall, top-3 overlap and regret recomputed in every replicate. No degenerate replicates (0 zero-denominator or zero-variance samples).
- Correlations use rank correlation across configurations (n=12; ties handled by average ranks / Kendall tau-b). Pairwise agreement = fraction of 66 candidate pairs ordered the same way. "Regret" is corpus WER of the numerical optimum minus best observed WER in that cohort. Numerical metrics are fidelity errors relative to R_QDQ, so lower is treated as better.

## 2. Main point results (full vs fixed-excluded vs matched-excluded)

| Metric | Full Spearman (boot mean [95% CI]) | Fixed numerical / excluded WER | Matched failure-excluded | Δ matched−full [95% CI] | P(Δ>0) |
|---|---:|---:|---:|---:|---:|
| Full-tensor MAE | 0.357; boot 0.367 [-0.091, 0.849] | 0.783; boot 0.686 [0.448, 0.867] | 0.790; boot 0.686 [0.448, 0.867] | +0.319 [-0.056, +0.769] | 0.721 |
| Valid-frame MAE | 0.252; boot 0.289 [-0.210, 0.853] | 0.797; boot 0.716 [0.480, 0.895] | 0.797; boot 0.715 [0.477, 0.895] | +0.426 [-0.014, +0.951] | 0.810 |
| Hidden relative L2 | 0.315; boot 0.337 [-0.147, 0.881] | 0.846; boot 0.752 [0.524, 0.916] | 0.846; boot 0.752 [0.524, 0.914] | +0.415 [-0.010, +0.918] | 0.817 |
| Hidden cosine distance | 0.315; boot 0.340 [-0.140, 0.881] | 0.846; boot 0.755 [0.529, 0.916] | 0.846; boot 0.754 [0.525, 0.916] | +0.414 [-0.009, +0.916] | 0.819 |
| Channel-normalized MAE | 0.413; boot 0.390 [-0.084, 0.897] | 0.881; boot 0.774 [0.552, 0.930] | 0.881; boot 0.773 [0.552, 0.930] | +0.383 [-0.014, +0.855] | 0.814 |
| Teacher-forced KL | 0.462; boot 0.388 [-0.102, 0.867] | 0.797; boot 0.706 [0.462, 0.888] | 0.797; boot 0.708 [0.466, 0.888] | +0.320 [-0.049, +0.797] | 0.748 |
| Jensen-Shannon divergence | 0.287; boot 0.360 [-0.140, 0.867] | 0.776; boot 0.712 [0.469, 0.895] | 0.825; boot 0.714 [0.469, 0.895] | +0.353 [-0.042, +0.847] | 0.756 |
| Top-1 disagreement | 0.385; boot 0.384 [-0.140, 0.853] | 0.734; boot 0.704 [0.462, 0.895] | 0.734; boot 0.706 [0.468, 0.895] | +0.322 [-0.028, +0.836] | 0.794 |
| Token-margin violations | 0.378; boot 0.401 [-0.070, 0.869] | 0.818; boot 0.721 [0.483, 0.893] | 0.818; boot 0.721 [0.483, 0.891] | +0.320 [-0.044, +0.790] | 0.745 |
| EOS probability distortion | 0.448; boot 0.431 [-0.063, 0.895] | 0.846; boot 0.744 [0.497, 0.923] | 0.846; boot 0.744 [0.498, 0.923] | +0.313 [-0.046, +0.792] | 0.755 |
| Reference NLL increase | 0.294; boot 0.343 [-0.154, 0.851] | 0.734; boot 0.687 [0.438, 0.879] | 0.734; boot 0.687 [0.441, 0.879] | +0.344 [-0.049, +0.846] | 0.742 |
| Pseudo-transcript error | 0.545; boot 0.536 [0.217, 0.837] | 0.727; boot 0.694 [0.438, 0.893] | 0.685; boot 0.678 [0.413, 0.881] | +0.142 [-0.056, +0.434] | 0.771 |

- Complete-cohort values reproduce the external review's preliminary calculations exactly for all 12 metrics (e.g., full MAE 0.357, valid MAE 0.252, hidden rel-L2 0.315, channel-normalized MAE 0.413, TF KL 0.462, JS 0.287, top-1 0.385, margin violations 0.378, EOS distortion 0.448, NLL increase 0.294, pseudo-transcript 0.545).
- With numerical aggregates held fixed at the complete cohort and WER recomputed after excluding the three limit recordings, correlations rise to 0.686–0.774 for metrics M1–M11 and 0.678–0.694 for M12 (bootstrap means differ slightly from point Spearman because of nonlinearity under resampling).
- The **matched** exclusion (both numerical metrics and WER recomputed on the same 2,045 recordings) gives almost identical point correlations to the fixed-numerical sensitivity for M1–M11, and 0.678 for M12 (vs 0.694 fixed) — no evidence that the increase is an artifact of mismatched numerical aggregation.

## 3. Uncertainty and whether the increase is resolved

Paired bootstrap 95% intervals for Δ(Spearman, matched excluded − full) are displayed above. **Every metric's delta interval includes zero** (M3 +0.415 [−0.010, +0.918]; M2 +0.426 [−0.014, +0.951]; M1 +0.319 [−0.056, +0.769]; M5 +0.383 [−0.014, +0.855]; M6 +0.320 [−0.049, +0.797]; M12 +0.142 [−0.056, +0.434]). The probability that the point change is positive is 0.72–0.82 across M1–M11 and 0.77 for M12. Full-cohort bootstrap Spearman intervals are wide (M3 full mean 0.337 [−0.147, +0.881]); failure-excluded intervals are much narrower and mostly positive (M3 mean 0.752 [0.524, 0.914]). Thus the descriptive increase is consistent across metrics but **not statistically resolved under cluster resampling**; the interval width reflects 99 clusters and 12 related configurations. Full-cohort M12 is the only metric whose bootstrap full-cohort interval excludes zero (mean 0.536 [0.217, 0.837]), but its increase after exclusion is the smallest (+0.14).

## 4. Influence: one recording and one dataset dominate

Influence table for selected metrics (matched analysis removes the row/cluster/dataset from both numerical and recognition aggregates; full point reference shown):

| Metric | Excluded unit | N | Full Spearman | Matched Spearman | Δ matched−full | Matched WER regret (pp) |
|---|---|---:|---:|---:|---:|---:|
| M1 | VF-A | 2047 | 0.357 | 0.727 | +0.371 | 0.030 |
| M1 | VF-B | 2047 | 0.357 | 0.210 | -0.147 | 0.357 |
| M1 | VF-C | 2047 | 0.357 | 0.328 | -0.029 | 0.372 |
| M1 | VF-A + VF-B + VF-C | 2045 | 0.357 | 0.790 | +0.434 | 0.015 |
| M3 | VF-A | 2047 | 0.315 | 0.769 | +0.455 | 0.030 |
| M3 | VF-B | 2047 | 0.315 | 0.161 | -0.154 | 0.357 |
| M3 | VF-C | 2047 | 0.315 | 0.247 | -0.068 | 0.372 |
| M3 | VF-A + VF-B + VF-C | 2045 | 0.315 | 0.846 | +0.531 | 0.015 |
| M6 | VF-A | 2047 | 0.462 | 0.762 | +0.301 | 0.030 |
| M6 | VF-B | 2047 | 0.462 | 0.280 | -0.182 | 0.357 |
| M6 | VF-C | 2047 | 0.462 | 0.402 | -0.059 | 0.372 |
| M6 | VF-A + VF-B + VF-C | 2045 | 0.462 | 0.797 | +0.336 | 0.015 |
| M12 | VF-A | 2047 | 0.545 | 0.678 | +0.133 | 0.030 |
| M12 | VF-B | 2047 | 0.545 | 0.406 | -0.140 | 0.055 |
| M12 | VF-C | 2047 | 0.545 | 0.501 | -0.045 | 0.045 |
| M12 | VF-A + VF-B + VF-C | 2045 | 0.545 | 0.685 | +0.140 | 0.015 |

- **VF-A alone** raises matched Spearman for M3 from 0.315 to 0.769 (+0.455); removing VF-B or VF-C alone lowers it (0.161 / 0.247), while removing the union gives 0.846 (+0.531). The increase is therefore not simply "more failures removed = higher correlation": it is dominated by the single S0_bp06/S0_bp08 failure at VF-A, with partial offsetting effects from VF-B and VF-C.
- **Dataset composition strongly affects the association.** Matched leave-one-dataset-out correlations for M3 are: excluding VoxForge (leaving CommonVoice+LibriSpeech, n=1,808) 0.888; excluding LibriSpeech (leaving CommonVoice+VoxForge, n=928) 0.042; excluding CommonVoice (leaving VoxForge+LibriSpeech, n=1,360) −0.028. For M6 the corresponding values are 0.769, 0.277, and −0.021. The most influential individual speaker cluster is `most influential speaker cluster` (8 recordings; removing it raises matched M3 from 0.315 to 0.783, Δ=+0.469, and M6 from 0.462 to 0.797, Δ=+0.336). The association therefore depends jointly on inclusion of particular recordings/clusters and dataset composition; it is not evidence of a dataset-general numerical-to-recognition law.
- Leave-one-speaker-cluster ranges (matched): M3 0.245–0.783; M6 0.364–0.797; M12 0.497–0.629. See `RANKING_INFLUENCE.csv` for all 12 metrics × 99 clusters + 3 datasets + 3 failures + union.

## 5. Subgroups, near-optimal ranking, and selection regret

| Subset | Metric | Full Spearman | Matched-excluded Spearman | Best metric / best WER (full) | Full regret (pp) | Matched regret (pp) |
|---|---|---:|---:|---|---:|---:|
| S0_original_softmax (6 cands) | M1 | 0.543 | 0.829 | S0_bp06 / S0_bp02 | 0.278 | 0.000 |
| S0_original_softmax (6 cands) | M3 | 0.600 | 0.943 | S0_bp06 / S0_bp02 | 0.278 | 0.000 |
| S0_original_softmax (6 cands) | M6 | 0.543 | 0.829 | S0_bp06 / S0_bp02 | 0.278 | 0.000 |
| S0_original_softmax (6 cands) | M12 | 0.600 | 0.829 | S0_bp06 / S0_bp02 | 0.278 | 0.000 |
| Corr 1/256-lattice (6 cands) | M1 | 0.771 | 0.771 | S1_bp06 / S1_bp06 | 0.000 | 0.000 |
| Corr 1/256-lattice (6 cands) | M3 | 0.829 | 0.829 | S1_bp06 / S1_bp06 | 0.000 | 0.000 |
| Corr 1/256-lattice (6 cands) | M6 | 0.829 | 0.829 | S1_bp06 / S1_bp06 | 0.000 | 0.000 |
| Corr 1/256-lattice (6 cands) | M12 | 0.543 | 0.543 | S1_bp04 / S1_bp06 | 0.064 | 0.036 |
| exclude_negative_bias_control (10 cands) | M1 | 0.067 | 0.648 | S0_bp06 / S1_bp06 | 0.372 | 0.015 |
| exclude_negative_bias_control (10 cands) | M3 | -0.018 | 0.745 | S0_bp06 / S1_bp06 | 0.372 | 0.015 |
| exclude_negative_bias_control (10 cands) | M6 | 0.200 | 0.648 | S0_bp06 / S1_bp06 | 0.372 | 0.015 |
| exclude_negative_bias_control (10 cands) | M12 | 0.358 | 0.467 | S1_bp04 / S1_bp06 | 0.064 | 0.015 |
| coarse_grid (8 cands) | M1 | 0.262 | 0.762 | S0_bp08 / S1_bp04 | 0.415 | 0.112 |
| coarse_grid (8 cands) | M3 | 0.286 | 0.881 | S0_bp04 / S1_bp04 | 0.336 | 0.000 |
| coarse_grid (8 cands) | M6 | 0.524 | 0.786 | S0_bp08 / S1_bp04 | 0.415 | 0.112 |
| coarse_grid (8 cands) | M12 | 0.619 | 0.952 | S1_bp04 / S1_bp04 | 0.000 | 0.000 |
| strong_compensation_bp04_bp06_bp08 (6 cands) | M1 | -0.029 | 0.429 | S0_bp06 / S1_bp06 | 0.372 | 0.015 |
| strong_compensation_bp04_bp06_bp08 (6 cands) | M3 | -0.257 | 0.657 | S0_bp06 / S1_bp06 | 0.372 | 0.015 |
| strong_compensation_bp04_bp06_bp08 (6 cands) | M6 | 0.200 | 0.429 | S0_bp06 / S1_bp06 | 0.372 | 0.015 |
| strong_compensation_bp04_bp06_bp08 (6 cands) | M12 | 0.829 | 0.143 | S1_bp04 / S1_bp06 | 0.064 | 0.015 |

- Within the Corr (1/256-lattice; historically labelled corrected) Softmax family, M3/M6 already track WER strongly (0.829 full and excluded) and pick S1_bp06; within S0, correlations rise after exclusion but the best numerical candidate in the full cohort is S0_bp06 while S0's best WER is S0_bp02 (full regret 0.278 pp) and S0_bp06 becomes tied after exclusion. The pooled high correlation is also inflated by weak negative-bias controls: excluding `bm02` leaves full-cohort M3 Spearman −0.018, rising to 0.745 after exclusion.
- **High rank correlation does not guarantee good selection regret.** For example, M3 matched Spearman 0.846 selects S0_bp06, whose full-cohort WER is 5.982% versus best S1_bp06 5.610% (regret 0.372 pp); only after excluding failures does that regret shrink to 0.015 pp (5 edits). M5 (channel-normalized MAE, highest matched Spearman 0.881) has the same regret. Conversely M9 (margin violations) has Spearman 0.378 full but picks S1_bp06 (regret 0). Among the strongest near-optimal candidates (S1_bp06, S1_bp02, S1_bp04, S0_bp02), rank ordering remains uncertain in bootstrap resampling (`RANKING_STABILITY.csv`; paired candidate CIs overlap widely). Correlation across grossly different configurations does not resolve near-optimal deployment choice.

## 6. Conditional interpretation

The data are **consistent with**, but do not establish, the interpretation that numerical fidelity tracks gross ordinary recognition behavior better than it anticipates rare, high-cost autoregressive decoding failures. The exclusion criterion is defined from observed decoder outcomes; the analysis does not estimate a hypothetical population without failures. There is no predictive evidence that numerical metrics predict rare failures: the failure recordings were identified by decoder outcomes, and three cases with matched controls are too few for a predictive threshold. The 12 configurations are related experimental conditions; bootstrap intervals describe recording/speaker sampling conditional on this fixed family, not uncertainty over ASR architectures. The complete-cohort negative selection result remains primary and is not overturned by this post-hoc sensitivity.
