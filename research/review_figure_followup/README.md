# Clearer figures and targeted mechanism follow-ups

This is a separate visual and experimental extension of the expiring-review
study. It preserves the previous research package, its frozen results and all
manuscripts. No new GPU inference is needed for this pass.

Open the [five-page vector figure booklet](../../artifacts/review_figure_followup/figures/figure_booklet.pdf)
for the quickest review. Each page has one message and two vertically stacked
panels, with 10-point axis labels, ticks and legends, and a 13-point title at
an actual 4.85-inch width. Every figure is also saved individually as PDF, SVG
and 360-dpi PNG. Captions and plotted numeric tables are saved beside the figures.

| Figure | What it shows | Evidence |
|---|---|---|
| [01 — Congestion](../../artifacts/review_figure_followup/figures/01_congestion.pdf) | Search's gain is largest between the capacity extremes; completion explains why | Replot of the previous primary A slice and separate abundance control |
| [02 — Duration estimates](../../artifacts/review_figure_followup/figures/02_duration_estimates.pdf) | Optimistic durations reverse the advantage, with a sharp feasibility step | **New** 1,536-scenario confirmation at 13 estimate ratios |
| [03 — Planning delay](../../artifacts/review_figure_followup/figures/03_planning_delay.pdf) | Computed schedule quality can be lost while planning blocks dispatch | Replot of measured CPU timings and paired overhead sensitivity |
| [04 — Reviewer evidence](../../artifacts/review_figure_followup/figures/04_reviewer_evidence.pdf) | Observed corrections, harm, and uncertain net gains | Replot of the retrospective Qwen/Phi HVAC evidence |
| [05 — Timing and quality](../../artifacts/review_figure_followup/figures/05_timing_quality.pdf) | Identical marginal quality/timing can hide opposite intervention values | **New** controlled joint-distribution experiment, 2,048 independent batches |

The figures are deliberately taller than the previous small-panel grids so the
labels remain readable at paper width. They are research assets, not a claim
that all five should occupy the main conference paper. The visual selection is
editorial: every selected slice and omitted diagnostic is identified in its
caption; all old and new raw results remain available.

## New evidence

The duration experiment uses the unchanged six-job simulator with fresh seeds.
The actual queue and latent correctness outcomes are paired across all duration
beliefs. Its primary contrast is search-minus-greedy loss. A 95% fixed-standard-
error max-t bootstrap band covers the 13 tested primary contrasts simultaneously;
it is an approximate bootstrap band, not a distribution-free guarantee or a
band over all possible continuous duration ratios.

At an estimated/true ratio of **0.75**, search loses by **0.329** points,
simultaneous band **[0.177, 0.482]**. At **0.751** its difference is uncertain.
By **0.90**, search wins by **0.136**, band **[0.030, 0.242]** for the gain.
A true two-tick job with a 1.5-tick cutoff appears feasible precisely when
`2 * estimated_ratio <= 1.5`; this explains the sharp dispatch change at 0.75.
It does not locate the performance crossover exactly. See the
[protocol](DURATION_PROTOCOL.md) and [full results](DURATION_RESULTS.md).

The timing-quality experiment holds the population error rate, conditional
correction/harm rates and service distribution fixed, varying their dependence.
Marginal quality and a correct mean duration alone are insufficient to predict
benefit at an expiring opportunity. The exact joint calculation changes sign
at a stipulated coupling of -1/3, while the invalid independence product stays
+0.05. Simulated per-proposal gain goes from **-0.1002** to **+0.2486** across the
extremes. Its 2,048 independent batches contain 32 isolated trials each, paired
across settings; there is no competing review queue in this experiment. These
are constructed synthetic conditions, not additional HVAC measurements. See the
[protocol](JOINT_PROTOCOL.md) and [full results](JOINT_RESULTS.md).

Both new studies include an arithmetic/runtime pilot, a source-hashed local freeze
before confirmation, raw paired rows, fixed seeds, and explicit replay checks.
They are targeted follow-ups motivated by prior results, not retroactively added
primary outcomes of the earlier study. Source freezes are local audit records,
not external preregistrations. Neither study modifies the historical scheduler.

## Reproduction

From the repository root with the existing Python/NumPy/Matplotlib environment:

```bash
# Read saved results and regenerate the five figures and booklet.
python3 -m research.review_figure_followup.plot
# Verify both experiment freezes, all raw hashes, and declared replay samples.
python3 -m research.review_figure_followup.joint_timing verify
python3 -m research.review_figure_followup.duration_refinement verify
# Test the experiment mechanisms and source-to-figure accounting.
python3 -m unittest discover -s research/review_figure_followup -p 'test_*.py' -v
```

`figure_manifest.json` records the exact inputs consumed by plotting and the
plot source hash. `plot_data/` contains the numbers used in the figures.
Rendering never launches inference or alters the old artifacts. Repeated
rendering can change export timestamps/IDs while preserving the scientific data.

To rerun experiments, use new destinations rather than overwrite recorded data:

```bash
python3 -m research.review_figure_followup.joint_timing all --out /tmp/review-joint-new-run
python3 -m research.review_figure_followup.duration_refinement pilot --out /tmp/review-duration-new-run
python3 -m research.review_figure_followup.duration_refinement freeze --out /tmp/review-duration-new-run
python3 -m research.review_figure_followup.duration_refinement confirm --out /tmp/review-duration-new-run
```

The destinations should not contain an existing run. Follow the experiment's
protocol if changing sample sizes or conditions; do not edit frozen source and
then present the old declaration as covering the new code.

[Figure audit and interpretation checks](FIGURE_AUDIT.md) explain the readability
changes, uncertainty conventions, and independent checks. No manuscript revision,
new branch, external submission, or push is part of this work.

Final validation passed all 19 follow-up tests, both frozen-run verifiers,
255 declared sampled row replays, local documentation links, and independent
inspection of all five figures at their intended width. All 659 files in the
previous package manifest remain byte-identical. The new package's
`validation.json`, `tests.log`, and `artifact_manifest.json` record these checks
and the delivered files; `FIGURE_INSPECTION.json` records the inspected exports.
