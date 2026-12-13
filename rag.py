"""Retrieval + answer generation. Used by app.py and evaluate.py."""
import os
from functools import lru_cache

import anthropic
import chromadb

import ingest

MODEL = os.getenv("LLM_MODEL", "claude-sonnet-5-5")
TOP_K = 4
REFUSAL = "I could not find this in the provided guidelines."
SYSTEM_PROMPT = f"""You answer questions about medical guidelines.
Use ONLY the context provided. If the context does not contain the answer,
reply with exactly: "{REFUSAL}"
After each claim, cite the source like [file.pdf, p.3].
You provide general information, not medical advice."""


@lru_cache(maxsize=1)
def collection():
    client = chromadb.PersistentClient(path=ingest.DB_DIR)
    try:
        found = client.get_collection("guidelines", embedding_function=ingest.embedder())
        if found.count():
            return found
    except Exception:
        pass
    return ingest.build()  # first run: create the index automatically


def retrieve(question):
    res = collection().query(query_texts=[question], n_results=TOP_K)
    return list(zip(res["documents"][0], res["metadatas"][0]))


def answer(question):
    hits = retrieve(question)
    context = "\n\n".join(f"[{m['source']}, p.{m['page']}]\n{doc}" for doc, m in hits)
    msg = anthropic.Anthropic().messages.create(
        model=MODEL,
        max_tokens=1500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"}],
    )
    text = "".join(block.text for block in msg.content if block.type == "text")
    sources = sorted({f"{m['source']} (p.{m['page']})" for _, m in hits})
    return text, sources
