# Phase 5.26 public analysis utilities

These CPU-only utilities verify the published Phase 5.26 aggregates and regenerate the four
main-text figures from public-safe data. Full per-recording bootstrap analysis requires private
per-recording outcome records and is not redistributed.

Run from the repository root:

```bash
python analysis/phase5_26/scripts/verify_public_evidence.py
python analysis/phase5_26/scripts/regenerate_public_figures.py --out-dir /tmp/cohere_nano_p526_figures
```
