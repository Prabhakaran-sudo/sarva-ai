import sqlite3
from flask import g
from config.settings import S

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
  id INTEGER PRIMARY KEY, google_sub TEXT UNIQUE NOT NULL, email TEXT NOT NULL,
  name TEXT, picture TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS applications(
  id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
  scheme_id TEXT NOT NULL, status TEXT NOT NULL, reference_number TEXT, message TEXT,
  data TEXT NOT NULL, consent_at TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP, updated_at TEXT DEFAULT CURRENT_TIMESTAMP);
"""


def get_db():
    if "db" not in g:
        S.DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(S.DATABASE_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


def init_db(app):
    @app.teardown_appcontext
    def _close(_):
        db = g.pop("db", None)
        if db:
            db.close()
    with app.app_context():
        get_db().executescript(SCHEMA)
