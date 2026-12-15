"""المرشد — the on-site guide for مسارك ٢.

Answers a student's questions from Masarak's own data (tracks, skills,
courses, resources, live jobs, personal gap). No external model, no paid API,
no quota: intent detection + retrieval over the catalog that is already in the
database, plus the same matching functions the rest of the site uses.
"""
from __future__ import annotations

import re
import time

from flask import current_app

from . import matching, nlp

_INDEX = {"t": 0.0, "data": None}
_TTL = 600


def _cat_label(key):
    from .api import CATEGORY_LABELS

    return CATEGORY_LABELS.get(key, key)


CATEGORY_WORDS = {
    "security": ["امن", "سايبر", "سيبراني", "اختراق", "هاكر", "حمايه", "security", "cyber"],
    "data": ["بيانات", "داتا", "تحليل", "محلل بيانات", "data"],
    "programming": ["برمجه", "كود", "تطوير", "ويب", "موبايل", "مبرمج", "developer", "programming"],
    "networks": ["شبكات", "network", "سيسكو", "cisco"],
    "ai": ["ذكاء اصطناعي", "تعلم الاله", "ai", "machine learning"],
    "finance": ["محاسبه", "مالي", "finance", "accounting", "بنوك"],
    "business": ["اعمال", "بيزنس", "business", "تسويق", "marketing"],
    "design": ["تصميم", "design", "ui", "ux"],
    "cloud": ["سحابه", "cloud", "aws", "azure"],
}


def _norm(text):
    return nlp.normalize(text or "")


def _has(text, words):
    return any(w in text for w in words)


def build_index(db):
    """Static catalog index, cached per process for ten minutes."""
    if _INDEX["data"] is not None and time.time() - _INDEX["t"] < _TTL:
        return _INDEX["data"]

    from .skills_data import SKILLS

    skills = [dict(r) for r in db.execute(
        "SELECT id, name, name_ar, category FROM skills").fetchall()]
    by_id = {s["id"]: s for s in skills}

    alias = {}
    for canonical, name_ar, _cat, aliases in SKILLS:
        for a in [canonical, name_ar] + list(aliases):
            if a:
                alias[_norm(a)] = canonical
    for s in skills:
        alias.setdefault(_norm(s["name"]), s["name"])
        if s.get("name_ar"):
            alias.setdefault(_norm(s["name_ar"]), s["name"])

    tracks = []
    for j in db.execute(
            "SELECT id, title, title_ar, category, description FROM jobs ORDER BY id").fetchall():
        reqs = [dict(r) for r in db.execute(
            """SELECT s.id, s.name, s.name_ar, js.importance FROM job_skills js
               JOIN skills s ON s.id = js.skill_id WHERE js.job_id = ?
               ORDER BY js.importance DESC, s.name""", (j["id"],)).fetchall()]
        tracks.append({
            "id": j["id"], "title": j["title"], "title_ar": j["title_ar"],
            "category": j["category"], "description": j["description"],
            "skills": reqs, "key": _norm(j["title"] + " " + (j["title_ar"] or "")),
        })

    resources = {}
    for r in db.execute("SELECT skill_id, title, url, kind FROM resources ORDER BY id").fetchall():
        resources.setdefault(r["skill_id"], []).append(dict(r))

    courses = []
    try:
        for r in db.execute(
                "SELECT title, provider, url, pricing, field FROM live_courses LIMIT 400").fetchall():
            courses.append(dict(r))
    except Exception:
        pass

    data = {"skills": skills, "by_id": by_id, "alias": alias, "tracks": tracks,
            "resources": resources, "courses": courses}
    _INDEX["t"], _INDEX["data"] = time.time(), data
    return data


_AR = re.compile(r"[\u0600-\u06FF]")
_STOP = set("من في على عن الى إلى ايه إيه هو هي انا أنا عايز عاوز محتاج ليه ليا فين ازاي إزاي اشرحلي "
            "قولي ممكن عشان علشان بتاع بتاعة حاجة حاجه ياريت لو ده دا ان إن ما مش".split())


