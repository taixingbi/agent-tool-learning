"""Paper 1 D-113: build the LOCAL anonymized reproduction bundle (nothing is uploaded).

  .venv/bin/python -I scripts/d113/make_bundle.py [--out data/processed/release/d113_bundle]

Contents: analysis code, stripped items (ids, labels, list type, gold ids; no request or tool text), scored model outputs without raw text,
stored results, preregistration. The build stops if any file still contains an identifying string.
"""
import argparse
import hashlib
import json
import re
import shutil
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A = "paper1-post-training/acl/"
CODE = [A + f for f in ("acl2_analyze.py", "acl5_analyze.py", "acl6_analyze.py", "d110_analyze.py", "d113_analyze.py", "d113_clean.py", "d113_common.py", "d113_train_build.py",
                        "d113_acl9_build.py", "d113_shortcut_audit.py", "d113_pair_audit.py", "d113_contamination.py")]
RESULTS = ["results/" + f for f in ("D113_analysis.json", "D113_clean_analysis.json", "D113_contamination.json", "D110_contamination.json", "D113_ai_labels.json", "D113_shortcut_audit.json", "D113_pair_audit.json")]
REPORTS = ["reports/D113_preregistration.md", "reports/D113_preregistration_amendments.md", "reports/D113_dataset_shortcut_audit.md"]
P = "data/processed/pt/"
ITEMS = [P + f for f in ("acl8/cal.jsonl", "acl9/holdout.jsonl", "acl7/holdout.jsonl", "acl7/cal.jsonl", "d110/apibank_test.jsonl", "d110/apibank_cal.jsonl")]
TRAIN = [P + f"d113/train_{s}.jsonl" for s in ("s3", "s4", "s5")]
DROP_ROW = {"raw", "alias", "latency_a", "provisional"}
SCRUB = [(r"/Volumes/kingston/[^\s\"')]*", "<path>"), (r"/Users/[^\s\"')]*", "<path>"), (r"/home/[^\s\"')]*", "<path>"), (r"gpu-node-[12]", "gpu-node"), (r"grpo-tool-calling", "project"), (r"taixingbi/agent-tool-(?:learning|lab)", "anonymous/repo")]
IDENT = re.compile(r"taixing|bitaihang|kingston|/Users/|/home/|gpu-node-\d|grpo-tool-calling|agent-tool-(?:learning|lab)|platform7|github\.com/|hf_[A-Za-z0-9]{20}|AKIA[0-9A-Z]{12}|ssh |@gmail", re.I)

