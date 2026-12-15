"""المرشد — the on-site guide for مسارك ٢.

Answers a student's questions from Masarak's own data (tracks, skills,
courses, resources, live jobs, personal gap). No external model, no paid API,
no quota: intent detection + retrieval over the catalog that is already in the
database, plus the same matching functions the rest of the site uses.
"""
from __future__ import annotations

import re
import threading
import time

from flask import current_app

from . import matching, nlp

_INDEX = {"t": 0.0, "data": None, "building": False}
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
    """Static catalog index, cached per process.

    A stale index is served at once and refreshed in a background thread, so no
    student ever waits for the rebuild."""
    if _INDEX["data"] is not None and time.time() - _INDEX["t"] < _TTL:
        return _INDEX["data"]
    if _INDEX["data"] is not None and not _INDEX["building"]:
        _INDEX["building"] = True
        threading.Thread(target=_rebuild_worker, args=(db,), daemon=True).start()
        return _INDEX["data"]
    _build_now(db)
    return _INDEX["data"]


def _rebuild_worker(db):
    try:
        _build_now(db)
    finally:
        _INDEX["building"] = False


def _build_now(db):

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
    out = []
    for w in text.split():
        if len(w) <= 1 or w in _STOP:
            continue
        if w.startswith("ال") and len(w) > 3:
            w = w[2:]
        if w and w not in _STOP:
            out.append(w)
    return out


def _track_from_text(text, idx):
    """A track named in the question, by full title or by distinctive word overlap."""
    qwords = set(_tokens(text))
    best = None
    for t in idx["tracks"]:
        names = [_norm(t["title"]), _norm(t["title_ar"])]
        for n in names:
            if n and len(n) > 3 and n in text and (best is None or len(n) > best[0]):
                best = (len(n) + 100, t)
        twords = set(_tokens(names[0] + " " + (names[1] or "")))
        if not twords:
            continue
        overlap = qwords & twords
        if not overlap:
            continue
        if len(overlap) >= 2 or any(len(w) >= 4 for w in overlap):
            score = 10.0 * len(overlap) / len(twords) + 2 * len(overlap)
            if best is None or score > best[0]:
                best = (score, t)
    return best[1] if best else None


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


# --- intent detection -------------------------------------------------------
# Longest matching phrase wins, and the specialised intents get a small bonus so
# that "مين عمل الموقع" is about-the-site, not how-to-use-the-site.
INTENTS = [
    ("admin", ["ادمن", "أدمن", "admin", "لوحه التحكم", "لوحة التحكم", "لوحه تحكم", "لوحة تحكم"]),
    ("about", ["مين عمل", "مين بني", "مين اللي عمل", "مين اللي بني", "مين طور", "مين صمم",
               "انت مين", "مين انت", "who made", "who built", "about the site"]),
    ("target_job", ["الوظيفه المستهدفه", "الوظيفة المستهدفة", "وظيفه مستهدفه", "وظيفة مستهدفة",
                    "تارجت", "target", "اغير الوظيفه", "أغير الوظيفة", "غير الوظيفه", "اغير التارجت"]),
    ("match_low", ["نسبه التطابق", "نسبة التطابق", "الماتش", "match", "نسبه قليله", "تطابق واطي",
                   "التطابق واطي", "match low"]),
    ("roadmap", ["خريطه التعلم", "خريطة التعلم", "خريطه تعلم", "roadmap", "خطه التعلم", "خطة التعلم",
                 "الخريطه", "الخريطة", "مراحل"]),
    ("faculty", ["مواد كليتي", "مواد الكليه", "مواد الكلية", "موادي", "المواد", "اضيف ماده", "أضيف مادة",
                 "اضيف مواد", "أضيف مواد", "ازاي اضيف", "إزاي أضيف", "اضيف كورس", "أضيف كورس",
                 "القسم بتاعي", "السنه بتاعتي"]),
    ("help", ["ازاي استخدم", "ازاى استخدم", "استخدم الموقع", "الموقع ده بيعمل", "الموقع بيعمل",
              "اشرحلي الموقع", "فايده مسارك", "فايدة مسارك", "فايده الموقع", "help", "بيعمل ايه"]),
    ("explore", ["التخصصات كام", "كام تخصص", "عدد التخصصات", "كل التخصصات", "المسارات كام",
                "الفرق بين التخصصات", "الفرق بين المسارات", "التخصصات ايه"]),
    ("pricing", ["بفلوس", "ببلاش", "مجاني ولا", "هل الموقع مجاني", "الموقع مجانا", "اشتراك", "سعر", "price", "paid"]),
    ("start", ["ابدا", "ابدأ", "منين ابدا", "اول خطوه", "أول خطوة", "اولي جامعه", "أولى جامعة",
               "مبتدئ", "محتار", "تايه", "معرفش ابدا", "start", "اعمل ايه", "ابدا بال", "ابدأ بال"]),
    ("gap", ["فجوه", "فجوة", "ناقص", "ناقصه", "ناقصني", "ناقصاني", "gap"]),
    ("best_track", ["انسب", "أنسب", "يناسبني", "انسبلي", "اختار", "أختار", "افضل تراك", "أفضل تراك",
                    "تراك ليا", "مجالي", "في مجال", "متاح ليا", "ترشحلي"]),
    ("course", ["كورس", "كورسات", "اتعلم", "أتعلم", "مصدر", "مصادر", "فيديو", "بلايليست", "course", "learn"]),
    ("jobs", ["وظيفه", "وظيفة", "وظائف", "وظايف", "شغل", "فرصه", "فرصة", "توظيف", "job", "شغلانه",
              "ريمود", "ريموت", "remote", "من البيت"]),
    ("greeting", ["مرحبا", "اهلا", "أهلا", "السلام عليكم", "هاي", "hello", "hi"]),
]
_BONUS = {"admin": 3, "about": 3, "target_job": 3, "match_low": 3, "roadmap": 3, "faculty": 2,
          "gap": 2, "pricing": 3, "best_track": 2}


