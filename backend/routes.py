from flask import Blueprint, current_app, jsonify, render_template, request, session, redirect, url_for

from applications import eligibility as elig
from chatbot import assistant
from documents import repository as repo
from rag import pipeline
from authentication.google_auth import current_user

api = Blueprint("api", __name__, url_prefix="/api")
pages = Blueprint("pages", __name__)


def err(msg, code=400):
    return jsonify(error=msg), code


@pages.get("/")
def home():
    return render_template("index.html")


@pages.get("/login")
def login_page():
    if current_user():
        return redirect(url_for("pages.home"))
    return render_template("login.html")


@api.get("/me")
def me():
    return jsonify(user=current_user())


@api.post("/login")
def login():
    # Simple demo login for now, can be expanded to check DB
    d = request.get_json(silent=True) or {}
    user = d.get("username")
    pwd = d.get("password")
    
    if user == "admin" and pwd == "admin123":
        # Mock user for demo
        session.clear()
        session["uid"] = 1 # Assume admin is user 1 for demo
        return jsonify(ok=True)
    
    return err("Invalid credentials", 401)


@api.post("/logout")
def logout():
    session.clear()
    return jsonify(ok=True)


@api.get("/sectors")
def sectors():
    return jsonify(sectors=repo.sectors())


@api.get("/sectors/schemes")  # sector selection
def sector_schemes():
    name = request.args.get("name", "")
    return jsonify(schemes=[repo.brief(s) for s in repo.all_schemes() if s["sector"] == name])


@api.get("/schemes")
def list_schemes():
    return jsonify(schemes=[repo.brief(s) for s in repo.all_schemes()])


@api.get("/schemes/search")  # semantic search with honest keyword fallback
def search():
    q = (request.args.get("q") or "").strip()[:200]
    if not q:
        return jsonify(schemes=[], semantic=True)
    try:
        ids = list(dict.fromkeys(h["scheme_id"] for h in pipeline.retrieve(q)))
        if ids:
            return jsonify(schemes=[repo.brief(repo.get(i)) for i in ids], semantic=True)
    except Exception:
        current_app.logger.exception("semantic search failed")
    kw = q.lower()
    res = [repo.brief(s) for s in repo.all_schemes() if kw in (s["name"] + s["summary"] + s["sector"]).lower()]
    return jsonify(schemes=res, semantic=False)


@api.get("/schemes/<sid>")
def scheme_details(sid):
    s = repo.get(sid)
    return (jsonify(scheme=repo.public(s)) if s else err("Unknown scheme.", 404))


@api.get("/schemes/<sid>/documents")
def scheme_documents(sid):
    s = repo.get(sid)
    if not s:
        return err("Unknown scheme.", 404)
    return jsonify(documents=s["documents"], fee=s["fee"], free=s["free"], apply_url=s["apply_url"], steps=s["steps"])


@api.post("/schemes/<sid>/eligibility")
def eligibility(sid):
    s = repo.get(sid)
    if not s:
        return err("Unknown scheme.", 404)
    applicant = elig.clean_applicant(s, request.get_json(silent=True))
    return jsonify(eligibility=elig.evaluate(s, applicant))


@api.post("/chat")
def chat():
    d = request.get_json(silent=True) or {}
    msg = str(d.get("message", "")).strip()[:1000]
    if not msg:
        return err("Message is empty.")
    hist = [{"role": m["role"], "content": str(m["content"])[:2000]}
            for m in (d.get("history") or [])[-6:]
            if isinstance(m, dict) and m.get("role") in ("user", "assistant") and m.get("content")]
    try:
        return jsonify(assistant.answer(msg, hist))
    except Exception:
        current_app.logger.exception("chat failed")
        return err("The assistant is unavailable. Check Qdrant ingestion (python -m rag.ingest) and LLM settings.", 503)