REPRO = '''"""Recompute every D-113 contrast from the stored outputs and compare it with the stored analysis. CPU only, numpy only, about 5 minutes on 6 cores.
  python reproduce.py            # exit code 0 = every number matches
"""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parent
sys.path.insert(0, str(R / "paper1-post-training/acl"))
import acl6_analyze as A6, d110_analyze as D10, d113_analyze as A
D10.B, D10.SEED = A.B, A.SEED
PT = R / "data/processed/pt"
load = lambda f: json.loads((R / "results" / f).read_text())
def cmp(a, b, p=""):
    if isinstance(a, dict): return [x for k in sorted(set(a) | set(b)) for x in (cmp(a[k], b[k], f"{p}/{k}") if k in a and k in b else [f"{p}/{k} missing"])]
    if isinstance(a, list): return [x for i, (u, v) in enumerate(zip(a, b)) for x in cmp(u, v, f"{p}/{i}")] + ([p + " length"] if len(a) != len(b) else [])
    if isinstance(a, (int, float)) and not isinstance(a, bool): return [] if a == b or (a != a and b != b) or abs(a - b) <= 2e-3 else [f"{p}: {a} vs {b}"]
    return [] if a == b else [f"{p}: {a} vs {b}"]
def count(a): return sum(map(count, a.values())) if isinstance(a, dict) else sum(map(count, a)) if isinstance(a, list) else 1
def job(d, f):
    cal = {e["id"]: e for e in A6.rows(PT / "acl8/cal.jsonl")}
    if d in ("acl7", "apibank"):
        ds, items = d, D10.load_cfg(d)[1]
    else:
        ex = set(load("D113_contamination.json")["sets"]["acl9"]["excluded_pids"]); out = set() if d == "acl9" else set(load("D113_ai_labels.json")["drop"][d])
        ds, items = "acl9", {e["id"]: e for e in A6.rows(PT / "acl9/holdout.jsonl") if e["provenance"]["pid"] not in ex and e["id"] not in out}
    return json.loads(json.dumps(A.analyze(f, ds, A.load(f, ds), items, cal), default=float))
def main():
    S, C = load("D113_analysis.json"), load("D113_clean_analysis.json")
    with ProcessPoolExecutor(min(6, os.cpu_count() or 1)) as T:
        J = {(d, f): T.submit(job, d, f) for f in A.ARMS for d in ("acl9", "strict", "conservative", "acl7", "apibank")}
        got = {k: v.result() for k, v in J.items()}
    bad, n = [], 0
    for (d, f), r in got.items():
        want = S["acl9"][f] if d == "acl9" else C[d][f] if d in ("strict", "conservative") else S["spent"][d][f]
        n += count(want); bad += cmp(want, r, f"{d}/{f}")
    reg = json.loads(json.dumps(A.registered({f: got["acl9", f] for f in A.ARMS}), default=float)); n += count(reg); bad += cmp(S["registered"], reg, "registered")
    for t in ("s3", "s4", "s5"):
        c = {}
        for e in map(json.loads, open(PT / f"d113/train_{t}.jsonl")): c[e["label"], e["list_type"]] = c.get((e["label"], e["list_type"]), 0) + 1
        print("training lists", t, dict(sorted(c.items())))
    print(f"{n} stored values compared, {len(bad)} differ; decision: {reg['decision']}"); print("\\n".join(bad[:20]))
    return bool(bad)
if __name__ == "__main__": sys.exit(main())
'''
README = '''# Reproduction bundle: candidate-list shortcut intervention

    python -m pip install numpy && python reproduce.py

recomputes every contrast of the controlled experiment from stored model outputs and compares it with `results/`.

- `paper1-post-training/acl/`: analysis and data-construction code. Construction needs the public sources and an embedding model, so it is included to be read, not run here.
- `data/`: items **without request or tool text** (ids, labels, list type, list length, gold ids). Sources and licences: xLAM/APIGen (CC BY 4.0), When2Call (CC BY 4.0), Glaive (Apache-2.0), API-Bank (MIT).
- `results/`: stored analyses and scored model outputs. Raw generations were removed; the scored outcome of each is kept.
- `reports/`: preregistration, its amendment, and the dataset audit.
- Not included: model weights, and the results that do not belong to this experiment.
- `results/D113_ai_labels.json` holds labels from an AI reader. It is not human validation.
'''


def scrub(t):
    for a, b in SCRUB:
        t = re.sub(a, b, t)
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/processed/release/d113_bundle")
    out = (ROOT / ap.parse_args().out).resolve()
    assert out.is_relative_to(ROOT / "data/processed/release")
    if out.exists():
        shutil.rmtree(out)

    def put(rel, text):
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        (out / rel).write_text(text)
    for f in CODE + RESULTS + REPORTS:
        put(f, scrub((ROOT / f).read_text()))
    for f in ITEMS + TRAIN:
        rows = []
        for e in map(json.loads, open(ROOT / f)):
            k = {x: e[x] for x in ("id", "split", "track", "subtype", "gold", "label", "k", "partition") if x in e}
            pv = e.get("provenance", {})
            k["provenance"] = {x: pv[x] for x in ("pid", "flag_ambiguous", "nocall_kind", "source") if x in pv}
            if f in TRAIN:
                k["list_type"] = e["subtype"]
            rows.append(json.dumps(k))
        put(f, "\n".join(rows) + "\n")
    for d in ("d113", "d110"):
        for p in sorted((ROOT / "results/pt_runs" / d).rglob("*.jsonl")):
            if d == "d110" and (p.parent.name == "invalid_A3" or not re.search(r"\.(t4_q|t4_g|t6_q|t6_g|[qg]_m[34](s43)?)\.R_name\.", p.name)):
                continue
            put(str(p.relative_to(ROOT)), "".join(json.dumps({k: v for k, v in json.loads(l).items() if k not in DROP_ROW}) + "\n" for l in open(p)))
    put("reproduce.py", REPRO)
    put("README.md", README)
    bad = [(str(p.relative_to(out)), m[0]) for p in out.rglob("*") if p.is_file() for m in [IDENT.search(p.read_text())] if m]
    if bad:
        raise SystemExit(f"identifying strings remain: {bad[:20]}")
    man = {str(p.relative_to(out)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.rglob("*")) if p.is_file()}
    put("SHA256SUMS", "".join(f"{h}  {f}\n" for f, h in man.items()))

    def anon(t):
        t.uid = t.gid = t.mtime = 0
        t.uname = t.gname = ""
        return t
    tar = out.with_suffix(".tar")
    with tarfile.open(tar, "w") as z:
        z.add(out, arcname="bundle", filter=anon)
    print(f"{len(man)} files, {tar.stat().st_size / 1e6:.1f} MB, sha256 {hashlib.sha256(tar.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
