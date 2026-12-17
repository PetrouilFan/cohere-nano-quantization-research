# Technical manuscript — public research report/preprint (published 2026-12-17)

**Title:** *From Quantization Fidelity to Recognition Quality: An Empirical Study of W8A8 Conformer Deployment on Embedded Accelerators* — with subtitle *With a Greek-adapted Cohere Transcribe 2.0 Nano case study and negative adaptation results*.

**Author:** Petros Fanioudakis. No institutional affiliation, coauthors, funding, external endorsement, DOI or peer-reviewed venue is claimed. AI-assisted research/software disclosure is in Section 14. This is a public technical report/preprint released as part of research release v1.0.0 on 2026-12-17; it has **not** been peer-reviewed or accepted at a venue and was not submitted to arXiv or any academic venue.

## Final deliverables in this directory

| file | description |
|---|---|
| `main.tex` | LaTeX master (article 10pt single column, natbib); title page, abstract, sections 1–17, appendices A–D, metadata via `hyperref` |
| `sections/*.tex` | Research sections with corrected statistics/timing and evidence-origin labels, physical qualification sections and conclusion |
| `appendices/A_candidates.tex`, `B_artifacts.tex`, `C_verification.tex` | Candidate screen/experiment counts, artifacts/deployment details, verification/prior-art boundary |
| `appendices/D_chronology.tex` | Dated phase chronology, evidence-origin labels, compact plain-name-to-historical-ID map and the 2026-12-17 publication row |
| `tables/*.tex` | Historical tables, final performance table, corrected errata table, physical qualification tables and experiment counts |
| `figures/fig01..fig29_*.pdf/.png` | 17 historical figure pairs + 12 focused-investigation figure pairs (the LaTeX build includes the PDF vector figures) |
| `references.bib` | 60 BibTeX entries; citations resolve; 45/45 arXiv IDs and 11/11 DOIs previously re-verified on 2026-12-17, 8/9 URLs reachable (one publisher blog blocks automated clients; retained from earlier verified bibliography) |
| `technical_report.pdf` | Final compiled PDF: **74 pages, 1,198,756 bytes, SHA-256 `4b6c27b5fb7fbf853314fa7f9cec045d3748f6acfd03ad7b4c4d05eac8b143a3`** (no unresolved references/placeholders/overfull boxes or missing glyphs; PDF metadata and text privacy-scanned; source rebuild is byte-identical) |
| `CLAIM_EVIDENCE_MATRIX.csv` | **67 claims** C01–C67 (publicly curated: valid paired sign-flip p-values replace withdrawn invalid ordinary-bootstrap p-values; C13 marked historical; device strings normalized in data copies; historical raw artifacts unchanged) |
| `SCIENTIFIC_LIMITATIONS.md` | Expanded threats-to-validity, physical/focused-investigation closure limitations, "do not claim" list, corrected 3.74× paired basis |
| `PUBLICATION_RECOMMENDATION.md` | Pre-publication venue/framing recommendation preserved as a historical assessment with a 2026-12-17 status note |
| `README.md` | This file |

The companion curated repository (source utilities, tests, quickstart, aggregate records, public evidence index, figures/tables, errata) is the parent directory. Raw tensors/audio/private bundle and proprietary runtime artifacts are excluded; no model weights or private deployment paths/commands are included.

## Final decisions (see repository `../CURRENT_DECISIONS.md`)

**Final B · N2 · G2 · T4 · C3 · D2 · H1** (historical physical-replication ratings: N-C · Q-B · C-C · D-B · L-C; the pre-publication gate P-B/R-B was superseded by publication on 2026-12-17).

- Retain frozen H5-Final S438: Basic canonical default; Extended explicit optional performance profile (D2; desktop Tier B 208 regression + Tier A-only physical confirmation; ~20% token drift); S438 only (C3; S256 218/383 = 56.92% < 90%); no deterministic correction promoted (G4 improves raw MAE −13.4% and bias −69% on 96 recordings but ΔWER −0.0604 pp CI [−0.7857,+0.6386], p=1.0, tokens 62/96 → G2); no training (T4; 0 GPU-h, 0 optimizer steps, 0 checkpoints; judged unjustified, not experimentally disproved); emulator partial (N2; −7.4% C64, −10.1% D42 MAE, below 20% threshold); current quantized invalid attention mass exactly 0 (32,640 desktop probe rows + 71/71 physical block-0 probes; historical 15.77% belongs to earlier pre-fix configuration); prerecorded 1× prototype 65-min stream qualifies H1 (primary 65.109 min 457/457; exact-1.0× confirmatory 65.064 min 470/470 baseline tokens, hottest sensor 77.570 °C UFS-thermal vs SoC 70.9 °C), while unrestricted full-throughput stops safely at 6.96 min (D-B).
- Key corrected numbers: matched450 historical Greek3 macro Enhanced/FastDecoder 9.3152%, INT4 9.7599%, Original Nano 10.4385%; full historical Greek4 macro 8.4378% (from 9.2901%); physical matched450 Basic 11.8465/12.3851/3.6955%, Extended=All 11.9546/12.5315/3.6955% (Q-B); corrected 992 H5 8.3227% vs KD5 8.2648% pooled (CI [−0.3672,+0.2684], valid sign-flip p=.756; Greek4 10.8304 vs 10.9773, p=.569); encoder board_set 0.658 s vs 5.870 s ARM CPU-split = 8.91×; paired same-12-item Extended 1353.1 ms vs Basic 5054.6 ms = 3.74× total / 5.87× decode (1457.7 ms 21-item Extended median separate).
- **Publication status:** published 2026-12-17 under Apache-2.0 as part of the public research repository release v1.0.0, alongside the companion Hugging Face model repository v1.1.0 (model weights and ONNX graphs unchanged; toolkit 1.2.0 included with corrected NOTICE/LICENSE packaging and bounded long-form processing). The pre-release long-form memory defect recorded in the historical physical-replication section was fixed before first public toolkit release. Private research W8A8 weights/contexts, replay tensors, board data and proprietary SDK material are excluded.

## Build (verified with project-local tectonic)

```bash
# from a fresh copy of paper/; SOURCE_DATE_EPOCH fixes the PDF CreationDate
SOURCE_DATE_EPOCH=1797465600 /path/to/tectonic main.tex
cp main.pdf technical_report.pdf
```

No system LaTeX installation beyond `tectonic` is required. The build may print benign underfull-hbox and BibTeX rerun-pass warnings; it produces a PDF with no unresolved references (`??`), no missing-glyph warnings, no overfull boxes and deterministic bytes across fresh builds. PDF metadata (Title/Author/Subject/Keywords/CreationDate) is set via `hyperref`/`SOURCE_DATE_EPOCH`. Rendered pages, floats, tables, figures and bibliography were inspected; resolved PDF text is free of private paths, board hostnames/IPs, secrets or raw transcript/audio content.

## Data provenance

All numbers are from archived aggregate records/reports of the historical evaluation, physical replication and focused-investigation campaigns (historical raw reports untouched; corrections in `../docs/EVIDENCE_ERRATA.md`). Raw physical tensors/audio/per-clip text and the private deployment bundle remain private/local and are excluded from public repositories; summary JSON/CSV, aggregate evidence and sanitized documentation are included. The 2026-12-17 publication curation added no new model measurements; it resolved public packaging and long-form implementation defects and published the sanitized repositories under owner authorization.
