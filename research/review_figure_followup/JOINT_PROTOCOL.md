# Secondary experiment: quality and completion time can be dependent

This experiment follows the first review-breaking-points study. Its rationale is
already stated in that study's `THEORY.md`, section 2: expiring interventions
require joint timely-correction and timely-harm probabilities. The earlier A/B
simulation assumes duration and reviewer outcome are independent. This new
experiment relaxes that assumption without altering any earlier artifact.

The experiment is synthetic and constructed to isolate a mathematical mechanism.
It is not an empirical model-review observation or a claim that the chosen
quality/timing dependence occurs in HVAC. It does not test queue optimization.

## Fixed marginals, changed dependence

Each trial is one independent proposal and an immediately available isolated
reviewer, starting at time zero. Wrong terminal outcomes cost one; correct
outcomes cost zero. Review has full corrective authority. A late result cannot
change the terminal decision. Completion at the cutoff is timely.

Initial error probability p=.5, conditional correction probability c=.6 and
conditional harm probability h=.2 remain fixed. Potential signed outcome Z has
P(Z=+1)=.3, P(Z=-1)=.1 and P(Z=0)=.6. These probabilities describe a correction,
a harmful change, and no correctness change respectively. If all reviews were
timely, the expected gain would be .2 per trial.

Duration is .5 or 1.5 abstract ticks, with probability .25 or .75. Its true mean
is 1.25 ticks. The inclusive terminal cutoff is 1.25, so planning with the exactly
correct mean duration admits the review. The marginal timely fraction is .25.
Neither duration nor deadline is an empirically measured human-review quantity.

Let theta vary between -1 and 1. Conditional probabilities of the fast duration
for Z=(+1,-1,0) are:

| theta range | q(+1) | q(-1) | q(0) |
|---|---:|---:|---:|
| theta <= 0 | .25(1+theta) | .25-.75 theta | .25 |
| theta >= 0 | .25 + (7/12)theta | .25(1-theta) | .25(1-theta) |

At theta=0 timing and signed correctness change are independent. At theta=-1
all harmful changes finish early while every correction is late. At theta=1
timely reviews are entirely corrections. In every case .3q(+1)+.1q(-1)+.6q(0)=.25,
so the duration distribution, its mean, reviewer quality and initial error rate
all remain unchanged at the population level. Finite sampled rates fluctuate.

The joint expected timely gain is `.3q(+1)-.1q(-1)`, namely
`.05+.15 theta` for theta<=0 and `.05+.20 theta` for theta>=0. It crosses zero
at theta=-1/3. The invalid independence product `.25*(.3-.1)=.05` predicts the
same positive gain everywhere. This is a specified analytical model; simulation
checks its outcome accounting and displays sampling uncertainty, not a novel
proof or a discovered universal threshold.

## Policies and information

`no_review` declines the intervention. `marginal_admission` has the correct p,c,h
and mean duration and admits the review in every condition. Assuming independence
and using the known .25 timely fraction also admits it, so these two rules are
operationally identical here and are not counted as distinct policy evidence.
`joint_reference` knows the true joint distribution and admits iff its expected
timely gain is positive. This is a synthetic information reference, not a learned
method. All decisions receive only distribution parameters and the cutoff. They
do not see correctness labels, realized durations or latent random numbers.
There are no competing queues, future arrivals, feedback, or planning overhead.

## Pilot, freeze and confirmation

The pilot uses 64 independent batch seeds 510000 through 510063 and theta=-1,0,1
only. It checks arithmetic and feasibility, not crossover-driven tuning. The
confirmation grid and sample size are specified here before the pilot: theta is
-1, -.75, -.5, -1/3, -.25, 0, .2, .4, .6, .8, 1. Use 2,048 independent batch
seeds 520000 through 522047, each containing 32 isolated review trials. All
potential correctness outcomes and duration uniforms are paired across theta and
policies. Each contrast uses 2,048 independent batches, not 67,584 independent
policy runs. The 65,536 underlying proposal trials per condition are not shared
capacity sessions or empirical source cases.

Freeze the source, this protocol and tests by SHA256 with UTC time after the
pilot and before any confirmation outcome. The new declaration is a local,
prospective secondary-study freeze, not external registration or retroactive
confirmation of the earlier primary protocol. All points and policies are kept.

The main contrast is marginal-admission gain relative to no review along theta.
The secondary decomposition shows timely corrections, timely harmful changes,
and completion rate, plus the joint-reference admission outcome. Loss and all
rates are per proposal (unit error cost), not divided by the number of timely
reviews. Use 2,000 paired batch bootstrap draws, seed 721109, with pointwise 95%
percentile intervals; no familywise significance claim. The zero-crossing is
analytical, so confidence bands concern Monte Carlo estimates, not uncertainty
about the stipulated formula. The exact independent product and joint curve
should be labeled separately from simulated points.

## Saved outputs and reproduction

`raw.csv.gz` stores every batch, theta and policy; `potential_outcomes.npz` stores
shared draws. `summary.csv` contains theta, policy, metric, mean, ci_low, ci_high,
analytic and independent_scenarios. `paired.csv` contains corresponding matched
contrasts. `analytic.csv` contains exact marginals and gains. All CSV line endings
are explicitly LF. Code never edits the original experiment or manuscript.

```bash
python3 -m unittest research.review_figure_followup.test_joint_timing -v
python3 -m research.review_figure_followup.joint_timing all
# For a new run, use a fresh destination instead of overwriting the declaration:
python3 -m research.review_figure_followup.joint_timing all --out /tmp/joint-timing-replication
# Saved-output analysis and audit, no fresh experiments:
python3 -m research.review_figure_followup.joint_timing analyze
python3 -m research.review_figure_followup.joint_timing verify
```
