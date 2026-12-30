"""Paper 1 D-113: tokenised SFT inputs for the matched arms (procedure of acl1_make_inputs.py, unchanged) and the E3 neutral-request file.
  HF_HUB_OFFLINE=1 .venv/bin/python -I paper1-post-training/acl/d113_make_inputs.py [qwen|granite]   (no argument: both, in parallel)"""
import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import acl1_make_inputs as A1  # noqa: E402  (MODELS, MAXLEN, sha, render path set-up)
from routing import conditions as C  # noqa: E402
from pt_make_sft import target  # noqa: E402

D = ROOT / "data/processed/pt/d113"
OUT = D / "inputs"
NEUTRAL = "Please help me with this."


def one(args):
    m, arm = args
    from transformers import AutoTokenizer
    tp, eot_s, repo, rev = A1.MODELS[m]
    tok = AutoTokenizer.from_pretrained(str(ROOT / tp))
    eot = tok.convert_tokens_to_ids(eot_s)
    p = OUT / f"sft_{arm}.{m}.jsonl.gz"
    L = []
    with gzip.GzipFile(p, "wb", mtime=0) as f:
        for line in open(D / f"train_{arm}.jsonl"):
            ex = json.loads(line)
            pid = tok(C.render(tok, ex, "R_name"), add_special_tokens=False)["input_ids"]
            cid = tok(target(ex, "R_name"), add_special_tokens=False)["input_ids"] + [eot]
            assert len(pid) + len(cid) <= A1.MAXLEN, (m, ex["id"], len(pid))
            f.write((json.dumps({"sample_id": ex["id"], "input_ids": pid + cid, "labels": [-100] * len(pid) + cid}) + "\n").encode())
            L.append(len(pid) + len(cid))
    return f"{arm}.{m}", {"rows": len(L), "tokens_total": sum(L), "mean_len": round(sum(L) / len(L), 1), "max_len": max(L), "sha256": A1.sha(p), "repo": repo, "revision": rev}


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    ms = sys.argv[1:] or list(A1.MODELS)
    with ProcessPoolExecutor(6) as ex:
        man = dict(ex.map(one, [(m, a) for m in ms for a in ("s3", "s4", "s5")]))
    n = 0
    with open(D / "neutral.jsonl", "w") as f:      # E3: ACL-8 cal lists (development data) with an uninformative request
        for line in open(ROOT / "data/processed/pt/acl8/cal.jsonl"):
            e = json.loads(line)
            f.write(json.dumps(dict(e, id="neutral." + e["id"], request=NEUTRAL)) + "\n")
            n += 1
    out = {"decision": "D-113", "files": man, "neutral": {"items": n, "request": NEUTRAL, "sha256": A1.sha(D / "neutral.jsonl")}}
    (ROOT / "data/manifests/derived/pt_d113_inputs.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
