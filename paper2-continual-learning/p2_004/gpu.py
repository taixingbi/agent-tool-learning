"""P2-004 model stages (.venv-p2): one model per process, resumable, with a hard stop and safety checks.      gpu.py MODEL STOP(HHMM) TASK...

Tasks:  first:SET[:hard|rest|FILE]            greedy first attempts
        retry:SET:SOURCE:ARMS:SAMPLES:SCOPE   MODEL repairs SOURCE's failed first attempts.  SCOPE param (failures chosen with the hidden label) or alarm (run-time alarm only)
        approve:SET:SOURCE:AGENT              yes/no approval of AGENT's corrections that match MODEL's own answer, for alarmed requests
        approve-first:SET:SOURCE              yes/no judgement of SOURCE's first attempts
        exp:SET:ARMS                          first attempts with retrieved experience (prompts prepared by reuse.py)
Exit codes: 0 done or time limit, 3 stopped for safety."""
import csv
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = Path(os.environ.get("P2_004", str(ROOT / "data/processed/p2_004")))
sys.path.insert(0, str(HERE))
import hints as H  # noqa: E402

P, A, S, R, C = H.P, H.A, H.S, H.R, H.C
BIG, TEMP = "mistral24b-4bit", .7
LOCALISER = {"qwen7b-4bit": BIG, "qwen1.5b": BIG}          # whose own answer localises a failure of this agent; Mistral's own failures use 7B
HARD = ("B3_", "B5_", "H2_", "B4_", "H03_", "H04_", "H08_")          # families where 7B got parameters wrong in P2-002's requests
MIN_FREE, MAX_SWAP_MB, CHUNK = 12, 2500, {"mistral24b-4bit": 8, "qwen7b-4bit": 32, "qwen1.5b": 48}
BATCH = {"mistral24b-4bit": 4, "qwen7b-4bit": 8, "qwen1.5b": 12}


def sh(*c):
    return subprocess.run(c, capture_output=True, text=True).stdout


def other_gpu_job():
    """A process of the embedding project that has the Metal driver open (its CPU analyses do not count)."""
    ps = sh("pgrep", "-f", "embedlab").split()
    return bool(ps) and "AGXMetal" in sh("lsof", "-p", ",".join(ps))


def health():
    """Free memory in percent, kernel pressure level (1 normal, 2 warning, 4 critical), swap in MB, thermal limit, another GPU job present?"""
    free = re.search(r"free percentage: (\d+)", sh("memory_pressure"))
    swap = re.search(r"used = ([\d.]+)M", sh("sysctl", "vm.swapusage"))
    th = re.search(r"CPU_Speed_Limit\s*=\s*(\d+)", sh("pmset", "-g", "therm"))
    return {"t": time.strftime("%H:%M:%S"), "free": int(free[1]) if free else 100, "level": int(sh("sysctl", "-n", "kern.memorystatus_vm_pressure_level") or 1), "swap": float(swap[1]) if swap else 0.0,
            "speed": int(th[1]) if th else 100, "other": other_gpu_job()}


def unsafe(h, swap0=0.0):
    return [n for n, bad in (("free memory", h["free"] < MIN_FREE), ("memory pressure", h["level"] >= 4), ("swap growth", h["swap"] - swap0 > MAX_SWAP_MB), ("thermal limit", h["speed"] < 70), ("another GPU job", h["other"])) if bad]


class Guard:
    def __init__(self, stop):
        self.end, self.swap0, self.bad = until(stop), health()["swap"], 0
        self.log = open(DATA / "health.csv", "a")

    def ok(self):
        if time.time() >= self.end:
            print("TIME LIMIT", flush=True)
            return False
        h = health()
        csv.writer(self.log).writerow(h.values())
        self.log.flush()
        u = unsafe(h, self.swap0)
        self.bad = self.bad + 1 if u else 0
        if u:
            print("UNSAFE", u, h, flush=True)
            if "another GPU job" in u or self.bad >= 2:
                sys.exit(3)
            time.sleep(20)
            return self.ok()
        return True


