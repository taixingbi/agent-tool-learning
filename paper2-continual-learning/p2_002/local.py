"""One-at-a-time local inference that reuses the longest shared beginning (MLX). Safe for a 24B model on 32 GB: one prompt in memory at a time."""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
P2 = Path(__file__).resolve().parents[1]
ROOT = P2.parent
sys.path[:0] = [str(P2 / "selfcorrect"), str(ROOT)]
import engine as E  # noqa: E402
import mlx.core as mx  # noqa: E402
from mlx_lm import load  # noqa: E402
from mlx_lm.models.cache import make_prompt_cache, trim_prompt_cache  # noqa: E402

MISTRAL = ROOT / "data/raw/p2_models/mistral-small-3.2-24b-4bit"          # mlx-community conversion, revision 2a1d5eab...; Apache-2.0
HOLD = ROOT / "data/processed/p2_002/HOLD"                                # create this file to keep the 24B model from loading
SWAP_LIMIT_MB = 6000


def swap_mb():
    return float(re.search(r"used = ([\d.]+)M", subprocess.run(["sysctl", "vm.swapusage"], capture_output=True, text=True).stdout).group(1))


class Seq:
    def __init__(self, key):
        self.key = key
        if key == "mistral24b-4bit":
            while HOLD.exists():                                                # another job is using the GPU memory
                print("waiting for", HOLD, flush=True)
                time.sleep(20)
            mx.set_memory_limit(19 << 30)
            self.model, self.tok = load(str(MISTRAL), tokenizer_config={"fix_mistral_regex": True})       # without the flag this conversion splits text wrongly
        else:
            from huggingface_hub import snapshot_download
            repo, rev = E.MODELS[key]
            self.model, self.tok = load(snapshot_download(repo, revision=rev, local_files_only=True))
        self.cache, self.ids = make_prompt_cache(self.model), []
        self.swap0 = swap_mb()

    def render(self, messages, tools=None):
        if self.key != "mistral24b-4bit":
            return self.tok.apply_chat_template(messages, tools=tools, add_generation_prompt=True, tokenize=False)
        # Mistral's own tool format (the converted chat template has none); requests here are single user messages
        s = "<s>"
        last = max(i for i, m in enumerate(messages) if m["role"] == "user")
        for i, m in enumerate(messages):
            if m["role"] == "system":
                s += f"[SYSTEM_PROMPT]{m['content']}[/SYSTEM_PROMPT]"
            elif m["role"] == "user":
                if tools and i == last:
                    s += f"[AVAILABLE_TOOLS]{json.dumps(tools, ensure_ascii=False)}[/AVAILABLE_TOOLS]"
                s += f"[INST]{m['content']}[/INST]"
            else:
                s += m["content"] + "</s>"
        return s

    def _feed(self, prompt):
        """Logits after the prompt; only tokens that differ from the previous prompt are computed."""
        ids = self.tok.encode(prompt, add_special_tokens=False)
        k = min(len(os.path.commonprefix([ids, self.ids])), len(ids) - 1)
        trim_prompt_cache(self.cache, len(self.ids) - k)
        new = ids[k:]
        for i in range(0, len(new), 512):
            out = self.model(mx.array(new[i:i + 512])[None], cache=self.cache)
            mx.eval(out[:, -1], [c.state for c in self.cache])
        self.ids = ids
        return out[0, -1].astype(mx.float32), len(ids), len(new)

    def p_yes(self, prompt):
        t = time.time()
        lg, n, new = self._feed(prompt)
        y, no = (self.tok.encode(x, add_special_tokens=False)[0] for x in ("Yes", "No"))
        return {"p_yes": float(mx.sigmoid(lg[y] - lg[no]).item()), "n_prompt": n, "n_new": new, "s": round(time.time() - t, 3)}

    def greedy(self, prompt, max_tokens=200, call_only=False):
        """call_only: stop after 12 tokens if no tool call has started (Mistral starts a call with [TOOL_CALLS])."""
        t = time.time()
        lg, n, _ = self._feed(prompt)
        out = []
        while len(out) < max_tokens:
            x = int(mx.argmax(lg).item())
            if x in self.tok.eos_token_ids:
                break
            out.append(x)
            if call_only and len(out) == 12 and "[TOOL_CALLS]" not in self.tok.decode(out):
                break
            lg = self.model(mx.array([[x]]), cache=self.cache)[0, -1]
            self.ids.append(x)
        return {"text": self.tok.decode(out), "n_prompt": n, "n_out": len(out), "s": round(time.time() - t, 3)}

    def safe(self):
        """Stop when this process pushes the machine deep into swap."""
        return swap_mb() - self.swap0 < SWAP_LIMIT_MB


def parse_mistral(text):
    """[TOOL_CALLS]name{json} , name[ARGS]{json}, or [TOOL_CALLS][{...}]  -> call or None."""
    text = text.replace("<SPECIAL_32>", "[ARGS]").replace("<SPECIAL_31>", "[CALL_ID]")
    if "[TOOL_CALLS]" not in text:
        return None
    body = text.split("[TOOL_CALLS]", 1)[1].strip()
    try:
        if body.startswith("["):
            o, _ = json.JSONDecoder().raw_decode(body)
            return {"name": o[0]["name"], "arguments": o[0].get("arguments", {})}
        m = re.match(r"([\w.-]+)\s*(?:\[CALL_ID\]\w+)?\s*(?:\[ARGS\])?\s*(\{.*)", body, re.S)
        o, _ = json.JSONDecoder().raw_decode(m.group(2))
        return {"name": m.group(1), "arguments": o}
    except (ValueError, KeyError, AttributeError, IndexError, TypeError):
        return {"name": None, "arguments": None}
