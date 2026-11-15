# Multi-agent framing revision

The revised title is **Shared Review for Multi-Agent LLM Workflows: Timing, Errors, and Planning Costs**.

The title, abstract, keywords and introduction now explicitly describe multiple LLM agents competing for a shared reviewer. Hypothetical cancellation/exchange and maintenance examples explain how checking one agent's proposal can consume another's intervention window. They are motivating illustrations, not newly reported incidents.

The model distinguishes an agent from an individual proposal. The experimental design explains that queue sizes are request counts, that the synthetic studies abstract review after proposal generation, and that the timing-quality construction intentionally removes competition. The results, application discussion and conclusion connect the findings back to allocating review across agents without claiming live multi-agent deployment or cooperative planning experiments.

Secondary explanation was shortened to retain the 10-page conference limit. Numerical findings, saved figure data and bibliography are unchanged. Earlier manual edits are preserved.

The comparison baseline is the exact working manuscript captured in `before/`, rather than Git HEAD. [The change-marked PDF](../../changes.pdf) and [diff source](../../changes.tex) show additions in blue and deletions in red. [The clean PDF](../../main.pdf) is the submission manuscript. See [DIFF_NOTES.md](DIFF_NOTES.md) for reproduction and artifact hashes.