def until(hhmm, now=None):
    """Next time the clock shows hhmm."""
    t = time.localtime(now or time.time())
    d = (int(hhmm[:2]) - t.tm_hour) * 3600 + (int(hhmm[2:]) - t.tm_min) * 60 - t.tm_sec
    return (now or time.time()) + (d if d > -12 * 3600 and d > 0 else d + 86400 if d <= -12 * 3600 else 0)


def engine(key):
    import engine as E
    import mlx.core as mx
    if key != BIG:
        mx.set_memory_limit(12 << 30)
        mx.set_cache_limit(1 << 30)
        return E.Engine(key, BATCH[key])
    import local as L
    mx.set_memory_limit(19 << 30)
    mx.set_cache_limit(1 << 29)
    e = E.Engine.__new__(E.Engine)
    e.key, e.batch, e.peak = key, BATCH[key], 0
    e.model, e.tok = L.load(str(L.MISTRAL), tokenizer_config={"fix_mistral_regex": True})
    e.render = lambda m, tools=None: L.Seq.render(e, m, tools)
    return e


def act(e, jobs, temp=0.0, seed=0):
    if e.key != BIG:
        return R.act(e, jobs, temp, seed)
    import local as L
    out = []
    for o in e.run([e.render(j["messages"], j["tools"]) for j in jobs], 130, temp, seed):
        c = L.parse_mistral(o["text"])
        out.append({"text": o["text"], "call": c, "n_calls": int(c is not None), "n_prompt": o["n_prompt"], "n_out": o["n_out"], "s": o["s"]})
    return out


def rd(d, n):
    p = DATA / d / f"{n}.jsonl"
    return [json.loads(x) for x in open(p)] if p.exists() else []


def by(d, n):
    return {r["key"]: r for r in rd(d, n)}


def stage(path, jobs, fn, g, chunk):
    done = {json.loads(x)["key"] for x in open(path)} if path.exists() else set()
    todo, t0 = [j for j in jobs if j["key"] not in done], time.time()
    print(path.name, "total", len(jobs), "to do", len(todo), flush=True)
    for k in range(0, len(todo), chunk):
        if not g.ok():
            return False
        part = todo[k:k + chunk]
        res = fn(part)
        with open(path, "a") as f:
            for j, r in zip(part, res):
                f.write(json.dumps({"key": j["key"], **{x: j[x] for x in ("hint", "note") if x in j}, **r}, ensure_ascii=False) + "\n")
        n = k + len(part)
        print(f"{path.name} {n}/{len(todo)} {(time.time() - t0) / n:.2f} s each", flush=True)
    return True


def localiser(source):
    return LOCALISER.get(source, "qwen7b-4bit")


def select(d, source, scope):
    first, big = by(d, f"{source}_first_obs"), by(d, f"{localiser(source)}_first_obs")
    wp = by(d, f"{source}_wrongparams")
    if scope == "param":
        return [k for k in first if wp.get(k, {}).get("wrong")], first, big, wp
    return [k for k in first if k in big and C.alarm(first[k], big[k])], first, big, wp


def retry_jobs(d, it, source, arm, s, scope, diag=None):
    ids, first, big, wp = select(d, source, "param" if scope.endswith(".json") else scope)
    if scope.endswith(".json"):                                                              # a fixed sample of the failures
        keep = set(json.loads((DATA / d / scope).read_text()))
        ids = [k for k in ids if k in keep]
    jobs = []
    for k in ids:
        if arm in ("R3", "R4") and k not in big:
            continue                                                                     # no localiser answer yet
        h = wp.get(k, {}) if arm in H.ORACLE else {}
        m, t = H.prompt(it[k], first[k], arm, big[k]["call"] if k in big else None, h.get("ref"), h.get("wrong"), (diag or {}).get(k))
        jobs.append({"key": f"{k}|{arm}.{s}", "messages": m, "tools": it[k]["tools"], "hint": t, "l": it[k]["list_id"]})
    return sorted(jobs, key=lambda j: j["l"])


def name(agent, source):
    return f"{agent}_retry" if agent == source else f"{agent}@{source}_retry"


