#!/usr/bin/env python3
"""Package editable manuscript and review-diff sources; run no experiments."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

paper = Path(__file__).resolve().parents[1]
files = {paper / name for name in (
    "main.tex", "changes.tex", "preamble-conf.tex", "references.bib",
    "llncs.cls", "splncs04.bst", "build.sh", "README.md", "FORMAT_NOTES.md",
    "CLAIM_EVIDENCE.md", "LITERATURE_NOTES.md")}
for directory in ("scripts", "figure-data", "template", "revisions/multiagent-context"):
    files.update(path for path in (paper / directory).rglob("*")
                 if path.is_file() and "__pycache__" not in path.parts)
files.update(path for path in (paper / "figures").iterdir()
             if path.suffix in {".pdf", ".svg", ".md"})
files.update(paper / "verification" / name for name in (
    "FINAL_CHECKS.md", "INDEPENDENT_LAYOUT_REVIEW.md", "validation.json"))
archive = paper / "manuscript-source.zip"
with ZipFile(archive, "w", compression=ZIP_DEFLATED) as bundle:
    for path in sorted(files):
        bundle.write(path, str(path.relative_to(paper)))
print("Packaged {} files in {}".format(len(files), archive))
