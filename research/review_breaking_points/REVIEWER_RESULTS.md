# Additional reviewer results

The pinned Phi-3.5-mini-instruct reviewer completed 24 development and 54
retrospective evaluation calls on the RTX 6000 Ada in BF16. The saved Qwen
proposals were fixed. All 78 raw prompt/response records, source snapshots,
configuration hashes and runtime metadata are preserved in
`artifacts/review_breaking_points/reviewer/`.

| Evaluation outcome | Qwen reviewer | Phi reviewer |
|---|---:|---:|
| Corrections / initially wrong | 1/35 | 0/35 |
| Harm / initially correct | 6/19 | 1/19 |
| Final correct / all windows | 14/54 | 18/54 |

The fixed initial proposals have 19/54 correct diagnoses. The day-block paired
Phi-minus-Qwen review accuracy difference is +0.0741, 95% percentile interval
[-0.0185, 0.1852]. This does not establish a reviewer improvement. Eight original
whole development days supply the new signed-benefit estimator; its gains are
zero, so all six allocation policies decline every review and tie no review.

The development-frozen leading-JSON parser yields seven invalid evaluation
responses. The strict whole-response parser yields 40, but the same final
accuracy, correction and harm counts because invalid review preserves the
proposal. Raw responses are unchanged. The adapter and native Transformers
runtime are part of this documented reviewer intervention, not an exact
same-runtime reproduction of Qwen/vLLM.

Zero observed Phi corrections produce a degenerate bootstrap interval. This is
not evidence of a precisely zero population correction probability. A sensitivity
bound in the JSON states a different estimand: under independent exchangeable
exposed days, zero corrections across 12 days gives a one-sided 95% upper bound
0.2209 for any correction in an exposed day. It is not a conditional per-window
c interval, and between-day exchangeability remains unverified.

The input and timestamp audit verifies development before freeze and every
evaluation generation afterward. Total usage: 64,701 prompt tokens, 9,294
completion tokens and 180.263 seconds of summed generation time. Peak allocated
GPU memory was approximately 8.42 GB. After inference the GPU returned to 2 MiB
used and 0% utilization. No inference server was started or left running.

No new source days were available: all 26 historical HVAC days had already been
examined. This is new model-response evidence on retrospective cases, not fresh
application confirmation. See [protocol and accounting corrections](REVIEWER_PROTOCOL.md),
[full integrated report](../../reports/REVIEW_BREAKING_POINTS.md), and
[summary JSON](../../artifacts/review_breaking_points/reviewer/summary.json).
