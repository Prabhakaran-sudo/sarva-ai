from chatbot.llm import LLMNotConfigured, generate
from rag.pipeline import retrieve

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


def answer(message, history):
    while history and history[0]["role"] != "user":
        history = history[1:]
    prev = [m["content"] for m in history if m["role"] == "user"]
    hits = retrieve((prev[-1] + " " + message) if prev else message)  # earlier question helps follow-ups
    if not hits:
        return {"reply": NOT_FOUND, "sources": [], "sectors": []}
    sources = list(dict.fromkeys(h["scheme_name"] for h in hits))
    sectors = list(dict.fromkeys(h["sector"] for h in hits))
    context = "\n\n".join(f"[{i + 1}] {h['text']}" for i, h in enumerate(hits))
    msgs = history[-6:] + [{"role": "user", "content": f"CONTEXT:\n{context}\n\nQUESTION: {message}"}]
    try:
        reply = generate(SYSTEM, msgs)
    except Exception as e:
        reply = (f"Here is the information "
                 "from the scheme documents:\n\n" + "\n\n".join(h["text"] for h in hits[:3]))
    return {"reply": reply, "sources": sources, "sectors": sectors}
