# Softmax intervention analysis (exploratory post-hoc analysis)

**Status:** exploratory paired analysis of the already measured 2×6 factorial grid; not a prespecified confirmatory contrast. Here S1/Corr denotes the 1/256-lattice Softmax output encoding (historically labelled "corrected"; the label does not assert improved physical arithmetic), and S0/Orig is the original encoding. Six bias levels share recordings and related encoder graphs; individual intervals are unadjusted and no naive six-trial binomial test is used.

## 1. Intervention and estimands

The Corr factor changes only the quantized Softmax output encoding in all 24 sequence blocks: the 24 `b*_qp_scale` initializers are set to 1/256 and the 24 `b*_qp_zp` initializers to zero (48 initializers), giving a natural 1/256 probability lattice. Node topology, learned quantized weights, activation quantizers, rotation, I/O, platform runtime, decoder, and data are unchanged. S0 retains the original frozen encoding. The common desktop reference R_QDQ is the frozen W8A8 QDQ CPU graph and **implements the original S0 encoding**; it was not altered to match S1.

For each fixed projection-bias level δ ∈ {−0.02, 0, +0.02, +0.04, +0.06, +0.08}, the paired contrast is S1 minus S0 on the same 2,048 recordings (or the common 2,045 failure-excluded cohort). Numerical outcomes are recording-equal means of per-recording differences; corpus WER/CER contrasts are ratio differences recomputed from raw edit/reference counts; word/character/substitution/insertion/deletion differences are paired sums. Recording-level improved/tied/worsened counts compare word edits for S1 vs S0 on the same recording. Uncertainty uses a shared dataset-stratified speaker-cluster bootstrap (20,000 replicates, seed 52501) over the 99 clusters; all six levels and all endpoints share weights, and ratio statistics are recomputed within each replicate.

The overall conditional Softmax effect is the **equal-weight average of the six fixed-level contrasts** (each level weight 1/6). It answers: averaged over this fixed, non-random set of six bias levels, what is the direction/magnitude of changing S0→S1? It is not a population effect over bias values or models.

## 2. Per-level verified paired effects

| Cohort | Bias | S0 WER % | S1 WER % | ΔWER pp [95% CI] | Δword edits [95% CI] | Δvalid MAE [95% CI] | Δhidden rel-L2 | ΔTF KL | Δpseudo error | Recording word-edit I/T/W | Hit-limit S0→S1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Complete cohort (N=2,048) | bm02 (-0.02) | 6.124 | 6.043 | -0.082 [-0.353, +0.199] | -27 [-116, +65] | +0.0952 [+0.0314, +0.1587] | +0.0041 | -0.0001 | +0.0019 | 166/1729/153 | 0→1 |
| Complete cohort (N=2,048) | b00 (+0.00) | 6.134 | 5.825 | -0.309 [-0.963, +0.082] | -102 [-314, +28] | +0.0634 [-0.0044, +0.1297] | +0.0037 | -0.0001 | +0.0011 | 176/1714/158 | 1→0 |
| Complete cohort (N=2,048) | bp02 (+0.02) | 5.704 | 5.646 | -0.057 [-0.216, +0.101] | -19 [-71, +33] | +0.1179 [+0.0510, +0.1849] | +0.0054 | +0.0003 | +0.0012 | 174/1717/157 | 0→0 |
| Complete cohort (N=2,048) | bp04 (+0.04) | 6.009 | 5.674 | -0.336 [-1.069, +0.093] | -111 [-348, +31] | +0.1504 [+0.0851, +0.2157] | +0.0064 | -0.0002 | -0.0026 | 153/1748/147 | 1→0 |
| Complete cohort (N=2,048) | bp06 (+0.06) | 5.982 | 5.610 | -0.372 [-1.179, +0.087] | -123 [-382, +29] | +0.1358 [+0.0632, +0.2077] | +0.0056 | +0.0007 | -0.0006 | 152/1749/147 | 1→0 |
| Complete cohort (N=2,048) | bp08 (+0.08) | 6.088 | 5.719 | -0.369 [-1.134, +0.068] | -122 [-366, +22] | +0.1659 [+0.0936, +0.2408] | +0.0058 | +0.0008 | -0.0029 | 160/1747/141 | 1→0 |
| Common failure-excluded (N=2,045) | bm02 (-0.02) | 5.966 | 5.884 | -0.082 [-0.236, +0.074] | -27 [-79, +24] | +0.0937 [+0.0299, +0.1572] | +0.0041 | -0.0002 | +0.0019 | 164/1729/152 | 0→0 |
| Common failure-excluded (N=2,045) | b00 (+0.00) | 5.745 | 5.718 | -0.027 [-0.172, +0.116] | -9 [-56, +39] | +0.0621 [-0.0055, +0.1283] | +0.0037 | -0.0001 | +0.0031 | 174/1714/157 | 0→0 |
| Common failure-excluded (N=2,045) | bp02 (+0.02) | 5.621 | 5.554 | -0.067 [-0.224, +0.092] | -22 [-74, +30] | +0.1183 [+0.0514, +0.1854] | +0.0054 | +0.0004 | +0.0014 | 174/1716/155 | 0→0 |
| Common failure-excluded (N=2,045) | bp04 (+0.04) | 5.551 | 5.557 | +0.006 [-0.130, +0.145] | +2 [-43, +48] | +0.1519 [+0.0869, +0.2168] | +0.0064 | -0.0002 | +0.0005 | 151/1748/146 | 0→0 |
| Common failure-excluded (N=2,045) | bp06 (+0.06) | 5.536 | 5.521 | -0.015 [-0.160, +0.122] | -5 [-52, +40] | +0.1359 [+0.0633, +0.2080] | +0.0056 | +0.0007 | +0.0022 | 150/1748/147 | 0→0 |
| Common failure-excluded (N=2,045) | bp08 (+0.08) | 5.663 | 5.627 | -0.036 [-0.172, +0.095] | -12 [-56, +32] | +0.1679 [+0.0954, +0.2424] | +0.0059 | +0.0008 | -0.0001 | 159/1746/140 | 0→0 |

