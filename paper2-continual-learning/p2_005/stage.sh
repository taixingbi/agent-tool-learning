#!/bin/sh
# One set after its model stage: execute and label, then the same for calls without empty optional fields.   stage.sh dev|ev
cd "$(dirname "$0")/../.." || exit 1
export P2_004=$PWD/data/processed/p2_005
T=paper2-continual-learning; PY=.venv-p2/bin/python
$PY - "$1" <<'P' || exit 1
import json, sys
sys.path.insert(0, "paper2-continual-learning/p2_004")
import clean as C
d, s = sys.argv[1], "qwen7b-4bit_mem"
it = {i["item_id"]: i for i in C.G.rd(d, "items_public")}
(C.G.DATA / d / f"{s}_clean.jsonl").write_text("".join(json.dumps({**r, "call": C.clean(r["call"], it[r["key"].split("|")[0]]["tools"])}, ensure_ascii=False) + "\n" for r in C.G.rd(d, s)))
P
sh $T/p2_004/observe.sh "$1" qwen7b-4bit_mem qwen7b-4bit_mem_clean
