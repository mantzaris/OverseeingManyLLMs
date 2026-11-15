# ICBDAIA 2027 manuscript draft

**Shared Review for Multi-Agent LLM Workflows: Timing, Errors, and Planning Costs**

- [Finished manuscript PDF](main.pdf): **10 total A4 pages**, including references.
- [Editable LaTeX manuscript](main.tex), [bibliography](references.bib), and [source archive](manuscript-source.zip).
- [Change-marked PDF](changes.pdf): additions in blue, deletions in red, compared with the working draft before the multi-agent framing edit. This review copy is separate from the 10-page submission manuscript. [Diff build and legend](revisions/multiagent-context/DIFF_NOTES.md).
- [Template and submission decisions](FORMAT_NOTES.md), [claim-to-source map](CLAIM_EVIDENCE.md), and [primary-literature checks](LITERATURE_NOTES.md).
- [Verification record](verification/FINAL_CHECKS.md).

This is a complete new draft of the scheduling paper originally titled “Planning Shared Review for Language Model Workflows with Expiring Intervention Opportunities.” It is separate from the repository's oversight-workflow manuscript. The original `paper/`, research implementations, raw experiments, and frozen declarations are unchanged.

The 174-word abstract explicitly frames multiple LLM agents competing for shared review. The introduction adds hypothetical retail and maintenance examples, and the model, methods, results, discussion, and conclusion explain the multi-agent context. Queue sizes count proposals, not agents; the isolated timing-quality construction removes competition to identify per-request value. The paper centers on timely correction versus harm, the fresh 1,536-scenario duration confirmation, and measured computational delay under explicit assumed operational clocks. Three vector figures present those mechanisms; congestion is explained compactly in text, and saved reviewer outcomes appear in one table. Uncertain and unfavorable HVAC and retail findings remain visible. No experiments, inference, timing benchmarks, or parameter sweeps were run for this draft.

## Build

From the repository root:

```sh
bash paper-ICBDAIA/build.sh
```

Or from an extracted source archive:

```sh
bash build.sh
```

Dependencies: a TeX Live installation with `pdflatex`, `latexmk`, BibTeX, `newtx`, `amsmath`, `geometry`, `fancyhdr`, `etoolbox`, `graphicx`, `booktabs`, and `hyperref`; Poppler's `pdfinfo`. The official class and bibliography style are included. Build intermediates go to `build/`, and the finished PDF is copied to `main.pdf`. The script rejects a result outside 8–10 total pages. The verified build used pdfTeX 1.40.20 / TeX Live 2019 (Debian).

The PDF can be rebuilt without accessing the historical results or network. To regenerate the review diff, run `bash paper-ICBDAIA/scripts/build_diff.sh` from the repository root (or `bash scripts/build_diff.sh` inside the source archive); this additionally requires `latexdiff`. Optional figure regeneration reads only the saved table copies in this directory:

```sh
python3 paper-ICBDAIA/scripts/make_figures.py
```

This requires Python 3, NumPy and Matplotlib. The equivalent command inside an extracted archive is `python3 scripts/make_figures.py`. It does not resample uncertainty or run scientific simulations. [Figure documentation](figures/FIGURES.md) gives dimensions, uncertainty conventions and provenance. PDF/SVG files are vector graphics; PNGs are inspection previews. The optional congestion figure is supplied but not inserted in the manuscript.

To refresh the editable source archive after building the clean manuscript and diff, run `python3 paper-ICBDAIA/scripts/package_sources.py` from the repository root.

After building, run `python3 paper-ICBDAIA/scripts/verify_manuscript.py` (or `python3 scripts/verify_manuscript.py` inside the archive) for page count, compile diagnostics, abstract length, page bounds, and copied-evidence hashes. It uses Python's standard library and Poppler; it runs no scientific experiments. Figure regeneration was verified with Python 3.8.10, NumPy 1.22.1 and Matplotlib 3.1.2.

## Format and remaining submission details

The actual conference-linked DOCX was retrieved and inspected. The official Springer guidance explicitly supports its proceedings LaTeX package for LNNS. The unchanged supplied class and bibliography style are used with the conference DOCX's A4 page placement and headers, preserving the official 122 × 193 mm text block, fonts, spacing and heading styles. Original templates, instructions, and source hashes are retained in `template/`.

The initial EasyChair submission is PDF. The conference explicitly requests Word/DOC as well as PDF at camera-ready stage; this draft supplies editable LaTeX for initial submission. A Word camera-ready version or an organizer exemption will be needed if the paper is accepted.

The public instructions do not settle review anonymity, and this repository does not establish a final author list and affiliations. The PDF therefore retains “Anonymous submission” as a working author placeholder. Author identification, a review-compatible repository link, and publishing declarations remain for the authors to finalize before submission. No external submission or contact was made.

Springer template files retain their original notices and are not relicensed under the repository's license.
