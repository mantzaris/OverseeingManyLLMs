# Multi-agent context revision: change-marked PDF

[changes.pdf](../../changes.pdf) compares the revised manuscript with the exact working source captured immediately before this revision in [before/main.tex](before/main.tex). It does **not** compare against Git HEAD, so earlier edits and the author's manually inserted acknowledgment are preserved in the baseline.

- Blue underlining marks added words.
- Red strikeout marks deleted words.
- Black text is unchanged.

Keyword changes are marked with the same colors as prose changes.

This is a review copy, not the submission PDF. Retaining deleted text can make it longer than the clean manuscript and can change page and float placement. The clean [main.pdf](../../main.pdf) remains the conference manuscript.

Rebuild from the repository root:

```sh
bash paper-ICBDAIA/scripts/build_diff.sh
```

The script uses `latexdiff` (installed version 1.3.0), `latexmk`, BibTeX, the official class, and the same bibliography and figure files as the clean manuscript. It generates [changes.tex](../../changes.tex), [changes.pdf](../../changes.pdf), and [diff-build.json](diff-build.json), recording source/PDF hashes and the review-copy page count. Build intermediates are isolated in `build/diff/`. It runs no experiments or figure regeneration.

The generated review source allows discretionary line breaks at red/blue markup boundaries and emergency line-breaking flexibility, preventing long replaced-word combinations from extending into the margin. Ragged page bottoms avoid stretching marked paragraphs to fill a page. This affects only the change-marked copy; the clean source, font sizes, margins and leading are unchanged.

The final review copy has 12 pages because it retains deleted prose as well as additions. All 12 pages were rendered and inspected. Titles, equations, citations, figures and the reviewer table are readable; there are no clipped lines, overfull boxes or unresolved references. One mild underfull-line diagnostic remains in marked prose without a visual defect. The existing acknowledgment is unchanged and carries no insertion/deletion markup.
