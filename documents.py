"""Read and search the text files in the docs/ folder."""
import hashlib
import json
import math
import os
import urllib.request

from storage import ROOT, load, save

DOCS = ROOT / "docs"
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")
EMBED_URL = os.getenv("OLLAMA_URL", "http://localhost:11434") + "/api/embed"
TYPES = {".txt", ".md", ".csv"}
MAX_CHARS = 6000


def _files():
    root = DOCS.resolve()
    return sorted(
        p for p in DOCS.rglob("*")
        if p.is_file() and p.suffix.lower() in TYPES and p.resolve().is_relative_to(root)
    )


def _read(path):
    return path.read_text(encoding="utf-8", errors="replace")


def list_files():
    return "\n".join(p.relative_to(DOCS).as_posix() for p in _files()) or "docs/ has no files."


def read_file(name):
    path = (DOCS / name).resolve()
    if not path.is_relative_to(DOCS.resolve()) or path.suffix.lower() not in TYPES:
        return "Only .txt, .md and .csv files inside docs/ can be read."
    if not path.is_file():
        return f"No such file. Available:\n{list_files()}"
    text = _read(path)
    return text if len(text) <= MAX_CHARS else text[:MAX_CHARS] + "\n[File cut off here]"


def _chunks():
    for path in _files():
        text = _read(path)
        for start in range(0, len(text), 700):
            yield path.name, text[start:start + 800]


def _embed(texts):
    body = json.dumps({"model": EMBED_MODEL, "input": texts}).encode()
    request = urllib.request.Request(EMBED_URL, data=body, headers={"content-type": "application/json"})
    with urllib.request.urlopen(request, timeout=300) as response:
        return json.load(response)["embeddings"]


def _similarity(a, b):
    size = math.hypot(*a) * math.hypot(*b)
    return sum(x * y for x, y in zip(a, b)) / size if size else 0.0


def _rank_by_meaning(query, chunks):
    cache = load("embeddings.json", {})
    keys = [hashlib.sha256(f"{EMBED_MODEL}\n{text}".encode()).hexdigest() for _, text in chunks]
    new = {k: text for k, (_, text) in zip(keys, chunks) if k not in cache}
    if new:
        cache.update(zip(new, _embed(["search_document: " + t for t in new.values()])))
        save("embeddings.json", cache)
    target = _embed(["search_query: " + query])[0]
    scores = [_similarity(target, cache[k]) for k in keys]
    return [chunk for _, chunk in sorted(zip(scores, chunks), key=lambda s: s[0], reverse=True)]


def _rank_by_words(query, chunks):
    words = [w for w in query.lower().split() if len(w) > 2]
    scored = [(sum(w in text.lower() for w in words), (name, text)) for name, text in chunks]
    return [chunk for score, chunk in sorted(scored, key=lambda s: s[0], reverse=True) if score]


def search_documents(query):
    chunks = list(_chunks())
    if not chunks:
        return "docs/ has no files."
    try:
        ranked = _rank_by_meaning(query, chunks)
    except OSError:  # embedding model not available
        ranked = _rank_by_words(query, chunks)
    return "\n\n".join(f"[{name}]\n{text}" for name, text in ranked[:3]) or "Nothing relevant found."
