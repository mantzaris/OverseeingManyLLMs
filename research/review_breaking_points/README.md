# Review breaking points: research package for ICBDAIA 2027

This extends **Planning Shared Review for Language Model Workflows with Expiring
Intervention Opportunities** (`paper/main.tex`). It does not belong to the
separate oversight-workflow manuscript. At the user's request, this pass improves
study evidence and leaves all manuscripts, historical code, declarations, and
results unchanged. No branch or push is required.

Start with [the integrated results report](../../reports/REVIEW_BREAKING_POINTS.md),
[mathematical statements and proofs](THEORY.md), and the saved
[figures](../../artifacts/review_breaking_points/figures/). The official
[venue check](VENUE.md) records the 8–10-page Springer limit for a later revision.

## Study structure and interpretation

| Family | Purpose | Protocol / implementation | Saved evidence |
|---|---|---|---|
| A | Quality, harm, congestion, capacity and authority | [A/B protocol](AB_PROTOCOL.md), [core](core.py), [runner](experiments_ab.py) | `ab/confirmation/`, `ab/summary.csv`, `ab/paired.csv` |
| B | Fix truth while changing scheduler beliefs | [A/B results](AB_RESULTS.md), same runner | Probability/ranking/duration axes in `ab/`; separately declared diagnostics below |
| C | Computation, incumbent quality, dispatch delay | [protocol](SCALING_PROTOCOL.md), [results](SCALING_RESULTS.md), [runner](scaling.py) | `scaling/raw/`, latency, quality and paired-effect CSVs |
| Empirical anchor | Recompute original HVAC evidence; preserve retail null/negative evidence | [audit](EMPIRICAL_AUDIT.md), [code](empirical.py) | `empirical/` |
| Additional reviewer | Fixed saved Qwen proposals, fresh Phi reviews on reused cases | [protocol](REVIEWER_PROTOCOL.md), [results](REVIEWER_RESULTS.md), [runner](reviewer.py) | `reviewer/`, including raw prompts/responses and frozen source snapshots |

All saved paths in the last column are under `artifacts/review_breaking_points/`.
A/B shares 384 independent scenario seeds across its conditions; repeated policies
and parameter settings are paired replays, not extra independent replications.
C has 32 independent queues at each size. The additional model uses 24 development
and 54 previously examined evaluation windows grouped by day, so its evaluation
is explicitly retrospective. It is not new application-source confirmation.

A/B's `true_search` is a synthetic true-benefit, true-mean current-queue reference.
For duration perturbations it changes assumed feasibility as well as benefits;
**the separate matched-feasibility reference** in `ab/duration_tail/` retains
public durations and changes only benefit parameters. Neither reference receives
hidden correctness outcomes or future realized service times. Neither is a
full-horizon or stochastic optimal policy. See the protocols before interpreting
`expected_loss`, which in stochastic A/B conditions is conditional on the
realized service path, with independent quality draws.

The core uses terminal weighted loss, inclusive deadlines, nonpreemptive review,
and a recoverable fraction of erroneous consequence for partial authority.
Harm still incurs its full weight. This generalizes HVAC's scoring mechanism;
it does not silently substitute for retail's distinct posting and service losses.
The `expired_opportunities` count includes initially infeasible, unselected, and
late beneficial jobs. It is not restricted to jobs that expired while waiting.

## Exploratory work versus confirmation

Pilot outputs select one simple A/B comparator and practical C queue sizes. Each
main run verifies a timestamped source/configuration hash declaration written
before its confirmation. These are **local freezes**, not externally registered
preregistrations. Base Git revision and exact source hashes together identify
uncommitted-at-freeze code; final committed source is retained.

Additional controls are explicitly secondary, declared after the main freeze
and before their own runs. They resolve specific interpretation issues rather
than replacing any unfavorable main result:

- `duration_tail.py`: genuine Pareto service-time tails, development-selected
  duration multiplier, and matched-feasibility true-benefit references.
- `abundance_control.py`: guaranteed abundant capacity (minimum cutoff equals
  maximum possible total service), as distinguished from near-abundant main cells.
- `counterexample_search.py`: exhaustive small-grid search and cardinality checks
  for constructed examples. `counterexamples.py` saves readable schedule witnesses.

The supplementary `rank_noise.py` diagnostic holds the multiset of estimated
risks fixed to separate permutation errors from the
main reversal interpolation's simultaneous calibration change. Correlation is
addressed by a proof and an exact two-job tail example in `THEORY.md`; no new
adaptive correlated-review experiment is claimed.

## CPU reproduction from saved outputs

From the repository root, with Python, NumPy and Matplotlib (`requirements-analysis.txt`):

```bash
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s research/review_breaking_points -p 'test_*.py' -v
python3 -m research.review_breaking_points.verify
python3 -m research.review_breaking_points.verify_ab
python3 -m research.review_breaking_points.reviewer verify
python3 -m research.review_breaking_points.experiments_ab analyze
python3 research/review_breaking_points/scaling.py summarize
python3 -m research.review_breaking_points.empirical
python3 -m research.review_breaking_points.reviewer analyze
python3 -m research.review_breaking_points.plot
```

Analysis and plots write only derived files inside the new artifact directory.
They do not regenerate model responses, resample additional empirical cases, or
rerun the original manuscript build. The package audit verifies frozen sources,
raw-file hashes, pairing, accounting, chronology and historical-path preservation.
The artifact directory's `.gitattributes` preserves exact CSV line endings so
byte-level provenance hashes also verify after a fresh Git checkout.
The tests independently check replay, exact small-instance objectives, invalid
review behavior, label isolation, cutoff equality and mathematical edge cases.

Figures are saved as vector PDF/SVG and 400-dpi PNG on a 4.85-inch-wide canvas.
Captions document uncertainty, units, selection and limitations. Inspect at that
physical width when integrating them into a future Springer manuscript; all four
figures need not be retained in the main paper.

For a new timing replication, preserve the current outputs and use a new directory:

```bash
mkdir -p artifacts/local-scaling-replication
cp research/review_breaking_points/configs_scaling.json artifacts/local-scaling-replication/frozen_configuration.json
python3 research/review_breaking_points/scaling.py run --out artifacts/local-scaling-replication
```

This repeats the frozen configuration, with a new runtime/environment record;
it does not overwrite the reported timing sample. Pilot/freeze commands intentionally
refuse to replace existing declarations. A new scientific configuration requires
its own declaration and output destination, not editing the recorded confirmation.

GPU reproduction is documented in [REVIEWER_PROTOCOL.md](REVIEWER_PROTOCOL.md).
It uses the preserved frozen inference snapshot and pinned Phi revision, BF16,
no CPU offloading, no quantization, and the same strict supported-hardware checks.
Downloading weights and generating new samples are unnecessary for CPU analysis.
Model weights and environment directories are not committed.

The complete A/B simulation can also be rerun without overwriting saved data:

```bash
python3 -m research.review_breaking_points.reproduce_ab --out /tmp/review-breaking-points-reproduction
```

The destination must not already exist. This recreates pilot, main confirmation
and secondary diagnostics; allow several minutes. It does not launch GPU inference.
