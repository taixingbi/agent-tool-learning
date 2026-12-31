#!/bin/sh
# Paper 1 v3.3: regenerate numbers and tables, compile, and report undefined references, overfull boxes and the page where the main text ends. CPU only.
set -e
cd "$(dirname "$0")/.."
P=paper1-tool-routing/paper/v3.3_acl_2026-12-31
.venv/bin/python -I $P/scripts/make_numbers.py
(cd $P && tectonic -X compile main.tex 2>&1) | grep -E -i "undefined|overfull|error" || echo "no undefined references, overfull boxes or errors"
pdfinfo $P/main.pdf | grep -E "Pages|Author|Title|Creator"
i=1; while [ $i -le 11 ]; do pdftotext -f $i -l $i $P/main.pdf - | grep -E "^(Limitations|References|Ethical Considerations)$|^Conclusion$" | sed "s/^/page $i: /" || true; i=$((i+1)); done
