from config.settings import S
from documents import repository as repo
from qdrant import store
from rag import embedder
from rag.chunker import chunk_text


def scheme_text(s):
    fee = "Free" if s["free"] else (f"Paid, fee Rs {s['fee']}" if s.get("fee") is not None else "Cost or contribution varies; check official terms")
    return "\n\n".join([
        f"{s['name']} - {s['sector']} ({s['level']}), {fee}",
        s["summary"],
        "Eligibility criteria: " + "; ".join(r["label"] for r in s["eligibility"]["rules"]) + ". "
        + " ".join(s["eligibility"].get("notes", [])),
        "Required documents: " + ", ".join(d["name"] for d in s["documents"]),
        "How to apply: " + " ".join(f"{i + 1}. {t}" for i, t in enumerate(s["steps"]))
        + f" Official website: {s['apply_url']}",
    ])


def ingest():
    """Chunk every scheme document, embed it and store it in Qdrant."""
    items = []
    for s in repo.all_schemes():
        for i, c in enumerate(chunk_text(scheme_text(s))):
            items.append((f"{s['id']}:{i}", f"{s['name']}: {c}",
                          {"scheme_id": s["id"], "scheme_name": s["name"], "sector": s["sector"], "chunk": i}))
    vecs = embedder.embed([t for _, t, _ in items])
    store.reset_collection(len(vecs[0]))
    store.upsert([(k, v, {**p, "text": t}) for (k, t, p), v in zip(items, vecs)])
    return len(items)


def retrieve(query, sector=None, k=None):
    hits = store.search(embedder.embed([query])[0], k or S.RAG_TOP_K, sector)
    return [{"score": h.score, **h.payload} for h in hits if h.score >= S.RAG_MIN_SCORE]
