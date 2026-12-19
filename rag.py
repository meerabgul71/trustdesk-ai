"""RAG over the bank's policy documents: chunk by '## ' headings, embed with Gemini,
cosine similarity with numpy (no vector-DB dependency, so it is tiny and easy to deploy)."""
import hashlib
import json
import re

import numpy as np

import config
import llm

_cache = {}


def load_chunks():
    chunks = []
    for path in sorted(config.POLICY_DIR.glob("*.md")):
        for part in re.split(r"(?m)^## ", path.read_text(encoding="utf-8"))[1:]:
            title, _, body = part.partition("\n")
            chunks.append({"source": path.name, "title": title.strip(), "text": f"{title.strip()}\n{body.strip()}"})
    return chunks


def _digest(chunks):
    raw = json.dumps(chunks, sort_keys=True) + ("mock" if config.MOCK else "live")
    return hashlib.sha256(raw.encode()).hexdigest()


def load_or_build():
    chunks = load_chunks()
    if not chunks:
        raise RuntimeError(f"No policy documents found in {config.POLICY_DIR}")
    digest = _digest(chunks)
    meta = json.loads(config.INDEX_META.read_text()) if config.INDEX_META.exists() else {}
    if config.INDEX_VEC.exists() and meta.get("digest") == digest:
        vecs = np.load(config.INDEX_VEC)
    else:
        vecs = llm.embed([c["text"] for c in chunks])
        config.DATA_DIR.mkdir(exist_ok=True)
        np.save(config.INDEX_VEC, vecs)
        config.INDEX_META.write_text(json.dumps({"digest": digest, "n": len(chunks)}))
    _cache.update(chunks=chunks, vecs=vecs)
    return len(chunks)


def retrieve(query, k=3):
    if not _cache:
        load_or_build()
    q = llm.embed([query], "RETRIEVAL_QUERY")[0]
    scores = _cache["vecs"] @ q
    top = np.argsort(-scores)[:k]
    return [(float(scores[i]), _cache["chunks"][i]) for i in top]
