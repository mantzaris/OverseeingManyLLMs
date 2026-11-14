# Experiment C results: a computed advantage can expire before dispatch

The frozen run completed 256 independent queues (32 at each of 4, 6, 8, 10,
12, 24, 48, 96 jobs), 1,440 planner calls and 8,640 paired overhead replays.
The scenarios, hidden potential outcomes, computed schedules, measured latencies,
and losses are saved under `artifacts/review_breaking_points/scaling/`.
Replaying a schedule at six overhead mappings is sensitivity analysis, not six
independent observations. No manuscript or historical experiment was changed.

## Computational boundary

CPU: Intel Core i5-10400 at advertised 2.90 GHz, Linux 5.4.0-216, Python 3.8.10,
NumPy 1.22.1; one CPU affinity (logical CPU 11). Other system load was uncontrolled.
The benchmark extends the historical six-job limit through a separate bounded
implementation, without removing historical checks. Exact feasible-prefix search
has a 150 ms cooperative limit and returns a valid incumbent at timeout.

| Queue size | Exact median / p95 ms | Exact timeouts / 32 | Median feasible prefixes examined | Greedy median ms | Beam 50 ms median ms |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 0.121 / 0.166 | 0 | 15 | 0.034 | 0.149 |
| 6 | 0.364 / 1.082 | 0 | 132 | 0.040 | 0.333 |
| 8 | 1.510 / 6.382 | 0 | 728.5 | 0.047 | 0.521 |
| 10 | 23.867 / 90.107 | 1 | 10,324 | 0.060 | 0.859 |
| 12 | 150.006 / 150.013 | 24 | 61,805 | 0.079 | 1.248 |
| 24 | not attempted | — | — | 0.231 | 6.357 |
| 48 | not attempted | — | — | 0.887 | 31.576 |
| 96 | not attempted | — | — | 3.105 | 50.408 |

Beam has width 16; all 32 runs hit its 50 ms cap at 96 jobs. Its median actual
latency exceeds the nominal cap slightly because checks are cooperative.
At 96 jobs it found no improvement over its greedy incumbent, a preserved null
result. Its maximum candidate frontier was 1,520 states. Process RSS high-water
was 34,556 KiB by the largest queues; this cumulative metric is not attributable
to a particular planner.

Beam improves the expected objective over greedy without latency charges at
sizes through 48, but is not exact. Where all exact references finish, beam's
mean optimality gaps are 0 (4 jobs), 0.018 (6), and 0.203 (8). At 10 jobs the gap
is 0.664 on 31 exact-finished scenarios; at 12 it is 0.540 on only eight. Those
last two gaps concern the completed subset and do not establish quality on the
harder timeout instances. Increasing beam budget from 10 to 50 ms does not help
on those small instances because the fixed-width beam already terminates; more
elapsed computation alone does not guarantee better solutions.

## Operational boundary and its uncertainty

Each schedule is evaluated with zero planning overhead and again after charging
its actual latency once before dispatch. There is no ongoing review. At the
primary **assumed 0.01 physical second per simulation tick**, the paired expected
loss difference (exact or timeout incumbent minus greedy) changes sign between
6 and 10 jobs; the 8-job estimate is uncertain.

| Jobs | Without overhead: expected difference [95% interval] | With overhead: expected difference [95% interval] | With overhead: realized difference [95% interval] |
| ---: | ---: | ---: | ---: |
| 4 | −0.169 [−0.276, −0.077] | −0.169 [−0.276, −0.077] | −0.344 [−0.750, 0.000] |
| 6 | −0.630 [−0.991, −0.357] | −0.450 [−0.863, −0.065] | +0.031 [−0.500, +0.594] |
| 8 | −0.911 [−1.223, −0.606] | +0.213 [−0.240, +0.688] | −0.094 [−1.282, +1.031] |
| 10 | −1.336 [−1.723, −0.987] | +5.350 [+3.866, +7.038] | +4.844 [+2.968, +6.875] |
| 12 | −1.842 [−2.393, −1.346] | +11.630 [+10.028, +13.185] | +11.594 [+8.124, +15.032] |

Intervals resample whole paired scenarios, with 2,000 bootstrap draws and no
multiplicity correction. Positive differences favor greedy. Exact rows at 10
and 12 include explicitly recorded timeouts; they must be called the bounded
exact-search policy, not universally solved exact optima.

The conversion is decisive. At **1 second/tick**, expected differences remain
negative at 10 jobs (−0.799 [−1.273, −0.208]) and 12 jobs
(−0.906 [−1.480, −0.383]); corresponding realized-loss intervals cross zero.
The finding is therefore a conditional latency failure, not evidence that
millisecond planning is harmful for actual human review. No human review service
times or live application deadlines were measured.

The scalable policy has its own boundary. At 24 jobs, beam 50 ms minus greedy
changes from −0.416 [−0.700, −0.170] without overhead to
+0.920 [+0.533, +1.348] at 0.01 second/tick. At 48 the analogous effect changes
from −0.910 [−1.688, −0.291] to +3.799 [+2.616, +4.961]. At 96 its zero-overhead
objective ties greedy, while its added waiting costs +5.880 [+4.915, +6.884].
Under the slower 1 second/tick mapping, beam retains expected benefit through
48 jobs and is approximately tied at 96. Timeout incumbents preserve a computed
solution; they do not preserve its value after dispatch is delayed.

## Scope, provenance, and reproduction

These are new controlled synthetic results with correct expected benefits and
deterministic service, not new HVAC or retail observations. The static all-released
queue intentionally isolates planning computation from future arrivals. It does
not evaluate current-queue replanning on an evolving workflow, background planning,
optimized compiled solvers, multiple hardware families, or queue-size-independent
physical deadlines. Deadline distributions scale with queue size by declaration.
The runtime crossover is implementation-, workload-, and hardware-dependent.

The source hash and git base revision are in `run_started.json`; the exact source
hash is fixed in both configuration copies. Pilot outcomes, UTC freeze, fresh
confirmation seed ranges, and complete settings are recorded separately.
`raw/*.json` preserves scenario inputs and schedules, `raw_metrics.csv` gives all
policy/mapping outcomes, `latency_summary.csv` has timing quantiles,
`paired_effects.csv` has paired uncertainty, and `solution_quality.csv` identifies
its exact-finished reference counts. Eight tests, including replay of all 8,640 stored rows, cover small-instance
optimality, timeout incumbents, deadline equality, harmful admission, and expired
schedule behavior.

```bash
python3 -m unittest research.review_breaking_points.test_scaling -v
python3 research/review_breaking_points/scaling.py summarize
```

The second command reproduces tables from saved timing records, without running
new inference or measuring new planning latency. New measurements must use a
separate destination and be labeled a new hardware/run replication.
