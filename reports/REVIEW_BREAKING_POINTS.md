# Review breaking points: completed research pass for ICBDAIA 2027

This pass strengthens the study behind **Planning Shared Review for Language
Model Workflows with Expiring Intervention Opportunities** (`paper/main.tex`).
Following the user's immediate instruction, neither that paper nor the separate
oversight-workflow manuscript was edited or compiled. All historical experiment
code, declarations and results remain unchanged. New code is in
`research/review_breaking_points/`; evidence is in `artifacts/review_breaking_points/`.
The starting repository revision was `70899b8de473778b7563fcfc327ec009e7ae078c`.

The strongest supported direction is a study of **three distinct failure
boundaries**: review can itself cause harm; optimization can act on wrong beliefs;
and computation can consume the remaining intervention window. The results do
not establish a universal advantage for search or a new scheduling algorithm.

## What was conducted

- A/B: 176 declared conditions, 384 paired independent scenario seeds, and 630,912
  policy replay rows. These are **384 independent seeds reused across conditions**,
  not 630,912 independent observations. The pilot selected greedy as the simple
  comparator; it was frozen before confirmation.
- C: 256 independent synthetic queues, 32 each at sizes 4, 6, 8, 10, 12, 24, 48
  and 96; 1,440 planner calls and 8,640 operational replays across time mappings.
- Historical audit: every one of the 3,888 saved HVAC traces replayed; original
  positive, null and unfavorable results preserved, with grouped reviewer-quality
  uncertainty. Retail comparisons retain their original account-bundle grouping.
- Additional reviewer: 78 actual Phi-3.5-mini-instruct GPU calls, with the saved
  Qwen proposer fixed; 24 development and 54 explicitly **retrospective** evaluation
  cases. No new source days are claimed. There is no remaining GPU experiment
  from this bounded pass.
- Separately declared secondary controls: true Pareto service tails, matched
  feasibility references, guaranteed abundant capacity, risk permutation, and
  small-instance constructed counterexamples. Their declarations follow the main
  freeze and precede their own runs; they are not relabeled as original primary
  contrasts.

Local timestamped freezes record source hashes, seeds, sample sizes and contrasts.
They are auditable local declarations, not external preregistrations. Bootstrap
intervals are pointwise paired summaries, without a simultaneous grid-wide claim.
See [A/B protocol](../research/review_breaking_points/AB_PROTOCOL.md),
[scaling protocol](../research/review_breaking_points/SCALING_PROTOCOL.md), and
[reviewer protocol](../research/review_breaking_points/REVIEWER_PROTOCOL.md).

## A. Review quality first; scheduling value is conditional on contention

For full-authority timely terminal review, the expected gain per unit consequence
is `g = p*c - (1-p)*h`. This is an identity under the explicitly stated scoring
model, not a fitted law. The new [proof notes](../research/review_breaking_points/THEORY.md)
show the conditional assumptions and replace marginal multiplication with joint
probabilities when duration and quality depend on one another.

At p=0.4, c=0.15 and h=0.25, g=-0.09. In the declared slack-6 cell, ignoring
harm in admission/objective increases search's realized loss over no review by
**2.023 [1.505, 2.505]** points. Correct signed admission declines those reviews.
This is a failure of review/admission, not evidence that a different ordering
would repair a reviewer with uniformly negative value.

For useful review, the primary c=0.7,h=0.1 condition supports the intermediate
congestion hypothesis within this generator:

| Slack multiplier | Search minus development-selected greedy loss, 95% paired interval |
|---:|---:|
| 0.75 | 0.000 [0.000, 0.000] |
| 1.5 | -0.055 [-0.190, 0.076] |
| 3 | -0.242 [-0.479, -0.018] |
| 6 | -0.607 [-0.815, -0.404] |
| 18 | -0.039 [-0.063, -0.018] |

Slack 18 is near-abundant, not guaranteed to complete every ordering. A secondary
slack-24 control guarantees that every deadline is at least the maximum total
service. All six review policies then tie on every one of 384 scenarios, while
search improves on no review by **5.451 [4.844, 6.071]**. This separates the value
of review from the value of choosing its order. The EDF prefix proposition gives
the corresponding deterministic sufficient condition; neither the experiment
nor the proposition proves a universal unimodal congestion curve.

The [regime figure](../artifacts/review_breaking_points/figures/regime_map.pdf)
shows gain, signed scheduling differences, timely completion and harmful-change
rates. Crosses preserve uncertain cells and mechanical ties. The plotted
h=0.25 slice is secondary; all grid results remain in the tables.