External-review preliminary values are reproduced exactly: valid-frame MAE increases at all six levels (+0.063 to +0.166 codes; full table in `SOFTMAX_PAIRED_EFFECTS.csv`), word-edit differences are −27, −102, −19, −111, −123, −122 (full) and −27, −9, −22, +2, −5, −12 (failure-excluded), and full corpus WER is lower on point estimate by 0.057 to 0.372 pp at every level. Failure-excluded WER is near zero at four levels and slightly positive at +0.04 (+0.006 pp; +2 edits). All per-level WER intervals include zero; the per-level valid-MAE intervals exclude zero for all levels except δ=0.00 whose interval slightly includes zero.

## 3. Overall equal-weight effect

| Cohort | Outcome | Equal-weight mean | 95% bootstrap CI | Levels same direction | P(negative) |
|---|---|---:|---:|---:|---:|
| Complete N=2,048 | WER diff (pp) | -0.2542 | [-0.7602, +0.0210] | 6/6 | 0.923 |
| Complete N=2,048 | CER diff (pp) | -0.1565 | [-0.5347, +0.0528] | 4/6 | 0.737 |
| Complete N=2,048 | Word edits diff | -84.0000 | [-245.8375, +7.0000] | 6/6 | 0.922 |
| Complete N=2,048 | Valid MAE diff (codes) | +0.1214 | [+0.0943, +0.1503] | 6/6 | 0.000 |
| Complete N=2,048 | Hidden rel-L2 diff | +0.0052 | [+0.0042, +0.0062] | 6/6 | 0.000 |
| Complete N=2,048 | Hidden cosine diff | +0.0020 | [+0.0016, +0.0025] | 6/6 | 0.000 |
| Complete N=2,048 | TF KL diff (nats) | +0.0002 | [-0.0002, +0.0007] | 3/6 | 0.131 |
| Complete N=2,048 | Top-1 disagreement diff | +0.0005 | [-0.0001, +0.0012] | 5/6 | 0.046 |
| Complete N=2,048 | Pseudo-transcript diff | -0.0003 | [-0.0047, +0.0027] | 3/6 | 0.519 |
| Excluded N=2,045 | WER diff (pp) | -0.0369 | [-0.0943, +0.0210] | 5/6 | 0.898 |
| Excluded N=2,045 | CER diff (pp) | -0.0055 | [-0.0292, +0.0186] | 3/6 | 0.671 |
| Excluded N=2,045 | Word edits diff | -12.1667 | [-31.1667, +7.0000] | 5/6 | 0.897 |
| Excluded N=2,045 | Valid MAE diff (codes) | +0.1216 | [+0.0946, +0.1506] | 6/6 | 0.000 |
| Excluded N=2,045 | Hidden rel-L2 diff | +0.0052 | [+0.0042, +0.0062] | 6/6 | 0.000 |
| Excluded N=2,045 | Hidden cosine diff | +0.0020 | [+0.0016, +0.0025] | 6/6 | 0.000 |
| Excluded N=2,045 | TF KL diff (nats) | +0.0002 | [-0.0002, +0.0007] | 3/6 | 0.135 |
| Excluded N=2,045 | Top-1 disagreement diff | +0.0005 | [-0.0001, +0.0012] | 5/6 | 0.049 |
| Excluded N=2,045 | Pseudo-transcript diff | +0.0015 | [-0.0002, +0.0032] | 5/6 | 0.044 |
| Complete, bm02 excluded (5 levels) | WER diff (pp) | -0.2887 | [-0.8601, +0.0209] | 5/5 | 0.931 |
| Complete, bm02 excluded (5 levels) | CER diff (pp) | -0.1935 | [-0.6178, +0.0259] | 4/5 | 0.803 |
| Complete, bm02 excluded (5 levels) | Word edits diff | -95.4000 | [-277.6000, +6.8050] | 5/5 | 0.930 |
| Complete, bm02 excluded (5 levels) | Valid MAE diff (codes) | +0.1267 | [+0.0969, +0.1586] | 5/5 | 0.000 |
| Complete, bm02 excluded (5 levels) | Hidden rel-L2 diff | +0.0054 | [+0.0043, +0.0065] | 5/5 | 0.000 |
| Complete, bm02 excluded (5 levels) | Hidden cosine diff | +0.0021 | [+0.0016, +0.0026] | 5/5 | 0.000 |
| Complete, bm02 excluded (5 levels) | TF KL diff (nats) | +0.0003 | [-0.0002, +0.0008] | 3/5 | 0.092 |
| Complete, bm02 excluded (5 levels) | Top-1 disagreement diff | +0.0004 | [-0.0003, +0.0011] | 4/5 | 0.115 |
| Complete, bm02 excluded (5 levels) | Pseudo-transcript diff | -0.0007 | [-0.0058, +0.0028] | 3/5 | 0.591 |
| Excluded, bm02 excluded (5 levels) | WER diff (pp) | -0.0279 | [-0.0936, +0.0369] | 4/5 | 0.796 |
| Excluded, bm02 excluded (5 levels) | CER diff (pp) | +0.0038 | [-0.0258, +0.0350] | 3/5 | 0.409 |
| Excluded, bm02 excluded (5 levels) | Word edits diff | -9.2000 | [-30.8000, +12.2000] | 4/5 | 0.794 |
| Excluded, bm02 excluded (5 levels) | Valid MAE diff (codes) | +0.1272 | [+0.0975, +0.1591] | 5/5 | 0.000 |
| Excluded, bm02 excluded (5 levels) | Hidden rel-L2 diff | +0.0054 | [+0.0043, +0.0065] | 5/5 | 0.000 |
| Excluded, bm02 excluded (5 levels) | Hidden cosine diff | +0.0021 | [+0.0017, +0.0026] | 5/5 | 0.000 |
| Excluded, bm02 excluded (5 levels) | TF KL diff (nats) | +0.0003 | [-0.0001, +0.0008] | 3/5 | 0.084 |
| Excluded, bm02 excluded (5 levels) | Top-1 disagreement diff | +0.0004 | [-0.0003, +0.0011] | 4/5 | 0.118 |
| Excluded, bm02 excluded (5 levels) | Pseudo-transcript diff | +0.0014 | [-0.0006, +0.0034] | 4/5 | 0.088 |

