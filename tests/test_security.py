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


def test_admin_page_is_not_guessable(tmp_path):
    app = create_app({"DATABASE": str(tmp_path / "a.sqlite3"), "TESTING": True,
                      "FEED_AUTO": False, "ADMIN_PASSWORD": "pw",
                      "ADMIN_PATH": "/owner-test-9f2c1d"})
    c = app.test_client()
    assert c.get("/admin").status_code == 404
    assert c.get("/admin.html").status_code == 404
    assert c.get("/owner-test-9f2c1d").status_code == 200
    assert c.get("/api/admin/overview").status_code in (401, 403)
    assert c.post("/api/admin/login", json={"password": "wrong"}).status_code == 401


def test_admin_page_off_without_path(client):
    assert client.get("/admin").status_code == 404
    assert client.get("/admin.html").status_code == 404
    assert client.get("/admin.js").status_code in (200, 404)


def test_csp_is_complete(client):
    csp = client.get("/").headers.get("Content-Security-Policy", "")
    for part in ("default-src 'self'", "script-src 'self'", "frame-ancestors 'none'",
                 "object-src 'none'", "base-uri 'self'", "form-action 'self'",
                 "style-src 'self'"):
        assert part in csp, part


def test_cross_user_matrix(client):
    a, b = hdr(client, "mx1@example.com"), hdr(client, "mx2@example.com")
    cid = client.post("/api/courses", headers=a,
                      json={"title": "Networks", "description": "tcp/ip routing"}).get_json()["id"]
    assert client.put("/api/profile", headers=a,
                      json={"university": "PSU", "major": "IS"}).status_code == 200
    # B cannot delete or see A's course
    assert client.delete(f"/api/courses/{cid}", headers=b).status_code in (403, 404)
    assert all(c["id"] != cid for c in client.get("/api/courses", headers=b).get_json()["courses"])
    # profile is always the caller's own row, even with another id in the URL
    for q in ("?user_id=1", "?id=1"):
        got = client.get("/api/profile" + q, headers=b).get_json()["profile"]
        assert got.get("university", "") == "" and got.get("major", "") == ""
    # B's personal views never borrow A's skills
    assert client.get("/api/skills", headers=b).get_json()["skills"] == []
    # admin API stays closed
    assert client.get("/api/admin/overview", headers=b).status_code in (401, 403)
