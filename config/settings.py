import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
_e = os.getenv


class S:
    BASE_DIR = BASE_DIR
    SECRET_KEY = _e("FLASK_SECRET_KEY") or os.urandom(24).hex()  # sessions reset on restart if unset
    COOKIE_SECURE = _e("COOKIE_SECURE", "false").lower() == "true"
    DATABASE_PATH = Path("/tmp/portal.db") if _e("VERCEL") else BASE_DIR / "instance" / "portal.db"
    UPLOAD_DIR = BASE_DIR / "instance" / "uploads"
    SCHEMES_FILE = BASE_DIR / "documents" / "schemes.json"
    GOOGLE_CLIENT_ID = _e("GOOGLE_CLIENT_ID")
    GOOGLE_CLIENT_SECRET = _e("GOOGLE_CLIENT_SECRET")
    QDRANT_URL = _e("QDRANT_URL")
    QDRANT_API_KEY = _e("QDRANT_API_KEY")
    QDRANT_PATH = Path("/tmp/qdrant_data") if _e("VERCEL") else BASE_DIR / "qdrant_data"
    QDRANT_COLLECTION = _e("QDRANT_COLLECTION", "gov_schemes")
    EMBED_MODEL = _e("EMBED_MODEL", "BAAI/bge-small-en-v1.5")
    RAG_TOP_K = int(_e("RAG_TOP_K", "5"))
    RAG_MIN_SCORE = float(_e("RAG_MIN_SCORE", "0.4"))
    LLM_PROVIDER = _e("LLM_PROVIDER", "anthropic").lower()
    LLM_API_KEY = _e("LLM_API_KEY")
    LLM_MODEL = _e("LLM_MODEL") or {"anthropic": "claude-sonnet-5-5", "openai": "gpt-4o-mini",
                                    "gemini": "gemini-2.0-flash"}.get(LLM_PROVIDER)
