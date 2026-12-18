# Limitations summary (v1.3.0)

- **Scope:** one model family (Cohere Transcribe 2.0 Nano Greek adaptation), one 2,048-recording
  Greek/English cohort from three heterogeneous datasets (99 metadata speaker clusters), one
  embedded board/toolchain and twelve related W8A8 configurations. Language is confounded with
  dataset, channel, duration and baseline WER; no causal language effect is claimed.
- **Cohort exposure:** expanded/primary datasets were locally unused before the preceding study
  but are not certified upstream-unseen because pretraining exposure is unknown. Four candidate
  outcomes were known earlier and eight new outcomes were prospective; recognition tables
  pre-existed final decision persistence. Selection code is software-separated from transcripts,
  not a claim of historical outcome blindness or a virgin test set.
- **Reference definition:** `R_QDQ` is a frozen W8A8 QDQ CPU graph implementing original Softmax,
  not FP32. Agreement with this reference, mathematical Softmax accuracy and downstream
  recognition are distinct; S1 (1/256-lattice) necessarily deviates more from an S0 reference.
  The original adapted FP32 parent was not run on the expanded cohort.
- **Candidate distinguishability:** paired bootstrap p-values and winner frequencies are
  conditional resampling summaries of this fixed cohort and related configuration family, not
  posteriors or population optima; non-significance is not equivalence. Multiplicity-adjusted
  conclusions depend on the stated exploratory Holm/BH families.
- **Oracles and simulation:** per-fold/global empirical oracles are optimistic and evaluated on the
  same data used to report regret. The hierarchical Gaussian variance-component simulation is a
  design illustration calibrated to observed variation, not independent evidence, retrospective
  power, or an adequate-budget claim.
- **Selection:** predictive Monte Carlo intervals condition on one calibration draw plus evaluation
  resampling; mean-over-draw sensitivity is reported separately. Repeated draws are not independent
  populations. No reference-transcript-free method showed a resolved advantage over random or
  simple baselines; equivalence was not established, and no sufficient label budget was found.
- **Failures:** only 3/2,048 primary-cohort recordings (5/24,576 outputs) and three historical
  intervention trajectories were analysed; broad repetition flags have normal-EOS false positives.
  Forced-token and encoder-memory interventions are diagnostic counterfactuals from stored hidden
  states, not new physical runs; no predictive failure detector or universal mechanism is claimed.
  Complete cohort remains primary; failure-excluded sensitivity is not a hypothetical failure-free
  population.
- **Attention:** attention distributions (invalid-key mass, entropy, maximum probability) were not
  measured because no attention tensors were saved and exposing them would require graph
  modification/recompilation; no attention-level mechanism is inferred.
- **Costs:** one implementation measured in desktop worker-wall seconds per recording across all
  12 candidates, sharing passes and excluding common board inference (~2.88 s/recording) and
  human annotation time. The ~30× serial-equivalent ratio corresponds to ~9× B=128 batch wall
  time under observed concurrency and ~14× adding board inference; it is not an end-to-end or
  algorithmic lower bound.
- **Public reproduction:** raw audio, transcripts, tokens, private speaker mappings, weights,
  compiled contexts, proprietary SDKs and credentials are withheld. Level 1 tests and Level 2
  aggregate/figure checks cannot reconstruct recording-level uncertainty intervals; Level 3
  physical replay requires private inputs and hardware.
