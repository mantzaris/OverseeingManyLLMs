#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
mkdir -p build
latexmk -pdf -interaction=nonstopmode -halt-on-error -file-line-error -outdir=build main.tex
pages=$(pdfinfo build/main.pdf | awk '/^Pages:/ {print $2}')
if (( pages < 8 || pages > 10 )); then
    echo "Page count $pages is outside the required 8–10 total pages." >&2
    exit 1
fi
cp build/main.pdf main.pdf
echo "Built main.pdf: $pages total pages."