def _detect(q):
    best = None
    for name, words in INTENTS:
        hit = 0
        for w in words:
            nw = _norm(w)
            if nw and nw in q:
                hit = max(hit, len(nw))
        if hit:
            score = hit + _BONUS.get(name, 0)
            if best is None or score > best[1]:
                best = (name, score)
    return best[0] if best else None


DEFAULT_CHIPS = ["أبدأ منين؟", "إيه أنسب تراك ليا؟", "فين كورس مجاني؟", "إيه الفجوة عندي؟"]


def answer(db, text, user_id=None):
    """Return {reply, chips, cards, intent} for one question."""
    idx = build_index(db)
    q = _norm(text)
    skill = _skill_from_text(q, idx)
    track = _track_from_text(q, idx)
    cats = _categories_in(q)
    intent = _detect(q)

    # --- about / admin ---------------------------------------------------
    if intent == "about":
        return {
            "intent": "about",
            "reply": "أنا المرشد، المساعد جوه مسارك.\nمسارك منصة بتربط مواد كليتك بمهارات السوق: "
                     "بتستخرج مهاراتك من المواد اللي تضيفها، وترشّح لك التخصصات الأنسب ليك، "
                     "والكورسات المجانية اللي توصلك للسوق، ووظائف اليوم المتاحة.",
            "chips": ["الموقع ده بيعمل إيه؟", "أبدأ منين؟", "فين كورس مجاني؟"],
            "cards": [],
        }
    if intent == "admin":
        return {
            "intent": "admin",
            "reply": "صفحة الأدمن دي لصاحب الموقع بس ومش بتفتح للطلبة.\n"
                     "لو محتاج تعدّل حاجة في حسابك — وظيفتك المستهدفة أو موادك — اعمله من «ملفي» و«مهاراتي».",
            "chips": ["إزاي أغير الوظيفة المستهدفة؟", "إزاي أضيف موادّي؟"],
            "cards": [],
        }

    # --- is it free --------------------------------------------------------
    if intent == "pricing":
        return {
            "intent": "pricing",
            "reply": "مسارك مجاني للطلبة: مفيش اشتراك ولا رسوم ولا كورسات مدفوعة إجبارية.\n"
                     "كل الكورسات اللي بنرشّحها في خريطة التعلّم مجانية وبلينكات جاهزة، والوظائف بتتحدّث يوميًا.",
            "chips": ["فين كورس مجاني؟", "الموقع ده بيعمل إيه؟"],
            "cards": [{"title": "الكورسات المجانية", "sub": "مجاني بالكامل", "url": "#/courses", "tag": "تصفح"}],
        }

    # --- how the site works ----------------------------------------------
    if intent == "help":
        return {
            "intent": "help",
            "reply": "مسارك بيمشي في ٤ خطوات:\n١. تدخل موادك (أو تختار مواد كليتك) فبنطلع منها مهاراتك.\n"
                     "٢. تشوف التخصصات الـ٥٣ والأنسب لمهاراتك.\n٣. تشوف الفجوة: إيه اللي ناقصك لكل تخصص.\n"
                     "٤. تاخد خطة تعلّم مجانية بلينكات جاهزة، ووظائف اليوم المتاحة.",
            "chips": ["أبدأ منين؟", "إيه أنسب تراك ليا؟", "فين كورس مجاني؟", "وظائف متاحة إيه؟"],
            "cards": [],
        }

    # --- changing the target job ------------------------------------------
    if intent == "target_job":
        return {
            "intent": "target_job",
            "reply": "الوظيفة المستهدفة بتتغير من «ملفي» → «الوظيفة المستهدفة»: اختار التخصص اللي بتستهدفه واحفظ.\n"
                     "بعد كده نسبة التطابق والفجوة ووظائف اليوم كلهم بيتحسبوا على التخصص الجديد.",
            "chips": ["إيه الفجوة عندي؟", "ليه نسبة التطابق واطية؟"],
            "cards": [{"title": "ملفي", "sub": "الوظيفة المستهدفة", "url": "#/me", "tag": "افتح"}],
        }

    # --- why is my match low ----------------------------------------------
    if intent == "match_low":
        return {
            "intent": "match_low",
            "reply": "نسبة التطابق = عدد مهارات التخصص اللي عندك ÷ كل مهاراته. مهاراتك بتيجي من مواد كليتك "
                     "ومن المهارات اللي بتضيفها بنفسك.\nلو النسبة واطية يبقى ناقصك مهارات: افتح التخصص وشوف «الفجوة»، "
                     "ابدأ بأهم مهارة ناقصة وخد كورسها المجاني. كل مادة تضيفها النسبة تطلع.",
            "chips": ["إيه الفجوة عندي؟", "إزاي أضيف موادّي؟", "إيه أنسب تراك ليا؟"],
            "cards": [{"title": "إيه الفجوة عندي؟", "sub": "المهارات الناقصة بالتفصيل", "url": "#/explore", "tag": "شوف"}],
        }

    # --- the roadmap --------------------------------------------------------
    if intent == "roadmap":
        return {
            "intent": "roadmap",
            "reply": "كل تخصص له خريطة تعلّم على ٣ مراحل: أساسيات، ثم متوسط، ثم متقدم. كل مهارة في الخريطة معاها "
                     "كورس مجاني بلينك جاهز، والترتيب مبني على أهمية المهارة في سوق العمل.\n"
                     "افتح «التخصصات» → اختار تخصصك → «خريطة التعلم».",
            "chips": ["إيه الفجوة عندي؟", "فين كورس مجاني؟"],
            "cards": [{"title": "التخصصات", "sub": "اختار تخصصك وافتح الخريطة", "url": "#/explore", "tag": "افتح"}],
        }

    # --- how to add my faculty courses ----------------------------------
    if intent == "faculty":
        return {
            "intent": "faculty",
            "reply": "من هنا: افتح تاب «مهاراتي» → أول اختيار «مواد كليتي».\n"
                     "١. اختار القسم (نظم معلومات الأعمال، إدارة نظم المعلومات، تكنولوجيا الإدارة، تكنولوجيا المحاسبة).\n"
                     "٢. اختار السنة (١ لـ٥).\n٣. اضغط «ضيفها» على المادة، وأول ما تضاف الموقع يستخرج مهاراتها ويحدّث الأنسب ليك.",
            "chips": ["إيه أنسب تراك ليا؟", "إيه الفجوة عندي؟", "وظائف متاحة إيه؟"],
            "cards": [{"title": "مهاراتي — مواد كليتي", "sub": "٤ أقسام × ٥ سنوات", "url": "#/courses", "tag": "افتح"}],
        }

    # --- where do I start -----------------------------------------------
    if intent == "start":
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

    # --- the catalog itself ------------------------------------------------
    if intent == "explore":
        return {
            "intent": "explore",
            "reply": f"عندنا {len(idx['tracks'])} تخصص في مجالات مختلفة: أمن سيبراني، بيانات، تطوير، شبكات، "
                     "ذكاء اصطناعي، محاسبة ومالية، أعمال وتسويق، تصميم، وسحابة.\n"
                     "افتح «التخصصات» وتشوفهم مرتبين بالأنسب لمهاراتك.",
            "chips": ["إيه أنسب تراك ليا؟", "إيه الفجوة عندي؟"],
            "cards": _cards_for_tracks(idx["tracks"][:3], prefix="#/track/"),
        }

    # --- gap ---------------------------------------------------------------
    if intent == "gap":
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
    if intent == "best_track":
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
    if intent == "course":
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
    if intent == "jobs":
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
                "chips": ["إيه أنسب تراك ليا؟"], "cards": [{"title": "وظائف اليوم", "sub": "محدّث يوميًا",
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

    if intent == "greeting":
        return {"intent": "greeting",
                "reply": "أهلاً بيك 👋 أنا المرشد. اسألني عن أي حاجة في مسارك: تبدأ منين، إيه أنسب تخصص ليك، "
                         "فين كورس مجاني، أو إيه الناقصك لوظيفة معينة.",
                "chips": DEFAULT_CHIPS, "cards": []}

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
            "chips": DEFAULT_CHIPS,
            "cards": []}
