# Phase 5.27 data and code dictionary

- `failure_aware_selection.py::select_failure_aware`: minimum observed generation-limit count,
  then lowest hidden relative-L2 metric mean, then lexicographic `candidate_id` within tolerance
  `1e-12 * max(1, |v_min|)`.
- `analysis/phase5_27/scripts/verify_public_evidence.py`: aggregate/privacy verifier for v1.3.1.
- `analysis/phase5_27/scripts/regenerate_public_figure.py`: regenerates corrected Figure 3.
- Public results include only aggregate statistics and public candidate labels. No raw audio,
  transcripts, token trajectories, private speaker mappings, recording IDs, credentials, weights
  or compiled contexts are included.
