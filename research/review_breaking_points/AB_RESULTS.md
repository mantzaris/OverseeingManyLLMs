# A/B results and limits

These are **new controlled simulations**, not new HVAC/retail observations and
not replacement results for the historical manuscripts. Historical GPU outputs
anchor a separately reported empirical-quality analysis. The loss here is weighted
terminal error; duration/cutoffs and authority remain constructed assumptions.

## Record and replication

The exploratory pilot used 48 independent seeds. It selected **greedy** from
FCFS/EDF/uncertainty/greedy by mean loss on the five A(c=.7,h=.1) pressure cells:
5.375, compared with EDF 5.758 and FCFS/uncertainty 5.763. Confirmation was frozen
with UTC time, source/test SHA256 hashes, seeds, conditions, metrics and contrasts
before execution. Main confirmation has **176 parameterizations × 384 paired
scenario seeds**, yielding **630,912 policy rows**. The same 384 independent random
scenario seeds are reused across cells as well as policies; these are not 67,584
globally independent experimental scenarios. Every reported main contrast has
n=384. Raw per-condition gzip CSVs, manifests and intervals are in
`artifacts/review_breaking_points/ab/`.

All raw manifest hashes and frozen source hashes verify. A declared first/middle/
last-scenario sample recomputes **4,929 policy rows**, exactly matching saved
metrics; the audit does not claim all 630,912 rows were recomputed. Twelve focused
unit tests cover public/hidden separation, future arrivals, deadline equality,
late service, harm, authority, signed admission, independent brute-force exact
references, malformed numeric inputs and deterministic replay.

## A: a scheduling benefit concentrated away from the capacity extremes

For p=.4,c=.7,h=.1, signed admission and one reviewer, search minus the
**development-selected greedy** loss is:

| Deadline multiplier | Paired loss difference | Pointwise 95% scenario bootstrap interval |
|---|---:|---:|
| 0.75 | 0.000 | [0.000, 0.000] |
| 1.5 | -0.055 | [-0.190, 0.076] |
| 3 | -0.242 | [-0.479, -0.018] |
| 6 | -0.607 | [-0.815, -0.404] |
| 18 | -0.039 | [-0.063, -0.018] |

Negative means lower search loss. The largest observed benefit is at intermediate
pressure (multiplier6), consistent with the declared hypothesis on this workload.
It is **not a theorem or a universal peak**. Multiplier18 is near-abundant, not a
guarantee that every order fits: its smallest cutoff is9 and maximum total service
is12. Smaller remaining effects there are retained.

A separately declared secondary **guaranteed-abundance control** uses multiplier24
(minimum cutoff12, total service at most12), 384 fresh seeds and otherwise the same
reviewer. Every review policy completes all six jobs and matches loss/corrections/
harm exactly. Search minus no review is -5.451 [-6.071,-4.844]. Thus review helps
while sophistication in ordering adds nothing, as predicted mathematically.

The full c×h×pressure map includes harmful, beneficial and no-completion regimes.
For full authority, homogeneous p=.4 gives the analytic boundary .4c-.6h=0.
Signed admission declines all nonpositive-gain jobs. The separate risk-only
ablation deliberately ignores harm; its unfavorable losses are evidence about
admission misspecification, not evidence of a scheduling algorithm's advantage.
Other p/capacity/burst-spacing/partial-authority checks are secondary. Corrective
authority scales recoverable error consequence; harmful-review consequence is
unchanged. This is not the retail block-only service objective.

## B: estimates can make intervention worse than no review

The main reversal axis changes estimated p while keeping true p,c,h, weights,
durations, arrivals and each latent outcome fixed. At lambda0 search minus no
review is -2.966 [-3.419,-2.510]. At lambda.625 it is -0.216 [-0.781,0.352], an
uncertain transition. At lambda.75 it is **+0.635 [0.125,1.148]**, and at lambda1
**+1.036 [0.544,1.524]**. These grid results bracket a deterioration into a regime
where no review is preferable; they do not locate a precise continuous threshold.

Search minus greedy starts at -0.318 [-0.458,-0.188] with correct information, but
**a robust search-worse-than-greedy crossover is not established** by this curve.
Most misestimated intervals span zero. Constructed examples prove such reversals
are possible; they do not make them representative of this generator.

The interpolation p_hat=(1-lambda)p+lambda(1-p) changes calibration magnitude,
keeps rank perfect below.5, ties all risk estimates at.5, and reverses rank above
.5. It should not be described as progressively noisy ranking. A **separately
frozen secondary** permutes subsets of the risk estimates while preserving their
exact multiset, on 384 fresh seeds. Mean Kendall tau is 1,.748,.310,-.009,-1 for
accurate/shuffle2/shuffle4/shuffle6/reversed. Under effectively uninformative full
shuffle, search still improves on no review by -1.062 [-1.516,-.609], but loses
1.977 [1.528,2.430] relative to the true-benefit reference. Under reversal, search
minus no review is +1.518 [1.112,1.922]. Search-versus-greedy intervals again span
zero; preserve that null rather than declaring a simpler scheduler superior.

