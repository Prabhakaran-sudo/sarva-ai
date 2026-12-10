import json
from functools import lru_cache
from config.settings import S

_PRIVATE = {"submission_env"}


@lru_cache
def all_schemes():
    return json.loads(S.SCHEMES_FILE.read_text(encoding="utf-8"))


def get(sid):
    return next((s for s in all_schemes() if s["id"] == sid), None)


def public(s):
    return {k: v for k, v in s.items() if k not in _PRIVATE}


def brief(s):
    return {k: s[k] for k in ("id", "name", "sector", "level", "free", "fee", "summary")}


def sectors():
    out = {}
    for s in all_schemes():
        out[s["sector"]] = out.get(s["sector"], 0) + 1
    return [{"name": k, "count": v} for k, v in sorted(out.items())]
