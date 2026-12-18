# Final research release summary (v1.2.0)

This release publishes the final preprint and public-safe supporting evidence for the
12-candidate quantized ASR deployment-selection study. It builds on the physical cohort and
selection experiment documented in `docs/PHASE_5_24_SUMMARY.md` and adds two exploratory analyses
requested by external scientific review, together with final statistical corrections.

## 1. Failure-sensitive configuration ranking

Configuration-level Spearman correlations between numerical metrics and WER across the 12 related
configurations are 0.25–0.55 on the complete 2,048-recording cohort. Excluding the common union of
three primary generation-limit recordings (VF-A, VF-B, VF-C; N=2,045) raises point correlations to
0.69–0.88; matched numerical-cohort exclusion gives nearly identical values. All 12 paired
dataset-stratified speaker-cluster bootstrap 95% intervals for the change include zero. VF-A alone
raises Hidden Rel-L2 correlation from 0.315 to 0.769; leave-one-dataset-out matched correlations
for Hidden Rel-L2 range from −0.028 (excluding CommonVoice) to 0.888 (excluding VoxForge).
High correlation also does not guarantee low selection regret. The finding is descriptive and
post hoc, defined by observed decoder outcomes, and not a predictive failure rule or unbiased
failure-free population estimate. See `results/phase5_25/MATCHED_RANK_CORRELATIONS.csv`,
`RANKING_BOOTSTRAP_RESULTS_PUBLIC.json` and `RANKING_INFLUENCE_PUBLIC.csv`.

## 2. Paired Softmax intervention

At each of six fixed projection-bias levels, Corr (1/256-lattice encoding, historically labelled
"corrected") increases encoder disagreement with the frozen Orig-Softmax QDQ reference on point
estimate and lowers complete-cohort WER point estimates.
Equal-weight mean effects (20,000 shared paired speaker-cluster bootstrap replicates):
valid-frame MAE +0.121 codes [0.094, 0.150]; hidden relative L2 +0.00517 [0.00421, 0.00623];
WER −0.254 pp [−0.760, +0.021], 6/6 levels negative; word edits −84.0 [−245.8, +7.0].
After excluding VF-A/VF-B/VF-C, WER difference is −0.037 pp [−0.094, +0.021], 5/6 levels negative,
word edits −12.2 [−31.2, +7.0]. Because the frozen reference implements the original-Softmax graph,
intentional deviation can worsen reference agreement without implying improved physical arithmetic;
the recognition point gain is not statistically resolved and is failure-sensitive.

## 3. Final statistical corrections

The primary B=128 contrast (teacher-forced KL vs hidden relative L2) is −0.1101 pp WER with
single-draw predictive 95% interval [−0.8756, +0.1765] and mean-over-draw sensitivity [−0.3725,
+0.0449] (fold×dataset) or [−0.3991, +0.0531] (dataset-stratified). Observed per-fold oracle WER
is 5.4920%; single best fixed global candidate is Corr +0.06 at 5.6100%. All nine methods' per-fold
regret predictive intervals exclude zero, while against the fixed global oracle only Retain Frozen's
does; bootstrap oracle recomputation and winner stability are reported. Blanket statements that
all intervals span zero are corrected with exact per-family zero-exclusion counts. Lowest point CER
is Orig +0.02 (1.7595%) versus Corr +0.06 (1.7600%), a one-character-edit difference. Cost figures are verified against timing logs and scoped to per-recording accumulated desktop
metric-analysis worker-wall time. The ~30× serial-equivalent worker-wall ratio corresponds to ~9×
B=128 batch wall time under observed worker concurrency and ~14× if common board encoder inference
is added; annotation is excluded. Selection separation is software-enforced and tested (19/19), but outcome tables pre-existed
persistence and four candidate outcomes were previously known; this is disclosed. Failure-excluded
selection is a sensitivity re-evaluation of fixed original draws after removing the three common
limit recordings, not a new selection experiment.

## 4. Release assets and checks

The release includes the final preprint PDF, LaTeX source archive, supplementary PDF and material,
public research snapshot, and SHA-256 checksums. Public aggregate manifests are in
`results/phase5_24/` and `results/phase5_25/`; all public checks and tests run CPU-only from the
clean repository. The companion Hugging Face model weights, tokenizer, ONNX files and inference
toolkit remain unchanged; only documentation links were updated.
