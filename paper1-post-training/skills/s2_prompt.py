"""S2 (D-098; preparation only): agent-owned routing prompt / routing skill, separated from the frozen tool catalogue.

The model input of every S2 arm is
    [system]  agent system prompt  (+ assembled routing skill)        <- the ONLY thing S2 may change
    [user]    the R_name user message, byte-identical to Paper 1:     <- frozen third-party catalogue + request
              "Available tools:\n- name: description[:400] ...\n\nUser request: ...\n\nAnswer with one tool name from the list or NO_CALL."
so tool names, descriptions, schemas, candidate sets / order, labels, decoding and the parser are untouched. P0 is the
original R_name system prompt (routing/conditions.py SYSTEM_NAME); render_s2(tok, ex, SYSTEM_NAME) == C.render(tok, ex,
"R_name") exactly (tested).

A routing skill is a versioned list of modules {"id", "title", "text"}; `assemble(skill, layout)` builds the system
prompt. layout "modular" = numbered titled sections; layout "flat" = the same module texts joined as one paragraph
(the organization control: identical content, different organization). The output-format sentence of P0 is always
kept last, so a single-call, 32-token greedy answer stays parseable.

CLI (CPU): .venv/bin/python paper1-post-training/skills/s2_prompt.py   -> results/S2_catalogue_hashes.json
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in ("paper1-tool-routing", "paper1-post-training/skills"):
    if str(ROOT / p) not in sys.path:
        sys.path.insert(0, str(ROOT / p))
from routing import conditions as C  # noqa: E402

P0 = C.SYSTEM_NAME
FORMAT_RULE = "Output only one tool name from the list, or NO_CALL, and nothing else."


def user_message(ex):
    return C._routing_user(ex, "R_name", C.identifiers(ex, "R_name"))


def catalogue_hash(ex):
    """sha256 of the frozen third-party part of one item: candidate (tool_id, name, description) in order + request"""
    blob = json.dumps({"request": ex["request"], "candidates": [[c["tool_id"], c["name"], c["description"]] for c in ex["candidates"]]},
                      sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blob.encode()).hexdigest()


def set_hash(items):
    h = hashlib.sha256()
    for ex in sorted(items, key=lambda e: e["id"]):
        h.update((ex["id"] + ":" + catalogue_hash(ex) + "\n").encode())
    return h.hexdigest()


def assemble(skill, layout="modular"):
    mods = [m for m in skill["modules"] if m.get("enabled", True)]
    if layout == "modular":
        body = "\n\n".join(f"{k + 1}. {m['title']}\n{m['text'].strip()}" for k, m in enumerate(mods))
    elif layout == "flat":
        body = " ".join(m["text"].strip() for m in mods)
    else:
        raise ValueError(layout)
    head = skill.get("preamble", "You route user requests to tools.").strip()
    return f"{head}\n\n{body}\n\n{FORMAT_RULE}"


def render_s2(tok, ex, system_text):
    msgs = [{"role": "system", "content": system_text}, {"role": "user", "content": user_message(ex)}]
    return tok.apply_chat_template(msgs, add_generation_prompt=True, tokenize=False)


def main():
    import s1_common as S
    sets = {"utrb_v1": S.utrb_items(), "s1_opt": S.rows(S.S1 / "s1_opt.jsonl"), "s1_val": S.rows(S.S1 / "s1_val.jsonl")}
    out = {"decision": "D-098", "status": "catalogue frozen for S2; any S2 arm must reproduce these hashes",
           "p0_system_sha256": hashlib.sha256(P0.encode()).hexdigest(), "conditions_py_sha256": S.sha(ROOT / "paper1-tool-routing/routing/conditions.py"),
           "registry_sha256": S.sha(S.PROC / "registry.jsonl"),
           "sets": {k: {"items": len(v), "catalogue_set_sha256": set_hash(v)} for k, v in sets.items()},
           "confirm3_file_sha256_sealed_not_read": json.load(open(ROOT / "data/manifests/derived/pt_s1.json"))["files"]["confirm3"]["sha256"]}
    p = ROOT / "results/S2_catalogue_hashes.json"
    p.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
