# Focused primary-source check

Checked 14 November 2026. These are conceptual comparisons, not reproduced systems or claims of exhaustive priority review.

| Primary source | Verified scope and distinction |
|---|---|
| Zavattari, C., Tommasi, A., Prencipe, G. (2026), *One Human, N Agents: Audit-Budget Allocation for LLM Agent Fleets under Miscalibrated, Correlated Confidence*, [arXiv:2607.28317](https://arxiv.org/abs/2607.28317), [full text §3](https://arxiv.org/html/2607.28317v1) | Allocates a limited number of noisy audits per round and scores residual undetected errors. Studies miscalibrated confidence and correlated errors. This establishes fleet-level shared auditing as prior work. The present study adds service durations, expiring opportunities, harmful action changes, duration-estimation mistakes and operational planning delay. Do not claim novelty for shared oversight alone. |
| Alves, J. V. et al. (2024), *Cost-Sensitive Learning to Defer to Multiple Experts with Workload Constraints*, [arXiv:2403.06906v3](https://arxiv.org/abs/2403.06906), [full text §§3.2–3.3](https://arxiv.org/html/2403.06906v3) | DeCCaF learns expert correctness and globally allocates cases under cost and per-batch expert capacity constraints. Its workload budgets are counts over batches. The present paper investigates timed correction and harm with deadlines and planning costs. Error-aware allocation itself is established. The author PDF first-page header confirms publication in **Transactions on Machine Learning Research (07/2024)**. Its linked [OpenReview primary record](https://openreview.net/forum?id=TAvGZm2Rqb) currently presents a browser challenge. |
| Elmachtoub, A. N., Grigas, P. (2022), *Smart “Predict, then Optimize”*, **Management Science 68(1), 9–26**, [DOI:10.1287/mnsc.2020.3922](https://pubsonline.informs.org/doi/10.1287/mnsc.2020.3922), [author manuscript](https://arxiv.org/abs/1710.08005) | Measures prediction-induced decision error and trains via an optimization-aware surrogate. Establishes that prediction accuracy should be assessed by downstream decisions. Present duration perturbations reveal a deadline feasibility mechanism; they do not train an SPO predictor or introduce decision-aware learning. Publication year 2022; online-first date 12 March 2021. Journal metadata also checked against publisher-deposited Crossref. |
| Hariri, A. M. A., Potts, C. N., Van Wassenhove, L. N. (1995), *Single Machine Scheduling to Minimize Total Weighted Late Work*, **ORSA Journal on Computing 7(2), 232–242**, [publisher](https://pubsonline.informs.org/doi/10.1287/ijoc.7.2.232) | Late work means processing performed after a due date. Includes nonpreemptive algorithms and branch and bound. This supports established deadline-aware weighted scheduling, but its objective is not identical to erroneous-action loss before correction plus terminal penalty. |
| Guo, S., Lu, L., Yuan, J., Ng, C. T., Cheng, T. C. E. (2022), *Pareto-scheduling with double-weighted jobs to minimize the weighted number of tardy jobs and total weighted late work*, **Naval Research Logistics 69(5), 816–837**, [publisher](https://onlinelibrary.wiley.com/doi/abs/10.1002/nav.22050) | Studies Pareto tradeoffs between weighted tardy jobs and late work, with exact/approximation results. Relevant to distinct cost/count objectives. The present controlled scheduling results are not a new Pareto frontier algorithm or universal scheduling law. |

Suggested addition to the working bibliography:

```bibtex
@article{elmachtoub2022smart,
  author = {Elmachtoub, Adam N. and Grigas, Paul},
  title = {Smart ``Predict, then Optimize''},
  journal = {Management Science},
  year = {2022}, volume = {68}, number = {1}, pages = {9--26},
  doi = {10.1287/mnsc.2020.3922}
}
```
