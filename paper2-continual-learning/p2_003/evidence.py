"""Diagnostic evidence for a failed call. Pure functions; nothing here opens a label file.

Practical localisation compares the agent's call with a checker model's own call, and reads parameter names from the error message.
The checker's VALUES never enter the hint: only parameter names, the agent's own values, the public schema, the error text and words of the request."""
import json
import re

CAP = 3                       # at most this many parameters in one hint
TIMEY = re.compile(r"\b(\d{1,2}(:\d{2})?\s*(am|pm)|\d{1,2}:\d{2}|noon|midnight|today|tomorrow|yesterday|now|week|month|day|hours?|minutes?|half|quarter|time|utc|monday|tuesday|wednesday|thursday|friday|saturday|sunday|"
                   r"january|february|march|april|may|june|july|august|september|october|november|december|since|before|after|between|until|last|next|past)\b", re.I)


def norm(v):
    return v.strip().lower() if isinstance(v, str) else float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else \
        {k: norm(x) for k, x in v.items()} if isinstance(v, dict) else [norm(x) for x in v] if isinstance(v, list) else v


def schema(item, tool):
    return next((t["function"]["parameters"] for t in item["tools"] if t["function"]["name"] == tool), {"properties": {}})


def differ(item, a, b):
    """Parameters that differ between two calls of one tool. Leaving a parameter out equals giving its declared default."""
    pr, x, y = schema(item, a["name"]).get("properties", {}), a["arguments"] or {}, b["arguments"] or {}
    val = lambda d, k: norm(d[k] if k in d and d[k] is not None else pr.get(k, {}).get("default"))  # noqa: E731
    return [k for k in [*x, *[k for k in y if k not in x]] if val(x, k) != val(y, k)]


def from_error(item, att):
    """Parameters named by the error message."""
    if att["obs"]["status"] != "error" or not att["call"] or not att["call"]["name"]:
        return []
    e, names = att["obs"]["error"] or "", [*schema(item, att["call"]["name"]).get("properties", {}), *(att["call"]["arguments"] or {})]
    return [k for k in dict.fromkeys(names) if re.search(rf"(?<![\w]){re.escape(k)}(?![\w])", e)]


def locate(item, att, other):
    """-> (type, parameters). type: WRONG_ARGUMENTS, WRONG_TOOL, NO_TOOL_NEEDED, MISSED_CALL or UNKNOWN. other: the checker's own call (None = it made no call)."""
    c, err = att["call"], from_error(item, att)
    if c is None:
        return ("UNKNOWN" if other is None else "MISSED_CALL"), []
    if not c["name"]:
        return "UNKNOWN", []
    if other is None:
        return "NO_TOOL_NEEDED", []
    if other.get("name") != c["name"]:
        return ("WRONG_ARGUMENTS", err) if err else ("WRONG_TOOL", [])
    d = differ(item, c, other)
    return "WRONG_ARGUMENTS", list(dict.fromkeys(err + d))


ADVICE = " Work out the right values yourself from the request, and leave out any parameter that is not needed."        # the same in R2, R3 and R4
TYPE = {"WRONG_ARGUMENTS": "The tool {t} looks right, but at least one of its parameters looks wrong.", "WRONG_TOOL": "{t} does not look like the right tool.",
        "NO_TOOL_NEEDED": "A tool call may not be right here.", "MISSED_CALL": "A tool call looks necessary.", "UNKNOWN": ""}


def clauses(text):
    return [c.strip() for c in re.split(r"(?<=[.?!;:,])\s+|\s+(?=(?:for|from|since|before|after|between|with|to|in|on|at|by|about|and)\b)", text) if c.strip()]


def said(item, k, p, hints=()):
    """The part of the request that bears on a parameter: clauses sharing words with its definition or with `hints`, or time words for date and time parameters."""
    text = item["messages"][-1]["content"]
    w = lambda s: set(re.findall(r"[a-z0-9]+", s.lower()))  # noqa: E731
    key = (w(k.replace("_", " ")) | {x for h in hints for x in w(str(h))}) - {"the", "a", "id", "of", "to", "in", "on", "at", "for", "start", "end", "date", "local"}
    timey = bool(re.search(r"time|date|after|before|start|end|duration|zone", k))
    hit = [c for c in clauses(text) if w(c) & key or (timey and TIMEY.search(c))]
    s = " ".join(hit)
    return s if hit and len(s) < 0.9 * len(text) else text


def evidence(item, att, k, other=None):
    """Words of the request, the public definition, and the error. `other` (the checker's value) is used only to choose which words of the request to quote."""
    a, p = att["call"]["arguments"] or {}, schema(item, att["call"]["name"]).get("properties", {})
    if k not in p:
        return f"'{k}' is not a parameter of this tool; it accepts {', '.join(p)}."
    d, text = p[k], item["messages"][-1]["content"]
    defn = (d.get("description") or "").strip()[:160]
    rule = f" Required form: {d['pattern']}" if "pattern" in d else f" Allowed: {', '.join(map(str, d['enum']))}" if "enum" in d else ""
    if k not in a:
        return f"'{k}' was not given. Definition: {defn}{rule} The request says: \"{said(item, k, d, [other] if other is not None else [])}\""
    v = json.dumps(a[k], ensure_ascii=False)
    words = re.findall(r"[a-z0-9]+", str(a[k]).lower())
    absent = a[k] in ("", [], None) or (words and not re.match(r"^\d{4}-\d{2}-\d{2}", str(a[k])) and not all(x in set(re.findall(r"[a-z0-9]+", text.lower())) for x in words))
    if absent and other is None:
        return f"'{k}' was given as {v}, but the request does not mention this value. Definition: {defn}{rule}"
    return f"'{k}' was given as {v}" + (", which does not appear in the request" if absent else "") + f". Definition: {defn}{rule} The request says: \"{said(item, k, d, [other] if other is not None else [])}\""


def hint(arm, item, att, kind, params, other=None):
    """Text added to the history note. R2: type and general advice. R3: + parameter names. R4: + evidence. other: the checker's arguments or {}."""
    t = TYPE[kind].format(t=att["call"]["name"] if att["call"] else "")
    if kind != "WRONG_ARGUMENTS":
        return t
    if arm == "R2" or not params:
        return t + ADVICE
    params = params[:CAP]
    one = len(params) == 1
    s = f"{t} Check {'this parameter' if one else 'these parameters'}: {', '.join(params)}."
    if arm == "R4":
        s += " " + " ".join(evidence(item, att, k, (other or {}).get(k)) for k in params)
    return s + ADVICE


def leaks(item, att, text, other):
    """Checker values that appear in the hint although they are neither in the request, the agent's own call, the schema nor the error. Must be empty."""
    src = (item["messages"][-1]["content"] + json.dumps(att["call"], ensure_ascii=False) + json.dumps(schema(item, att["call"]["name"]), ensure_ascii=False) + str(att["obs"]["error"])).lower()
    return [k for k, v in (other or {}).items() if v not in (None, "", [], {}) and str(v).lower() in text.lower() and str(v).lower() not in src]
