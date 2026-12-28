"""Paper 1 ACL extension / ACL-1 (D-106): tokenised SFT / GRPO inputs from the ACL-1 data, for Qwen2.5 and Granite 3.1.

  HF_HUB_OFFLINE=1 .venv/bin/python -I paper1-post-training/acl/acl1_make_inputs.py

Same R_name interface as N2 (pt_n2_make_inputs.py), each model's own chat template (routing.conditions.render):
completion "<tool name or NO_CALL><eot>" supervised, eot = <|im_end|> (Qwen) / <|end_of_text|> (Granite).
Max length 3,328 (the longest K = 100 Granite prompt is 3,074 tokens). Training order is the file order
(the trainer shuffles with its seed). Writes data/processed/pt/acl1/inputs/ and data/manifests/derived/pt_acl1_inputs.json.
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
OUT = A1 / "inputs"
MAXLEN = 3328
MODELS = {"qwen": ("data/raw/qwen25_1p5b_tokenizer", "<|im_end|>", "Qwen/Qwen2.5-1.5B-Instruct", "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"),
          "granite": ("data/raw/granite31_2b_tokenizer", "<|end_of_text|>", "ibm-granite/granite-3.1-2b-instruct",
                      "bbc2aed595bd38bd770263dc3ab831db9794441d")}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    from transformers import AutoTokenizer
    OUT.mkdir(parents=True, exist_ok=True)
    load = lambda s: [json.loads(l) for l in open(A1 / f"{s}.jsonl")]  # noqa: E731
    data = {s: load(s) for s in ("train_std", "train_hn", "grpo_pool_hn", "dev")}
    val = random.Random(106002).sample(data["dev"], 240)
    man = {"decision": "D-106", "max_len": MAXLEN, "models": {}}
    for m, (tp, eot_s, repo, rev) in MODELS.items():
        tok = AutoTokenizer.from_pretrained(str(ROOT / tp))
        eot = tok.convert_tokens_to_ids(eot_s)

        def rows(items):
            out = []
            for ex in items:
                pid = tok(C.render(tok, ex, "R_name"), add_special_tokens=False)["input_ids"]
                cid = tok(target(ex, "R_name"), add_special_tokens=False)["input_ids"] + [eot]
                assert len(pid) + len(cid) <= MAXLEN, (m, ex["id"], len(pid))
                out.append({"sample_id": ex["id"], "input_ids": pid + cid, "labels": [-100] * len(pid) + cid})
            return out
        mm = {"repo": repo, "revision": rev, "eot": eot_s, "files": {}}
        for name, items in (("sft_std", data["train_std"]), ("sft_hn", data["train_hn"]), ("val_dev", val)):
            rs = rows(items)
            p = OUT / f"{name}.{m}.jsonl.gz"
            with gzip.GzipFile(p, "wb", mtime=0) as f:          # mtime 0: byte-reproducible
                for r in rs:
                    f.write((json.dumps(r) + "\n").encode())
            L = [len(r["input_ids"]) for r in rs]
            mm["files"][p.name] = {"rows": len(rs), "tokens_total": sum(L), "mean_len": round(sum(L) / len(L), 1), "max_len": max(L), "sha256": sha(p)}
        gp = OUT / f"grpo_pool_hn.{m}.jsonl"
        with open(gp, "w") as f:
            for ex in data["grpo_pool_hn"]:
                f.write(json.dumps({"id": ex["id"], "prompt": C.render(tok, ex, "R_name"), "candidates": ex["candidates"], "gold": ex["gold"],
                                    "label": ex["label"], "cond": "R_name", "track": ex["track"], "k": ex["k"]}) + "\n")
        mm["files"][gp.name] = {"prompts": len(data["grpo_pool_hn"]), "sha256": sha(gp)}
        man["models"][m] = mm
    (ROOT / "data/manifests/derived/pt_acl1_inputs.json").write_text(json.dumps(man, indent=1) + "\n")
    print(json.dumps(man, indent=1))


if __name__ == "__main__":
    main()
