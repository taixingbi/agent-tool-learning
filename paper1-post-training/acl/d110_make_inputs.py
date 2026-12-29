"""Paper 1 D-110 Phase B: tokenised SFT inputs for the third model family (OLMo 2 7B Instruct) from the FROZEN D-107 ACL-1
training data (train_std = arm M3 / standard SFT, train_hn = arm M4 / hard-negative SFT; the same 240-item val_dev sample).

  HF_HUB_OFFLINE=1 .venv/bin/python -I paper1-post-training/acl/d110_make_inputs.py

Identical procedure to acl1_make_inputs.py (R_name interface, the model's own chat template via routing.conditions.render,
completion "<tool name or NO_CALL><eot>" supervised, eot = <|endoftext|> for OLMo 2). Writes data/processed/pt/d110/inputs/.
"""
import gzip
import hashlib
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "paper1-tool-routing"))
sys.path.insert(0, str(ROOT / "paper1-post-training/train"))
from routing import conditions as C  # noqa: E402
from pt_make_sft import target  # noqa: E402

A1 = ROOT / "data/processed/pt/acl1"
OUT = ROOT / "data/processed/pt/d110/inputs"
MAXLEN = 3328
TOK, EOT = "data/raw/olmo2_7b_tokenizer", "<|endoftext|>"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    from transformers import AutoTokenizer
    (OUT / "val_olmo").mkdir(parents=True, exist_ok=True)
    load = lambda s: [json.loads(l) for l in open(A1 / f"{s}.jsonl")]  # noqa: E731
    data = {s: load(s) for s in ("train_std", "train_hn", "dev")}
    val = random.Random(106002).sample(data["dev"], 240)               # the D-107 val_dev sample (same seed)
    tok = AutoTokenizer.from_pretrained(str(ROOT / TOK))
    eot = tok.convert_tokens_to_ids(EOT)
    man = {"decision": "D-110", "model": "allenai/OLMo-2-1124-7B-Instruct", "revision": "470b1fba1ae01581f270116362ee4aa1b97f4c84",
           "eot": EOT, "max_len": MAXLEN, "files": {}}

    def rows(items):
        out = []
        for ex in items:
            pid = tok(C.render(tok, ex, "R_name"), add_special_tokens=False)["input_ids"]
            cid = tok(target(ex, "R_name"), add_special_tokens=False)["input_ids"] + [eot]
            assert len(pid) + len(cid) <= MAXLEN, (ex["id"], len(pid))
            out.append({"sample_id": ex["id"], "input_ids": pid + cid, "labels": [-100] * len(pid) + cid})
        return out
    for name, items, path in (("sft_std", data["train_std"], OUT / "sft_std.olmo.jsonl.gz"), ("sft_hn", data["train_hn"], OUT / "sft_hn.olmo.jsonl.gz"),
                              ("val_dev", val, OUT / "val_olmo" / "val_dev.jsonl.gz")):
        rs = rows(items)
        with gzip.GzipFile(path, "wb", mtime=0) as f:
            for r in rs:
                f.write((json.dumps(r) + "\n").encode())
        L = [len(r["input_ids"]) for r in rs]
        man["files"][str(path.relative_to(ROOT))] = {"rows": len(rs), "tokens_total": sum(L), "mean_len": round(sum(L) / len(L), 1),
                                                     "max_len": max(L), "sha256": sha(path)}
    ex0 = data["train_std"][0]
    man["render_example_head"] = C.render(tok, ex0, "R_name")[:160]
    (ROOT / "data/manifests/derived/pt_d110_inputs.json").write_text(json.dumps(man, indent=1) + "\n")
    print(json.dumps(man, indent=1))


if __name__ == "__main__":
    main()