def _skill_from_text(text, idx):
    """Longest alias present in the normalized question.

    Arabic aliases match anywhere (للبايثون, بالبايثون); Latin ones need word
    boundaries so 'java' does not match inside 'javascript'."""
    best = None
    for a, canonical in idx["alias"].items():
        if len(a) < 3:
            continue
        if _AR.search(a):
            if a in text and (best is None or len(a) > len(best[0])):
                best = (a, canonical)
        else:
            if re.search(r"(?<![\w])" + re.escape(a) + r"(?![\w])", text):
                if best is None or len(a) > len(best[0]):
                    best = (a, canonical)
    return best[1] if best else None


def _tokens(text):
    return [w for w in text.split() if len(w) > 1 and w not in _STOP]


def _track_from_text(text, idx):
    """Full title inside the question, or enough word overlap to be sure."""
    best = None
    qwords = set(_tokens(text))
    for t in idx["tracks"]:
        names = [_norm(t["title"]), _norm(t["title_ar"])]
        for n in names:
            if n and n in text and (best is None or len(n) > best[0]):
                best = (n, t, 100)
        twords = set(_tokens(names[0] + " " + names[1]))
        if twords:
            overlap = len(qwords & twords)
            if overlap >= 2 or (overlap == 1 and len(qwords) <= 2):
                score = overlap * 10 / max(1, len(twords)) + overlap
                if best is None or score > best[2]:
                    best = ("", t, score)
    if best and best[2] >= 2:
        return best[1]
    return None


def _categories_in(text):
    out = []
    for key, words in CATEGORY_WORDS.items():
        if _has(text, [_norm(w) for w in words]):
            out.append(key)
    return out


def _cards_for_tracks(tracks, limit=3, prefix="#/track/"):
    return [{"title": t["title_ar"] or t["title"], "sub": _cat_label(t["category"]),
             "url": f"{prefix}{t['id']}", "tag": f"{len(t['skills'])} مهارة"}
            for t in tracks[:limit]]


def _course_cards(idx, skill_name, limit=3):
    """Free learning material for one skill: site resources first, then courses."""
    cards = []
    skill = next((s for s in idx["skills"] if s["name"] == skill_name), None)
    if skill:
        for r in idx["resources"].get(skill["id"], [])[:2]:
            cards.append({"title": r["title"], "sub": "مصدر مجاني", "url": r["url"], "tag": "يوتيوب"})
    low = (skill_name or "").lower()
    for c in idx["courses"]:
        if low and low in (c["title"] or "").lower():
            cards.append({"title": c["title"], "sub": c.get("provider") or "كورس",
                          "url": "#/courses", "tag": "مجاني" if (c.get("pricing") or "free") == "free" else "مدفوع"})
        if len(cards) >= limit:
            break
    return cards[:limit]


