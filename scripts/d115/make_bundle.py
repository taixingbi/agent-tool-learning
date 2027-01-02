"""Paper 1 D-115: build the LOCAL anonymized archive for manuscript v3.3 (nothing is uploaded). Supersedes scripts/d113/make_bundle.py.

  .venv/bin/python -I scripts/d115/make_bundle.py      # -> data/processed/release/d115_bundle{,.tar}

New against the D-113 bundle: the second Granite seed (D-114), the D-115 audits, training and evaluation code with configs and pinned versions, licences,
and everything needed to regenerate each table, number and figure of the paper. Taken out: the AI label file, because the blinded human check is still
open. The review folder (key, packet, AI files) is never opened. The build stops if a file contains an identifying string or a forbidden name.
"""
import ast
import hashlib
import json
import re
import shutil
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data/processed/release/d115_bundle"
A, P, PAPER = "paper1-post-training/acl/", "data/processed/pt/", "paper1-tool-routing/paper/v3.3_acl_2026-12-31/"
RUN = [A + f for f in ("acl2_analyze.py", "acl5_analyze.py", "acl6_analyze.py", "d110_analyze.py", "d113_analyze.py", "d114_analyze.py", "d115_tool_clusters.py")]
READ = [A + f for f in ("acl1_build.py", "d110_acl7_build.py", "d110_apibank_build.py", "d110_contamination.py", "d111_acl8_build.py", "d111_analyze.py", "d112_flips.py", "d112_intervals.py", "d112_posthoc.py", "d113_common.py", "d113_train_build.py",
                        "d113_acl9_build.py", "d113_make_inputs.py", "d113_shortcut_audit.py", "d113_pair_audit.py", "d113_contamination.py", "d113_clean.py", "d115_audit.py", "d115_public_audit.py")]
TRAIN_CODE = ["src/training/sft_train.py", "paper1-post-training/train/grpo_routing.py", "paper1-post-training/eval/pt_eval.py", "scripts/gpu/acl_train.sh", "scripts/gpu/d110_train.sh", "scripts/gpu/d110_fullft.sh", "scripts/gpu/d111_grpo.sh",
              "scripts/gpu/d111_merge.sh", "scripts/gpu/d113_train.sh", "scripts/d113/eval.sh", "scripts/d114/eval.sh"]
CONFIGS = ["paper1-post-training/configs/" + f for f in ("acl1_sft_qwen.yaml", "acl1_sft_granite.yaml", "d110_sft_olmo.yaml", "d111_grpo_r0.yaml", "d111_grpo_r1.yaml", "d111_grpo_r1b.yaml")]
RESULTS = ["results/" + f for f in ("ACL2_analysis.json", "ACL4_tables.md", "ACL6_analysis.json", "ACL6_contamination.json", "ACL6_gepa_runs.json", "ACL6_window_acl6_w1.json", "D110_analysis.json", "D110_contamination.json", "D110_phasec.json", "D111_analysis.json",
                                    "D112_posthoc.json", "D112_intervals.json", "D112_flips.json", "D113_analysis.json", "D113_clean_analysis.json", "D113_contamination.json", "D113_shortcut_audit.json", "D113_pair_audit.json", "D114_analysis.json",
                                    "D115_audit.json", "D115_tool_clusters.json", "D115_public_audit.json")] + ["data/manifests/derived/pt_acl6.json", "data/manifests/derived/pt_d113_train.json"]
REPORTS = ["reports/" + f for f in ("D110_preregistration.md", "D111_preregistration.md", "D113_preregistration.md", "D113_preregistration_amendments.md", "D114_preregistration.md", "D114_preregistration_amendments.md", "D113_dataset_shortcut_audit.md")] + ["reports/ACL6_preregistration.md"]
PAPER_FILES = [PAPER + "scripts/make_numbers.py", PAPER + "scripts/make_figures.py"]
PINS = ["requirements-cpu.txt", "requirements-gpu.lock"]
ITEMS = [P + f for f in ("acl8/cal.jsonl", "acl9/holdout.jsonl", "acl7/holdout.jsonl", "acl7/cal.jsonl", "d110/apibank_test.jsonl", "d110/apibank_cal.jsonl")]
TRAIN = [P + f"d113/train_{s}.jsonl" for s in ("s3", "s4", "s5")] + [P + "acl1/train_std.jsonl", P + "acl1/train_hn.jsonl"]
DROP_ROW = {"raw", "alias", "latency_a", "provisional"}
FORBIDDEN = re.compile(r"(^|/)(key\.json|ai_[^/]*|packet[^/]*|D113_ai_[^/]*)$")
SCRUB = [(r"/Volumes/kingston/[^\s\"')]*", "<path>"), (r"/Users/[^\s\"')]*", "<path>"), (r"/home/[^\s\"')]*", "<path>"), (r"gpu-node-?[12]?", "gpu-host"), (r"grpo-tool-calling", "project"), (r"taixingbi/agent-tool-(?:learning|lab)", "anonymous/repo")]
IDENT = re.compile(r"taixing|taihang|kingston|/Users/|/home/|gpu-node|grpo-tool-calling|agent-tool-(?:learning|lab)|platform7|github\.com/(?!ShishirPatil|AlibabaResearch|HowieHwong|huggingface|vllm)|hf_[A-Za-z0-9]{20}|AKIA[0-9A-Z]{12}|751605536513|\bssh [^-]|@gmail|(?<![=\d.])(?:\d{1,3}\.){3}\d{1,3}\b(?<!127\.0\.0\.1)(?<!0\.0\.0\.0)", re.I)
DIRS = ["", "scripts", "paper1-tool-routing", "paper1-tool-routing/scripts", "paper1-post-training/data", "paper1-post-training/benchmark", "paper1-post-training/acl", "paper1-post-training/eval", "paper1-post-training/train"]

