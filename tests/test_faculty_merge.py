import pytest
from degreepath import create_app, faculty_merge as F
from degreepath.db import get_db


@pytest.fixture()
def app(tmp_path):
    return create_app({"DATABASE": str(tmp_path / "t.sqlite3"), "TESTING": True, "FEED_AUTO": False})


@pytest.fixture()
def client(app):
    return app.test_client()


def test_merge_idempotent_and_no_duplicates(app):
    with app.app_context():
        db = get_db()
        n1 = db.execute("SELECT COUNT(*) c FROM course_catalog").fetchone()["c"]
        F.apply_faculty_merge(db)
        F.apply_faculty_merge(db)
        db.commit()
        assert db.execute("SELECT COUNT(*) c FROM course_catalog").fetchone()["c"] == n1 == 261
        assert db.execute("SELECT COUNT(*) c FROM (SELECT title, department FROM course_catalog WHERE kind <> 'elective' GROUP BY title, department, level, semester HAVING COUNT(*)>1) x").fetchone()["c"] == 0
        assert db.execute("SELECT COUNT(*) c FROM (SELECT name FROM skills GROUP BY lower(name) HAVING COUNT(*)>1) x").fetchone()["c"] == 0
        assert db.execute("SELECT COUNT(*) c FROM (SELECT title FROM jobs GROUP BY lower(title) HAVING COUNT(*)>1) x").fetchone()["c"] == 0
        assert db.execute("SELECT COUNT(*) c FROM catalog_skills").fetchone()["c"] > 100


def test_maps_point_to_real_names(app):
    with app.app_context():
        db = get_db()
        sk = {r["name"] for r in db.execute("SELECT name FROM skills")}
        jb = {r["title"] for r in db.execute("SELECT title FROM jobs")}
        assert {v for v in F.SKILL_MAP.values() if v} <= sk
        assert set(F.JOB_MAP.values()) <= jb
        p = F.plan(db)
        assert p["unmatched"] == ["Object-Oriented Programming"] or len(p["unmatched"]) == 1
        for t in p["by_title"]:
            assert t in p["cat"], t


def test_catalog_api_has_new_fields(client):
    r = client.post("/api/register", json={"name": "T", "email": "fm@x.com", "password": "password123"}).get_json()
    h = {"Authorization": "Bearer " + (r.get("token") or r.get("access_token"))}
    cat = client.get("/api/catalog", headers=h).get_json()["catalog"]
    assert len(cat) == 261
    c = [x for x in cat if x["title"] == "قواعد البيانات"][0]
    assert c["title_en"] and c["skills"] and c["jobs"]
    ids = [x["id"] for x in cat if x["title"] == "قواعد البيانات"][:1]
    a = client.post("/api/courses/from-catalog", json={"catalog_ids": ids}, headers=h).get_json()
    assert a["added"] == 1 and a["extracted_skills"]
