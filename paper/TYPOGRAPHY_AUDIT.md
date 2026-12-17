# Typography audit (revised comprehensive report)

**Tooling:** Tectonic 0.17.0 (`SOURCE_DATE_EPOCH=1797465600`), PyMuPDF span extraction on final
PDF, and visual/contact-sheet inspection of rendered pages. Final PDF: **85 pages**, 1,212,703
bytes, SHA-256 `5cdae8ffc84b0845b0f9c53d39ef8a9d75d80ca238a93c80b94ec4bca61ce949`; zero
unresolved references/citations and zero overfull boxes.

## Baseline defects identified
- Baseline 74-page PDF contained table text as small as **2.2 pt** (p.32), **2.4 pt** (p.45),
  **3.0 pt** (p.46) and ~**4.2 pt** (p.50) because wide tables were wrapped in
  `\resizebox{\textwidth}{!}{...}`. Several dense multi-panel figures also had scaled labels
  below 7 pt.
- Baseline abstract was ~861 words and overflowed onto a second page; contained internal codes
  and operational language.

## Fixes applied
- Removed every table `\resizebox`; redesigned wide tables with `tabularx`/wrapped `p{}` columns,
  shorter multi-line headings, and `pdflscape` landscape pages for wide numeric tables.
- Table body text is now `\footnotesize` (8 pt nominal; measured **7.97 pt** minimum for table
  cells/captions/footnotes); no substantive table text below 7 pt.
- Abstract rewritten to **232 words** and contained on page 1.
- New secondary-analysis section uses 8 pt tables and newly generated 8–9 pt-source figures.
- Body text remains 10 pt; captions 9 pt; mathematics/subscripts/superscripts may be smaller.

## Final rendered-font measurements (PyMuPDF)
- **Table text minimum:** 7.97 pt (8 pt `\footnotesize`); pages with table-only/caption content
  measured 7.97–8.97 pt minimum.
- **Figure internal labels:** inherited dense vector figures 1–14 and 15–29 retain internal
  labels with minimum measured span **2.38 pt** (smallest on a dense multi-panel figure page;
  many axis/tick labels 3–6 pt); new secondary-analysis figures are 8–9 pt source text and at
  least ~8 pt at final placement.
- **Substantive body text:** 10 pt; smallest spans below 7 pt outside figures are mathematical
  subscripts/superscripts, footnote markers and table/axis glyphs (explicitly permitted).
- **Triangle/square bullet markers** at ~6.0–7.0 pt are symbols, not substantive prose.

## Explicitly justified exception (figures)
The 29 legacy multi-panel diagnostic figures are inherited vector artwork from earlier
measurement reports, embedded to preserve complete evidence. Several panels were authored on
large canvases and scaled to column width, leaving internal tick/legend labels below 7 pt
(minimum 2.38 pt). Splitting/rebuilding every multi-panel figure would require regenerating
source data figures for historical campaigns and is beyond this correction release; these
figures remain zoomable vector graphics (text extracts cleanly, no pixelation). New figures in
this revision were generated at readable font sizes. This exception is disclosed rather than
claiming all figure labels meet 8 pt. Tables, body text, captions and abstract meet targets.

## Page inspection notes
- Landscape table pages and long table/tabularx pages were inspected for overlap, clipping and
  orphaned headings; no overfull box remains.
- Page 12 contains Tables 3 and 4 plus Figure 1; table text is 8 pt while the inherited figure
  panel labels remain small (same disclosed exception).
- Widest tables (physical matched450, performance, context, Extended decoder and candidate
  appendices) now wrap text or use landscape pages; no text is shrunk below 7 pt.
- Header/URL line breaking and hyperlinks verified in PDF outline; no missing glyph warnings.
