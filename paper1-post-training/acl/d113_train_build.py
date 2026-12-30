"""Paper 1 D-113: matched training sets that differ ONLY in how candidate-list type is paired with the label (CPU, deterministic).

  PYTHONHASHSEED=0 .venv/bin/python -I paper1-post-training/acl/d113_train_build.py     (after d113_acl9_build.py)

One set of 4,000 requests with fixed label, K and gold position, in one fixed order:
  CALL     2,280  the CALL requests of D-107 train_hn
  NO_CALL  1,720  = 684 unavailable-tool (the gold is removed; the CALL requests of the never-SFT-trained ACL-1 GRPO pool)
                  + 800 dataset-irrelevant (sampled from the 1,720 of train_hn) + 236 intrinsic (need no tool; Glaive v2)
Two list types. The lexical part (20 %, request matches) is the same recipe in both; only the semantic slots differ:
  NM  near-miss: 40 % bge-m3 neighbours of an anchor + 20 % lexical + random        (D-107 "hard" CALL recipe)
  LR  random:    20 % lexical + random                                              (D-107 "hard" NO_CALL recipe)
Arms (each has exactly 2,280 NM and 1,720 LR lists):
  s4 cue kept   NM if and only if CALL (the D-107 association; CALL and irrelevant lists are D-107's own, verbatim)
  s3 balanced   NM for 57 % of every label x NO_CALL kind x K cell (list type independent of the label)
  s5 no near-miss (ablation, optional): every list LR
NM lists for NO_CALL: anchor a = the removed gold, or the registry tool nearest to the request (irrelevant / intrinsic; the next four
nearest are excluded too). a is never offered. The list is built around a stand-in c, the nearest tool to a that passes the D-107
validity rules against a; c takes the gold's slot, so NM lists have the same shape (centre + its neighbours) for both labels. Every
distractor passes the validity rules against a and c. Trainable tools (T) only, as in D-107.
"""
from __future__ import annotations

import collections
import hashlib
import json
import os
import random
import sys
from pathlib import Path

if __name__ == "__main__" and (os.environ.get("PYTHONHASHSEED") != "0" or sys.flags.ignore_environment):
    os.execve(sys.executable, [sys.executable, "-s", "-P", __file__, *sys.argv[1:]], dict(os.environ, PYTHONHASHSEED="0"))

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
for p in ("", "paper1-tool-routing", "paper1-tool-routing/scripts", "paper1-post-training/data", "paper1-post-training/benchmark", "paper1-post-training/acl"):
    sys.path.insert(0, str(ROOT / p))
import acl1_build as A  # noqa: E402
import d113_common as C13  # noqa: E402
import p1b_build as PB  # noqa: E402
from routing.core import norm_name, tokens  # noqa: E402
from pt_n9_build import load_registry  # noqa: E402

PT = ROOT / "data/processed/pt"
OUT = PT / "d113"
SEED = 113101
N_IRR, N_INTR = 800, 236


def rows(p):
    return [json.loads(l) for l in open(p)]


