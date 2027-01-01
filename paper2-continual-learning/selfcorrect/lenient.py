"""Post hoc: Granite often wrote its corrected call as JSON inside prose, which a runtime would not execute. Read the first such JSON as the call.
.venv-p2: lenient.py  ->  stage files for the pseudo-agent granite2b-lenient; then observe.py, run.py verify and analyze.py as usual."""
import json
import re
import shutil

import analyze as A

SRC, NEW = "granite2b", "granite2b-lenient"


def embedded(text):
    for m in re.finditer(r"\{", text):
        try:
            o, _ = json.JSONDecoder().raw_decode(text[m.start():])
        except ValueError:
            continue
        if isinstance(o, dict) and isinstance(o.get("name"), str) and isinstance(o.get("arguments"), dict):
            return {"name": o["name"], "arguments": o["arguments"]}
    return None


if __name__ == "__main__":
    for s in ("first", "first_obs", "first_gold", "verify_qwen7b-4bit"):
        shutil.copy(A.D / f"{SRC}_{s}.jsonl", A.D / f"{NEW}_{s}.jsonl")
    shutil.copy(A.D / f"{SRC}_verify_{SRC}.jsonl", A.D / f"{NEW}_verify_{NEW}.jsonl")
    n = 0
    with open(A.D / f"{NEW}_recover.jsonl", "w") as f:
        for r in A.rd(f"{SRC}_recover.jsonl"):
            if r["call"] is None and (c := embedded(r["text"])):
                r["call"], n = c, n + 1
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(n, "calls read from prose")
