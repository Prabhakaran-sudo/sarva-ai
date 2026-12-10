# Government Schemes Portal

Flask + Qdrant (RAG) + LLM chatbot + Google sign-in. Frontend: plain HTML, CSS, JavaScript.
Scheme data in `documents/schemes.json` is **sample data**: replace it with verified official information.

## Setup
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                  # then edit .env
python -m rag.ingest                                  # chunk + embed + store schemes in Qdrant
python app.py                                         # http://127.0.0.1:5000
```

## What you must configure (nothing is faked)
| Item | How |
|---|---|
| LLM | Set `LLM_PROVIDER` (anthropic/openai/gemini) and `LLM_API_KEY`. Without a key the chatbot returns retrieved passages only. |
| Google sign-in | Google Cloud Console > Credentials > OAuth client (Web). Authorized redirect URI: `http://127.0.0.1:5000/auth/callback`. Put ID/secret in `.env`. Use `127.0.0.1` consistently in the browser. |
| Qdrant | Default: local on-disk (`qdrant_data/`). For a server: `docker run -p 6333:6333 qdrant/qdrant`, set `QDRANT_URL=http://localhost:6333` (add `QDRANT_API_KEY` for Qdrant Cloud). |
| Embeddings | `fastembed` downloads `BAAI/bge-small-en-v1.5` on first run (needs internet). For Tamil text use a multilingual model via `EMBED_MODEL`, then re-run ingest. |
| Application process | Guidance only. The portal checks eligibility, displays document checklists and step-by-step instructions, and links to the official scheme website. Users complete and submit applications themselves on that official website. This project does not collect application documents or submit applications. |

## Structure
`backend/` app factory and routes · `templates/`, `static/` UI · `chatbot/` LLM + assistant · `rag/` chunking, embeddings, pipeline ·
`qdrant/` vector store · `authentication/` Google OAuth · `applications/` eligibility + application workflow ·
`documents/` scheme data · `config/` settings + SQLite (users, applications) · `frontend/` original design assets.

## Notes
- Tune `RAG_MIN_SCORE` if relevant questions return "not found" or unrelated ones return answers.
- Production: run behind HTTPS with `COOKIE_SECURE=true`, use gunicorn, add rate limiting, and move uploads to private storage.

## Push to GitHub
```bash
git init && git add . && git status      # confirm .env is NOT listed
git commit -m "Initial commit: Government Schemes Portal"
git branch -M main
git remote add origin https://github.com/Prabhakaran-sudo/gov-schemes-portal.git
git push -u origin main
```
