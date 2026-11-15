# Independent page and figure review

Reviewed the 10-page `main.pdf` build dated 2026-11-14 14:54 EST by rendering
all pages to 1350-pixel A4 images in `review-pages/` and inspecting each page.

- Pages 1–4: title, abstract, body, numbered equations and method paragraphs
  fit the official text block. No clipping or broken equation was observed.
- Pages 5–8: all three figures are readable at 122 mm printed width. Plot signs,
  simulation units and uncertainty definitions agree with the captions. The
  duration panel A label slightly overlapped its y-axis label. This was fixed in
  `scripts/make_figures.py` by moving panel labels horizontally within the same
  outer figure dimensions, then regenerating all figure files. Text bounding-box
  checks confirm separation after the fix.
- Page 9: the reviewer table has readable column separation, with explicit
  denominators. Application paragraphs and the limitations heading fit.
- Page 10: conclusion and all eight references fit without overflow.
  The final page has only the normal remaining space beneath references.

Figure placement in the inspected build lagged the discussion: figures 1–3
were on pages 6–8, after their sections began on pages 5–7. A normal float-source
relocation test showed that moving
figure 1 after the first timing-quality results paragraph, and figure 2 after
the first duration-results paragraph, with `[htb]`, places these figures within
their sections on pages 5 and 6 and retains 10 total pages. Adding `[p]` permitted
a separate float page and increased that alternative to 11 pages, so it was
rejected. No margins, fonts, line spacing or page breaks were changed in the test.

The only caption recommendation was to identify the duration plot's two vertical
dotted lines explicitly: purple at ratio 0.75 and gray at ratio 1. The remaining
caption descriptions accurately distinguish simultaneous from pointwise bands
and latency quantiles from confidence intervals.

The final manuscript implements the first two float relocations and the caption
key, and retains the corrected panel labels. Temporary test renders were removed
after completion; [FINAL_CHECKS.md](FINAL_CHECKS.md) describes the delivered pages.

This review concerns formatting and consistency of saved evidence. It did not
run experiments, inference or timing benchmarks.

## Current page review

The updated pages 2–9 were rendered and independently inspected again. Equations, figures, captions and table are readable and unclipped, with no panel-label overlap. Figures 1 and 2 remain in their results sections; figure 3 follows the planning discussion on the next page. No further layout edits were needed.
