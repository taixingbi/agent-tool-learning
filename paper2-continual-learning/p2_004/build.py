"""Requests for P2-004 (.venv-bfcl) -> data/processed/p2_004/{s2,s3,s4}/items_{public,hidden}.jsonl and results/P2_004_items_<set>.json      build.py s2|s3|s4

s2  the 271 requests of P2-003's second set that Mistral answered; copied unchanged. Qwen 7B never saw them.
s3  new requests, weighted towards families where 7B gets parameters wrong, plus other families so that detection has right calls and no-call cases.
s4  later set for experience reuse: unseen templates (t3 of the core families), two unseen families (X1, D3) and new values of earlier templates.
The `support` domain and every sealed Paper 1 set stay untouched. Exact earlier requests are removed."""
import json
import os
import sys
from pathlib import Path

if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable, *sys.argv])
P2 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P2 / "p2_002"))
import build as B  # noqa: E402

DATA = P2.parent / "data/processed"
OUT = DATA / "p2_004"
EX, OR = "p4h_train", "p4h_dev"
# (family, templates, requests per template[, split of the expenses or orders domain])
PLAN = {
    "s3": [("B3_relative_date_event", (0, 1, 2), 18), ("B5_email_filter_extraction", (0, 1, 2), 14), ("H2_redundant_avoidance", (1,), 12), ("B4_metric_entity_resolution", (0, 1, 2), 10), ("B2_arithmetic", (0, 2), 7),
           ("F3_optional_missing", (0, 1), 7), ("D2_metrics_vs_logs", (0,), 8), ("F1_default_params", (0, 2), 6), ("A2_incident_lookup", (0, 1), 3), ("G3_missing_record", (0, 1), 3), ("G2_invalid_arg_recovery", (0,), 4),
           ("E2_no_suitable_tool", (0, 1, 2), 5), ("F2_required_missing", (0,), 8),
           *[(f, (0, 1, 2, 3), n, EX) for f, n in (("H03_date_count", 10), ("H04_aggregate_period", 8), ("H08_unit_write", 4), ("H07_tz_write", 3), ("H01_id_lookup", 2), ("H12_read_not_write", 4), ("H09_clarify_missing", 4), ("H13_no_tool_context", 4))],
           *[(f, (0, 1), n, OR) for f, n in (("H03_date_count", 10), ("H04_aggregate_period", 4), ("H08_unit_write", 12), ("H07_tz_write", 6), ("H01_id_lookup", 2), ("H12_read_not_write", 4), ("H09_clarify_missing", 4), ("H13_no_tool_context", 4))]],
    "s4": [("A2_incident_lookup", (3,), 6), ("B2_arithmetic", (3,), 10), ("B3_relative_date_event", (3,), 20), ("B4_metric_entity_resolution", (3,), 14), ("B5_email_filter_extraction", (3,), 20), ("F3_optional_missing", (3,), 8),
           ("G2_invalid_arg_recovery", (3,), 6), ("G3_missing_record", (3,), 6), ("E2_no_suitable_tool", (3,), 6), ("X1_timezone_answer", (0, 1, 2, 3), 7), ("D3_calendar_read_vs_write", (0, 2, 3), 9),
           ("B3_relative_date_event", (0, 1, 2), 7), ("B5_email_filter_extraction", (0, 1, 2), 7), ("H2_redundant_avoidance", (1,), 8), ("B4_metric_entity_resolution", (0, 1, 2), 4), ("F3_optional_missing", (0, 1), 4),
           *[(f, (0, 1, 2, 3), n, EX) for f, n in (("H03_date_count", 6), ("H08_unit_write", 2), ("H07_tz_write", 2), ("H01_id_lookup", 2), ("H12_read_not_write", 2), ("H09_clarify_missing", 2), ("H13_no_tool_context", 2))],
           *[(f, (0, 1), n, OR) for f, n in (("H03_date_count", 6), ("H08_unit_write", 7), ("H07_tz_write", 3), ("H01_id_lookup", 2), ("H12_read_not_write", 2), ("H09_clarify_missing", 2), ("H13_no_tool_context", 2))]]}
SEED = {"s3": 50001, "s4": 60001}
EARLIER = {"s3": ("p2_002", "p2_003/new"), "s4": ("p2_002", "p2_003/new", "p2_004/s3")}


def earlier(which):
    return [DATA / e / "items_public.jsonl" for e in EARLIER[which]]


def tasks(which):
    from src.environment.p4h_families import make_task as mh
    from src.environment.taskgen import make_task as mk
    old = B.B.old_prompts() | {json.loads(x)["messages"][-1]["content"].strip().lower() for f in (B.B.OUT / "items_public.jsonl", *earlier(which)) for x in open(f)}
    for f, tp, n, *dom in PLAN[which]:
        for t in tp:
            got = 0
            for i in range(60):
                x = mh(f, t, dom[0], i, SEED[which]) if dom else mk(f, t, "p2_004" + which, i, SEED[which])
                s, k = x["hidden"]["oracle"]["steps"], x["prompt"].strip().lower()
                if f == "G2_invalid_arg_recovery":
                    x["hidden"]["oracle"]["steps"] = s[-1:]
                elif len(s) > 1:
                    continue
                if k in old:
                    continue
                old.add(k)
                yield x, "orders" if dom == [OR] else "fresh"
                got += 1
                if got == n:
                    break


def s2():
    src, out = DATA / "p2_003/new", OUT / "s2"
    out.mkdir(parents=True, exist_ok=True)
    keep = set(json.loads((src / "answered.json").read_text()))
    for n in ("items_public", "items_hidden", "mistral24b-4bit_first", "mistral24b-4bit_first_obs", "mistral24b-4bit_first_gold", "qwen1.5b_first", "qwen1.5b_first_obs", "qwen1.5b_first_gold", "qwen1.5b_wrongparams"):
        rows = [x for x in open(src / f"{n}.jsonl") if (r := json.loads(x)).get("item_id", r.get("key")) in keep]
        (out / f"{n}.jsonl").write_text("".join(rows))
        print(n, len(rows))


if __name__ == "__main__":
    w = sys.argv[1]
    if w == "s2":
        s2()
    else:
        B.OUT, B.SEED, B.TAG, B.MANIFEST, B.N_LISTS, B.MIN_IN, B.EARLIER = OUT / w, SEED[w], "p2_004", f"P2_004_items_{w}.json", 12, 4, tuple(earlier(w))
        B.tasks = lambda: tasks(w)
        B.main()
