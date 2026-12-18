# Limitations summary (v1.2.0)

- One model family (Cohere Transcribe 2.0 Nano Greek adaptation), one 2,048-recording
  Greek/English cohort, one embedded board/toolchain (Dragon Q6A, QAIRT 2.52/QNN 2.8) and 12
  closely related near-baseline configurations; no intentionally catastrophic controls. The bias
  grid is coarse; no dose–response optimum or broad generalization is established.
- Historical 96 recordings are retrospective and all belong to the local training/adaptation
  inventory (89/96 `adapt_all`). Expanded 4,539 and primary 2,048 records were locally unused before
  the preceding study but are not certified upstream-unseen because pretraining exposure is
  unknown. On the primary cohort four candidate outcomes were known earlier; eight new candidate
  outcomes were prospective. Metadata speaker clusters (99) are not biometric identities; language
  is confounded with dataset, channel, duration and baseline WER.
- The desktop reference `R_QDQ` is a frozen W8A8 QDQ CPU graph, not FP32; it implements the Orig
  Softmax encoding, so an intentional Corr-encoding intervention necessarily moves away from it.
  The adapted FP32 parent is a historical-96 diagnostic only. Teacher-forced metrics isolate encoder effects along
  reference-model greedy prefixes only; pseudo-transcript disagreement remains
  reference-model-dependent, not fully reference-free.
- Selection intervals are wide; non-significance is not equivalence. Monte Carlo intervals are
  predictive for one calibration draw plus evaluation resampling, not confidence intervals for
  the mean over 1,000 draws; mean-over-draw sensitivity intervals are reported separately. Oracle
  comparisons are optimistic and conditioned on observed winners; recomputing oracles inside
  bootstrap samples reduces apparent certainty. Repeated draws are not independent populations.
- Primary selection and candidate conclusions are failure-sensitive: excluding three generation-limit
  recordings changes Orig +0.06 vs Corr +0.06 WER from 0.372 to 0.015 pp and makes Hidden Rel-L2
  selection the lowest-point-WER method (5.536%); complete-cohort results remain primary.
- Lowest point CER belongs marginally to Orig +0.02 (1.7595% vs 1.7600%, one character edit; not
  practically meaningful). Cost figures reflect one measured implementation, exclude common board inference (~2.88
  s/recording for all 12 candidates) and annotation time, and share execution passes where
  applicable. They are per-recording accumulated worker-wall totals under differing observed
  concurrency (2 vs 8 workers): the ~30× ratio is serial-equivalent worker-wall compute,
  corresponding to ~9× B=128 batch wall time under observed concurrency and ~14× with common board
  inference added; it is not an end-to-end wall-clock ratio or algorithmic lower bound.
- Failure analysis is post hoc with three intensively analysed events and four matched controls
  per failure; broad repetition criteria flag some normal-EOS controls; hidden-state interpolation
  and token forcing are diagnostic counterfactuals, not physical executions. The exploratory
  repetition safeguard was offline, historical-only and not deployed.
- Failure-sensitive rank association and paired Softmax intervention are exploratory post-hoc
  analyses of 12 related configurations; cluster-bootstrap intervals condition on this fixed
  family rather than a population of ASR architectures. Exclusion is defined by observed decoder
  outcomes, so failure-excluded estimates are not unbiased estimates of a hypothetical failure-free
  deployment population. Single recordings, speaker clusters and dataset composition strongly
  influence point correlations; no predictive failure rule is established.
- Selection code is software-enforced separate from human-reference scoring (19/19 separation
  tests), but outcome tables pre-existed decision persistence and four candidate outcomes were
  known earlier; the study is not an outcome-blind historical replication or independent
  replication of all 12 candidates. The strict novel-metadata-label subset (308 recordings, 11 clusters, 7,570 words) is
  exploratory and English-only LibriSpeech.
- Public reproduction is partial: raw audio/transcripts/tokens, private speaker mappings, private
  weights, compiled contexts, proprietary SDKs and credentials are withheld. Level 1 tests and
  Level 2 aggregate/figure checks are public but cannot reconstruct recording-level uncertainty
  intervals; Level 3 physical replay requires private inputs.