## B. Wrong beliefs can erase gains; several anticipated effects remain uncertain

Truth and per-job potential outcomes remain fixed while the scheduler's estimates
change. Ordinary policies never receive hidden correctness or future arrivals.
The frozen reversal interpolation changes both calibration and risk ordering;
it is exactly uninformative at 0.5 and fully reverses ranks above 0.5. A secondary
permutation diagnostic holds the risk multiset fixed to isolate ranking loss.

In the primary reversal contrast, search minus no-review loss changes from
**-2.966 [-3.419, -2.510]** at accurate estimates to **+0.635 [0.125, 1.148]**
at reversal 0.75 and **+1.036 [0.544, 1.524]** at full reversal. The intermediate
0.625 cell is uncertain. This confirms a harmful-allocation regime for the
chosen generator, not a universally located threshold. The same reversal
experiment does **not** establish that search systematically loses to greedy;
that unfavorable comparison remains uncertain or tied.

A secondary duration-estimation contrast does establish an optimization failure
relative to the same-information simple policy:

| Duration estimate relative to truth | Search minus greedy loss, 95% interval |
|---:|---:|
| 1.00 | -0.318 [-0.458, -0.188] |
| 0.75 | +0.404 [0.167, 0.635] |
| 0.50 | +0.523 [0.211, 0.836] |

The paired crossing brackets a failure between correct and 25% underestimated
service time in this discrete workload. It is a prespecified secondary axis,
not a primary multiplicity-adjusted finding. A saved two-job construction also
proves that planning at exactly correct mean duration can choose the lower true
expected-value order near a cutoff.

The stochastic controls are less decisive: with correct mean duration, the
bounded rare-slow mixture gives search-minus-greedy **+0.044 [-0.104, 0.203]**;
the separately declared Pareto(alpha=1.5) diagnostic gives approximately
**+0.164 [-0.023, 0.362]**. These are unfavorable point estimates with intervals
crossing zero. The conservative duration multiplier selected on development is
1, so it supplies no demonstrated improvement. No successful uncertainty-aware
method or lower-confidence-bound guarantee is invented from these null results.

Three comparisons are kept distinct. Search optimizes its estimated current
queue objective; ordinary baselines share that information; synthetic references
receive true expected benefits. The original `true_search` additionally receives
true means, so duration perturbations change its assumed feasible set. The
separate matched-feasibility reference retains public durations. Its 4,608
replays exactly tie ordinary search on those axes because p,c,h were already
correct. This exposes duration modeling, not benefit estimation, as the changed
mechanism. Neither reference knows realized future durations or globally
optimizes future arrivals.

[Paired-effect figure](../artifacts/review_breaking_points/figures/estimation_boundaries.pdf);
[full A/B results and secondary diagnostics](../research/review_breaking_points/AB_RESULTS.md).

## C. Planning delay reverses the computed advantage

The new exact implementation has a 150 ms wall limit and a valid EDF/greedy
incumbent. Beam search has width 16 and bounded budgets. Exact references are used
only when enumeration actually finishes; a timed-out incumbent is never labeled
an optimal solution. Historical three/six-job guards remain unchanged.

On the recorded Intel Core i5-10400 CPU, exact median latency grows from 0.121 ms
at four jobs to 23.867 ms at ten and 150.006 ms at twelve. It times out on 1/32
ten-job and 24/32 twelve-job queues. At the declared primary conversion of
**0.01 seconds per abstract tick**, search-minus-greedy expected operational loss
is -0.450 [-0.863, -0.065] at six jobs, uncertain at eight, and
**+5.350 [3.866, 7.038]** at ten. The same ten-job schedules improve the computed
objective by 1.336 points when overhead is omitted.

This is a conditional compute failure. At one second per tick, expected advantages
remain negative at ten and twelve jobs. No millisecond-to-tick conversion is
presented as measured human service time. Planning occurs once before dispatch,
there is no ongoing review, overhead is charged once, and newly infeasible jobs
are skipped. The setting is static, not background replanning in an evolving queue.

Beam scales to 96 jobs but also has limits. At 96 it finds no improvement over
its greedy incumbent within 50 ms and incurs additional operational loss when
that latency is charged. All negative and null results remain saved. This is an
implementation/workload/hardware result, not a universal queue-size limit.

[Scaling figure](../artifacts/review_breaking_points/figures/scaling.pdf) and
[detailed results](../research/review_breaking_points/SCALING_RESULTS.md) report
quantiles, timeouts, memory, objective gaps, actual loss and time-mapping sensitivity.

## Application evidence remains the limiting empirical claim

