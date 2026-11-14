# Mathematical notes for the breaking-point experiments

These are supporting research notes, not a revised manuscript. Statements below
concern explicitly defined synthetic models. The elementary expectation,
interchange and perturbation arguments are not claimed as new algorithms or new
general scheduling theory. The useful application is to separate failure of
review, failure of estimation, and failure to deliver review before expiry.

## 1. A reviewer can have negative value

Let E indicate an initially incorrect proposal, C a correction when E=1, and H
a harmful change when E=0. A wrong terminal decision incurs w>=0, a correct one
zero. Review replaces the proposal once; there are no other effects, review fees,
downstream changes, or partial losses. Write p=P(E), c=P(C|E), h=P(H|not E).
If review is guaranteed timely and has full corrective authority, its expected
loss reduction is

    B = w [p c - (1-p) h] = w g.

Proof: the final error probability is p(1-c)+(1-p)h. Subtract it from p.
No independence between initial correctness and review correctness is assumed;
c and h are conditional probabilities. For c+h>0, g<=0 exactly when
p<=h/(c+h); equivalently h>=pc/(1-p) for p<1. If c=h=0, review is inert.
At p=1 only correction matters, and at p=0 only harm matters. The relationship
does not require a binary label space, only binary scoring of correctness.

If every available review has nonpositive expected value conditional on all
information used to allocate it, doing nothing weakly minimizes expected additive
loss when capacity has no beneficial side effects. Marginal nonpositive value
alone is insufficient: a public signal could identify a positive-value subgroup.
This qualification prevents an aggregate HVAC estimate from implying that every
individual review must be harmful.

Restricted authority can reduce a corrected error's loss by a fraction alpha in
[0,1], leaving residual loss. With unchanged harm consequences the benefit is
w[alpha p c-(1-p)h]. This is a stylized partial-loss model, not a claim that the
historical retail approve/block mechanism is literally fractional correction.
Retail separates unresolved service from a wrong posting; those two weights
should be retained when mapping back to the application.

## 2. Expiry requires a joint probability

Let T be review completion and d its inclusive deadline. Let late results have
no effect on the posted outcome, and let A={T<=d}. Without independence assumptions,

    B = w {alpha P(E,C,A) - P(not E,H,A)}.

Equivalently, integrate the signed conditional correction/harm probabilities
against the completion-time distribution. Multiplication by P(A) is justified
only if A is independent of the signed correction/harm outcome (sufficiently,
independent of the joint tuple (E,C,H)). A weaker, different formula uses
P(A|E,C) and P(A|not E,H) separately. Identical marginal mean duration does not
identify these probabilities.

Constructed example: p=1/2, c=h=1, half the reviews finish before d. If only
corrections are timely, B=w/2; if only harmful changes are timely, B=-w/2.
Both examples have the same p,c,h and marginal timely fraction. Multiplying
P(A) by the marginal g=0 incorrectly returns zero in both. This is an algebraic
counterexample, not an empirical observation.

When a simulator draws each job's duration independently of that job's quality
and other jobs' outcomes, scheduling on public records and past durations makes
that job's dispatch/completion independent of its own latent correction/harm
variables conditional on the public records. Then weighting its true net benefit
by its realized timely indicator is a valid conditional-mean loss calculation.
It still is not the fully integrated expected value over all duration paths.
With feedback or shared latent quality, this justification must be re-established.

## 3. When EDF leaves no additive gain for search

Consider a single idle reviewer at time t, a finite set of already released jobs,
deterministic strictly positive service times s_i, deadlines d_i, and
time-independent nonnegative benefits b_i whenever timely (zero otherwise).
There are no future arrivals, setup times, release constraints inside this queue,
planning delays, or side effects. Order jobs by nondecreasing deadline. If

    t + sum_{j<=r} s_(j) <= d_(r)   for every prefix r,

EDF completes them all and obtains sum_i b_i. No feasible schedule can exceed
that upper bound, so current-queue search cannot improve its objective.

Moreover, if any single-reviewer order completes all these jobs, EDF does too.
Proof: exchange adjacent deadline inversions i,j with d_i>d_j. If i,j were both
timely, j after moving first finishes no later than before, and i finishes at
the previous completion of j, which is <=d_j<d_i. Other completions are unchanged.
Repeated exchanges produce EDF. This is the classical interchange argument,
included to expose the assumptions, not a novelty claim.

The historical ideal-HVAC equality is particularly transparent: three jobs with
deadlines 2,4,6 and common duration 2, all released at zero. EDF attains the upper
bound. This is a property of the constructed oversight dynamics. The theorem
does not assert EDF optimality for weighted selection when some jobs must be
omitted, multiple reviewers with arbitrary durations, or future arrivals.

## 4. A conditional estimation-regret bound

Let F be the same finite feasible set for both comparisons, including the empty
plan. Each plan contains at most k interventions. Let v_i(pi) include that
intervention's value at its completion time in plan pi, and suppose uniformly
over all feasible plans and their interventions that

    |v_i(pi) - vhat_i(pi)| <= epsilon.