def answer(db, text, user_id=None):
    """Return {reply, chips, cards, intent} for one question."""
    idx = build_index(db)
    q = _norm(text)
    skill = _skill_from_text(q, idx)
    track = _track_from_text(q, idx)
    cats = _categories_in(q)

    # --- how the site works ---------------------------------------------
    if _has(q, ["ازاي استخدم", "ازاى استخدم", "استخدم الموقع", "الموقع ده بيعمل", "اشرحلي الموقع", "help"]):
        return {
            "intent": "help",
            "reply": "مسارك بيمشي في ٤ خطوات:\n١. تدخل موادك (أو تختار مواد كليتك) فبنطلع منها مهاراتك.\n"
                     "٢. تشوف التخصصات الـ٥٣ والأنسب لمهاراتك.\n٣. تشوف الفجوة: إيه اللي ناقصك لكل تخصص.\n"
                     "٤. تاخد خطة تعلّم مجانية بلينكات جاهزة، ووظائف اليوم المتاحة.",
            "chips": ["أبدأ منين؟", "إيه أنسب تراك ليا؟", "فين كورس مجاني؟", "وظائف متاحة إيه؟"],
            "cards": [],
        }

    # --- how to add my faculty courses ----------------------------------
    if _has(q, ["مواد كليتي", "مواد الكليه", "مواد الكلية", "اضيف مواد", "أضيف مواد", "ازاي اضيف", "إزاي أضيف",
                "اضيف كورس", "أضيف كورس", "موادي"]):
        return {
            "intent": "faculty",
            "reply": "من هنا: افتح تاب «مهاراتي» → أول اختيار «مواد كليتي».\n"
                     "١. اختار القسم (نظم معلومات الأعمال، إدارة نظم المعلومات، تكنولوجيا الإدارة، تكنولوجيا المحاسبة).\n"
                     "٢. اختار السنة (١ لـ٥).\n٣. اضغط «ضيفها» على المادة، وأول ما تضاف الموقع يستخرج مهاراتها ويحدّث الأنسب ليك.",
            "chips": ["إيه أنسب تراك ليا؟", "إيه الفجوة عندي؟", "وظائف متاحة إيه؟"],
            "cards": [{"title": "مهاراتي — مواد كليتي", "sub": "٤ أقسام × ٥ سنوات", "url": "#/courses", "tag": "افتح"}],
        }

    # --- where do I start -----------------------------------------------
    if _has(q, ["ابدأ", "ابدا", "منين", "ابتداء", "محتار", "اول خطوه", "أول خطوة", "start"]):
        return {
            "intent": "start",
            "reply": "لو محتار، ابدأ بالخطوات دي بالترتيب:\n"
                     "١. روح «مهاراتي» وضيف موادك الدراسية — الموقع هيستخرج منها مهاراتك لوحده.\n"
                     "٢. افتح «التخصصات» وشوف اللي مكتوب عليه «الأنسب لمهاراتك».\n"
                     "٣. من صفحة التخصص شوف «الفجوة» — دي المهارات اللي ناقصاك.\n"
                     "٤. امشي على خريطة التعلّم المجانية، وابدأ بمهارة واحدة بس لحد ما تخلصها.",
            "chips": ["إيه أنسب تراك ليا؟", "إزاي أضيف موادّي؟", "وظائف متاحة إيه؟"],
            "cards": [
                {"title": "التخصصات", "sub": "٥٣ مسار مرتبين بالأنسب ليك", "url": "#/explore", "tag": "ابدأ هنا"},
                {"title": "مهاراتي", "sub": "ضيف موادك واعرف مهاراتك", "url": "#/me", "tag": "خطوة ١"},
            ],
        }

    # --- gap ---------------------------------------------------------------
    if _has(q, ["فجوه", "فجوة", "ناقص", "ناقصه", "ناقصني", "gap"]):
        if not user_id:
            return {"intent": "gap", "reply": "الفجوة بتتحسب على مهاراتك إنت، فمحتاج تسجّل دخول الأول "
                    "وتضيف موادك أو مهاراتك، وبعدها أقولك بالظبط ناقصك إيه لكل تخصص.",
                    "chips": ["إزاي أضيف موادّي؟", "إيه أنسب تراك ليا؟"], "cards": []}
        mine = matching.student_skill_ids(db, user_id)
        target = track
        if target is None:
            ranked = matching.rank_jobs(db, user_id)
            if not ranked:
                return {"intent": "gap", "reply": "لسه مفيش مهارات مسجّلة عندك، ضيف موادك الأول وأنا أحسب الفجوة.",
                        "chips": ["إزاي أضيف موادّي؟"], "cards": []}
            top = ranked[0]
            target = next((t for t in idx["tracks"] if t["id"] == top["job_id"]), None)
        if target is None:
            return {"intent": "gap", "reply": "مش لاقي التخصص ده، جرّب تكتب اسمه زي ما هو في «التخصصات».",
                    "chips": ["التخصصات"], "cards": []}
        missing = [s for s in target["skills"] if s["id"] not in mine]
        have = [s for s in target["skills"] if s["id"] in mine]
        if not missing:
            reply = (f"ماشي صح: مهاراتك بتغطي كل متطلبات «{target['title_ar'] or target['title']}». "
                     "الخطوة الجاية إنك تبني مشروع صغير يثبت المهارات دي.")
        else:
            names = "، ".join((s["name_ar"] or s["name"]) for s in missing[:6])
            reply = (f"في «{target['title_ar'] or target['title']}» عندك {len(have)} مهارة من {len(target['skills'])}، "
                     f"وناقصك {len(missing)}: {names}.\n"
                     "ابدأ بأهم واحدة (اللي أهميتها ٣) وخد الكورس المجاني بتاعها من صفحة التخصص.")
        return {"intent": "gap", "reply": reply, "chips": ["فين كورس للـ" + (missing[0]["name"] if missing else "مهارة"),
                "وظائف متاحة إيه؟"],
                "cards": [{"title": target["title_ar"] or target["title"], "sub": "خريطة التعلّم والفجوة",
                           "url": f"#/track/{target['id']}", "tag": f"ناقصك {len(missing)}"}]}

    # --- which track fits me ----------------------------------------------
    if _has(q, ["انسب", "أنسب", "يناسبني", "انسبلي", "اختار", "افضل تراك", "أفضل تراك", "تراك ليا", "مجالي"]):
        if user_id:
            ranked = matching.rank_jobs(db, user_id)
            if ranked:
                top = ranked[:3]
                tracks = [t for t in idx["tracks"] if t["id"] in {r["job_id"] for r in top}]
                tracks.sort(key=lambda t: [r["job_id"] for r in top].index(t["id"]))
                names = "، ".join((t["title_ar"] or t["title"]) for t in tracks)
                return {"intent": "best_track",
                        "reply": f"على حسب مهاراتك الحالية، أقرب تخصصات ليك: {names}.\n"
                                 "دي محسوبة من موادك ومهاراتك المسجّلة، مش تخمين.",
                        "chips": ["إيه الفجوة عندي؟", "وظائف متاحة إيه؟"],
                        "cards": _cards_for_tracks(tracks)}
        if cats:
            picks = [t for t in idx["tracks"] if t["category"] in cats]
            if picks:
                return {"intent": "best_track",
                        "reply": f"في مجالك ده عندنا {len(picks)} تخصص. أشهرهم:",
                        "chips": ["إيه الفجوة عندي؟", "فين كورس مجاني؟"],
                        "cards": _cards_for_tracks(picks)}
        return {"intent": "best_track",
                "reply": "عشان أقولك أنسب تراك بجد، محتاج أعرف مهاراتك. اختار مجالك وأنا أرشحلك، "
                         "أو سجّل دخول وضيف موادك فأحسبها من بياناتك.",
                "chips": ["أمن سيبراني", "بيانات", "تطوير ويب", "محاسبة ومالية", "شبكات"],
                "cards": []}

    # --- courses / where to learn ------------------------------------------
    if _has(q, ["كورس", "كورسات", "اتعلم", "أتعلم", "مصدر", "مصادر", "فيديو", "بلايليست", "course", "learn"]):
        if skill:
            cards = _course_cards(idx, skill)
            if cards:
                return {"intent": "course",
                        "reply": f"لـ{skill} عندك {len(cards)} مصدر مجاني جوه الموقع، وكلهم بلينكات جاهزة:",
                        "chips": [f"إيه مهارات {skill}؟", "وظائف متاحة إيه؟", "إزاي أضيف موادّي؟"],
                        "cards": cards}
            return {"intent": "course",
                    "reply": f"مفيش مصدر مسجّل لـ{skill} لسه، بس تقدر تدور في صفحة الكورسات "
                             "بفلتر «مجاني» وتلاقي أقرب حاجة.",
                    "chips": ["الكورسات المجانية", "وظائف متاحة إيه؟"],
                    "cards": [{"title": "الكورسات المجانية", "sub": "كل الكورسات المجانية في مكان واحد",
                               "url": "#/courses", "tag": "مجاني"}]}
        return {"intent": "course",
                "reply": "قولي المهارة اللي عايز تتعلمها وأنا أجيبلك الكورس المجاني بتاعها من الموقع "
                         "(مثال: بايثون، SQL، أمن سيبراني، Excel).",
                "chips": ["كورس بايثون", "كورس SQL", "كورس أمن سيبراني", "كورس Excel"],
                "cards": [{"title": "كل الكورسات", "sub": "مجاني ومدفوع، مفصولين", "url": "#/courses", "tag": "تصفح"}]}

    # --- jobs ---------------------------------------------------------------
    if _has(q, ["وظيفه", "وظيفة", "وظائف", "شغل", "فرصه", "فرصة", "توظيف", "job", "شغلانة"]):
        rows = []
        try:
            rows = [dict(r) for r in db.execute(
                "SELECT title, company, location, url, field FROM live_jobs LIMIT 40").fetchall()]
        except Exception:
            rows = []
        if rows:
            return {"intent": "jobs",
                    "reply": f"في {len(rows)}+ وظيفة متاحة دلوقتي، منها في مصر وخارجها. "
                             "افتح «وظائف اليوم» وكل وظيفة جنبها نسبة تطابق مع مهاراتك.",
                    "chips": ["وظائف مصر", "إيه الفجوة عندي؟", "إيه أنسب تراك ليا؟"],
                    "cards": [{"title": r["title"], "sub": (r.get("company") or "") + " • " + (r.get("location") or ""),
                               "url": "#/jobs", "tag": "وظيفة"} for r in rows[:3]]}
        return {"intent": "jobs", "reply": "الوظائف بتتحدّث كل يوم من مصادر مختلفة، افتح «وظائف اليوم» وتشوف اللي نزل.",
                "chips": ["إيه أنسب تراك ليا؟"], "cards": [{"title": "وظائف اليوم", "sub": "محدّثة يوميًا",
                                                          "url": "#/jobs", "tag": "افتح"}]}

    # --- one track in detail --------------------------------------------------
    if track:
        names = "، ".join((s["name_ar"] or s["name"]) for s in track["skills"][:6])
        return {"intent": "track",
                "reply": f"«{track['title_ar'] or track['title']}» محتاج {len(track['skills'])} مهارة، "
                         f"أهمهم: {names}.\nافتح التخصص تشوف الخريطة على ٣ مراحل وكل مهارة بلينك كورسها المجاني.",
                "chips": ["إيه الفجوة عندي؟", "وظائف متاحة إيه؟"],
                "cards": _cards_for_tracks([track])}

    # --- one skill in detail ---------------------------------------------------
    if skill:
        cards = _course_cards(idx, skill, 2)
        return {"intent": "skill",
                "reply": f"مهارة {skill} موجودة في التخصصات دي، ومعاها كورس مجاني جوه الموقع.",
                "chips": [f"كورس {skill}", "إيه أنسب تراك ليا؟"],
                "cards": cards or [{"title": skill, "sub": "شوفها في التخصصات", "url": "#/explore", "tag": "مهارة"}]}

    # --- fallback: search everything ---------------------------------------------
    words = [w for w in q.split() if len(w) > 2][:4]
    hits = []
    for t in idx["tracks"]:
        score = sum(1 for w in words if w in t["key"] or w in _norm(t["description"]))
        if score:
            hits.append((score, t))
    hits.sort(key=lambda x: -x[0])
    if hits:
        return {"intent": "search", "reply": "أقرب حاجة لسؤالك:",
                "chips": ["أبدأ منين؟", "إيه أنسب تراك ليا؟"],
                "cards": _cards_for_tracks([t for _, t in hits])}

    return {"intent": "unknown",
            "reply": "أنا المرشد بتاع مسارك. أقدر أساعدك في: تبدأ منين، أنسب تراك ليك، كورس مجاني لمهارة معينة، "
                     "الفجوة في مهاراتك، والوظائف المتاحة. اسألني بأي صيغة.",
            "chips": ["أبدأ منين؟", "إيه أنسب تراك ليا؟", "فين كورس مجاني؟", "إيه الفجوة عندي؟"],
            "cards": []}
