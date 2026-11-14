# Figure audit and redesign rationale

The four original figures and their saved-data sources were reviewed for this
follow-up. They remain preserved under `artifacts/review_breaking_points/figures/`.
This note concerns presentation and interpretation, not a revision to either
manuscript or a replacement of frozen experimental evidence.

## Main diagnosis

The original plots contain the relevant evidence, but compact four- and six-panel
layouts at 4.85 inches use 6–7.5-point text. Readers must decode several different
objectives, sign conventions and units at once. Increasing pixel resolution alone
does not make text larger at physical manuscript width. The clearest improvement
is fewer panels, larger physical type, and one scientific question per figure.

The A heatmap also shows a secondary h=0.25 slice rather than the primary
c=0.7,h=0.1 congestion curve. Its harmful-change fraction is nearly constant across
cells, which is expected under fixed p and h; that panel is less informative than
showing how successful scheduling changes timely completion. The empirical plot
mixes observed reviewer outcomes with unrelated constructed schedules. Separate
those evidence types so readers cannot confuse a mechanics witness with an
application case.

## Recommended narrative and displays

| Figure question | Readable display | Required interpretation |
|---|---|---|
| When does ordering add value? | Two stacked panels: search-minus-greedy paired loss against slack, then timely completion fractions for search and greedy; EDF may be a secondary diagnostic | The baseline was development-selected. The largest observed benefit is at intermediate pressure in this generator; not a general unimodality theorem. |
| How inaccurate may service estimates be? | Dense fresh-scenario loss-difference curve with the accurate estimate at ratio 1, plus a mechanism panel for late reviews | Ratio means estimated/actual service. A sign bracket is not a continuously estimated threshold; discrete scheduler choices can cause jumps. |
| Can computation erase schedule quality? | Two stacked panels: latency/timeout information, then operational loss with/without overhead | Exact search is bounded and may return an incumbent. Seconds per tick are explicitly assumed. Hardware and workload matter. |
| Do measured reviewers improve these proposals? | Corrections and harmful changes with count labels, plus signed net correctness gain and grouped uncertainty | Qwen and Phi review the same 54 proposals. Phi is a retrospective model/format/runtime intervention. No benefit or superiority is established by a zero-containing interval. |
| Can equal average quality hide opposite timely value? | New joint-timing experiment: actual paired gain and analytical joint expectation versus the flat independence approximation, plus unchanged marginal checks | New controlled synthetic evidence; conditional timing-quality dependence varies while error/correction/harm and duration marginals remain fixed. |
| What does losing the risk ranking do? | Optional saved-data plot for the risk-permutation diagnostic, with a fixed risk multiset and no-review comparison | Fully shuffled and reversed rankings are different mechanisms. Do not claim a search-versus-greedy loss unless that paired contrast supports it. |

The constructed schedules are best provided as separate large supplemental
explanatory panels. They should retain the word **constructed**, arrivals,
deadlines, weights, review intervals and consequences. They are not selected
representative empirical cases.

## Values checked independently against saved rows

For the primary A configuration p=0.4, c=0.7, h=0.1, signed admission and six jobs:

| Slack multiplier | Search mean loss | Greedy mean loss | Search timely fraction | Greedy timely fraction |
|---:|---:|---:|---:|---:|
| 0.75 | 8.3698 | 8.3698 | 0.1072 | 0.1072 |
| 1.5 | 7.4896 | 7.5443 | 0.2391 | 0.2188 |
| 3 | 6.1172 | 6.3594 | 0.4709 | 0.4193 |
| 6 | 4.6432 | 5.2500 | 0.8550 | 0.6927 |
| 18 | 4.2630 | 4.3021 | 1.0000 | 0.9848 |

The severe-pressure cell is **not** a zero-completion regime. Search and greedy
tie there while both still help relative to no review (mean loss 8.7031).
At slack 18 search and EDF complete all reviews in these saved scenarios, but
all orderings are not guaranteed feasible. The separate slack-24 control has a
mathematical all-orders guarantee. If shown on the same axis, identify it using
a distinct marker and do not imply it reuses the same independent scenario sample.

The original C expected-loss comparison at 0.01 second/tick changes from a
negative interval at six jobs to a positive interval at ten; eight jobs remain
uncertain. The much slower one-second/tick mapping preserves expected gains.
Consequently a title should not imply that exact planning always becomes useless
at a particular queue size.

The empirical reviewer gain is an absolute accuracy difference from the fixed
proposal: Qwen -5/54 and Phi -1/54. Their displayed bootstrap summaries are grouped
by day within mode. The paired **between-reviewer** accuracy difference, +4/54,
has an interval spanning zero. Separate marginal intervals do not replace that
paired comparison. Phi's observed zero corrections do not justify a precise
zero population correction rate.

## Typography and visual rules

