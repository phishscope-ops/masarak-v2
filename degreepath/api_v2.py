"""Public read-only endpoints for مسارك ٢ + the guide (المرشد).

Everything here works before sign-in: browsing tracks, courses and jobs, and
talking to the guide. Personal endpoints (my skills, my gap) stay behind
/api and login.
"""
import time

from flask import Blueprint, current_app, g, jsonify, request

from . import feed, guide, matching
from .api import CATEGORY_LABELS, _feed_job_row
from .auth import current_user
from .db import get_db

bp = Blueprint("api_v2", __name__, url_prefix="/api/v2")

_RL = {"hits": {}, "t": 0.0}


def _rate_ok(key, limit=120, window=60):
    now = time.time()
    if now - _RL["t"] > window:
        _RL["t"], _RL["hits"] = now, {}
    n = _RL["hits"].get(key, 0) + 1
    _RL["hits"][key] = n
    return n <= limit


def _user_id():
    try:
        u = current_user()
        return u["id"] if u else None
    except Exception:
        return None


def _scalar(row, default=0):
    """First column of a row, on sqlite3.Row and on Postgres dict rows alike."""
    if row is None:
        return default
    try:
        return row[0]
    except Exception:
        try:
            return list(row.values())[0]
        except Exception:
            return default


@bp.get("/home")
def home():
    db = get_db()
    def count(sql):
        try:
            return _scalar(db.execute(sql).fetchone())
        except Exception:
            return 0
    stats = {
        "tracks": count("SELECT COUNT(*) FROM jobs"),
        "skills": count("SELECT COUNT(*) FROM skills"),
        "courses": count("SELECT COUNT(*) FROM live_courses"),
        "jobs": count("SELECT COUNT(*) FROM live_jobs"),
        "faculty_courses": count("SELECT COUNT(*) FROM course_catalog"),
    }
    tracks = [dict(r) for r in db.execute(
        "SELECT id, title, title_ar, category, description FROM jobs ORDER BY id LIMIT 6").fetchall()]
    for t in tracks:
        t["category_label"] = CATEGORY_LABELS.get(t["category"], t["category"])
        t["n_skills"] = _scalar(db.execute(
            "SELECT COUNT(*) FROM job_skills WHERE job_id = ?", (t["id"],)).fetchone())
    cats = [dict(r) for r in db.execute(
        "SELECT category, COUNT(*) AS n FROM jobs GROUP BY category ORDER BY n DESC").fetchall()]
    for c in cats:
        c["label"] = CATEGORY_LABELS.get(c["category"], c["category"])
    return jsonify({"stats": stats, "tracks": tracks, "categories": cats})


@bp.get("/explore")
def explore():
    db = get_db()
    cat = matching.catalog(db)
    out = []
    for j in cat["jobs"]:
        reqs = cat["reqs"].get(j["id"], [])
        out.append({
            "id": j["id"], "title": j["title"], "title_ar": j["title_ar"],
            "category": j["category"], "category_label": CATEGORY_LABELS.get(j["category"], j["category"]),
            "description": j["description"], "n_skills": len(reqs),
            "top_skills": [cat["smap"][r["skill_id"]]["name"] for r in reqs[:4] if r["skill_id"] in cat["smap"]],
        })
    seen, cats = [], []
    for c in out:
        if c["category"] not in seen:
            seen.append(c["category"])
            cats.append({"key": c["category"], "label": c["category_label"],
                         "count": sum(1 for x in out if x["category"] == c["category"])})
    return jsonify({"tracks": out, "categories": cats})


