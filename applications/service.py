import json
from pathlib import Path
from werkzeug.utils import secure_filename

from config.db import get_db
from config.settings import S

ALLOWED_EXT = {".pdf", ".jpg", ".jpeg", ".png"}


def _row(r):
    d = dict(r)
    d["data"] = json.loads(d["data"])
    return d


def _save(a):
    db = get_db()
    db.execute("UPDATE applications SET status=?,reference_number=?,message=?,consent_at=?,data=?,"
               "updated_at=CURRENT_TIMESTAMP WHERE id=?",
               (a["status"], a.get("reference_number"), a.get("message"), a.get("consent_at"),
                json.dumps(a["data"]), a["id"]))
    db.commit()


def create(uid, scheme, applicant, evaluation):
    db = get_db()
    cur = db.execute("INSERT INTO applications(user_id,scheme_id,status,data) VALUES(?,?,?,?)",
                     (uid, scheme["id"], "DRAFT",
                      json.dumps({"applicant": applicant, "documents": {}, "eligibility": evaluation})))
    db.commit()
    return cur.lastrowid


def get(uid, aid):
    r = get_db().execute("SELECT * FROM applications WHERE id=? AND user_id=?", (aid, uid)).fetchone()
    return _row(r) if r else None


def list_for(uid):
    rows = get_db().execute("SELECT * FROM applications WHERE user_id=? ORDER BY id DESC", (uid,)).fetchall()
    return [_row(r) for r in rows]


def save_document(a, doc_id, file):
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXT:
        raise ValueError("Only PDF, JPG or PNG files are allowed.")
    folder = S.UPLOAD_DIR / str(a["id"])
    folder.mkdir(parents=True, exist_ok=True)
    name = f"{doc_id}_{secure_filename(file.filename)}"
    file.save(folder / name)
    a["data"]["documents"][doc_id] = name
    _save(a)