- At approximately five-inch final figure width, use 10-point or larger labels,
  ticks and legend text; short panel titles can be 11–12 points. A presentation
  export should increase both canvas size and type (at least 14 points), not only
  image DPI. Every graphical title and annotation must remain readable after
  export at its stated physical width.
- Prefer two vertically stacked panels to a dense 2×2 or 3×2 grid. Use short
  titles and move full assumptions to a caption. Long legends belong above/below
  the data or can be replaced by direct labels.
- Use the same policy colors across every figure. Blue/orange plus solid/dashed
  or different markers distinguish policies without relying solely on color.
  Neutral gray is suitable for no review, analytical reference lines and zero.
- For policy contrasts consistently plot **loss(search) − loss(comparator)**.
  State “below zero: search better” and “above zero: comparator better” explicitly.
  For reviewer accuracy or joint benefit use “gain” in both title and y-axis so
  the reversed desirable direction is clear rather than hidden.
- A zero-containing interval is uncertain; do not color its entire region as a
  confirmed winner. Pointwise bootstrap bands are not simultaneous bands, and
  multiple policy rows do not create independent replications.
- Draw measured points and uncertainty before any connecting line. Do not fit a
  smooth curve to discrete scheduler jumps without an independently justified
  model. The joint-probability curve can be drawn continuously because it is an
  analytical expectation under a specified generative law.
- Paper exports should be vector PDF/SVG plus high-resolution PNG; slides may
  also use a PNG at a larger canvas. Use an exact-size low-resolution preview to
  evaluate real type size, along with a normal high-resolution inspection for
  clipping and overlap.

## Independent review of the new exports

All five new PDF figures were independently rendered at 485 pixels across for
their declared 4.85-inch width (100 pixels/inch) and inspected. The duration
figure was also inspected at its full 360-dpi PNG resolution. Panel titles,
axes, legends and footnotes were legible; no clipping, obscured data or major
overlap was found. The two-panel layout makes the primary findings easier to
read than the old four- and six-panel layouts. Comparison directions and
accessible blue/orange color choices are consistent.

| Export | Independent interpretation check |
|---|---|
| `01_congestion` | Search-minus-development-selected-greedy loss and timely fractions match the saved 384-scenario primary slice. The independent abundance control is visually separated. The title describes this generator's pattern, not a universal theorem. |
| `02_duration_estimates` | The new 1,536-scenario paired effects show harm at ratio 0.75 and benefit at 0.9 under the simultaneous band. The 0.750-to-0.751 feasibility jump is visible; the latter point remains uncertain. The lower panel counts late completed reviews, not all expired opportunities. |
| `03_planning_delay` | Both policies pay their own measured latency under the stated clock mapping. The zero-delay comparator removes both costs. Timeouts are described as incumbents, and assumed seconds/tick are distinguished from measured milliseconds. The upper ribbon is median-to-p95, unlike the lower confidence ribbon; the graphic and caption now state this distinction. |
| `04_reviewer_evidence` | Bars show the actual 1/6 and 0/1 correction/harm counts. Net gains are -5/54 and -1/54, with the saved day-block intervals. Reused cases are labeled retrospective and zero observed events are not treated as precise zero risk. |
| `05_timing_quality` | Per-proposal simulated gains match the joint analytical expectation. The unchanged marginal-product prediction is positive even where true gain is negative. The zero-crossing case remains uncertain in simulation. Changes in joint probabilities are not misidentified as new empirical reviewer evidence. |

The revised exports use 10-point axis labels, ticks and legends, 10.5-point
panel titles and 13-point main titles. Footnotes and short in-panel annotations
retain a 9-point minimum; subtitles use 9.5 points. The larger legends require
explicit clearance from curves and reference lines. Three initial overlaps were
reported and resolved: the congestion legend was raised, the latency legend was
moved, and the joint-timing panel gained vertical space. The final inspection
confirmed those clearances. A presentation-sized export
can increase the physical figure and type together.

Seven artifact-dependent tests in `test_figures.py` independently recompute
plotted estimands from saved source rows. They check the development-selected
baseline, 384 paired seeds, source confidence intervals, independent abundance
seeds and all-policy ties, common reviewer cases and 18 day groups, each planner's
clock conversion, fixed duration-experiment truth across all 13 ratios, the
1,536-scenario pairing, 2,048 independent joint-experiment batch means and the
joint expectation. Source hashes and the plotting-source hash also match the
figure manifest. These tests verify scientific provenance rather than mirroring
layout code. Run them after generating all figures:

```sh
python3 -m unittest research.review_figure_followup.test_figures -v
```

New experiments are separately declared follow-ups. None of these inspections
or tests modifies the historical confirmation files, application records or
either manuscript. The separate `FIGURE_INSPECTION.json` records the inspected
export hashes so subsequent rendering changes can be identified.
