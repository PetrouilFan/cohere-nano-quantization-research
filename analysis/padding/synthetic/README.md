# Synthetic cluster-level statistical fixture

This directory contains a **fully synthetic** 24-row fixture (`cluster_bootstrap_fixture.csv`)
created solely to validate the public cluster-bootstrap and leave-one-cluster-out
implementation. It contains no real recordings, speakers, audio, transcripts, timing or derived
experimental measurements; the identifiers `SYN_001`–`SYN_024` and `SYN_C01`–`SYN_C11` are
invented, and the edit counts and reference-word counts are arbitrary integers.

`EXPECTED_RESULTS.json` stores the deterministic output (seed `20261218`, 2,000 cluster
resamples) computed from this fixture. `scripts/reproduce_padding_analysis.py --check` recomputes
it. This demonstrates that the published cluster-level statistical code implements cluster
resampling and leave-one-cluster-out aggregation correctly; it is **not** evidence about the
real study cohort, whose detailed per-recording table with speaker-cluster labels is withheld
to limit speaker-linkage risk. Aggregate cluster-bootstrap and leave-one-cluster-out results
for the real cohort are reported in `../results/recognition_statistical_validation.json`
without per-cluster labels.
