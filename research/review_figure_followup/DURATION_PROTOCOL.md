# Duration-estimation boundary refinement

This is a new secondary follow-up motivated by the earlier duration-bias result.
The original frozen experiments, source and figures remain unchanged. It tests
whether search's apparent disadvantage under underestimated service persists on
fresh scenarios, and where the discrete workload changes that ordering.

The unchanged six-job B generator from `research/review_breaking_points/` fixes
true risks (.05,.1,.2,.4,.65,.9), c=.7, h=.3, public consequence weights, true
service durations (one or two ticks), deadlines (1.5,3,4.5 ticks), and latent
correctness/review draws. Every job is released at zero. Only the public duration
estimate changes by a common ratio. The same true scenario and potential outcomes
are paired across every ratio and policy. No scheduler sees hidden correctness
or future realized durations. Actual durations here are deterministic conditional
on true scenario parameters; this study isolates belief error, not service noise.

Policies are no review, EDF, greedy and current-queue exact search, with the same
signed-benefit admission. Greedy is the comparator selected on development in the
previous study, not selected anew on these evaluation scenarios. There is one
nonpreemptive reviewer, no planning-delay charge, and completion at the deadline
is timely. Expired active reviews continue to consume their full service time.

Pilot seeds 1714000–1714063 (64 independent scenarios) evaluate ratios
.5,.6,.7,.75,.8,.85,.9,.95,1,1.1,1.25. The confirmation retains this range and adds
.749/.751 probes around the analytically relevant .75 cutoff/service ratio.
Those probes distinguish inclusive equality from a hypothetical smooth crossing.
Confirmation uses **1,536 independent scenario seeds, 1715000–1716535**, fixed
before execution, with no early stopping. All ratios reuse these seeds, so they
are paired conditions rather than additional independent samples.

Before confirmation, freeze records UTC time, base Git revision, the exact new
runner/protocol/test hashes, and hashes of both imported historical modules.
Pilot outputs remain separate. The confirmation runner refuses source changes
and resumes only existing completed ratio files. A different new run must use a
separate output directory.

The primary contrast is paired **search minus greedy realized terminal loss**
across the declared 13 ratios. Positive means search is worse. We report
pointwise 95% percentile bootstrap intervals plus an approximate simultaneous
band across these 13 contrasts using the 95th percentile of the maximum absolute
bootstrap-centered mean divided by the observed standard error. Resample the
1,536 whole scenario rows together across ratios (4,000 draws; seed1716114).
The band is a fixed-standard-error studentized bootstrap summary, not a finite
sample guarantee. A robust positive/negative sampled bracket is reported without
claiming a precise continuous zero crossing. Multiple or absent crossings remain
possible; the discrete feasibility set produces steps rather than a smooth law.

Secondary metrics are corrections, harmful changes, completed/timely reviews,
deadline misses, full service spent on reviews that finish late, conditional mean
loss/gain, and the gap between summed dispatch-estimated gain and timely true
expected gain. In this experiment p,c,h are known, so that gap isolates benefit
lost through late delivery. The initial exact estimated plan is additionally
replayed under true durations as a diagnostic of mistaken feasibility; it is not
confused with the policy's later replanned realized trajectory.

All losses are dimensionless synthetic consequence units and times abstract
ticks, not measured human timing. No new empirical HVAC/retail cases or GPU
responses are produced. Saved raw CSVs use LF line endings, declarations include
provenance, and first/middle/last scenario traces support exact replay auditing.
