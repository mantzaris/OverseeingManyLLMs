# ICBDAIA 2027 manuscript draft

**When Shared Review Helps: Timing, Errors, and Planning Costs in LLM Workflows**

- [Finished manuscript PDF](main.pdf): **10 total A4 pages**, including references.
- [Editable LaTeX manuscript](main.tex), [bibliography](references.bib), and [source archive](manuscript-source.zip).
- [Template and submission decisions](FORMAT_NOTES.md), [claim-to-source map](CLAIM_EVIDENCE.md), and [primary-literature checks](LITERATURE_NOTES.md).
- [Verification record](verification/FINAL_CHECKS.md).

This is a complete new draft of the scheduling paper originally titled “Planning Shared Review for Language Model Workflows with Expiring Intervention Opportunities.” It is separate from the repository's oversight-workflow manuscript. The original `paper/`, research implementations, raw experiments, and frozen declarations are unchanged.

The 173-word abstract now emphasizes the practical problem and integrated insight rather than listing HVAC results. The paper centers on timely correction versus harm, the fresh 1,536-scenario duration confirmation, and measured computational delay under explicit assumed operational clocks. Three vector figures present those mechanisms; congestion is explained compactly in text, and saved reviewer outcomes appear in one table. Uncertain and unfavorable HVAC and retail findings remain visible. No experiments, inference, timing benchmarks, or parameter sweeps were run for this draft.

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

The PDF can be rebuilt without accessing the historical results or network. Optional figure regeneration reads only the saved table copies in this directory:

```sh
python3 paper-ICBDAIA/scripts/make_figures.py
```

This requires Python 3, NumPy and Matplotlib. The equivalent command inside an extracted archive is `python3 scripts/make_figures.py`. It does not resample uncertainty or run scientific simulations. [Figure documentation](figures/FIGURES.md) gives dimensions, uncertainty conventions and provenance. PDF/SVG files are vector graphics; PNGs are inspection previews. The optional congestion figure is supplied but not inserted in the manuscript.

After building, run `python3 paper-ICBDAIA/scripts/verify_manuscript.py` (or `python3 scripts/verify_manuscript.py` inside the archive) for page count, compile diagnostics, abstract length, page bounds, and copied-evidence hashes. It uses Python's standard library and Poppler; it runs no scientific experiments. Figure regeneration was verified with Python 3.8.10, NumPy 1.22.1 and Matplotlib 3.1.2.

## Format and remaining submission details

The actual conference-linked DOCX was retrieved and inspected. The official Springer guidance explicitly supports its proceedings LaTeX package for LNNS. The unchanged supplied class and bibliography style are used with the conference DOCX's A4 page placement and headers, preserving the official 122 × 193 mm text block, fonts, spacing and heading styles. Original templates, instructions, and source hashes are retained in `template/`.

The initial EasyChair submission is PDF. The conference explicitly requests Word/DOC as well as PDF at camera-ready stage; this draft supplies editable LaTeX for initial submission. A Word camera-ready version or an organizer exemption will be needed if the paper is accepted.

The public instructions do not settle review anonymity, and this repository does not establish a final author list and affiliations. The PDF therefore retains “Anonymous submission” as a working author placeholder. Author identification, a review-compatible repository link, competing-interest declarations, and human approval of the manuscript and AI disclosure remain for the authors to finalize before submission. No author details or human endorsement have been invented. The draft includes the publisher's requested first-page, caption, and end-of-paper AI-assistance disclosures. No external submission or contact was made.

Springer template files retain their original notices and are not relicensed under the repository's license.