def main():
    reg, M = load_registry()
    S = A.tool_sets(reg, M)
    T = S["isT"]
    Tix = np.flatnonzero(T)
    idx = {}
    for i, t in enumerate(reg):
        idx.setdefault((t["name"], t["description"]), i)
    BM = PB.BM25([tokens(t["name"] + " " + t["description"]) for t in reg])
    DT = [frozenset(tokens(t["description"])) for t in reg]
    NT = [frozenset(tokens(t["name"])) for t in reg]
    NN = [norm_name(t["name"]) for t in reg]

    def valid(i, j):
        return not (NN[i] == NN[j] or float(M[i] @ M[j]) >= A.COS_MAX or A.jac(DT[i], DT[j]) >= 0.25 or A.jac(NT[i], NT[j]) >= 0.34)

    hn = rows(PT / "acl1/train_hn.jsonl")
    pool = rows(PT / "acl1/grpo_pool_hn.jsonl")
    base = [dict(r, kind="call") for r in hn if r["label"] == "tool"]
    irr = [r for r in hn if r["label"] == "no_call"]
    base += [dict(r, kind="irrelevant") for r in random.Random(f"{SEED}:irr").sample(irr, N_IRR)]
    base += [dict(r, kind="unavailable") for r in pool if r["label"] == "tool"]
    ks, w = list(A.KW), list(A.KW.values())
    for q in C13.intrinsic_requests("train", N_INTR):
        base.append({"request": q["request"], "k": random.Random(f"{SEED}:k:{q['pid']}").choices(ks, weights=w)[0], "kind": "intrinsic", "label": "no_call",
                     "provenance": {"pid": q["pid"], "source": "glaive_v2_nofunctions", "nocall_kind": "intrinsic", "flag_ambiguous": False, "fresh": True}})
    random.Random(f"{SEED}:order").shuffle(base)
    need_q = [r for r in base if r["kind"] in ("irrelevant", "intrinsic")]
    Q = dict(zip([r["provenance"]["pid"] for r in need_q], C13.embed([r["request"] for r in need_q])))
    stats = collections.Counter()

    def build(r, ltype, gold=None, anchors=(), banned=()):
        """tool indices, slot 0 = gold / stand-in / None (LR NO_CALL has no centre), and the ambiguity flag"""
        K, rng = r["k"], random.Random(f"{SEED}:{ltype}:{r['provenance']['pid']}")
        refs = [gold] if gold is not None else list(anchors)
        head = [gold] if gold is not None else []
        names, flag = {NN[g] for g in head}, False

        def ok(i):
            return T[i] and NN[i] not in names and i not in banned and all(valid(i, a) for a in refs)
        if ltype == "NM" and gold is None:
            c = next((int(i) for i in np.argsort(-(M @ M[anchors[0]])) if ok(int(i))), None)
            head, refs = [c], refs + [c]
            names.add(NN[c])
        pick, need = [], K - len(head)

        def take(i):
            nonlocal flag
            if not ok(i):
                return 0
            flag |= any(float(M[i] @ M[a]) >= A.COS_FLAG for a in refs)
            names.add(NN[i])
            pick.append(i)
            return 1
        if ltype == "NM":
            n_sem = round(0.4 * need)
            for i in np.argsort(-(M @ M[head[0]]))[:1500]:
                if len(pick) >= n_sem:
                    break
                take(int(i))
        n_lex, got = round(0.2 * need), 0
        for i, _ in BM.top(tokens(r["request"]), 400):
            if got >= n_lex:
                break
            got += take(i)
        for _ in range(50 * K):
            if len(pick) >= need:
                break
            take(int(Tix[rng.randrange(len(Tix))]))
        assert len(pick) == need, r["provenance"]["pid"]
        return head, pick, flag

    def item(r, arm, ltype, gpos, verbatim=None):
        pid = r["provenance"]["pid"]
        out = {"id": f"d113.{pid}", "request": r["request"], "split": f"d113_{arm}", "track": r["kind"], "subtype": ltype, "k": r["k"], "label": r["label"] if r["kind"] != "unavailable" else "no_call",
               "gold_name": r["gold_name"] if r["kind"] == "call" else None,
               "provenance": {"pid": pid, "source": r["provenance"]["source"], "nocall_kind": None if r["kind"] == "call" else r["kind"], "flag_ambiguous": False}}
        if verbatim:
            out.update(candidates=verbatim["candidates"], gold=verbatim["gold"])
            out["provenance"].update(flag_ambiguous=verbatim["provenance"]["flag_ambiguous"], verbatim_d107=True)
            return out
        anchors, banned, gold = (), set(), None
        if r["kind"] == "call":
            gold = idx[next((c["name"], c["description"]) for c in r["candidates"] if c["tool_id"] in r["gold"])]
        elif r["kind"] == "unavailable":
            anchors = (idx[next((c["name"], c["description"]) for c in r["candidates"] if c["tool_id"] in r["gold"])],)
        else:
            top = [int(i) for i in np.argsort(-(M @ Q[pid])) if T[i]][:5]
            anchors, banned = (top[0],), set(top)
        head, pick, flag = build(r, ltype, gold, anchors, banned)
        rng = random.Random(f"{SEED}:fin:{ltype}:{pid}")
        rng.shuffle(pick)
        L = pick[:gpos] + head + pick[gpos:]
        ids = set()
        while len(ids) < len(L):
            ids.add("t_" + "".join(rng.choice("abcdefghijklmnopqrstuvwxyz0123456789") for _ in range(5)))
        cands = [{"tool_id": t, "name": reg[i]["name"], "description": reg[i]["description"]} for t, i in zip(sorted(ids), L)]
        out.update(candidates=cands, gold=[cands[gpos]["tool_id"]] if gold is not None else ["NO_CALL"])
        out["provenance"]["flag_ambiguous"] = bool(flag)
        if anchors:
            out["provenance"]["anchor"] = reg[anchors[0]]["name"]
        return out

    # balanced assignment: the NM share of s4 (2,280 / 4,000) inside every label x kind x K cell, largest remainders to the exact total
    share = sum(r["kind"] == "call" for r in base) / len(base)
    cells = collections.defaultdict(list)
    for r in base:
        cells[(r["kind"], r["k"])].append(r["provenance"]["pid"])
    quota = {c: int(share * len(v)) for c, v in cells.items()}
    rem = sorted(cells, key=lambda c: -(share * len(cells[c]) - quota[c]))
    for c in rem[: round(share * len(base)) - sum(quota.values())]:
        quota[c] += 1
    nm3 = {p for c, v in cells.items() for p in random.Random(f"{SEED}:nm:{c}").sample(v, quota[c])}
    hold = {json.loads(l)["provenance"]["pid"] for l in open(PT / "acl9/holdout.jsonl")}
    assert not hold & {r["provenance"]["pid"] for r in base}
    data = {"s3": [], "s4": [], "s5": []}
    for r in base:
        pid, call = r["provenance"]["pid"], r["kind"] == "call"
        gpos = next(k for k, c in enumerate(r["candidates"]) if c["tool_id"] in r["gold"]) if call else random.Random(f"{SEED}:gpos:{pid}").randrange(r["k"])
        made = {}
        for arm, lt in (("s4", "NM" if call else "LR"), ("s3", "NM" if pid in nm3 else "LR"), ("s5", "LR")):
            if lt not in made:
                verb = r if (call and lt == "NM") or (r["kind"] == "irrelevant" and lt == "LR") else None
                made[lt] = item(r, arm, lt, gpos, verb)
            data[arm].append(dict(made[lt], split=f"d113_{arm}"))
    OUT.mkdir(parents=True, exist_ok=True)
    man = {"decision": "D-113", "seed": SEED, "builder_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
           "common_sha256": hashlib.sha256((Path(__file__).parent / "d113_common.py").read_bytes()).hexdigest(), "files": {}}
    for arm, rs in data.items():
        p = OUT / f"train_{arm}.jsonl"
        p.write_text("".join(json.dumps(r) + "\n" for r in rs))
        man["files"][arm] = {"path": str(p.relative_to(ROOT)), "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "items": len(rs),
                             "label_x_list": {f"{a}|{b}": n for (a, b), n in sorted(collections.Counter((r["label"], r["subtype"]) for r in rs).items())},
                             "kind_x_list": {f"{a}|{b}": n for (a, b), n in sorted(collections.Counter((r["track"], r["subtype"]) for r in rs).items())},
                             "k": dict(sorted(collections.Counter(r["k"] for r in rs).items())),
                             "flagged_ambiguous": sum(r["provenance"]["flag_ambiguous"] for r in rs),
                             "chars": sum(len(c["name"]) + len(c["description"][:400]) for r in rs for c in r["candidates"])}
    for a in ("s4", "s5"):
        assert [(r["id"], r["label"], r["k"], len(r["candidates"])) for r in data["s3"]] == [(r["id"], r["label"], r["k"], len(r["candidates"])) for r in data[a]]
        gp = lambda r: next((k for k, c in enumerate(r["candidates"]) if c["tool_id"] in r["gold"]), None)  # noqa: E731
        assert [gp(r) for r in data["s3"]] == [gp(r) for r in data[a]]
    (ROOT / "data/manifests/derived/pt_d113_train.json").write_text(json.dumps(man, indent=1) + "\n")
    print(json.dumps(man, indent=1), dict(stats))


if __name__ == "__main__":
    main()
