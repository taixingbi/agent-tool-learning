"""Local batched inference on Apple silicon (MLX); no server, no shared service. Runs in .venv-p2.

Prompts that share a long beginning (system text and tool definitions) share one precomputed cache."""
from __future__ import annotations

import collections
import importlib
import os
import time

os.environ.setdefault("HF_HUB_OFFLINE", "1")
import mlx.core as mx  # noqa: E402
from mlx_lm import load  # noqa: E402
from mlx_lm.models.cache import make_prompt_cache  # noqa: E402

G = importlib.import_module("mlx_lm.generate")
MODELS = {"qwen1.5b": ("Qwen/Qwen2.5-1.5B-Instruct", "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"),
          "granite2b": ("ibm-granite/granite-3.1-2b-instruct", "bbc2aed595bd38bd770263dc3ab831db9794441d"),
          "qwen7b-4bit": ("mlx-community/Qwen2.5-7B-Instruct-4bit", "c26a38f6a37d0a51b4e9a1eb3026530fa35d9fed")}


PREFILL = 5000         # unshared prompt tokens processed together; larger batches pushed a 32 GB machine into swap
LIGHT = bool(os.environ.get("P2_LIGHT"))          # P2-003: stay near 5 GB beside another job (same outputs are not guaranteed bit for bit, as batches differ)
if LIGHT:
    PREFILL = 4000
if os.environ.get("P2_CPU"):
    mx.set_default_device(mx.cpu)
mx.set_cache_limit((1 << 28) if LIGHT else (2 << 30))
mx.set_memory_limit((5 << 30) if LIGHT else (14 << 30))


class Engine:
    def __init__(self, key, batch=12):
        from huggingface_hub import snapshot_download
        repo, rev = MODELS[key]
        self.key, self.batch, self.peak = key, batch, 0
        self.model, self.tok = load(snapshot_download(repo, revision=rev, local_files_only=True))

    def render(self, messages, tools=None):
        return self.tok.apply_chat_template(messages, tools=tools, add_generation_prompt=True, tokenize=False)

    def _prefix(self, ids):
        c = make_prompt_cache(self.model)
        for i in range(0, len(ids), 1024):
            self.model(mx.array(ids[i:i + 1024])[None], cache=c)
            mx.eval([x.state for x in c])
        return c

    def run(self, prompts, max_tokens=160, temperature=0.0, seed=0, score=None, budget_s=1e9):
        """-> one dict per prompt: text, n_prompt, n_out, s (batch time share); with score=(yes, no) -> p_yes instead of text."""
        from mlx_lm.sample_utils import make_sampler
        enc = [self.tok.encode(p, add_special_tokens=False) for p in prompts]
        order = sorted(range(len(enc)), key=lambda i: enc[i])        # neighbours share the longest beginnings
        groups = []
        for i in order:
            if groups:
                g = groups[-1]
                n = os.path.commonprefix([enc[g[0]], enc[i]])
                keep = len(n)
                if len(g) < self.batch and keep >= 200 and keep >= 0.5 * min(g_min(g, enc), len(enc[i])):
                    g.append(i)
                    continue
            groups.append([i])
        out, last, t00 = [None] * len(enc), (None, None), time.time()
        mx.random.seed(seed)
        sampler = make_sampler(temp=temperature) if temperature > 0 else None
        # singletons are batched together without a shared cache
        single = [g[0] for g in groups if len(g) == 1]
        groups = [g for g in groups if len(g) > 1] + [single[i:i + self.batch] for i in range(0, len(single), self.batch)]
        yes = no = None
        if score:
            yes, no = (self.tok.encode(x, add_special_tokens=False)[0] for x in score)
        for g in split(groups, enc):
            t0 = time.time()
            pre = os.path.commonprefix([enc[i] for i in g])
            k = min(len(pre), min(len(enc[i]) for i in g) - 1)
            caches = None
            if last[0] and all(enc[i][:len(last[0])] == last[0] and len(enc[i]) > len(last[0]) for i in g) and len(last[0]) >= 0.5 * k:
                k = len(last[0])                                  # the previous cache still fits
                caches = [last[1] for _ in g]
            elif k >= 200 and len(g) > 1:
                if last[0] != pre[:k]:
                    last = (pre[:k], self._prefix(pre[:k]))
                caches = [last[1] for _ in g]
            else:
                k = 0
            gen = G.BatchGenerator(self.model, stop_tokens=[[t] for t in self.tok.eos_token_ids], sampler=sampler, completion_batch_size=self.batch,
                                   prefill_batch_size=self.batch)
            uids = gen.insert([enc[i][k:] for i in g], [1 if score else max_tokens] * len(g), caches=caches)
            acc, pr = collections.defaultdict(list), {}
            while rs := gen.next_generated():
                for r in rs:
                    if score:
                        lp = r.logprobs
                        pr[r.uid] = float(1 / (1 + mx.exp(lp[no] - lp[yes]).item()))
                    elif r.finish_reason != "stop":
                        acc[r.uid].append(r.token)
            gen.close()
            mx.clear_cache()
            dt = (time.time() - t0) / len(g)
            for u, i in zip(uids, g):
                out[i] = {"n_prompt": len(enc[i]), "s": round(dt, 3)}
                out[i].update({"p_yes": pr[u]} if score else {"text": self.tok.decode(acc[u]), "n_out": len(acc[u])})
            if LIGHT and mx.get_peak_memory() > self.peak + (1 << 28):
                self.peak = mx.get_peak_memory()
                print(f"peak memory {self.peak / (1 << 30):.1f} GB", flush=True)
            if time.time() - t00 > budget_s:
                break
        return out


def split(groups, enc):
    """Cut a group so that its unshared part stays under PREFILL tokens."""
    for g in groups:
        pre = len(os.path.commonprefix([enc[i] for i in g]))
        pre = pre if pre >= 200 and len(g) > 1 else 0
        cur, n = [], 0
        for i in sorted(g, key=lambda i: len(enc[i])):
            m = len(enc[i]) - pre
            if cur and max(n, m) * (len(cur) + 1) > PREFILL:
                yield cur
                cur, n = [], 0
            cur.append(i)
            n = max(n, m)
        yield cur


def g_min(g, enc):
    return min(len(enc[i]) for i in g)
