#!/usr/bin/env python3
"""Check a built manuscript and copied evidence, without running experiments."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

PAPER = Path(__file__).resolve().parents[1]


def output(*args):
    return subprocess.check_output(args, text=True)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    pdf = PAPER / "main.pdf"
    info = output("pdfinfo", str(pdf))
    pages = int(re.search(r"^Pages:\s+(\d+)", info, re.M).group(1))
    assert 8 <= pages <= 10, "Outside the 8–10 total-page requirement"
    assert "(A4)" in info, "Expected conference A4 page placement"
    log = (PAPER / "build/main.log").read_text(errors="replace")
    for failure in ("Undefined control sequence", "undefined references",
                    "undefined citations", "Overfull", "Underfull", "Warning:"):
        assert failure not in log, "Build diagnostic: " + failure
    text = output("pdftotext", "-layout", str(pdf), "-")
    assert not re.search(r"\b(?:TODO|TBD|FIXME)\b|\?\?", text)
    assert "Anonymous submission" in text, "Working author placeholder changed"
    source = (PAPER / "main.tex").read_text()
    abstract = source.split(r"\begin{abstract}", 1)[1].split(r"\keywords", 1)[0]
    abstract_words = len(abstract.split())
    assert 150 <= abstract_words <= 180, abstract_words
    figures = re.findall(r"\\includegraphics\[[^]]+\]\{([^}]+)\}", source)
    assert len(figures) == 3
    assert len(re.findall(r"\\begin\{table\}", source)) == 1
    for name in figures:
        assert (PAPER / name).is_file(), name

    provenance = json.loads((PAPER / "figure-data/PROVENANCE.json").read_text())
    data_checks = []
    for row in provenance["sources"]:
        local = PAPER / "figure-data" / row["local_file"]
        assert digest(local) == row["sha256"], str(local)
        original = PAPER.parent / row["repository_source"]
        original_checked = original.is_file()
        if original_checked:
            assert digest(original) == row["sha256"], str(original)
        data_checks.append({"file": row["local_file"],
                            "copied_hash_verified": True,
                            "repository_original_verified": original_checked})
    for name in ("llncs.cls", "splncs04.bst"):
        assert digest(PAPER / name) == digest(PAPER / "template/springer-latex" / name)

    # Poppler's XML can contain control characters from mathematical font maps.
    # Remove XML-illegal controls for bounding-box inspection only.
    bbox = output("pdftotext", "-bbox", str(pdf), "-")
    bbox = "".join(c for c in bbox if ord(c) >= 32 or c in "\n\r\t")
    root = ET.fromstring(bbox)
    ns = {"h": "http://www.w3.org/1999/xhtml"}
    page_boxes = []
    for number, page in enumerate(root.findall(".//h:page", ns), 1):
        words = [w for w in page.findall(".//h:word", ns)
                 if float(w.attrib["yMin"]) > 145]
        box = [min(float(w.attrib["xMin"]) for w in words),
               min(float(w.attrib["yMin"]) for w in words),
               max(float(w.attrib["xMax"]) for w in words),
               max(float(w.attrib["yMax"]) for w in words)]
        # 44 mm side margins; a 3 pt glyph-box allowance below the final baseline.
        assert box[0] >= 123.7 and box[2] <= 471.6, (number, box)
        assert box[3] <= 697.5, (number, box)
        page_boxes.append({"page": number, "body_glyph_bounds_pt": box})

    result = {"pdf_sha256": digest(pdf), "pages": pages,
              "page_size": "A4", "abstract_words": abstract_words,
              "main_figures": 3, "main_tables": 1,
              "compile_warnings": 0, "undefined_references_or_citations": 0,
              "overfull_or_underfull_boxes": 0,
              "unchanged_official_class_and_bibliography_style": True,
              "figure_data_checks": data_checks, "page_bounds": page_boxes,
              "scope": "Build, copied-data hashes, text and page bounds only; no experiments or statistical resampling."}
    dest = PAPER / "verification"
    dest.mkdir(exist_ok=True)
    (dest / "validation.json").write_text(json.dumps(result, indent=2) + "\n")
    print("Verified: {} A4 pages; {} abstract words; 3 figures; 1 table; clean build.".format(pages, abstract_words))


if __name__ == "__main__":
    main()
