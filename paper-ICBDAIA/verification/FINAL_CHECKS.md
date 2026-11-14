# Final manuscript verification

Verified 14 November 2026. This record concerns manuscript preparation from saved evidence, not a rerun of the scientific experiments.

## Build and format

- `bash paper-ICBDAIA/build.sh` succeeds; the final PDF has **10 total pages**, including references, on A4.
- Official conference DOCX retrieved and inspected; the official Springer guidance explicitly covers LNNS and supports the supplied LaTeX package. The class and bibliography style remain unchanged. A4 page placement and headers match the conference DOCX; the 122 × 193 mm text block is preserved.
- 173-word abstract; three vector figures; one reviewer table; eight resolved references.
- No compile warnings, undefined citations/references, overfull boxes, or underfull boxes in the final log. No TODO/TBD/FIXME or unresolved question-mark placeholders. “Anonymous submission” is the intentional author placeholder allowed by the task, with the unresolved author/policy check documented outside the paper.
- Body glyph bounds checked with Poppler. A small font-bounding-box allowance below the last baseline distinguishes glyph extents from the nominal text area. There is no text or figure clipping.
- Final PDF hash, page bounds, and evidence-copy checks are in [validation.json](validation.json). Figures use embedded fonts and vector paths, not rasterized charts.

## Visual inspection of the delivered pages

Every final page was rendered at 110 dpi and inspected, with an independent earlier complete-page review and figure previews at their native 122 mm width. Changes after the earlier review moved figures 1 and 2 closer to their results and resolved the duration panel-label overlap.

| Page | Inspection outcome |
|---|---|
| 1 | Conference header, two-line title, anonymous author line, abstract, keywords, and AI footnote are readable and within the official area. |
| 2 | Introduction, related work and opening model definitions flow without overflow or isolated headings. |
| 3 | Joint-value, gain, scheduling objective and latency equations render intact; mathematical symbols and equation numbers are legible. |
| 4 | Study descriptions and inference definitions fit with normal paragraph and heading spacing. |
| 5 | Timing-quality figure is adjacent to its construction; legend, axes, curves and caption are readable. The piecewise equation is intact at the page bottom. |
| 6 | Duration contrasts precede the duration figure. Panel labels no longer overlap the axis label; uncertainty and dotted-line keys are readable. |
| 7 | Duration mechanism, planning results and congestion introduction are complete and legible. The planning figure is on the following page, near its first reference. |
| 8 | Planning figure clearly separates measured latency from loss under assumed clocks; median-to-p95 shading and pointwise intervals are distinguished. Congestion explanation follows with normal spacing. |
| 9 | Reviewer table has adequate column separation. Reviewer limits and unfavorable retail results are retained. |
| 10 | Discussion, conclusion, disclosure and the full reference list fit without clipping, tiny text or an extra reference page. |

No full-page figures, manual negative spacing, reduced leading, smaller-than-template body/reference text, or forced blank pages were used.

## Evidence and scope

- All manuscript numerical claims were checked against saved tables and reports; selected duration, joint-timing and planning means were independently recomputed from saved raw rows. Existing interval endpoints were checked, not regenerated.
- The fresh 1,536-scenario duration confirmation is kept separate from earlier 384-scenario evidence. Its simultaneous band is distinguished from pointwise intervals and from the analytical admission threshold.
- Joint timing-quality outcomes are per isolated proposal. Planning uses one static schedule and one own-latency charge, while duration comparisons replan. CPU timing is distinguished from assumed seconds per tick and from human timing.
- Qwen/Phi share the same proposals; Phi's evaluation is retrospective. No positive reviewer effect or reliable improvement is claimed. Retail comparisons retain their bundle denominators and unfavorable/uncertain signs.
- The copied figure tables match their saved-source SHA-256 hashes. Figure regeneration changes presentation only. No simulation, inference, parameter sweep, statistical resampling, or CPU timing campaign was run for the manuscript.
- `git diff --exit-code` passed for the pre-existing tracked repository; the only new top-level content is `paper-ICBDAIA/`. The original manuscript and historical evidence are preserved.

The source archive was extracted into an isolated manuscript subdirectory, built successfully, and passed the same verification script. Its ten-page extracted text and layout matched the delivered PDF exactly; PDF creation timestamps may differ. It can rebuild without historical datasets or network. Author details, review-identification policy, human approval and final publishing declarations, and the camera-ready Word requirement remain submission matters listed in the README; the template check itself is resolved.
