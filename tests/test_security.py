"""Security checks: auth required, no cross-user access, safe errors, SQL-injection-shaped input."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

from degreepath import create_app


@pytest.fixture()
def client(tmp_path):
    app = create_app({"DATABASE": str(tmp_path / "t.sqlite3"), "TESTING": True, "FEED_AUTO": False})
    return app.test_client()


def hdr(client, email):
    r = client.post("/api/register", json={"email": email, "password": "secret123", "name": "T"})
    assert r.status_code == 201
    return {"Authorization": "Bearer " + r.get_json()["token"]}


PROTECTED = ["/api/me", "/api/profile", "/api/courses", "/api/catalog", "/api/skills", "/api/jobs",
             "/api/careers", "/api/careers/1", "/api/jobs/1", "/api/matches", "/api/analysis/1",
             "/api/feed/jobs", "/api/feed/courses"]


def test_protected_routes_need_login(client):
    for p in PROTECTED:
        assert client.get(p).status_code == 401, p
    assert client.get("/api/me", headers={"Authorization": "Bearer nope"}).status_code == 401
    assert client.get("/api/admin/overview").status_code in (401, 403)


def test_user_cannot_delete_or_see_other_users_courses(client):
    a, b = hdr(client, "a@example.com"), hdr(client, "b@example.com")
    cid = client.post("/api/courses", headers=a, json={"title": "Python Programming", "description": "python and sql"}).get_json()["id"]
    assert client.delete(f"/api/courses/{cid}", headers=b).status_code in (403, 404)
    assert any(c["id"] == cid for c in client.get("/api/courses", headers=a).get_json()["courses"])
    assert not any(c["id"] == cid for c in client.get("/api/courses", headers=b).get_json()["courses"])


def test_injection_shaped_input_is_inert(client):
    h = hdr(client, "c@example.com")
    for q in ["' OR 1=1 --", "x'; DROP TABLE users; --"]:
        assert client.get("/api/skills/search", headers=h, query_string={"q": q}).status_code == 200
        assert client.get("/api/feed/jobs", headers=h, query_string={"q": q, "field": q}).status_code == 200
    assert client.get("/api/me", headers=h).status_code == 200


def test_bad_json_and_unknown_route_do_not_leak(client):
    r = client.post("/api/login", data="{bad", content_type="application/json")
    assert r.status_code in (400, 401) and b"Traceback" not in r.data
    r = client.get("/api/nope")
    assert r.status_code == 404 and b"Traceback" not in r.data


def test_security_headers(client):
    r = client.get("/")
    assert r.headers.get("X-Content-Type-Options") == "nosniff"
    assert r.headers.get("X-Frame-Options")
    assert "frame-ancestors" in r.headers.get("Content-Security-Policy", "")