REPRO = r'''"""Recompute the paper's intervention results from stored model outputs, and regenerate every number and table. CPU only.

  python reproduce.py --quick     # numbers and tables, byte for byte; test-tool clustering (about 1 minute)
  python reproduce.py             # the same, plus every registered and secondary contrast of both intervention studies (about 5 minutes on 6 cores)
Exit code 0 = everything matches. Figures need matplotlib: python <paper dir>/scripts/make_figures.py
"""
import hashlib, json, math, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parent
sys.path.insert(0, str(R / "paper1-post-training/acl"))
import acl6_analyze as A6, d110_analyze as D10, d113_analyze as A, d114_analyze as B
PT = R / "data/processed/pt"
load = lambda f: json.loads((R / "results" / f).read_text())
js = lambda x: json.loads(json.dumps(x, default=float))
def cmp(a, b, p=""):
    if isinstance(a, dict) and isinstance(b, dict): return [x for k in sorted(set(a) | set(b)) for x in (cmp(a[k], b[k], f"{p}/{k}") if k in a and k in b else [f"{p}/{k} missing"])]
    if isinstance(a, list) and isinstance(b, list): return [x for i, (u, v) in enumerate(zip(a, b)) for x in cmp(u, v, f"{p}/{i}")] + ([p + " length"] if len(a) != len(b) else [])
    if all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (a, b)): return [] if a == b or (a != a and b != b) or abs(a - b) <= 2e-3 else [f"{p}: {a} vs {b}"]
    return [] if a == b else [f"{p}: {a} vs {b}"]
def count(a): return sum(map(count, a.values())) if isinstance(a, dict) else sum(map(count, a)) if isinstance(a, list) else 1
def first(ds, fam):
    D10.B, D10.SEED = A.B, A.SEED
    cal = {e["id"]: e for e in A6.rows(PT / "acl8/cal.jsonl")}
    if ds == "acl9":
        ex = set(load("D113_contamination.json")["sets"]["acl9"]["excluded_pids"])
        items = {e["id"]: e for e in A6.rows(PT / "acl9/holdout.jsonl") if e["provenance"]["pid"] not in ex}
    else: items = D10.load_cfg(ds)[1]
    return js(A.analyze(fam, ds, A.load(fam, ds), items, cal))
def second(ds, view): return js(B.job((ds, view, False))[2])
def main():
    quick, n, bad = "--quick" in sys.argv, 0, []
    gen = next((R / "paper1-tool-routing/paper").iterdir()) / "generated"
    before = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in gen.glob("*.tex")}
    subprocess.run([sys.executable, "-I", str(gen.parent / "scripts/make_numbers.py")], check=True)
    after = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in gen.glob("*.tex")}
    diff = [k for k in sorted(set(before) | set(after)) if before.get(k) != after.get(k)]
    print(f"paper numbers and tables: {len(after)} files regenerated, {len(diff)} differ", diff); bad += diff
    want = load("D115_tool_clusters.json")
    subprocess.run([sys.executable, "-I", str(R / "paper1-post-training/acl/d115_tool_clusters.py")], check=True, stdout=subprocess.DEVNULL)
    d = cmp(want, load("D115_tool_clusters.json")); n += count(want); bad += d
    print(f"resampling by gold tool: {count(want)} values, {len(d)} differ")
    if not quick:
        S, T = load("D113_analysis.json"), load("D114_analysis.json")
        with ProcessPoolExecutor(min(6, os.cpu_count() or 1)) as X:
            J = {("first", d_, f): X.submit(first, d_, f) for d_ in ("acl9", "acl7", "apibank") for f in A.ARMS} | {("second", d_, v): X.submit(second, d_, v) for d_ in B.SETS for v in ("seed43", "both_seeds")}
            got = {k: v.result() for k, v in J.items()}
        for (w, d_, v), r in got.items():
            want = (S["acl9"][v] if d_ == "acl9" else S["spent"][d_][v]) if w == "first" else T[v][d_]
            e = cmp(want, r, f"{w}/{d_}/{v}"); n += count(want); bad += e
            print(f"  {w} study, {d_}, {v}: {count(want)} values, {len(e)} differ")
        for name, want, r in (("first", S["registered"], js(A.registered({f: got["first", "acl9", f] for f in A.ARMS}))), ("second", T["registered"], js(B.registered(got["second", "acl9", "seed43"])))):
            e = cmp(want, r, "registered " + name); n += count(want); bad += e
            print(f"  registered verdict, {name} study: {r.get('decision') or r.get('verdict')}, {len(e)} differ")
    print(f"{n} stored values compared, {len(bad)} problems"); print("\n".join(map(str, bad[:20])))
    return bool(bad)
if __name__ == "__main__": sys.exit(main())
'''
README = '''# Anonymous archive: candidate-list shortcuts in fine-tuned tool routers

    python -m venv venv && . venv/bin/activate && pip install numpy==2.4.6      # Python 3.11
    python reproduce.py --quick      # about 1 minute
    python reproduce.py              # about 5 minutes on 6 cores

## What is reproduced, and from what

| Claim in the paper | How | Status |
|---|---|---|
| Every number and table | `make_numbers.py` from the stored analyses in `results/` | recomputed by `reproduce.py`, compared byte for byte |
| Intervention, all contrasts, both studies (Qwen and Granite, seeds 42 and 43; I5, I3, API-Bank) | stored scored outputs, analysis code | recomputed by `reproduce.py` |
| Registered API-Bank and I3 tests with gold tools as the resampling unit | same | recomputed by `reproduce.py` |
| Figures | `make_figures.py` (needs matplotlib) | from stored analyses |
| I2 and I4 results, GRPO, prompt optimization, label-cleaned repeat | stored analyses only | **not recomputable here**; their code is included to be read |
| Rescoring of raw generations, list-only classifiers, public-data audit | `d115_audit.py`, `d113_shortcut_audit.py`, `d115_public_audit.py` | need texts that are not redistributed; code and results included |
| Training and inference | `src/`, `scripts/`, `configs/`, seeds 42 and 43 | need a 24 GB GPU and the public sources |

## Names

| Paper | Files | | Paper | Files |
|---|---|---|---|---|
| I1 | `acl1` | | Base / standard / hard-negative SFT | S0 / S1 / S2 |
| I2 | `acl6` | | Balanced / cue kept / no near-misses | S3 / S4 / S5 |
| I3 | `acl7` | | suffix `b`, `s43` | seed 43 |
| I4 | `acl8` | | `q_`, `g_`, `o_` | Qwen, Granite, OLMo |
| I5 | `acl9` | | D-110, D-111, D-113, D-114 | registered plans for I3 + API-Bank, I4, the intervention, its second Granite seed |

"GO", "spent" and similar words in the plans are internal decision labels: a set is *spent* once its results have been seen.

## Contents

- `paper1-post-training/acl/`: analysis (runs here) and data construction (to be read; it needs the public sources and an embedding model).
- `src/`, `scripts/`, `paper1-post-training/{train,eval,configs}/`: training and evaluation. Host names were replaced.
- `data/`: items **without request or tool text**: ids, labels, list type, length, gold ids. Gold tools appear as ranks (`tool_0123`).
- `results/`: stored analyses, and model outputs without the raw text.
- `reports/`: registered plans and amendments.
- `requirements-cpu.txt`, `requirements-gpu.lock`: versions used. `DATA_LICENSES.md`: sources, revisions and licences.

## Not included

Model weights; third-party text; the labels of the AI reader and the material of the human label check, which is not finished. No label has been checked by a human.
'''
LIC = '''# Data sources and licences

No request text, tool description or dialogue is redistributed. Items carry ids, labels and list structure only.

| Source | Used for | Licence | Revision |
|---|---|---|---|
| Salesforce/xlam-function-calling-60k (Liu et al., 2024, APIGen) | training and internal sets | CC BY 4.0; its access terms ask for research use and citation | 26d14eb |
| MadeAgents/xlam-irrelevance-7.5k (derived from the above) | public-data audit, internal sets | CC BY 4.0 | 34323bf |
| nvidia/When2Call (Ross et al., 2025) | internal sets, external test, public-data audit | CC BY 4.0 | 0582f77 |
| glaiveai/glaive-function-calling-v2 | requests that need no tool | Apache-2.0 | e7f4b64 |
| API-Bank (Li et al., 2023) | external test, adapted | MIT | see `d110_apibank_build.py` |
| BFCL v4 (Patil et al., 2025) | external test, adapted | Apache-2.0 | 6ea5797 |
| MetaTool (Huang et al., 2024) | external test, adapted | MIT | see the paper |

**Changes made:** sampling, new candidate lists, removal of gold tools, removal of all text.

Models used: Qwen2.5-1.5B-Instruct (Apache-2.0), Granite 3.1 2B Instruct (Apache-2.0), OLMo 2 7B Instruct (Apache-2.0). No weights are included.

The authors' code in this archive is provided for review. A licence for it will be chosen on release.
'''