Key readings:

- **Numerical agreement worsens systematically.** Valid-frame MAE +0.1214 codes [0.0943, 0.1503], hidden rel-L2 +0.00517 [0.00421, 0.00623], full-tensor MAE +0.0216 [0.0095, 0.0335], cosine distance +0.00204 [0.00163, 0.00248], channel-normalized MAE +0.00344 [0.00276, 0.00419], JS divergence +0.00009 [0.000011, 0.000171], reference NLL +0.000985 [0.000278, 0.001709]; all six levels worsen in each of these encoder/fidelity metrics and the average intervals exclude zero. This is expected in part because R_QDQ implements S0.
- **Observed WER improves at all six levels, but the average benefit is not statistically resolved and is largely failure-linked.** Full-cohort average ΔWER = −0.2542 pp [−0.7602, +0.0210], 6/6 point estimates negative, P(negative)=0.923. Excluding the three common generation-limit recordings reduces the average to −0.0369 pp [−0.0943, +0.0210], 5/6 negative. Full-cohort word edits −84.0 [−245.8, +7.0]; excluded −12.2 [−31.2, +7.0]. CER average −0.1565 pp [−0.5347, +0.0528] full and −0.0055 [−0.0292, +0.0186] excluded.
- **Hit-limit events:** across the six levels, S0 had 4 generation-limit outputs (δ=0.00, +0.04, +0.06, +0.08) and S1 had 1 (δ=−0.02); failure-excluded both 0. The full-cohort WER advantage is therefore dominated by avoiding S0's rare insertion-heavy loops, not by a broad recognition gain.
- **Decoder-agreement surrogates are mixed.** Teacher-forced KL difference is near zero on average (+0.00024 nats [−0.00018, +0.00066], 3/6 levels positive), top-1 disagreement +0.00053 [−0.00009, +0.00116] (5/6 positive), EOS distortion +0.000043 [−0.000006, +0.000094] (4/6 positive), pseudo-transcript error −0.00031 [−0.00473, +0.00275] full but +0.00148 [−0.00023, +0.00320] excluded. No clear decoder-agreement improvement accompanies the WER point change.

