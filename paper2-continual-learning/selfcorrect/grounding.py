"""Post hoc check, defined after the main results were read: are all argument values supported by the conversation?  .venv-p2: grounding.py <agent>

A value is grounded if it is empty, a default or an enum value the user also names, or if its text (words or digits) appears in the conversation or system text.
Enum values that the user never names are not grounded. Dates and times are not checked, because requests use relative dates. No label is used."""
import json
import re
import sys

import analyze as A

DATE = re.compile(r"^\d{4}-\d{2}-\d{2}([T ]\d{2}:\d{2}(:\d{2})?)?(Z|[+-]\d{2}:\d{2})?$")
words = lambda s: re.findall(r"[a-z0-9]+", s.lower())  # noqa: E731


def leaves(v):
    if isinstance(v, dict):
        for x in v.values():
            yield from leaves(x)
    elif isinstance(v, list):
        for x in v:
            yield from leaves(x)
    else:
        yield v


def grounded(item, call):
    text = " ".join([item["system"] or ""] + [str(m["content"]) for m in item["messages"]])
    have = set(words(text))
    props = next((t["function"]["parameters"].get("properties", {}) for t in item["tools"] if t["function"]["name"] == call["name"]), {})
    for k, v in (call["arguments"] or {}).items():
        if k in props and "default" in props[k] and props[k]["default"] == v:
            continue
        for x in leaves(v):
            if x is None or x == "" or isinstance(x, bool) or (isinstance(x, str) and DATE.match(x)):
                continue
            if isinstance(x, (int, float)):
                if str(int(x) if float(x).is_integer() else x) not in text:
                    return False
            elif not all(w in have for w in words(str(x))):
                return False
    return True


def main(agent):
    rows = [r for r in A.load(agent) if not r["injected"]]
    for r in rows:
        for s in r["arms"].values():
            if s:
                g = s["exec"] and grounded(r["item"], s["call"])
                s["ground"], s["judge+ground"], s["agree+ground"] = g, g and s["judge"], g and s["agree"]
    out = {}
    for n in ("natural_pooled", "toolenv", "bfcl", "apibank"):
        R = [r for r in rows if n in ("natural_pooled", r["source"])]
        if R:
            out[n] = {}
            for u in ("judge", "ground", "judge+ground", "agree+ground"):
                b = lambda r, u=u: A.b4(r, u)[0]  # noqa: E731
                acc = lambda r, b=b: bool(r["flag"] and r["arms"] and b(r))  # noqa: E731
                out[n][u] = {"B4": A.ratio(R, lambda r: b(r)["ok"], acc), "B4_right_and_first_was_wrong": A.ratio(R, lambda r: b(r)["ok"] and not r["first"]["ok"], acc),
                             "templates_right": len({r["group"] for r in R if acc(r) and b(r)["ok"]}),
                             "B3": A.ratio(R, lambda r: r["arms"]["B3"]["ok"], lambda r, u=u: bool(r["flag"] and r["arms"].get("B3") and r["arms"]["B3"][u]))}
    (A.RES / f"P2_001_grounding_{agent}.json").write_text(json.dumps(out, indent=1) + "\n")
    for n, v in out.items():
        for u, x in v.items():
            print(n, u, {k: (f"{y['k']}/{y['n']}={y['pct']} {y['ci']}" if isinstance(y, dict) else y) for k, y in x.items()})


if __name__ == "__main__":
    main(sys.argv[1])
