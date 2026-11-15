#!/usr/bin/env bash
# Review-only word diff against the captured working manuscript, not git HEAD.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
baseline="revisions/multiagent-context/before/main.tex"
test -f "$baseline"
command -v latexdiff >/dev/null
mkdir -p build/diff
latexdiff \
  --type=UNDERLINE \
  --subtype=SAFE \
  --floattype=FLOATSAFE \
  --graphics-markup=none \
  --disable-citation-markup \
  --append-textcmd=keywords \
  --label="Before multi-agent framing edit" \
  --label="Revised manuscript" \
  "$baseline" main.tex > build/diff/changes.generated.tex
mv build/diff/changes.generated.tex changes.tex
# Adjacent deleted/added runs can form unbreakable word pairs under ulem.
# Add discretionary breaks at markup boundaries in the review copy only.
python3 - <<'PY'
from pathlib import Path
p = Path('changes.tex')
s = p.read_text()
for command in ('DIFaddbegin', 'DIFaddend', 'DIFdelbegin', 'DIFdelend'):
    old = r'\providecommand{\NAME}{}'.replace('NAME', command)
    new = r'\providecommand{\NAME}{\ifhmode\allowbreak\fi}'.replace('NAME', command)
    assert old in s, command
    s = s.replace(old, new, 1)
s = s.replace(r'\begin{document}',
    '\\emergencystretch=3em\n\\raggedbottom\n\\begin{document}', 1)
p.write_text(s)
PY
latexmk -pdf -interaction=nonstopmode -halt-on-error -file-line-error \
  -outdir=build/diff changes.tex
cp build/diff/changes.pdf changes.pdf
python3 - <<'PY'
import hashlib
import json
from pathlib import Path
import re
import subprocess

baseline = Path('revisions/multiagent-context/before/main.tex')
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
pages = int(re.search(r'^Pages:\s+(\d+)',
    subprocess.check_output(['pdfinfo', 'changes.pdf'], text=True), re.M).group(1))
log = Path('build/diff/changes.log').read_text(errors='replace')
record = {
    'baseline': str(baseline),
    'baseline_sha256': sha(baseline),
    'current_source_sha256': sha(Path('main.tex')),
    'diff_source_sha256': sha(Path('changes.tex')),
    'diff_pdf_sha256': sha(Path('changes.pdf')),
    'pages': pages,
    'overfull_boxes': len(re.findall(r'Overfull \\[hv]box', log)),
    'underfull_boxes': len(re.findall(r'Underfull \\[hv]box', log)),
    'undefined_references_or_citations': bool(re.search(
        r'undefined references|undefined citations|Citation .* undefined|Reference .* undefined', log)),
    'legend': 'Blue underlining: additions. Red strikeout: deletions. Black: unchanged.',
    'purpose': 'Review copy; retained deletions can exceed the clean manuscript page limit.',
}
Path('revisions/multiagent-context/diff-build.json').write_text(
    json.dumps(record, indent=2) + '\n')
print('Built changes.pdf: {} review-only pages.'.format(pages))
PY