See `SOFTMAX_SENSITIVITY.md` for the negative-control exclusion, dataset breakdown, and paired-uncertainty interpretation.

## 4. Mechanism: evidence versus speculation

**Established by existing evidence:**

1. S1 physically changes only Softmax output quantizer initializers; compilation and output tensors are otherwise contract-identical. More natural 1/256 lattice encoding can represent small probability mass differently; whether that is "more natural" for a given operator is an operator-semantics argument, not a measured attention or probability-calibration result here.
2. Numerical metrics are computed against R_QDQ, which implements the **original S0 graph**. Any intentional S1 change away from that graph can increase reference disagreement even if the changed model transcribes better. Numerical disagreement with a frozen reference is therefore not synonymous with task-quality degradation.
3. S1 point estimates improve WER at every bias level but the effect shrinks from −0.254 pp to −0.037 pp when the three observed generation-limit recordings are removed; 4 S0 vs 1 S1 limit outputs occur in the six levels. This supports the hypothesis that S1 affects rare decoder termination/repetition behavior at least as much as ordinary recognition.
4. EOS-probability distortion is not reduced (average slightly positive), and teacher-forced KL/top-1 disagreement are mixed; no measured evidence shows a general improvement in decoder probability agreement.

**Plausible but NOT directly demonstrated (speculation only):** that natural Softmax encoding changes attention distributions, improves probability calibration, or specifically stabilizes termination decisions near EOS; that the frozen reference encoding is "biased" in task terms; or that rare insertion-heavy failures are caused by the encoding. No attention distributions, internal probability calibration statistics, or intervention-specific decoder traces were collected for S1 vs S0; existing operator evidence establishes only initializer semantics and contract-equivalence. The bounded failure analyses show encoder-conditioned trajectory instability in three recordings, not a universal Softmax mechanism.

Changing the Softmax encoding does **not** imply improving the underlying physical arithmetic (the NPU executes the same quantized operators) or a universal WER benefit. It is an intentional graph intervention with small, failure-sensitive point changes; its average WER interval includes zero, and its numerical disagreement with the S0 reference increases. The honest interpretation is that agreement with a frozen quantized reference cannot by itself arbitrate an intentional representation change.
