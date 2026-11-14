# Manuscript figure adaptations

Generated with `python3 paper-ICBDAIA/scripts/make_figures.py` from the byte-for-byte
saved-table copies in `../figure-data/`. `PROVENANCE.json` identifies the original
repository files and SHA-256 hashes. The script reads summaries and renders graphics;
it runs no simulations, model calls, bootstrap resampling, or timing benchmarks.

PDF and SVG are vector exports. PNG exports and 100 dpi print-size previews support
visual inspection. All figures are 122 mm wide. Axis labels and ticks are 10 pt;
legends and short annotations are 9 pt at that native width. Panel labels are 10 pt.
The original presentation headlines and footer explanations have moved into captions.
Data means and interval endpoints are unchanged. Lines join sampled settings except
the specified analytical timing-quality expectation; no crossover is fitted.

| File | Height | Main interpretation |
|---|---:|---|
| `duration.pdf` | 78.74 mm | Duration estimates alter policy rankings and late completions. |
| `timing-quality.pdf` | 59.69 mm | Fixed aggregate quality and duration marginals allow opposite timely gain. |
| `planning-delay.pdf` | 87.63 mm | A computed scheduling gain can disappear when measured planning delay is charged. |
| `congestion.pdf` | 49.53 mm | Ordering matters under competition, and all policies tie under guaranteed abundance. |

## Suggested captions

**Duration.** Optimistic duration estimates can reverse the benefit of search.
(A) Paired search-minus-greedy realized terminal loss on 1,536 fresh scenarios;
negative values favor search. Shading is the approximate 95% simultaneous bootstrap
band across the 13 tested ratios. (B) Reviews completed after their cutoff, with
pointwise 95% intervals; these count late completed reviews, not all expired
opportunities. Purple and gray dotted lines mark the constructed 0.75 admission
boundary and accurate estimates, respectively. Truth and potential outcomes are
paired across ratios. No planning delay is charged. Time is in abstract ticks.

**Timing-quality.** Which outcomes arrive in time determines review value.
Aggregate initial error, correction and harm probabilities and the duration
distribution remain fixed while their dependence varies. Positive gain means
fewer wrong terminal decisions than no review. Points and pointwise 95% bootstrap
intervals use 2,048 independent batches of 32 isolated trials; the dotted curve is
the exact joint expectation. The constant independence product incorrectly predicts
positive benefit throughout. This constructed experiment contains no competing
queue; its zero crossing is stipulated by the model, not a universal threshold.

**Planning delay.** Planning can consume the opportunity a schedule aims to preserve.
(A) Median measured CPU latency, shaded to the 95th percentile, on an Intel Core
i5-10400 with one logical-CPU affinity; shading is not a confidence interval.
Search has a cooperative 150 ms limit and returns an incumbent on timeout.
(B) Expected search-minus-greedy loss, with pointwise paired 95% bootstrap intervals
over 32 queues per size. Each policy pays its own measured latency, converted using
the stated assumed seconds per tick; the dashed control removes both delays.
These mappings are not measured human review times. One schedule is constructed
before service, and expired planned jobs are skipped. Negative values favor search.

**Congestion (optional).** Scheduling gains depend on competition in the studied
workload. The primary six-job slice uses error probability 0.4, correction 0.7,
harm 0.1, signed admission and the development-selected greedy comparator.
Negative search-minus-greedy loss favors search; shading is a pointwise paired
95% interval over 384 scenarios. The diamond is a separate 384-scenario abundance
control in which all orders are feasible and all policies tie. The main setting
at multiplier 18 does not provide that guarantee. This curve is not a universal
unimodality claim.

## Inspection

All four 100 dpi native-size previews were visually inspected. The two panels in
the duration and planning figures retain readable labels and uncertainty. The
planning latency legend was repositioned to avoid curves. No plotted values,
uncertainty definitions or sign conventions were changed during adaptation.
