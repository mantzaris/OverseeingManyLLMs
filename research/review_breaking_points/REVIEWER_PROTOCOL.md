# Additional reviewer-family protocol

This is a separate, bounded model intervention under the current user request.
Historical authorizations, expiry checks and GPU configuration are unchanged.
The fixed proposer is the saved Qwen2.5-7B-Instruct model at revision
`a09a35458c702b33eeacc393d103063234e8bc28`. No proposal is regenerated or selected
based on review performance.

## Selection and scope before inference

The additional reviewer is **Microsoft Phi-3.5-mini-instruct**, revision
`2fe192450127e6a83f7441aef6e3ca586c338b77`, chosen as a different model family that
fits the available RTX 6000 Ada in BF16. Its [primary model card](https://huggingface.co/microsoft/Phi-3.5-mini-instruct)
identifies its family and usage. Model revision was resolved from the public
Hugging Face model API before downloading. No model search is conducted.

All eight original development days (24 windows) are used for development. Every
one of the original 18 evaluation days (54 windows) is included in the follow-up.
All 26 source days were already used by the original study: **this is a
retrospective evaluation on previously examined cases**, not a fresh held-out
confirmation. There are new reviewer generations but not new empirical source
cases. The 78-call cap comprises one new review per window, no proposal calls,
no review retries and no additional generation replicates.

The same original revised system and review instructions and public numeric
representation are reused. The Phi tokenizer applies its model-native chat
serialization. Inputs contain public observations and the exact saved proposal,
including its reason; source labels, dates, source filenames and future
observations are excluded. `prepare` writes label-free task JSON and hashes every
historical input. The reviewer sees no scheduler action or future model output.

Sampling uses temperature 0.3, top-p 1, top-k disabled, 128 new-token maximum,
2,048 input-token limit and case-derived deterministic seeds. This matches the
historical sampling temperature and top-p, but uses native Transformers SDPA
instead of vLLM. It is a reviewer-family intervention under a documented new
runtime, **not exact reproduction** of historical generations. GPU sampling
reproducibility across hardware/software is not assumed.

## Hardware and resource discipline

The fresh pod has one RTX 6000 Ada, 49,140 MiB VRAM, driver 595.91.07,
PyTorch 2.8.0+cu128, and no existing model server or cached model. Jupyter and
existing pod services remain running. A new isolated environment under
`/workspace/review-breaking-points-20261114/` adds Transformers 4.55.2,
SentencePiece 0.2.1 and Safetensors 0.6.2 without changing the system environment.

The new runner requires exactly one original-supported GPU (RTX 6000 Ada or L40S)
with at least 45,000 MiB VRAM, native CUDA BF16 support and a verified BF16 matrix
operation. All model parameters must reside on CUDA in BF16. No quantization,
CPU offload or remote model code is enabled. These independent checks preserve
the hardware intent; the historical vLLM launcher and checks are not edited.
Downloading roughly 7.2 GB of model weights is separate from generation. The
runner enforces a 2,400-second wall cap per split and one pass over each declared
case, skips saved results for resumability, and never silently retries a response.

## Freeze and evaluation

Development results are inspected before writing `evaluation_freeze.json`.
The freeze records code/config/task hashes, all development-output hashes, the
source revision, UTC time and the decision whether to retain or revise the
protocol. Evaluation cannot run unless its config, inference script and task
hashes match that freeze. The prompt/decoding/parser are frozen before evaluation. The exact executed development and evaluation code/configs are retained in `source_snapshot/`, and their hashes match runtime records.
No evaluation result is used to fit the signed-benefit estimator.

Invalid review JSON preserves the original proposal, matching historical runtime
loss semantics. Valid abstention counts as unresolved and can therefore harm an
initially correct proposal. The development run exposed trailing explanatory prose: 20/24 responses failed the historical whole-response parser, while 20/24 had a complete valid initial JSON object. Before evaluation we froze an adapter that reads exactly that first JSON object and ignores trailing prose; leading prose, incomplete objects and invalid categories still fail. The unadapted strict parser is retained as sensitivity. No diagnosis is recovered from a partial object or selected from a later object. This compares model, native chat formatting and documented runtime/adapter together, not a pure model-family causal effect.
The primary retrospective contrast is **Phi minus Qwen review-everything final
accuracy**, paired within the same saved proposals and day blocks. Secondary
outcomes are correction/harm conditional rates and a replay with the
Phi-development-fitted signed-benefit admission rule (one slot, two ticks,
heterogeneous weights). Replay comparison is secondary because that estimator is
small and does not estimate the same coefficients as the old Qwen estimator.

Uncertainty uses 5,000 day-block bootstrap draws stratified by control mode, seed
20261114. All windows/conditions remain paired. Zero observed events produce a degenerate nonparametric interval, which does not establish a zero population rate. We additionally report a one-sided zero-event bound on the probability of any event per exposed day under an independent exchangeable-day assumption; this is not a window-level c/h interval. These intervals do not generalize
to other apparatuses and do not treat model generations or policy replays as new
independent source units. Read raw prompts/responses, runtime metadata, transition
rows and source hashes in the new reviewer artifact directory.

## Reproduction commands

CPU-only replay of the saved experiment, from repository root:

```bash
python3 -m research.review_breaking_points.empirical
python3 -m research.review_breaking_points.reviewer verify
python3 -m research.review_breaking_points.reviewer analyze
python3 -m unittest research.review_breaking_points.test_empirical -v
```

The original inference command on the pod was:

```bash
HF_HOME=/workspace/review-breaking-points-20261114/model-cache \
 /workspace/review-breaking-points-20261114/venv/bin/python \
 /workspace/review-breaking-points-20261114/reviewer.py infer \
 --split development --directory /workspace/review-breaking-points-20261114
# After development inspection and local freeze, the same command used:
# --split evaluation --directory /workspace/review-breaking-points-20261114
```

For an exact generation reproduction, create a **fresh output directory** on the
pod; copy `source_snapshot/development_reviewer.py` there as `reviewer.py`,
`development_config.json` as `configs_reviewer.json`, and the saved
`development_tasks.json`. Use that directory with `infer --split development`.
For evaluation, copy `source_snapshot/evaluation_reviewer.py` there as
`reviewer.py`, `evaluation_config.json` as `configs_reviewer.json`, the saved
`evaluation_tasks.json` and **the recorded `evaluation_freeze.json`**, and use
`infer --split evaluation`. Reuse the isolated environment and model cache in the
command above or install its recorded versions in a new isolated environment.
The saved freeze checks the executed snapshot, configuration and task hashes.
Do not regenerate that freeze using the edited analysis script: its hash differs
because of the documented accounting fix. These are retrospective repeat
samples, not new source cases or fresh confirmation. Never overwrite this run's
saved raw outputs to create a purported replication.

The current `prepare`/`freeze` functions are the original development workflow,
not required for saved-output reproduction. Their default destination is the
recorded directory; use a new declared destination when designing a new study.
No inference command is outstanding for the completed bounded intervention.

## Recorded outcome and analysis corrections

The completed 78 calls contain 64,701 prompt tokens and 9,294 completion tokens;
measured summed generation time is 180.263 seconds (downloads/model loads excluded).
Evaluation begins after the recorded freeze, and every development output finishes
before it. `verification.json` checks timestamps, input identity, call counts and
executed source/config hashes. New inference processes have exited; the GPU is idle.
No GPU-dependent work remains for this bounded reviewer intervention.

The prefix-adapted reviewer corrects **0/35** initial errors and harms **1/19**
correct proposals, with seven invalid outputs preserving the proposal. Accuracy
is **18/54**, compared with historical Qwen review's **14/54** and the fixed
proposer's **19/54**. Phi-minus-Qwen review accuracy is **+0.0741**, grouped interval
**[-0.0185, 0.1852]**. It provides no observed corrective benefit; fewer harmful
changes here do not establish superior general reviewer performance. Strict parsing
marks 40/54 outputs invalid but yields the same final correctness/correction/harm
counts in this sample. Development has zero corrections and harms, so the new
signed estimator rejects all reviews; all six policy losses tie at 15.3333.

A post-freeze analysis correction maps an invalid review to its preserved proposal
when fitting the new estimator. The historical fit function otherwise treats an
invalid review as incorrect, unlike its runtime preservation rule. One Phi
development case (`run16_w2`) exercises this discrepancy. Original Qwen had no
invalid reviews, so no historical result changes. This correction changes no new
admission decisions, which remain nonpositive, and changes no prompts or generations.
It is recorded in `postfreeze_analysis_correction.json`. Current `reviewer.py`
includes the fix; the recorded frozen inference source is preserved separately.

The original subprocess dependency capture resolved base Python through PATH.
The base capture is preserved as `requirements.base-environment.txt`; a subsequent
explicit isolated-interpreter capture supplies `requirements.actual.txt`. Runtime
metadata independently records the actual Torch and Transformers versions. The
current runner uses `sys.executable` for dependency capture.
