# Data and code availability

Public sanitized data, tables, figures, scripts, methodology, experiment registry and aggregate
evidence are distributed in the public research repository
`PetrouilFan/cohere-nano-quantization-research` (release v1.1.0 / tag v1.1.0).

For the focused padding-aware audit (release v1.1.0), the repository provides:

- aggregate results (`analysis/padding/results/`), seven publication figures in PDF/SVG/300-dpi
  PNG (`analysis/padding/figures/`), and offline reproduction and plotting scripts;
- the previously published v1.0.2 sanitized per-recording derived table (96 rows; no audio,
  transcript text, speaker-cluster labels or source-recording identifiers), used to recompute
  region MAE, paired counts, decomposition, weighting shares, canonical bootstrap intervals and
  sign-flip statistics;
- verified aggregate cluster-bootstrap and leave-one-cluster-out summaries without per-cluster
  labels (the detailed per-recording table with opaque speaker-cluster labels is withheld to
  limit speaker-linkage risk), plus a public synthetic cluster fixture that validates the
  cluster-resampling implementation.

The full original audio/transcripts, private Qualcomm SDK/runtime artifacts, compiled QNN
contexts, private W8A8 weights, replay tensors, board configuration/credentials, the
original-to-opaque speaker mapping and detailed cluster-labelled records are **not** publicly
redistributed. Model weights, tokenizers, ONNX graphs and the published toolkit are available
from `Petrouil/cohere-transcribe-2.0-nano-greek` (tag `v1.1.0`, toolkit 1.2.0; immutable).
Authorized third-party datasets are referenced by their public sources and licenses but not
redistributed. Aggregate reproduction is demonstrated publicly; exact physical-experiment
reconstruction requires private artifacts and is not publicly reproducible.