Other separately controlled main axes perturb estimated initial risk, correction,
harm and mean duration. Their complete results remain in the aggregate and raw
files, without selecting only favorable effects.

## Service uncertainty and reference definitions

Main `duration_safety` is a **bounded two-point rare-slow mixture** (.5×mean with
probability.9;5.5×mean with probability.1), not a mathematical heavy-tailed law.
A frozen source docstring informally says “heavy-tail”; this report corrects that
terminology without silently changing the frozen execution source. At the exact
mean estimate, search misses 0.203 reviews per scenario despite a correct mean.
Conservative multipliers reduce misses by rejecting opportunities and need not
reduce total loss; at5.5 no review is feasible on this generator.

The secondary Pareto experiment uses alpha1.5 and scale=mean/3, giving the same
finite mean but infinite variance. Its independent pilot has64 seeds and selects
multiplier1 from {1,1.5,2,3}; **no conservative inflation is selected**. Its fresh
384-scenario confirmation at multiplier1 yields search minus greedy +0.164
[-0.023,0.362], unfavorable but uncertain, and search minus no review -2.596
[-3.065,-2.130]. The selected conservative-alternative contrast is therefore a
mechanical zero. Do not retrospectively select1.5 because its evaluation mean is
lower. More aggressive multipliers can avoid misses by forgoing useful service.

Main `true_search` knows true p,c,h and true **mean** durations. It never knows
correctness labels, future arrivals or future realized service times. It is exact
for a deterministic current-queue objective, not stochastic or full-horizon
optimal control. For p/c/h/rank perturbations it shares the ordinary feasibility
set. For duration perturbations its mean-duration belief changes that set. A
separately declared matched-feasibility sidecar therefore retains each ordinary
estimated duration and replaces only p,c,h with truth. Its 4,608 rows match ordinary
search exactly, as expected: duration-only axes already have accurate p,c,h.
This isolates a feasibility-model failure from a benefit-estimation failure.

`true_expected_gain` and `expected_loss` are conditional-mean outcome accounting
along the realized timely schedule, not a fully integrated stochastic planning
objective. This is justified here because service draws are independent of hidden
correctness and review-quality draws, and policies do not adapt to labels. The
estimated gain is the positive predicted objective accumulated at dispatch,
including a review that subsequently misses its deadline. `expired_opportunities`
is deliberately inclusive: all true positive-gain jobs lacking timely review,
including initially infeasible, skipped and late jobs. It must not be relabeled
as opportunities lost only through waiting. Corrections/harm count transitions;
partial-authority loss additionally scales the consequence removed.

## Minimal examples

`counterexample_search.py` exhausts valid one-job then two-job integer duration/
deadline/weight grids, choosing the first strict expected-value reversal in
lexicographic order. EDF witnesses require different deadlines, avoiding a tie
artifact. Two jobs are minimal for ordering disagreement under common admission;
one job already suffices for harmful mistaken admission versus no review.
The found examples show greedy consumes an expiring slot, EDF ignores consequence,
wrong risk estimates misdirect exact search, and a service distribution crossing a
hard cutoff invalidates planning from its mean. The mean-duration witness has
service .5 or3.5 with equal probability (mean2), deadline2, value2, versus a certain
two-tick review worth1.5: mean planning chooses expected value1 instead of1.5.
All are constructed mathematics/fixtures, not representative empirical cases.

## Reproduction

Saved-data analysis and verification (no GPU and no historical overwrites):

```bash
python3 -m unittest discover -s tests -p test_review_breaking_points.py -v
python3 -m research.review_breaking_points.experiments_ab analyze
python3 -m research.review_breaking_points.duration_tail analyze
python3 -m research.review_breaking_points.verify_ab
python3 -m research.review_breaking_points.counterexample_search
```

Rerun the full experiment sequence in a **new, nonexistent** directory:

```bash
python3 -m research.review_breaking_points.reproduce_ab --out /tmp/review-breaking-points-reproduction
```

This recreates pilot selection, source-hashed freezes, main confirmation and all
three secondary diagnostics. Main confirmation took about four minutes on the
recorded workstation; analyses/secondary runs add time. Gzip archive timestamps
can differ while all numerical scenario outputs remain deterministic. All tests
and raw traces use the existing Python3/numpy environment; version information is
saved in `analysis_environment.json`.

The protocol does not establish a universal scheduling winner, a measured human
service-time model, a robust improvement from conservative admission, independent
empirical replication by resampling one response, or a feedback-dependent LLM
counterfactual. Correlated-error/adaptive-policy extensions were not run; dependence
alone cannot change a fixed additive allocation's expectation with fixed marginals.
