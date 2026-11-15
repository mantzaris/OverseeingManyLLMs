# Final manuscript verification

Verified 14 November 2026. This record concerns manuscript preparation from saved evidence, not a rerun of the scientific experiments.

## Build and format

- `bash paper-ICBDAIA/build.sh` succeeds; the final PDF has **10 total pages**, including references, on A4.
- Official conference DOCX retrieved and inspected; the official Springer guidance explicitly covers LNNS and supports the supplied LaTeX package. The class and bibliography style remain unchanged. A4 page placement and headers match the conference DOCX; the 122 × 193 mm text block is preserved.
- 174-word abstract; three vector figures; one reviewer table; eight resolved references.
- No compile warnings, undefined citations/references, overfull boxes, or underfull boxes in the final log. No TODO/TBD/FIXME or unresolved question-mark placeholders. “Anonymous submission” is the intentional author placeholder allowed by the task, with the unresolved author/policy check documented outside the paper.
- Body glyph bounds checked with Poppler. A small font-bounding-box allowance below the last baseline distinguishes glyph extents from the nominal text area. There is no text or figure clipping.
- Final PDF hash, page bounds, and evidence-copy checks are in [validation.json](validation.json). Figures use embedded fonts and vector paths, not rasterized charts.

## Visual inspection of the delivered pages

Every current final page was rendered at 105 dpi and inspected after the multi-agent context revision. The title, abstract and examples fit the official type area. Figure labels remain readable at their native 122 mm width.

| Page | Inspection outcome |
|---|---|
| 1 | Two-line multi-agent title, 174-word abstract, single-line keywords, and hypothetical agent examples are readable. |
| 2 | Contributions, related work, and per-proposal model definitions fit without overflow. |
| 3 | Joint value, gain, scheduling objective and latency equations are intact and legible. |
| 4 | Methods explicitly distinguish request counts from agent counts and isolated trials from shared queues. |
| 5 | Timing-quality figure has readable curves, uncertainty, legend and caption. |
| 6 | Piecewise joint expectation and duration results are intact; the duration figure follows on the next page. |
| 7 | Duration figure is readable; planning results and congestion introduction follow with normal spacing. |
| 8 | Planning figure separates measured CPU latency from assumed operational clocks; no panel overlap. |
| 9 | Reviewer table and application evidence remain legible with explicit denominators and retrospective limits. |
| 10 | Conclusion, existing closing statement, and all eight references fit within the page. |

No full-page figures, manual negative spacing, reduced leading, smaller-than-template body/reference text, or forced blank pages were used.

## Evidence and scope

- All manuscript numerical claims were checked against saved tables and reports; selected duration, joint-timing and planning means were independently recomputed from saved raw rows. Existing interval endpoints were checked, not regenerated.
- The fresh 1,536-scenario duration confirmation is kept separate from earlier 384-scenario evidence. Its simultaneous band is distinguished from pointwise intervals and from the analytical admission threshold.
- Joint timing-quality outcomes are per isolated proposal. Planning uses one static schedule and one own-latency charge, while duration comparisons replan. CPU timing is distinguished from assumed seconds per tick and from human timing.
- Qwen/Phi share the same proposals; Phi's evaluation is retrospective. No positive reviewer effect or reliable improvement is claimed. Retail comparisons retain their bundle denominators and unfavorable/uncertain signs.
- The copied figure tables match their saved-source SHA-256 hashes. Figure regeneration changes presentation only. No simulation, inference, parameter sweep, statistical resampling, or CPU timing campaign was run for the manuscript.
- All work remains within `paper-ICBDAIA/`. The original manuscript and historical evidence are preserved. The multi-agent framing revision changes interpretation and presentation, not numerical findings or figure data.

The source archive was extracted into an isolated manuscript subdirectory, built successfully, and passed the same verification script. Its ten-page extracted text and layout matched the delivered PDF exactly; PDF creation timestamps may differ. It can rebuild without historical datasets or network. Author details, review-identification policy, final publishing declarations, and the camera-ready Word requirement remain submission matters listed in the README; the template check itself is resolved.

## Change-marked review copy

`changes.pdf` compares the exact working source captured before the multi-agent framing edit against the current manuscript. It retains deletions, so its page count is separate from the clean submission's ten-page limit. Blue underlining marks additions and red strikeout marks deletions. [DIFF_NOTES.md](../revisions/multiagent-context/DIFF_NOTES.md) documents rendering and inspection, and [diff-build.json](../revisions/multiagent-context/diff-build.json) records both source hashes, PDF hash, page count, and diagnostics. The equations, bibliography, figures and earlier manual closing statement remain unchanged.