The original Qwen reviews correct **1/35** wrong HVAC proposals and harm **6/19**
correct ones. Their unweighted signed gain is -5/54, with a grouped interval
[-0.204, 0]. The development signed estimator declines everything. Under ideal
review, EDF completes the simple 2/4/6 deadline pattern and matches search exactly.
Retail's original search-minus-greedy results remain **+0.250 [-0.333, 1.000]**
and **+1.667 [0.000, 4.667]** under different intervention authorities.

The new BF16 Phi-3.5-mini reviewer gives **0/35 corrections, 1/19 harms** and
18/54 final correct outcomes versus Qwen review's 14/54. The paired accuracy
change is **+0.074 [-0.019, 0.185]**, so an improvement is not established.
Both remain below the fixed proposer's 19/54 correct outcomes. Phi's development
signed estimator again declines all reviews. Zero corrections produce a
degenerate empirical bootstrap; the notes explicitly warn that this is not a
precise zero population correction probability.

The reviewer comparison used a pinned new model family, exact saved proposer
outputs, matched substantive instructions and sampling parameters, and a new
Transformers runtime with native chat serialization. Development selected a
leading-JSON parser because Phi often appended prose. Strict-parser sensitivity
has the same correction, harm and final accuracy counts. This is a documented
reviewer/format/runtime intervention, not an isolated causal estimate of model
family. Invalid responses preserve the proposal. A bug in fitting that failure
case was fixed only for the new estimator and logged; historical Qwen artifacts
had no invalid responses and were unaffected.

All 26 original HVAC source days had already been used. The new evaluation is
retrospective, with one apparatus, assumed operational deadlines and costs, and
no human-review outcomes. Saved HVAC/retail preparation replay cannot establish
counterfactual feedback-dependent maintenance rollouts. The
[empirical/constructed figure](../artifacts/review_breaking_points/figures/empirical_region.pdf)
shows day-grouped uncertainty and two explicitly constructed timelines.

## Scientific improvement, limits, and next manuscript pass

The package now connects precise, assumption-limited propositions to empirical
and synthetic breaking points: nonpositive signed gain, all-beneficial EDF
completion, the standard `2*k*epsilon` shared-feasible-set regret bound, and
opportunity destruction by planning delay. Exhaustive small examples and tests
support implementation; proofs, not simulations, establish the propositions.
The joint timing/quality counterexample and fixed-marginal correlation example
prevent misleading marginal-product or expected-loss claims.

Primary literature was checked before framing novelty. Shared audit allocation
under miscalibration/correlation is already studied by
[One Human, N Agents](https://arxiv.org/abs/2607.28317); fallible expert allocation
under cost/workload constraints by
[DeCCaF](https://arxiv.org/abs/2403.06906); and prediction versus downstream
decision error by
[Smart Predict, then Optimize](https://arxiv.org/abs/1710.08005).
The prospective contribution is the integrated study of fallible timed
interventions, explanatory failures and operational compute cost, not those
prior concepts or exact enumeration itself.

Still unsupported are external validity beyond the limited application data,
measured human timing/costs, a universal best scheduler, a hardware-independent
compute crossover, and a reliably useful new HVAC reviewer. The main hypothesis
about intermediate congestion is generator-dependent. The source data may not
excite every labeled fault; one additional model cannot resolve that limitation.

No GPU-dependent work remains for the experiments reported here. The pod was
left idle with existing services intact. Four inspected figures are available as
vector PDF/SVG and 400-dpi PNG, with code reading saved results only. The
[reproduction guide](../research/review_breaking_points/README.md) lists commands;
[package verification](../artifacts/review_breaking_points/verification.json)
records raw accounting, chronology and preservation checks.

Validation completed with **105 passing tests** (84 repository tests and 21
research-package tests), all 3,888 historical HVAC traces replayed, all 8,640 C
operational rows replayed, and 4,929 declared first/middle/last-seed A/B rows
recomputed exactly. Manifest checks cover every main A/B raw file; this is not a
claim that all 630,912 rows were recomputed. All four PDFs were rendered and
visually inspected at a 4.85-inch manuscript width (100-dpi preview), after fixing
long labels. One integration-test assumption about the number of constructed
examples was updated to identify examples by name when the fifth witness was
added; scientific results and frozen experiment sources were unchanged.

The [official ICBDAIA'27 instructions](https://icbdaia.com/) specify 8–10 Springer
pages, with no checked exclusion for references or appendices. A future manuscript
pass should use at most ten total pages, select the strongest three or four
figures, and preserve these unfavorable and uncertain findings. Manuscript
revision and compilation are deliberately deferred in this commit.
