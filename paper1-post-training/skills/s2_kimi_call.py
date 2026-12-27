"""S2 pilot (D-099): ONE Kimi K3.1 call (Bedrock, research-user profile) with a file-locked cost ledger and hard cap.

  <bedrock-runtime venv>/bin/python paper1-post-training/skills/s2_kimi_call.py --request req.json --response resp.json --cap-usd 25

Standard library + bedrock_runtime.client.converse (via s1c_kimi.converse). The request JSON has {kind, label, system,
user}. Before sending, the ledger (results/S2_bedrock_ledger.json) must show total + reserve <= cap; the reserve of
in-flight calls is held in the ledger, so parallel calls cannot cross the cap. Kimi K3 list prices are a PROXY for
K3.1 (estimate, not billing). The full prompt / reply is appended to data/processed/pt/s2/kimi_history.jsonl
(gitignored); the ledger holds tokens and cost only.
"""
import argparse
import fcntl
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1c_kimi as K  # noqa: E402  (stdlib; Bedrock client imported lazily)

ROOT = Path(__file__).resolve().parents[2]
LEDGER = ROOT / "results/S2_bedrock_ledger.json"
HIST = ROOT / "data/processed/pt/s2/kimi_history.jsonl"
RESERVE = 0.25   # USD held per in-flight call (largest expected S2 call is ~ $0.15)


def locked(fn):
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with open(str(LEDGER) + ".lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        d = json.loads(LEDGER.read_text()) if LEDGER.exists() else {
            "price_usd_per_mtok": K.PRICE, "price_source": "Kimi K3 list price (AWS Price List API, us-east-1) as a proxy for K3.1; estimate, not billing",
            "total_usd": 0.0, "reserved_usd": 0.0, "calls": [], "by_kind": {}}
        out = fn(d)
        LEDGER.write_text(json.dumps(d, indent=1) + "\n")
        fcntl.flock(lk, fcntl.LOCK_UN)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--request", required=True)
    ap.add_argument("--response", required=True)
    ap.add_argument("--cap-usd", type=float, required=True)
    a = ap.parse_args()
    req = json.load(open(a.request))

    def reserve(d):
        if d["total_usd"] + d["reserved_usd"] + RESERVE > a.cap_usd:
            return False
        d["reserved_usd"] = round(d["reserved_usd"] + RESERVE, 6)
        return True
    if not locked(reserve):
        json.dump({"ok": False, "error_type": "budget_stop"}, open(a.response, "w"))
        return 3
    t0 = time.time()
    res = K.converse(K.MODEL, [{"role": "user", "content": req["user"]}], system=req["system"], max_tokens=8192, region=K.REGION,
                     profile=K.PROFILE, max_attempts=6, backoff_s=2.0, backoff_max_s=60.0, read_timeout=300)
    cost = ((res.input_tokens or 0) * K.PRICE["input"] + (res.output_tokens or 0) * K.PRICE["output"]
            + (res.cache_read_input_tokens or 0) * K.PRICE["cache_read"] + (res.cache_write_input_tokens or 0) * K.PRICE["cache_write"]) / 1e6

    def settle(d):
        d["reserved_usd"] = round(max(0.0, d["reserved_usd"] - RESERVE), 6)
        d["total_usd"] = round(d["total_usd"] + cost, 6)
        d["calls"].append({"kind": req["kind"], "label": req.get("label"), "ok": res.ok, "attempts": res.attempts, "error_type": res.error_type,
                           "input_tokens": res.input_tokens, "cache_write": res.cache_write_input_tokens, "cache_read": res.cache_read_input_tokens,
                           "output_tokens": res.output_tokens, "cost_usd": round(cost, 6), "latency_s": round(time.time() - t0, 2),
                           "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
        b = d["by_kind"].setdefault(req["kind"], {"calls": 0, "cost_usd": 0.0})
        b["calls"] += 1
        b["cost_usd"] = round(b["cost_usd"] + cost, 6)
    locked(settle)
    HIST.parent.mkdir(parents=True, exist_ok=True)
    with open(HIST, "a") as f:
        f.write(json.dumps({"kind": req["kind"], "label": req.get("label"), "system": req["system"], "user": req["user"], "ok": res.ok,
                            "text": res.text, "reasoning_chars": len(res.reasoning_text or ""), "cost_usd": round(cost, 6), "ts": time.time()}) + "\n")
    json.dump({"ok": res.ok, "text": res.text, "error_type": res.error_type, "cost_usd": round(cost, 6)}, open(a.response, "w"))
    return 0 if res.ok else 2


if __name__ == "__main__":
    sys.exit(main())