def scrub(t):
    for a, b in SCRUB:
        t = re.sub(a, b, t)
    return t


def closure(files):
    """add the repository modules that the given files import, transitively"""
    todo, seen = list(files), set(files)
    while todo:
        f = todo.pop()
        if not f.endswith(".py"):
            continue
        for n in ast.walk(ast.parse((ROOT / f).read_text())):
            for m in ([n.module] if isinstance(n, ast.ImportFrom) and n.module else [x.name for x in n.names] if isinstance(n, ast.Import) else []):
                for d in DIRS:
                    q = (Path(d) / (m.replace(".", "/") + ".py")).as_posix()
                    if (ROOT / q).is_file() and q not in seen:
                        seen.add(q)
                        todo.append(q)
    return sorted(seen)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)

    def put(rel, text):
        assert not FORBIDDEN.search(rel), rel
        (OUT / rel).parent.mkdir(parents=True, exist_ok=True)
        (OUT / rel).write_text(text)
    code = closure(RUN + READ + TRAIN_CODE)
    for f in code + CONFIGS + RESULTS + REPORTS + PAPER_FILES + PINS:
        put(f, scrub((ROOT / f).read_text()))
    for d in ("src", "src/training", "scripts", "paper1-tool-routing/routing"):
        if (ROOT / d / "__init__.py").exists():
            put(d + "/__init__.py", "")
    for p in sorted((ROOT / PAPER / "generated").glob("*.tex")):
        put(str(p.relative_to(ROOT)), p.read_text())
    for f in ITEMS + TRAIN:
        E = [json.loads(x) for x in open(ROOT / f)]
        tools = sorted({t for e in E for t in (e.get("gold_name"), e["provenance"].get("removed_gold")) if t})
        rank = {t: f"tool_{i:04d}" for i, t in enumerate(tools)}  # order kept, so cluster bootstraps draw the same samples
        rows = []
        for e in E:
            k = {x: e[x] for x in ("id", "split", "track", "subtype", "gold", "label", "k", "partition") if x in e}
            k["gold_name"] = rank.get(e.get("gold_name"))
            pv = e["provenance"]
            k["provenance"] = {x: pv[x] for x in ("pid", "flag_ambiguous", "nocall_kind", "source") if x in pv} | {"removed_gold": rank.get(pv.get("removed_gold"))}
            if f in TRAIN:
                k["list_type"] = e.get("subtype")
            rows.append(json.dumps(k))
        put(f, "\n".join(rows) + "\n")
    for d in ("d113", "d114", "d110"):
        for p in sorted((ROOT / "results/pt_runs" / d).rglob("*.jsonl")):
            if d == "d110" and (p.parent.name == "invalid_A3" or not re.search(r"\.(t[46]_[qgo]|[qgo]_m[34](s43)?)\.R_name\.", p.name)):
                continue
            put(str(p.relative_to(ROOT)), "".join(json.dumps({k: v for k, v in json.loads(x).items() if k not in DROP_ROW}) + "\n" for x in open(p)))
    put("reproduce.py", REPRO)
    put("README.md", README)
    put("DATA_LICENSES.md", LIC)
    files = [p for p in OUT.rglob("*") if p.is_file()]
    bad = [(str(p.relative_to(OUT)), m[0]) for p in files for m in [IDENT.search(p.read_text())] if m] + [str(p) for p in files if IDENT.search(str(p.relative_to(OUT))) or FORBIDDEN.search(str(p.relative_to(OUT)))]
    if bad:
        raise SystemExit(f"identifying or forbidden content remains: {bad[:20]}")
    man = {str(p.relative_to(OUT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
    put("SHA256SUMS", "".join(f"{h}  {f}\n" for f, h in man.items()))

    def anon(t):
        t.uid = t.gid = t.mtime = 0
        t.uname = t.gname = ""
        return t
    tar = OUT.with_suffix(".tar")
    with tarfile.open(tar, "w") as z:
        z.add(OUT, arcname="bundle", filter=anon)
    print(f"{len(man)} files ({len(code)} code), {tar.stat().st_size / 1e6:.1f} MB, sha256 {hashlib.sha256(tar.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
