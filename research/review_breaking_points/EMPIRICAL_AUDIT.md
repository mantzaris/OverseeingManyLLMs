# Historical evidence audit for the review breaking-points study

This audit identifies the target by the title **Planning Shared Review for Language
Model Workflows with Expiring Intervention Opportunities**, in `paper/main.tex`.
It does not modify that manuscript or the separate oversight-workflow manuscript.
All historical evidence remains in place. The new outputs are under
`artifacts/review_breaking_points/empirical/`.

## Verified findings

The audit recomputes the development estimator from the saved **revised** development
responses, checks it exactly against the historical estimator, and reproduces
**all 3,888 HVAC policy traces**, excluding nondeterministic planning duration from
the equality comparison. This is fixed-preparation replay: no subsequent HVAC
prompt depends on allocation. It cannot validate counterfactual feedback-dependent
maintenance trajectories.

On 54 evaluation windows grouped into 18 days from one physical laboratory unit:

| Quantity | Estimate | 95% grouped percentile interval |
|---|---:|---:|
| Initial proposal error probability p | 35/54 = 0.6481 | [0.4259, 0.8519] |
| Correction conditional on initial error c | 1/35 = 0.0286 | [0.0000, 0.0909] |
| Harm conditional on initial correctness h | 6/19 = 0.3158 | [0.1667, 0.4615] |
| Unweighted timely-review gain g | -5/54 = -0.0926 | [-0.2037, 0.0000] |
| Review-everything accuracy | 14/54 = 0.2593 | [0.1296, 0.4074] |

Intervals use 5,000 bootstrap draws (seed 20261114), resampling **whole day blocks
within equipment control mode**, preserving the three paired windows. These are
conditional resampling summaries: day exchangeability is unverified and one
physical unit does not support equipment-population inference. Zero observed
corrections in bootstrap samples does not establish zero correction probability.
The correlated joint bootstrap is saved rather than treating p, c and h as
independent uncertainties. Exact numbers and input hashes are in
`historical_summary.json`; `hvac_grouped_bootstrap.npz` stores columns p, c, h, g,
and review accuracy for plotting empirical regions.

The fitted development gain is never positive. The populated heating bin is
negative and the pooled fallback is zero. Consequently signed-benefit admission
rejects every evaluation request, producing the primary mechanical policy tie.
This is not evidence that queue-ordering policies are generally equivalent.

With ideal review, three simultaneous two-tick services fit deadlines 2, 4 and 6
in EDF order. EDF and search both achieve zero modeled loss, versus greedy's
3.333 mean loss. Exact enumeration here examines 16 ordered subsets for only three
requests. The maintenance search guard permits at most six queued requests. The
new scaling experiment is separate; it does not silently remove those guards.
Application arrivals, durations, deadlines and loss weights are experimental
assumptions. They are not measured human-review times or externally validated
repair/business consequences.

## Retail evidence and its role as an anchor

The preserved primary search-minus-greedy differences are:

- Stage 5 full transaction correction: **+0.2500**, interval [-0.3333, 1.0000],
  32 source bundles, each containing distinct accounts; three generation
  replicates averaged within bundle.
- Stage 6 approve/block authority: **+1.6667**, interval [0.0000, 4.6667],
  eight account-disjoint source bundles; three replicates averaged within bundle.

These are read from their original saved grouped tables, with SHA-256 provenance,
not recomputed as if individual replayed transactions were independent cases.
The tables and source reports define both unfavorable results; neither is replaced
with a favorable contrast. Stage 6 also has 21 unstaged failures among 72
preparations: no scheduler can correct errors that never reach its intervention
boundary.

Retail assumes perfect detection/correction at its review boundary; it does
**not** empirically estimate a fallible reviewer c or h. It anchors the simulator's
ideal-review and restricted-authority regimes, not a measured (p,c,h) operating
region. Perfect transaction replacement and approve/block have different loss
semantics. A block prevents posting loss while leaving unresolved-service loss.
Synthetic parameter sweeps do not create additional HVAC or retail observations.

## Reproduction

From repository root:

```bash
python3 -m research.review_breaking_points.empirical
```

Only the new empirical directory is written. NumPy is required; no GPU inference,
source-data download, historical launcher or historical authorization is used.
