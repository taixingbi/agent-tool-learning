"""All text shown to the agent and to the verifier. Nothing here reads a label."""
import json

CAUSES = ("WRONG_TOOL", "WRONG_ARGUMENTS", "MISSING_ARGUMENTS", "TOOL_UNAVAILABLE", "NO_TOOL_NEEDED")
DIAG = ("That step did not complete my request. Name the most likely cause. Reply with one of WRONG_TOOL, WRONG_ARGUMENTS, MISSING_ARGUMENTS, "
        "TOOL_UNAVAILABLE, NO_TOOL_NEEDED, then a colon and one short sentence. Do not call a tool yet.")


def base(item):
    return ([{"role": "system", "content": item["system"]}] if item["system"] else []) + item["messages"]


GRANITE = False          # set by run.py: how the agent model writes its own calls


def call_text(call):
    if GRANITE:
        return "<|tool_call|>" + json.dumps([call], ensure_ascii=False)
    return "<tool_call>\n" + json.dumps(call, ensure_ascii=False) + "\n</tool_call>"


def seen(att):
    """What the agent saw after its step."""
    o = att["obs"]
    return o["error"] if o["status"] == "error" else o["result"]


def after_failure(item, att):
    m = base(item)
    if att["call"] is None:
        return m + [{"role": "assistant", "content": att["text"][:1200] or "(no reply)"}]
    return m + [{"role": "assistant", "content": call_text(att["call"])}, {"role": "tool", "content": seen(att) or "null"}]


def diagnosis(item, att):
    return after_failure(item, att) + [{"role": "user", "content": DIAG}]


def correction(item, att, diag=None, cause=None):
    """The original conversation again, with a note about the failed step (A1: a first version that continued the failed dialogue made the agent
    explain itself in text instead of acting)."""
    c = att["call"]
    what = f"An earlier try called {json.dumps(c, ensure_ascii=False)[:600]} and got: {(seen(att) or 'null')[:500]}" if c else f"An earlier try called no tool and replied: {att['text'][:400]}"
    note = f"(Note: {what}\nThat did not complete this request." + (f" Likely cause: {diag.strip()[:300]}" if diag else "") + \
        ("" if cause == "NO_TOOL_NEEDED" else " Make the corrected tool call now.") + ")"
    m = [dict(x) for x in base(item)]
    if m[-1]["role"] == "user":
        m[-1]["content"] += "\n\n" + note
    else:
        m.append({"role": "user", "content": note})
    return m


def parse_cause(text):
    hits = [(text.upper().find(c), c) for c in CAUSES if c in text.upper()]
    return min(hits)[1] if hits else "UNPARSED"


def verifier(item, att):
    """Same question for the independent verifier and for the agent's self-check. Tools come first so that prompts share a beginning."""
    tl = "\n".join(f"- {t['function']['name']}({', '.join(t['function']['parameters'].get('properties', {}))}): {t['function']['description'][:160]}" for t in item["tools"])
    conv = "\n".join(f"{m['role'].upper()}: {m['content'][:500]}" for m in item["messages"][-6:])
    ctx = f"CONTEXT: {item['system'][:500]}\n" if item["system"] else ""
    c, o = att["call"], att["obs"]
    if c is None:
        act = f"The assistant called no tool and replied:\n{att['text'][:600]}"
        q = "Is replying without a tool call the right next step for the user's latest request?"
    else:
        full = next((t["function"] for t in item["tools"] if t["function"]["name"] == c.get("name")), None)
        act = (f"The assistant called:\n{json.dumps(c, ensure_ascii=False)[:800]}\n" + (f"Definition of this tool:\n{json.dumps(full['parameters'], ensure_ascii=False)[:1200]}\n" if full else "")
               + (f"The call failed with: {o['error']}" if o["status"] == "error" else f"The call returned: {(o['result'] or 'null')[:900]}"))
        q = "Is this the right tool with the right arguments for the next step of the user's latest request, and does the result fit that request?"
    return [{"role": "system", "content": "You check the work of an assistant that uses tools. Be strict about the choice of tool, every argument value, and filters the user asked for. Answer only Yes or No."},
            {"role": "user", "content": f"AVAILABLE TOOLS\n{tl}\n\n{ctx}CONVERSATION\n{conv}\n\nSTEP TO CHECK\n{act}\n\n{q} Answer Yes or No."}]
