import logging
import os
import re

from chatbot.llm import generate
from documents import repository as repo
from rag.pipeline import retrieve, scheme_text

log = logging.getLogger(__name__)

SYSTEM = (
    "You are the assistant of a Government Schemes Portal for Tamil Nadu and India. "
    "Answer ONLY from the CONTEXT passages. If the context does not contain the answer, say you do not have "
    "that information in the portal's documents and point to the official website. Never invent schemes, "
    "amounts, dates, eligibility rules, documents or URLs. Never declare that the user is eligible; explain "
    "the criteria and suggest the portal's eligibility checker. Name the schemes you refer to. Be concise. "
    "If the user writes in Tamil, answer in Tamil."
)
NOT_FOUND = ("I couldn't find this in the scheme documents available on the portal. "
             "Please check the official website or contact the concerned department.")


def keyword_hits(query):
    """Backup search used only if Qdrant or the embedding model fails."""
    words = {w for w in re.findall(r"\w{3,}", query.lower()) if w not in {"the", "for", "and", "what", "how", "are", "scheme", "schemes"}}
    scored = []
    for s in repo.all_schemes():
        text = scheme_text(s)
        score = sum((w in text.lower()) + 3 * (w in s["name"].lower()) for w in words)
        if score:
            scored.append((score, {"text": text, "scheme_name": s["name"], "sector": s["sector"]}))
    return [h for _, h in sorted(scored, key=lambda x: -x[0])[:3]]


def answer(message, history):
    while history and history[0]["role"] != "user":
        history = history[1:]
    prev = [m["content"] for m in history if m["role"] == "user"]
    query = (prev[-1] + " " + message) if prev else message  # earlier question helps follow-ups
    try:
        # Vercel without Qdrant Cloud has no ingested data, so use keyword search directly
        if os.getenv("VERCEL") and not os.getenv("QDRANT_URL"):
            hits = keyword_hits(query)
        else:
            hits = retrieve(query)
    except Exception:
        log.exception("Qdrant search failed, using keyword search")
        hits = keyword_hits(query)
    if not hits:
        return {"reply": NOT_FOUND, "sources": [], "sectors": []}
    sources = list(dict.fromkeys(h["scheme_name"] for h in hits))
    sectors = list(dict.fromkeys(h["sector"] for h in hits))
    context = "\n\n".join(f"[{i + 1}] {h['text']}" for i, h in enumerate(hits))
    msgs = history[-6:] + [{"role": "user", "content": f"CONTEXT:\n{context}\n\nQUESTION: {message}"}]
    try:
        reply = generate(SYSTEM, msgs)
    except Exception as e:  # no key, no credit, network or API error
        log.warning("LLM unavailable: %s", e)
        reply = ("AI answers are unavailable right now, so here is the closest information "
                 "from the scheme documents:\n\n" + "\n\n".join(h["text"] for h in hits[:2]))
    return {"reply": reply, "sources": sources, "sectors": sectors}