@bp.get("/track/<int:job_id>")
def track(job_id):
    db = get_db()
    uid = _user_id()
    mine = matching.student_skill_ids(db, uid) if uid else set()
    r = matching.full_roadmap(db, job_id, mine)
    if r is None:
        return jsonify({"error": "التخصص غير موجود"}), 404
    r["job"]["category_label"] = CATEGORY_LABELS.get(r["job"]["category"], r["job"]["category"])
    r["sources"] = [dict(x) for x in db.execute(
        "SELECT label, url FROM job_sources WHERE job_id = ? ORDER BY label", (job_id,)).fetchall()]
    r["have_count"] = sum(1 for st in r["stages"] for s in st["skills"] if s["have"])
    return jsonify(r)


@bp.get("/jobs")
def jobs():
    db = get_db()
    uid = _user_id()
    mine = matching.student_skill_ids(db, uid) if uid else set()
    country = request.args.get("country") or ""
    q = (request.args.get("q") or "").strip()
    try:
        limit = max(1, min(int(request.args.get("limit", 30)), 60))
    except ValueError:
        limit = 30
    sql, args = "SELECT * FROM live_jobs", []
    if country == "eg":
        sql += " WHERE country = 'EG'"
    elif country == "world":
        sql += " WHERE COALESCE(country,'') <> 'EG'"
    sql += " ORDER BY posted_at DESC LIMIT 200"
    rows = [_feed_job_row(db, j, mine) for j in db.execute(sql, args).fetchall()]
    if q:
        from . import arsearch
        groups = arsearch.parse(q)
        if groups:
            rows = [r for r in rows if arsearch.matches(groups, r["title"], r["company"], r["field_label"], r["location"])]
    rows.sort(key=lambda r: (r["match_pct"], r["posted_at"] or ""), reverse=True)
    return jsonify({"total": len(rows), "jobs": rows[:limit]})


@bp.get("/courses")
def courses():
    db = get_db()
    pricing = "paid" if request.args.get("pricing") == "paid" else "free"
    q = (request.args.get("q") or "").strip()
    try:
        limit = max(1, min(int(request.args.get("limit", 24)), 60))
    except ValueError:
        limit = 24
    where = "COALESCE(pricing,'free') = 'free'" if pricing == "free" else "pricing = 'paid'"
    rows = [dict(r) for r in db.execute(
        "SELECT id, source, title, summary, url, level, duration_min, field FROM live_courses WHERE "
        + where + " ORDER BY CASE WHEN source = 'arabic' THEN 0 ELSE 1 END, id").fetchall()]
    if q:
        from . import arsearch
        groups = arsearch.parse(q)
        if groups:
            rows = [r for r in rows if arsearch.matches(groups, r["title"], r["summary"])]
    out = []
    for r in rows[:limit]:
        info = feed.SOURCE_INFO.get(r["source"], {})
        out.append({"id": r["id"], "title": r["title"], "summary": r["summary"] or "", "url": r["url"],
                    "level": r["level"], "duration_min": r["duration_min"],
                    "provider": info.get("name", r["source"]),
                    "pricing": pricing,
                    "field_label": feed.FIELD_LABELS.get(r["field"] or "other", "")})
    return jsonify({"total": len(rows), "pricing": pricing, "courses": out})


@bp.post("/guide")
def guide_chat():
    ip = request.headers.get("X-Forwarded-For", request.remote_addr or "?").split(",")[0].strip()
    if not current_app.config.get("TESTING") and not _rate_ok(ip):
        return jsonify({"error": "هدّي شوية 🙂 اسألني تاني بعد دقيقة."}), 429
    data = request.get_json(silent=True) or {}
    text = (data.get("message") or "").strip()[:400]
    if not text:
        return jsonify({"error": "اكتب سؤالك"}), 400
    db = get_db()
    out = guide.answer(db, text, _user_id())
    out["ok"] = True
    return jsonify(out)


@bp.get("/guide/chips")
def guide_chips():
    return jsonify({"chips": ["أبدأ منين؟", "إيه أنسب تراك ليا؟", "فين كورس مجاني؟",
                              "إيه الفجوة عندي؟", "وظائف متاحة إيه؟", "إزاي أستخدم الموقع؟"]})