Write V(pi)=sum_i v_i(pi). Let pi* maximize V and pihat maximize Vhat over F.
Then

    0 <= V(pi*) - V(pihat) <= 2 k epsilon.

Proof: |V(pi)-Vhat(pi)|<=k epsilon for each plan. Insert Vhat(pi*) and
Vhat(pihat) between the two true objectives. The middle difference is <=0 by
estimated optimality; each remaining term is <=k epsilon. For an approximate
planner with a certified estimated-objective gap delta, add delta to the bound.
Without a certified gap, a beam incumbent alone does not supply this guarantee.

Completion-time dependence is allowed only because the uniform bound is on
plan-specific values. An error bound on instantaneous benefit at time zero is
insufficient. Under constant terminal values and the same deterministic service
times, uniform per-job benefit error does imply the plan-specific condition.
With weights, epsilon must be in loss units, not an unweighted probability error.
For full authority, a useful sufficient error bound is

    |g-ghat| <= 2|p-phat| + |c-chat| + |h-hhat|,

obtained by changing p first (derivative c+h<=2), then c and h. Multiplication
by the job's loss weight converts this to benefit units. The bound is loose.

Estimated admission can remove jobs from F. To apply the proof to the unrestricted
physical set, optimize the estimated signed objective over that set, allowing
the empty plan; in this monotone terminal setting nonpositive jobs can be omitted
without reducing value. The reference must not silently inherit an admission
filter that excludes truly beneficial jobs and then be described as optimal over
all physically feasible choices. Always state the reference's feasible set.

Duration errors can change feasibility discontinuously. One job with true value
w, true duration 1, deadline 1 and estimated duration 1+eta is rejected for any
eta>0, even with exactly known pre-expiry value. The regret is w and need not
vanish with eta. An assumption that only benefits, and not the feasible set or
completion-time value, are perturbed is therefore material.

These are standard finite-objective stability arguments, consistent with the
predict-then-optimize literature. They are deterministic statements; they do not
guarantee low realized regret on every random outcome or multiply across adaptive
dispatches to give a full-horizon result without further assumptions.

## 5. Planning latency can erase an opportunity

Suppose dispatch is blocked for planning latency L seconds and one simulation
tick represents tau>0 seconds. Planning delay is ell=L/tau ticks. At a free
reviewer, an otherwise immediately timely job becomes untimely exactly when

    t+s <= d < t+ell+s.

Proof: compare the two completion times; equality remains timely. If every
beneficial job has slack d-t-s<ell, planning before dispatch destroys every
currently feasible benefit. The effect is not captured by comparing objective
values computed at time t. A dispatch-time feasibility recheck avoids launching
expired work but cannot recover the opportunity. Planning overhead must be
charged once, and the workload must specify whether other reviewers continue.

For example, take a unit-duration job with positive benefit and deadline 1 at
t=0. A fast rule starting immediately gains its benefit. A mathematically exact
planner that blocks dispatch for any positive delay loses it. This is a hard
boundary consequence, not evidence of a hardware-independent compute crossover.

## 6. Correlation and the congestion hypothesis

For a fixed nonadaptive allocation, unchanged marginal outcomes imply unchanged
expected summed loss by linearity of expectation, regardless of dependence.
Correlation changes variance through covariance terms and can alter tail risk:
two unreviewed unit-loss errors with p=1/2 have expected total loss 1 both when
independent and when perfectly shared, but P(total loss=2) is 1/4 versus 1/2.
An adaptive allocator could also benefit from a signal about a shared state.
We make no experimental claim about that untested adaptive mechanism.

The idea that sophisticated scheduling helps most at intermediate congestion is
a workload-dependent hypothesis. Abundant capacity may satisfy the EDF prefix
condition. Severe congestion may leave no timely review. Neither implies a
unimodal curve between the extremes: discrete deadlines, heterogeneous weights,
admission changes, and future arrivals can create multiple peaks or no peak.
The A/B grid tests one declared generator, not a universal theorem.

## Primary-source positioning (checked 2026-11-14)

* [One Human, N Agents, arXiv:2607.28317](https://arxiv.org/abs/2607.28317)
  already studies shared audit allocation under miscalibration and correlated
  confidence. We must not claim that topic or phase diagrams as new. Our focus
  is timely, potentially harmful intervention and measured planning delay.
* [DeCCaF, arXiv:2403.06906v3](https://arxiv.org/html/2403.06906v3)
  models expert error and optimizes cost under workload constraints. Fallible
  expertise and cost-sensitive allocation are prior art, not our invention.
* [Smart Predict, then Optimize, arXiv:1710.08005](https://arxiv.org/abs/1710.08005)
  distinguishes prediction error from downstream decision loss. The estimation
  experiments follow this established distinction; we do not reproduce its
  training method or claim a new regret framework.

The reviewed sources motivate a careful empirical contribution rather than a
priority claim. A final manuscript will still require a targeted literature
review of stochastic deadline scheduling and anytime dispatch methods.
