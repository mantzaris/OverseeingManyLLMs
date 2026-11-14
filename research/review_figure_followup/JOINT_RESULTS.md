# Same reviewer quality and completion rate, opposite review value

The new secondary experiment confirms the specified joint-probability mechanism:
**the same p, c, h and duration distribution can produce either harmful or useful
timely review**. This is a controlled synthetic construction, not new empirical
HVAC evidence or discovery of an unknown universal threshold.

Every condition has p=.5, c=.6, h=.2. If all reviews were timely, net gain would
be .2 per proposal. The review duration is .5 or 1.5 abstract ticks with probabilities
.25 and .75, giving mean 1.25. The inclusive cutoff is 1.25. Correct mean-duration
planning admits review, while a model accounting for the timely rate but incorrectly
assuming independence predicts gain `.25*.2=.05` in every condition.

What changes is which reviewer outcomes finish early. Theta=-1 makes every
correction late and every harmful change early; theta=1 makes all timely changes
corrective. The two-point duration distribution and reviewer-quality marginals
are analytically identical throughout. Sampled timely rates fluctuate around .25,
as they should; this is not a claim of exact equality in every Monte Carlo sample.

## Gain changes sign while marginal predictions cannot change

| Quality/timing coupling theta | Analytic true gain | Simulated gain per proposal [pointwise 95% interval] |
|---:|---:|---:|
| -1 | -0.10000 | -0.10019 [-0.10249, -0.09787] |
| -0.5 | -0.02500 | -0.02603 [-0.02841, -0.02357] |
| -1/3 | 0.00000 | -0.00104 [-0.00340, 0.00137] |
| -0.25 | +0.01250 | +0.01141 [0.00900, 0.01392] |
| 0: independence | +0.05000 | +0.04895 [0.04662, 0.05139] |
| 1 | +0.25000 | +0.24858 [0.24530, 0.25179] |

Gain is no-review loss minus reviewed loss. Positive is beneficial. The exact
boundary at theta=-1/3 follows from the stipulated joint probabilities; the
intervals quantify Monte Carlo sampling of each point, not uncertainty about
the algebraic threshold. The simulated point at the exact boundary remains
uncertain, not declared harmful by its negative sample mean.

At theta=-1, timely correction is exactly zero and mean timely harmful changes
are .10019 per proposal. At independence the corresponding rates are .07425 and
.02530. At theta=1, timely corrections are .24858 and timely harmful changes
exactly zero. The net benefit can exceed the full-timely .2 gain because adverse
changes are late and cannot affect the terminal outcome. That is selective expiry
in the construction, not a reviewer that gained new corrective ability.

A synthetic `joint_reference` knows the joint probabilities and declines when
the true expected timely gain is nonpositive. It avoids the harmful region.
This is an information reference, not a trained practical policy or an oracle
that sees hidden labels. No queue competes for service, so the experiment makes
no claim about search versus a simpler ordering rule. It shows a limitation of
admission/objective estimates based only on marginal reviewer quality and timing.

## Design, data, and verification

The protocol specified 11 theta values and sample sizes before a 64-batch arithmetic
pilot. A source-hashed freeze precedes confirmation. Confirmation contains
**2,048 independent batches of 32 isolated trials**, or 65,536 proposal trials per
condition. Every potential correctness outcome and timing uniform is paired
across conditions/policies. There are 67,584 policy rows, not 67,584 independent
replications. Bootstrap resampling uses whole batches, 2,000 draws and a fixed
seed. All conditions remain in the saved tables.

Seven focused tests pass. They establish exact fixed population marginals,
joint-versus-product sign reversal, inclusive deadline accounting, harmful-review
accounting, no hidden-outcome admission arguments, deterministic pairing, and
invalid-parameter rejection. Source/config and raw-artifact hashes verify.
Every raw row satisfies the loss identity; 99 declared first/middle/last-batch
policy rows replay exactly, and saved latent draws match regenerated draws.
This does not claim exhaustive recomputation of all 67,584 rows.

The four-column signed-outcome/timing model is fully documented in
[JOINT_PROTOCOL.md](JOINT_PROTOCOL.md). Figure-ready saved data under
`artifacts/review_figure_followup/joint_timing/`:

- `summary.csv`: per-policy gain, loss, timely corrections, harmful changes,
  completion, misses, service and initial error; means, intervals and analytic values.
- `analytic.csv`: exact joint gain, naive marginal-product gain, unchanged
  marginals, and correction/harm decomposition across theta.
- `paired.csv`: marginal-admission versus no review and joint-reference contrasts.
- `raw.csv.gz` and `potential_outcomes.npz`: all scenario outcomes and shared draws.
- `pilot.json`, `declaration.json`, `started.json`, `completed.json`, and
  `verification.json`: chronology and provenance.

The intended two-panel figure can put observed gain, its pointwise interval,
exact joint gain, and the invalid independence prediction in one panel. A second
panel separates timely corrections from harmful changes while retaining the
constant completion-rate reference. Labels should say **gain per proposal**;
dividing by completed reviews would change the estimand.
