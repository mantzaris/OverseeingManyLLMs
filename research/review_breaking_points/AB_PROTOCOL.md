# A/B protocol (new study; historical manuscript and evidence preserved)

The manuscript identified by title is `paper/main.tex`, *Planning Shared Review
for Language Model Workflows with Expiring Intervention Opportunities*. This
extension is independent of the repository's separate oversight-workflow study.
The source paper, Stage 7 report/declaration, HVAC signed-gain implementation,
retail scheduler/configuration and existing deadline/harm tests were inspected
before this code was written. Existing results are not replaced or reinterpreted
as new empirical observations.

## Model and assumptions

Each independent scenario contains six jobs. Hidden error, potential correction,
potential harm and realized duration are sampled once per job, then reused across
policies. Public requests contain arrival, deadline, *estimated* duration, p,c,h,
consequence weight and authority only. Labels/outcomes are never scheduler inputs.
Review is nonpreemptive. Finish at deadline is timely. Late review cannot affect
terminal loss and still consumes service until completion. An unstarted job may
be skipped. Policies replan only the released queue after an arrival/completion.
They have no future-arrival information. This is fixed-preparation replay, with
no claim about counterfactual feedback-dependent LLM trajectories.

Initial terminal loss is weight times initial error. A timely correction removes
weight*authority; a timely harmful change adds the full weight. The authority
parameter is the recoverable fraction of erroneous terminal consequence, in [0,1];
it is **not** a reproduction of retail block-only service-loss semantics. Full
authority matches HVAC weighted correctness loss. For each job, the signed
expected gain is weight*[authority*p*c-(1-p)*h]. Correctness, review quality and
service duration are independent conditional on public job parameters in this
study. Under quality/time dependence this factorization must be replaced by the
joint expectation of timely corrected loss minus timely introduced loss.

A/B uses zero operational planning delay; runtime effects belong to C. Reviewer
capacity is explicit. Ongoing reviews continue. For parallel-server sensitivity,
search assigns subsequent requests to the earliest estimated free server. Hidden
realized finish times are never sent to the planner. Main comparisons use one
reviewer, avoiding multi-server stochastic state ambiguity.

## A: reviewer-quality and congestion boundary

A crosses c={0,.15,.4,.7,1}, h={0,.1,.25,.4,.6}, and slack={.75,1.5,3,6,18},
with p=.4. Duration is independently 1 or 2 ticks; deadline is slack times an
independent factor {.5,1,1.5}. Weights are independently {1,2,4,8}. Thus the grid
includes harmful review, impossible completion, contested queues and abundant
capacity. Sensitivities vary p, capacity, arrival spacing and authority in a
small declared set. No fitted empirical parameter is treated as precisely known.

Compare no review, FCFS, EDF, uncertainty, delay-aware greedy, random feasible
selection and exact current-queue optimization. Signed positive-gain admission
is identical across these policies. Separate risk-only ablation ignores h in both
admission and objective, and compares no review, greedy and search. That ablation
is intentionally misspecified, not an advantage of one scheduling policy.

## B: fixed truth, perturbed information

Each queue has shuffled true risks {.05,.1,.2,.4,.65,.9}, c=.7,h=.3, and the same
public weight/duration/deadline generator. For each perturbation axis, the true
queue, latent outcomes and random policy draws are invariant across its levels.
Axes change estimated p, c, h, risk ranking, or mean duration separately.
Risk reversal interpolates p_hat=(1-lambda)*p+lambda*(1-p); lambda=.5 is exactly
uninformative and lambda=1 reverses ranks. Duration-safety comparisons hold a
fixed two-point service distribution: duration equals .5*mean with probability
.9 and 5.5*mean with probability .1. It has accurate public mean but a long upper
tail. A multiplier of one therefore tests mean-duration planning near cutoffs;
larger/smaller estimates change beliefs, not the realized duration process.

The `true_search` synthetic reference receives true expected p,c,h and true mean
durations, with identical releases/cutoffs/capacity. It receives no hidden outcomes
or realized future service durations. It is exact for its deterministic current
queue objective, not globally optimal over future arrivals or a stochastic
scheduling oracle. Ordinary policies share the same perturbed information.
Recorded metrics separate estimated gain at dispatch, conditional true expected
gain along the realized timely schedule, realized loss, harm, correction, misses,
expired positive-value opportunities, utilization and completed review count.
The conditional expectation is valid here because service draws are independent
of correctness/reviewer draws; it is not claimed under arbitrary dependence.

## Exploration, freeze and confirmation

Pilot seeds 14000:14048 cover A(c=.7,h=.1) at all five slacks plus B risk reversal
and duration safety. Pick exactly one simple comparator from FCFS/EDF/uncertainty/
greedy by minimum mean realized loss across the five A pilot cells; declared
list order breaks ties. Pilot results can assess compute feasibility, but are
never pooled into confirmation. No crossover-dependent sample-size stopping.

Before confirmation, `freeze` writes UTC time, current Git revision, full source
SHA256 hashes, every condition, seeds 28000:28384, metrics, contrasts and bootstrap
settings. Confirmation verifies frozen hashes and resumes completed condition
files without replacing them. Each policy row is one replay; the 384 independent
scenario seeds are the replication unit. Resample scenario paired differences
2,000 times for pointwise 95% percentile intervals. Across-grid comparisons are
secondary unless specified below. No familywise significance claim is made.

Primary contrasts: A signed search minus the development-selected simple policy
across slack at c=.7,h=.1; A risk-only search minus no review across quality/slack;
B signed search minus selected simple and no review across risk reversal.
All other cells/axes are secondary descriptive mechanism checks. The hypothesis
that ordering value peaks at intermediate congestion may fail. Near-zero or
crossing intervals remain uncertain; absolute loss differences are used.

Save per-condition compressed raw CSV, complete config and manifest, summary
CSV and paired-effect CSV. Root-level plotting consumes these saved files only.
No additional reviewer inference is part of A/B; its separate empirical analysis
must preserve day/account grouping and label retrospective case reuse.

The pilot used the same mechanics at full authority. Before freezing, numeric
input validation and the non-primary partial-authority semantics were tightened:
authority scales correction only, preserving harmful consequence. Since every
pilot condition has authority=1, neither change alters pilot outcomes.
