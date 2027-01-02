"""Sentence embeddings with BGE-small (MLX, 33M parameters, already in the local cache), for retrieval of similar experiences."""
import glob
import json
import os
from pathlib import Path

import numpy as np


def embed(texts, batch=64):
    import mlx.core as mx
    from tokenizers import Tokenizer
    d = Path(sorted(glob.glob(os.path.expanduser("~/.cache/huggingface/hub/models--BAAI--bge-small-en-v1.5/snapshots/*/model.safetensors")))[0]).parent
    w, c, tk = mx.load(str(d / "model.safetensors")), json.loads((d / "config.json").read_text()), Tokenizer.from_file(str(d / "tokenizer.json"))
    w = {k.removeprefix("bert."): v.astype(mx.float32) for k, v in w.items() if v.dtype != mx.int64}
    tk.enable_padding()
    tk.enable_truncation(256)
    H, eps = c["num_attention_heads"], c["layer_norm_eps"]
    lin = lambda x, n: x @ w[n + ".weight"].T + w[n + ".bias"]  # noqa: E731
    ln = lambda x, n: mx.fast.layer_norm(x, w[n + ".weight"], w[n + ".bias"], eps)  # noqa: E731
    out = []
    for i in range(0, len(texts), batch):
        e = tk.encode_batch(texts[i:i + batch])
        ids, m = mx.array([x.ids for x in e]), mx.array([x.attention_mask for x in e])
        x = w["embeddings.word_embeddings.weight"][ids] + w["embeddings.position_embeddings.weight"][mx.arange(ids.shape[1])] + w["embeddings.token_type_embeddings.weight"][0]
        x = ln(x, "embeddings.LayerNorm")
        mask = (m[:, None, None, :] == 1)
        B, L, D = x.shape
        sp = lambda y: y.reshape(B, L, H, D // H).transpose(0, 2, 1, 3)  # noqa: E731,B023
        for n in range(c["num_hidden_layers"]):
            p = f"encoder.layer.{n}."
            a = mx.fast.scaled_dot_product_attention(*(sp(lin(x, p + "attention.self." + k)) for k in ("query", "key", "value")), scale=(D // H) ** -.5, mask=mask)
            x = ln(x + lin(a.transpose(0, 2, 1, 3).reshape(B, L, D), p + "attention.output.dense"), p + "attention.output.LayerNorm")
            g = lin(x, p + "intermediate.dense")
            g = g * (1 + mx.erf(g / 2 ** .5)) / 2
            x = ln(x + lin(g, p + "output.dense"), p + "output.LayerNorm")
        v = x[:, 0]
        v = v / mx.linalg.norm(v, axis=1, keepdims=True)
        mx.eval(v)
        out.append(np.array(v))
    return np.concatenate(out)
