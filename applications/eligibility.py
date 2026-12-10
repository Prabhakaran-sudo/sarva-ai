COMMON = ["name", "age", "gender", "state", "district", "income", "occupation", "education"]


def clean_applicant(scheme, raw):
    allowed = set(COMMON) | {f["name"] for f in scheme.get("extra_fields", [])}
    return {k: str(v).strip()[:100] for k, v in (raw or {}).items()
            if k in allowed and v is not None and str(v).strip()}


def _ok(rule, v):
    op, t = rule["op"], rule["value"]
    if op == "eq":
        return str(v).lower() == str(t).lower()
    if op == "in":
        return str(v).lower() in [str(x).lower() for x in t]
    n = float(str(v).replace(",", ""))
    if op == "lte":
        return n <= t
    if op == "gte":
        return n >= t
    if op == "between":
        return t[0] <= n <= t[1]
    raise ValueError(op)


def evaluate(scheme, applicant):
    """ELIGIBLE only when every rule could be checked and passed. Missing data is never assumed."""
    passed, failed, missing = [], [], []
    for r in scheme["eligibility"]["rules"]:
        v = applicant.get(r["field"])
        if v is None:
            missing.append(r["label"])
            continue
        try:
            (passed if _ok(r, v) else failed).append(r["label"])
        except ValueError:
            missing.append(r["label"] + " (value not understood)")
    status = ("NOT_ELIGIBLE" if failed else
              "ADDITIONAL_VERIFICATION_REQUIRED" if missing else "ELIGIBLE")
    return {"status": status, "passed": passed, "failed": failed, "missing": missing,
            "notes": scheme["eligibility"].get("notes", [])}
