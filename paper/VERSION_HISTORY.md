# Version history — comprehensive technical report

- **v1.0.0 (2026-12-17, previous public release):** 74-page technical report initially posted
  with the public research repository. Superseded by the corrected v1.0.1 report; original bytes
  remain available in Git tag `v1.0.0` of `PetrouilFan/cohere-nano-quantization-research`.
- **v1.0.1 (2026-12-17, this revision):**
  - Replaced the ~860-word abstract with a 232-word abstract focused on problem, approach,
    quantitative findings, conclusion and scope.
  - Removed internal operational/agent/WP terminology from the scientific narrative, added a
    terminology note and rewrote the AI-assistance disclosure transparently.
  - Corrected G4 restored-hidden relative L2 from 0.3920 to 0.3920 (exact 0.392047) across text,
    tables, repository documentation and generated metadata.
  - Added a retrospective secondary-analysis section (`sections/9d_secondary_analysis.tex`):
    within-runtime per-recording correlations, G4 paired outcome contingency table, leave-one-out
    and split sensitivity, precision/power and a separate sanitized paragraph on the subsequent
    180-min packaged-runtime validation.
  - Narrowed overstated claims: matched450 non-inferiority not established; C64 prior exposure
    disclosed; massive-token share not treated as causal bottleneck; risk/safety and licensing
    statements scoped; no universal hardware claims.
  - Redesigned tables: removed all `\resizebox` shrinking; used `tabularx`/wrapped columns,
    landscape pages for wide numeric tables and 8 pt table text; zero overfull boxes.
  - Rebuilt manuscript twice from fresh copies with fixed `SOURCE_DATE_EPOCH`; outputs
    byte-identical (85 pages, SHA-256 `5cdae8ff...`).
