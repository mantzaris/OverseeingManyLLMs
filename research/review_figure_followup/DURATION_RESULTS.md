# Duration estimates create a sharp admission boundary, followed by an uncertain transition

The new duration refinement completed **1,536 independent fresh synthetic
scenario seeds × 13 duration ratios × 4 policies = 79,872 replay rows**. Policies
and ratios share each scenario's true requests and potential review outcomes.
The 64-scenario pilot was kept separate. The new declaration/source hashes
precede every confirmation output. Earlier experiments, code and figures were
not changed.

The broad earlier result replicates: search is worse than the previously
selected greedy comparator under substantial duration underestimation, and
better with accurate duration information. The larger fresh sample also makes a
useful qualification visible: the policy gap collapses sharply just above ratio
0.75, but its sign remains uncertain until ratio 0.90. A line drawn through point
estimates is not evidence of a precisely known zero crossing.

| Estimated / true service duration | Search minus greedy loss | Pointwise 95% paired interval | Approximate simultaneous 95% band |
|---:|---:|---:|---:|
| 0.50 | +0.6940 | [0.5527, 0.8379] | [0.5049, 0.8831] |
| 0.60 | +0.4674 | [0.3451, 0.5905] | [0.3034, 0.6315] |
| 0.70 | +0.3294 | [0.2174, 0.4421] | [0.1773, 0.4815] |
| 0.749 | +0.3294 | [0.2174, 0.4421] | [0.1773, 0.4815] |
| 0.750 | +0.3294 | [0.2174, 0.4421] | [0.1773, 0.4815] |
| 0.751 | -0.0241 | [-0.1159, 0.0658] | [-0.1440, 0.0958] |
| 0.80 | -0.0241 | [-0.1159, 0.0658] | [-0.1440, 0.0958] |
| 0.85 | -0.0573 | [-0.1465, 0.0326] | [-0.1747, 0.0601] |
| 0.90 | -0.1361 | [-0.2136, -0.0566] | [-0.2424, -0.0297] |
| 0.95 | -0.1895 | [-0.2604, -0.1204] | [-0.2843, -0.0947] |
| 1.00 | -0.1895 | [-0.2604, -0.1204] | [-0.2843, -0.0947] |
| 1.10 | -0.1855 | [-0.2637, -0.1074] | [-0.2882, -0.0829] |
| 1.25 | -0.1126 | [-0.1855, -0.0397] | [-0.2103, -0.0149] |

Negative favors search. The narrowest sampled robust opposite-sign bracket is
**0.75 to 0.90** using the simultaneous band. This is a statement about the sampled
ratios in this fixed generator, not a universal tolerance for duration error.
The simultaneous band covers only the 13 primary search-minus-greedy realized-loss
contrasts, using a paired max-t bootstrap with fixed observed standard errors.
Its critical value is 2.6238; it is approximate rather than a finite-sample coverage
guarantee. All secondary metrics retain pointwise intervals.

## The mechanism is false feasibility at an inclusive cutoff

A true two-tick review with deadline 1.5 can be admitted immediately when its
estimated duration 2r satisfies 2r<=1.5, that is **r<=0.75**. It then finishes too
late, consumes two full service ticks and cannot alter terminal loss. Crossing
the equality threshold changes the admitted current queue abruptly. This
mathematical mechanism belongs to the declared discrete durations and deadlines,
not to a fitted smooth response curve.

| Ratio | Policy | Missed reviews / scenario | Full service on late reviews / scenario |
|---:|---|---:|---:|
| 0.750 | Search | 0.4896 [0.4609, 0.5182] | 0.9792 [0.9219, 1.0365] ticks |
| 0.750 | Greedy | 0.2246 [0.2038, 0.2467] | 0.4492 [0.4075, 0.4935] ticks |
| 0.751 | Search | 0 | 0 ticks |
| 0.751 | Greedy | 0 | 0 ticks |
| 1.000 | Search | 0 | 0 ticks |
| 1.000 | Greedy | 0 | 0 ticks |

At 0.75, search spends an additional 0.5299 ticks per scenario on late reviews
relative to greedy. Its dispatch-estimated minus timely true expected gain is
0.7341 points, versus greedy 0.4266. Since true benefit probabilities are unchanged
and correctly supplied here, this is lost delivery value, not misestimated
reviewer quality.

The initial estimated full-queue plan is deliberately a separate diagnostic.
At 0.751 it expects 2.2956 timely reviews, while replaying that fixed order under
true durations gives 2.1523. The actual policy replans after each completion and
has zero late dispatches there. Thus a wrongly predicted *whole schedule* need
not cause a late individual intervention once public time advances. Confusing the
initial plan with its later realized sequence would overstate failure.

## Interpretation and plotting guidance

Use a large two-panel figure: paired loss difference with the simultaneous band
and zero line; missed-review or wasted-service curves for search and greedy.
Mark r=1 as an accurate-duration reference, r=.75 as the explicit admission
boundary, and leave the .751–.85 sign region visually uncertain. Draw sampled
markers without smoothing. Any interpolation is a visual connector, not an
estimated continuous response function.

The study is synthetic, secondary to the original pre-existing study, and
independently frozen for its own fresh confirmation. Only duration beliefs change.
No new HVAC/retail source case, model output, human-review time, or planning-latency
measurement is involved. Review is fallible with c=.7,h=.3; terminal consequences
are dimensionless. Search remains exact for its estimated deterministic current
queue objective, not globally optimal under unknown duration or future arrivals.

## Evidence and reproduction

Files under `artifacts/review_figure_followup/duration_refinement/` include:

- `declaration.json` and digest: code/test/protocol/imported-source hashes,
  seeds, metrics and contrasts frozen before confirmation.
- `pilot/` and `pilot_summary.json`: 64 exploratory scenarios, never pooled.
- `confirmation/ratio_*.csv.gz`: all 79,872 numerical policy rows.
- `summary.csv`: ratio/policy/metric means and pointwise intervals.
- `paired.csv`: search-minus-greedy/EDF/no-review differences; simultaneous bounds
  populated only for the primary loss contrast.
- `findings.json`: complete primary table, declared band scope and bracket.
- `trace_samples.json`: exact first/middle/last-seed inputs, outcomes and schedules.
- `verification.json`: complete manifest check and 156 sampled exact replays.

Five tests pass, covering fixed truth across ratios, exact replay, known-duration
feasibility, inclusive false feasibility, and unchanged imported frozen source.
No source was changed after its confirmation freeze.

```bash
python3 -m unittest research.review_figure_followup.test_duration_refinement -v
python3 -m research.review_figure_followup.duration_refinement verify
python3 -m research.review_figure_followup.duration_refinement analyze
```

To rerun with the same predefined seeds in a fresh destination, run `pilot`,
`freeze`, and `confirm` in that order, passing `--out /tmp/new-duration-refinement`
to each command. Existing declarations refuse replacement. Numerical results are
deterministic; gzip file-header timestamps may differ on regeneration.