def run(e, g, model, task):
    what, d, *a = task.split(":")
    it, c = {i["item_id"]: i for i in rd(d, "items_public")}, CHUNK[model]
    D = DATA / d
    if what == "first":
        sel = a[0] if a else ""
        keep = set(json.loads((D / sel).read_text())) if sel.endswith(".json") else None
        js = [{"key": k, "messages": P.base(i), "tools": i["tools"], "l": i["list_id"]} for k, i in it.items() if (keep is None or k in keep) and (sel not in ("hard", "rest") or i["family"].startswith(HARD) == (sel == "hard"))]
        return stage(D / f"{model}_first.jsonl", sorted(js, key=lambda j: j["l"]), lambda x: act(e, x), g, c)
    if what == "retry":
        source, arms, samples, scope = a
        for s in map(int, samples.split(",")):
            for arm in arms.split(","):
                if "+" in arm:                                                               # R1+R6: all arms of a request run together, so an early stop leaves complete pairs
                    js = [j for x in arm.split("+") for j in retry_jobs(d, it, source, x, s, scope)]
                    if not stage(D / f"{name(model, source)}.jsonl", sorted(js, key=lambda j: (j["l"], j["key"])), lambda x, s=s: act(e, x, TEMP, 101 + s), g, c):
                        return False
                    continue
                diag = None
                if arm == "R2":
                    first = by(d, f"{source}_first_obs")
                    dj = [{"key": k} for k in select(d, source, scope)[0]]
                    if not stage(D / f"{model}_diag.jsonl", dj, lambda js: [{"diag": o["text"], "tok": o["n_prompt"] + o["n_out"]} for o in e.run([e.render(P.diagnosis(it[j["key"]], first[j["key"]]), it[j["key"]]["tools"]) for j in js], 60)], g, c):
                        return False
                    diag = {r["key"]: r["diag"] for r in rd(d, f"{model}_diag")}
                if not stage(D / f"{name(model, source)}.jsonl", retry_jobs(d, it, source, arm, s, scope, diag), lambda x, s=s: act(e, x, TEMP, 101 + s), g, c):
                    return False
        return True
    yes = lambda js: [{"p_yes": o["p_yes"], "n_prompt": o["n_prompt"], "s": o["s"]} for o in e.run([e.render(j["messages"]) for j in js], score=("Yes", "No"))]  # noqa: E731
    if what in ("approve", "approve-first"):
        source, own, want = a[0], by(d, f"{model}_first_obs"), {}
        first = by(d, f"{source}_first_obs")
        rows = first.values() if what == "approve-first" else rd(d, f"{name(a[1], source)}_obs")
        for r in rows:
            k, _, arm = r["key"].partition("|")
            if what == "approve" and (arm[:2] in H.ORACLE or k not in own or r["obs"]["status"] != "ok" or not C.alarm(first[k], own[k]) or not A.same(r, own[k])):
                continue
            want[S.vkey(k, r)] = {"key": S.vkey(k, r), "messages": S.question(it[k], r, "overall")}
        return stage(D / f"check_{model}.jsonl", sorted(want.values(), key=lambda j: j["messages"][-1]["content"]), yes, g, c)
    if what == "exp":
        js = [j for j in rd(d, "exp_prompts") if j["key"].split("|")[1] in a[0].split(",")]
        arms = a[0].split(",")
        js = [{**j, "messages": P.base(it[k := j["key"].split("|")[0]])[:-1] + [{"role": "user", "content": it[k]["messages"][-1]["content"] + ("\n\n" + j["note"] if j["note"] else "")}], "tools": it[k]["tools"], "l": it[k]["list_id"]} for j in js]
        js.sort(key=lambda j: (j["l"], arms.index(j["key"].split("|")[1])))             # lists in turn and all arms of a list together: an early stop leaves complete comparisons
        return stage(D / f"{model}_exp.jsonl", js, lambda x: act(e, x), g, c)
    raise SystemExit(f"unknown task {task}")


def main(model, stop, tasks):
    g = Guard(stop)
    if not g.ok():
        return
    t0, e = time.time(), engine(model)
    print(f"{model} loaded in {time.time() - t0:.0f} s", flush=True)
    for t in tasks:
        print("==", time.strftime("%H:%M:%S"), t, flush=True)
        if not run(e, g, model, t):
            break
        print("TASK DONE", t, time.strftime("%H:%M:%S"), flush=True)
    import mlx.core as mx
    print(f"peak memory {mx.get_peak_memory() / (1 << 30):.1f} GB", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
