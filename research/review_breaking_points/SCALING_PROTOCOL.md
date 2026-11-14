# Experiment C: computational and operational breaking points

This is a new CPU simulation, separate from the preserved ICAART experiments.
Read before implementation: `paper/main.tex` (identified by “Planning Shared
Review for Language Model Workflows with Expiring Intervention Opportunities”),
`overseeing/research_scheduler.py`, `reports/STAGE4_RESEARCH.md`, and
`reports/STAGE7_EMPIRICAL.md`. The historical six-request guard remains intact.
This experiment makes no new application-time or human-performance measurement.

## Mechanism and scope

Every queue is released at time zero, with one nonpreemptive reviewer. Positive
terminal expected benefit is `weight * (p*c - (1-p)*h)`, and completion at deadline
equality is timely. Public durations are deterministic and correct in C; A/B
separately tests inaccurate duration assumptions. Jobs have heterogeneous risk,
consequence weights, service durations, and deadlines. All generated benefits are
positive. Hidden initial errors and correction/harm potential outcomes are drawn
once per independent queue and reused by all planners. The planner's `Job` type
contains probabilities and public consequences, never realized correctness.

C isolates a **one-shot static current-queue plan**, rather than repeatedly
measuring the same queue or claiming an optimum over future arrivals. Search
examines every feasible positive-benefit ordered prefix until completion or the
wall-clock budget. Pruning infeasible prefixes is exact for this deterministic,
nonincreasing terminal-value setting. Exhausting the tree certifies optimum;
timeout returns the better of the best prefix and EDF/greedy initial incumbents.
Timeout rows never count as exact references. `examined` counts feasible prefix
nodes including the empty plan, not all infeasible permutations.

The scalable comparison retains width 16 prefixes by accumulated expected
benefit, then shorter elapsed time. It also starts with the better EDF/greedy
incumbent. This is heuristic beam search, with no optimality guarantee even if
its beam finishes. A budget is checked inside expansion, after building a valid
incumbent. Setup, incumbent construction, a final sort, and return can cause
small budget overshoot; actual elapsed time, not requested budget, drives the
operational calculation. This is a cooperative runtime limit, not preemptive OS
termination. No unbounded factorial launch is allowed.

## Planning overhead

The reviewer is initially idle. Planning blocks first dispatch. The measured
wall latency is charged **once**, as `latency_seconds / seconds_per_tick`; no
ongoing review exists in this static experiment. The same computed plan is
executed both with zero overhead and with the charged delay. Jobs made infeasible
by the delay are skipped without consuming service time; later planned jobs can
still execute. No reoptimization is performed after charging delay. This isolates
loss due to dispatch latency for a fixed plan. It is not an online workflow or a
model of parallel planning while a prior review proceeds.

Declared mappings are 0.001, 0.01, 0.1, 1 and 10 physical seconds per abstract tick.
They are **assumption sensitivity analyses**, not measured reviewer times. The
0.01 second mapping is the primary contrast; other mappings show dependence on
an application's physical slack. Zero in CSV means overhead suppressed, not an
actual zero-second tick. Expired counts include every unreviewed queued job and
are potential opportunities, not necessarily erroneous proposals. Utilization
is service ticks divided by the largest deadline. Planning delay is reported
separately and is not counted as review utilization.

## Pilot, freeze, and confirmation

The exploratory pilot (`pilot.json`) used four independent seeds at queue sizes
4, 6, 8, 10, 12 and a 0.15-second exact limit. It found all four exact runs finished
through size 10; three of four size-12 runs timed out. Thus exact confirmation
stops at 12. The bounded beam pilot at sizes 12/24/48/96 found the 96-job run reached
its 0.05-second cap. All four larger sizes are feasible for bounded confirmation.
No pilot outcome is counted as confirmation.

After this pilot, `freeze` writes `configs_scaling.json` and an identical artifact
copy, with UTC timestamp, source SHA-256, and pilot SHA-256. Confirmation refuses
a changed source hash. Confirmation uses 32 new independent queues at each
size: 4/6/8/10/12/24/48/96. Seeds are `920000 + 1000*n + replicate` and do not
intersect pilot seeds. Exact is evaluated only through size 12 at 0.15 seconds.
Beam width is 16 with budgets 0.001/0.01/0.05 seconds; EDF and greedy are included
at every size. Planner order rotates by scenario to reduce systematic order
bias. Raw scenario files are written atomically and resumed without rerunning
completed timings. The run-start record precedes all confirmation outputs.

Primary: scenario-paired expected operational loss difference, exact or its
reported timeout incumbent minus greedy, at 0.01 second/tick, separately for
each exact-tested size. Each interval is a pointwise 95% percentile bootstrap
using 2,000 whole-scenario resamples, seed 112233. There is no simultaneous-grid
inference. Realized loss, other mappings, beam comparisons, and larger queues are
secondary. Report both a crossover and its scope if one occurs; preserve nulls.

Timing summaries report median/p90/p95, timeout counts, plans examined, and beam
frontier size. The process is bound to one available CPU, serially timed, with
platform, CPU, Python, NumPy and git revision recorded. Other system activity is
uncontrolled. `ru_maxrss` is cumulative process high-water RSS, not a per-planner
memory estimate. Quality gaps use only scenarios with completed exact references;
subset counts are explicit and must not be generalized to the timeout subset.
The wall-clock-based beam/timeout incumbents need not replay bit-for-bit on a
different machine. Saved orders and simulated outcomes do replay exactly.

## Commands

From repository root, in a fresh artifact destination for a new measurement:

```bash
python3 -m unittest research.review_breaking_points.test_scaling -v
python3 research/review_breaking_points/scaling.py pilot
python3 research/review_breaking_points/scaling.py freeze
python3 research/review_breaking_points/scaling.py run
python3 research/review_breaking_points/scaling.py summarize
```

The frozen checked-in configuration and raw timings are historical measurements.
For replay use `summarize`, which never measures new latency or changes raw data.
A genuinely new pilot/freeze requires separately named paths and configuration;
never delete the checked-in freeze to overwrite evidence. `run --out NEW_PATH`
can rerun the frozen confirmation if the frozen configuration is copied there,
but hardware timing changes are expected and must be reported separately.
