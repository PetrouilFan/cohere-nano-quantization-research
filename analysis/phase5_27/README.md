# Phase 5.27 public analysis utilities

CPU-only public-safe utilities for the v1.3.1 correction release.

- `scripts/failure_aware_selection.py`: deterministic exploratory selector logic. It takes
  calibration-subset generation-limit counts, existing hidden relative-L2 metric values and
  candidate identifiers; it never reads transcripts, WER, reference counts or outcomes.
- `scripts/verify_public_evidence.py`: verifies Phase 5.27 manifests/checksums, privacy patterns,
  restored failure-excluded values, F1 aggregate results, dataset decomposition and safeguard.
- `scripts/regenerate_public_figure.py`: regenerates the corrected Figure 3 from public-safe figure
  data (`--out-dir` required).

Run from the repository root:

```bash
python analysis/phase5_27/scripts/verify_public_evidence.py
python analysis/phase5_27/scripts/regenerate_public_figure.py --out-dir /tmp/cohere_nano_p527_figures
python -m pytest -q tests/test_phase5_27_public.py
```

The selector has a pure public unit implementation; full per-recording replay and bootstrap
uncertainty require private evidence records and are not redistributed.
