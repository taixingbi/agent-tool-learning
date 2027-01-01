"""Granite sometimes writes its call as JSON inside prose. Read the first such JSON as the call, in place, and mark the row.   lenient.py FOLDER STEM"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "selfcorrect"))
from lenient import embedded  # noqa: E402

p = Path(sys.argv[1]) / f"{sys.argv[2]}.jsonl"
rows, n = [json.loads(x) for x in open(p)], 0
for r in rows:
    if r["call"] is None and (c := embedded(r["text"])):
        r["call"], r["lenient"], n = c, True, n + 1
p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
print(p.name, n, "calls read from prose")
