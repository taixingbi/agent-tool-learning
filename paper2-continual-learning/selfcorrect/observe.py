"""Execute calls (.venv-bfcl).  observe.py run <stem>    -> <stem>_obs.jsonl, what the agent can see
                              observe.py label <stem>  -> <stem>_gold.jsonl, hidden label; for analyze.py only
                              observe.py ids <agent>   -> which items get a recovery attempt"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import envs as E  # noqa: E402

import os; D = Path(os.environ.get("P2_DATA", str((E.ROOT if "E" in globals() else ROOT) / "data/processed/p2")))


def rd(p):
    return [json.loads(x) for x in open(p)]


def main(mode, stem):
    pub = {i["item_id"]: i for i in rd(D / "items_public.jsonl")}
    hid = {i["item_id"]: i for i in rd(D / "items_hidden.jsonl")}
    if mode == "ids":
        gold = {r["key"]: r["ok"] for r in rd(D / f"{stem}_first_gold.jsonl")}
        ver = {r["key"]: r["p_yes"] for r in rd(D / f"{stem}_verify_qwen7b-4bit.jsonl")}
        ids = []
        for r in rd(D / f"{stem}_first_obs.jsonl"):
            s = r["key"] + "|" + json.dumps([r["call"], r["obs"]["status"]] if r["call"] else [None, r["text"]], sort_keys=True)
            if r["obs"]["status"] == "error" or ver[s] < 0.5 or not gold[r["key"]]:
                ids.append(r["key"])
        (D / f"{stem}_recover_ids.json").write_text(json.dumps(ids))
        print(len(ids), "items get a recovery attempt")
        return
    first = {r["key"]: r for r in rd(D / f"{stem.replace('_recover', '_first')}.jsonl")} if stem.endswith("_recover") else {}
    with open(D / f"{stem}_{'obs' if mode == 'run' else 'gold'}.jsonl", "w") as f:
        for r in rd(D / f"{stem}.jsonl"):
            k = r["key"].split("|")[0]
            if mode == "run":
                # a scripted outage counts calls, so the retry continues the same episode; everything else restarts from the saved state
                prior = [first[k]["call"]] if hid[k]["injected"] and first.get(k, {}).get("call") and first[k]["call"]["name"] else []
                f.write(json.dumps({**r, "obs": E.execute(pub[k], hid[k], r["call"], prior)}, ensure_ascii=False) + "\n")
            else:
                gt = E.gold_tool(pub[k], hid[k])
                f.write(json.dumps({"key": r["key"], "ok": E.judge_gold(pub[k], hid[k], r["call"]), "gold_tool": gt}) + "\n")
    print(mode, stem, "done")


if __name__ == "__main__":
    main(*sys.argv[1:3])
