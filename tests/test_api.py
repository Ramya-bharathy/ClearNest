"""API / database integration tests: auth, permissions, submission, workflow, analytics."""
import csv
from datetime import timedelta
from pathlib import Path
from app.database import SessionLocal, utcnow
from app.models import Complaint
from conftest import RES1, login, submit

PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 64


# ---------- Authentication ----------
def test_activate_resident_and_hashes_password(client):
    from app.models import User

    db = SessionLocal()
    u = User(
        name="Pending Resident",
        email="new@example.com",
        password_hash="",
        role="resident",
        is_active=False,
        activation_code_hash="eligible"
    )
    db.add(u)
    db.commit()
    db.close()

    r = client.post("/api/auth/activate", json={
        "login_id": "new@example.com",
        "name": "New Person",
        "password": "LongPassword1"
    })

    assert r.status_code == 200, r.text
    assert r.json()["user"]["role"] == "resident"

    db = SessionLocal()
    u = db.query(User).filter_by(email="new@example.com").one()
    db.close()

    assert u.password_hash != "LongPassword1"
    assert u.password_hash.startswith("$2")
    assert u.is_active is True
    assert u.activation_code_hash is None


def test_activate_cannot_choose_admin_role(client):
    from app.models import User

    db = SessionLocal()
    db.add(User(
        name="Pending",
        email="s@example.com",
        password_hash="",
        role="resident",
        is_active=False,
        activation_code_hash="eligible"
    ))
    db.commit()
    db.close()

    r = client.post("/api/auth/activate", json={
        "login_id": "s@example.com",
        "name": "Sneaky",
        "password": "LongPassword1",
        "role": "admin"
    })

    assert r.status_code == 200, r.text
    assert r.json()["user"]["role"] == "resident"


def test_duplicate_and_weak_activation_rejected(client):
    from app.models import User

    db = SessionLocal()
    db.add(User(
        name="Pending",
        email="dup@example.com",
        password_hash="",
        role="resident",
        is_active=False,
        activation_code_hash="eligible"
    ))
    db.commit()
    db.close()

    body = {
        "login_id": "dup@example.com",
        "name": "X Y",
        "password": "LongPassword1"
    }

    assert client.post("/api/auth/activate", json=body).status_code == 200
    assert client.post("/api/auth/activate", json=body).status_code == 409

    weak = {
        "login_id": "another@example.com",
        "name": "X Y",
        "password": "short"
    }
    assert client.post("/api/auth/activate", json=weak).status_code == 422

def test_login_wrong_password(client):
    assert client.post("/api/auth/login", data={"username": RES1[0], "password": "nope"}).status_code == 401


def test_protected_endpoints_need_token(client):
    for path in ("/api/complaints/mine", "/api/complaints", "/api/analytics", "/api/auth/me"):
        assert client.get(path).status_code == 401
    assert client.get("/api/auth/me", headers={"Authorization": "Bearer garbage"}).status_code == 401


# ---------- Role permissions ----------
def test_resident_cannot_use_admin_endpoints(client, res1_h):
    assert client.get("/api/complaints", headers=res1_h).status_code == 403
    assert client.get("/api/analytics", headers=res1_h).status_code == 403
    cid = submit(client, res1_h, "Tap leak", "Kitchen tap is leaking badly").json()["id"]
    assert client.patch(f"/api/complaints/{cid}/status", json={"status": "In Progress"}, headers=res1_h).status_code == 403


def test_admin_cannot_submit_complaints(client, admin_h):
    assert submit(client, admin_h, "Tap leak", "Kitchen tap is leaking badly").status_code == 403


def test_resident_cannot_view_others_complaint(client, res1_h, res2_h):
    cid = submit(client, res1_h, "Tap leak", "Kitchen tap is leaking badly").json()["id"]
    assert client.get(f"/api/complaints/{cid}", headers=res2_h).status_code == 403
    assert client.get(f"/api/complaints/{cid}", headers=res1_h).status_code == 200
    assert client.get("/api/complaints/mine", headers=res2_h).json() == []


# ---------- Submission ----------
def test_submit_sets_open_category_confidence_and_timestamp(client, res1_h):
    r = submit(client, res1_h, "Lift broken", "The lift is not working since morning")
    d = r.json()
    assert r.status_code == 201 and d["status"] == "Open" and d["category"] == "Lift"
    assert 0 < d["confidence"] <= 100 and d["created_at"].endswith("Z")
    assert d["timeline"][0]["event"] == "submitted"


def test_submit_validation(client, res1_h):
    assert submit(client, res1_h, "ab", "Kitchen tap is leaking badly").status_code == 422
    assert submit(client, res1_h, "Valid title", "short").status_code == 422


def test_urgent_complaint_flagged_and_critical(client, res1_h, admin_h):
    d = submit(client, res1_h, "Danger", "Water is leaking into the electrical panel and there are sparks").json()
    assert d["is_urgent"] and d["risk_level"] == "critical" and d["priority"] == "Critical" and d["urgency_reasons"]
    first = client.get("/api/complaints", headers=admin_h).json()[0]
    assert first["id"] == d["id"]  # most critical sorted first


def test_photo_upload_valid_and_invalid(client, res1_h):
    ok = client.post("/api/complaints", data={"title": "Leak", "description": "Bathroom pipe is leaking"},
                     files={"image": ("p.png", PNG, "image/png")}, headers=res1_h)
    assert ok.status_code == 201 and ok.json()["image_url"].startswith("/uploads/")
    assert client.get(ok.json()["image_url"]).status_code == 200
    bad_ext = client.post("/api/complaints", data={"title": "Leak", "description": "Bathroom pipe is leaking"},
                          files={"image": ("x.exe", b"MZ" + b"0" * 20, "application/octet-stream")}, headers=res1_h)
    assert bad_ext.status_code == 422
    fake = client.post("/api/complaints", data={"title": "Leak", "description": "Bathroom pipe is leaking"},
                       files={"image": ("x.png", b"not really an image", "image/png")}, headers=res1_h)
    assert fake.status_code == 422


# ---------- 30+ sample complaints end-to-end ----------
def test_36_sample_complaints_through_api(client, res1_h, admin_h):
    path = Path(__file__).resolve().parents[1] / "ml" / "data" / "test.csv"
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    assert len(rows) >= 30
    correct = 0
    for i, r in enumerate(rows):
        resp = submit(client, res1_h, f"Complaint {i + 1}", r["text"], building="Block A", floor="3")
        assert resp.status_code == 201
        assert resp.json()["status"] == "Open"
        correct += resp.json()["category"] == r["category"]
    assert correct / len(rows) >= 0.80
    all_c = client.get("/api/complaints", headers=admin_h).json()
    assert len(all_c) == len(rows)
    stats = client.get("/api/analytics", headers=admin_h).json()
    assert stats["total"] == len(rows) and sum(x["count"] for x in stats["by_category"]) == len(rows)
    assert {x["category"] for x in stats["by_category"]} == {"Plumbing", "Electrical", "Security", "Cleanliness", "Lift", "Other"}


# ---------- Status workflow ----------
def _resolve(client, admin_h, cid):
    assert client.patch(f"/api/complaints/{cid}/status", json={"status": "In Progress"}, headers=admin_h).status_code == 200
    return client.patch(f"/api/complaints/{cid}/status", headers=admin_h,
                        json={"status": "Resolved", "resolution_description": "Pipe replaced", "actions_taken": "Replaced washer and sealed joint"})


def test_status_workflow_and_invalid_transitions(client, res1_h, admin_h):
    cid = submit(client, res1_h, "Tap leak", "Kitchen tap is leaking badly").json()["id"]
    skip = client.patch(f"/api/complaints/{cid}/status", json={"status": "Resolved", "resolution_description": "x", "actions_taken": "y"}, headers=admin_h)
    assert skip.status_code == 409
    r = _resolve(client, admin_h, cid)
    d = r.json()
    assert r.status_code == 200 and d["status"] == "Resolved" and d["resolved_at"]
    assert [t["event"] for t in d["timeline"]] == ["submitted", "work_started", "resolved"]
    assert d["resolutions"][0]["resolved_by"] == "Admin" and d["resolutions"][0]["actions_taken"]
    assert client.get(f"/api/complaints/{cid}", headers=res1_h).json()["status"] == "Resolved"
    back = client.patch(f"/api/complaints/{cid}/status", json={"status": "Open"}, headers=admin_h)
    assert back.status_code == 409


def test_resolving_requires_resolution_details(client, res1_h, admin_h):
    cid = submit(client, res1_h, "Tap leak", "Kitchen tap is leaking badly").json()["id"]
    client.patch(f"/api/complaints/{cid}/status", json={"status": "In Progress"}, headers=admin_h)
    r = client.patch(f"/api/complaints/{cid}/status", json={"status": "Resolved"}, headers=admin_h)
    assert r.status_code == 422


# ---------- Feedback & reopening ----------
def test_feedback_only_after_resolved_and_once(client, res1_h, res2_h, admin_h):
    cid = submit(client, res1_h, "Tap leak", "Kitchen tap is leaking badly").json()["id"]
    fb = {"rating": 4, "comment": "Good", "issue_fixed": True}
    assert client.post(f"/api/complaints/{cid}/feedback", json=fb, headers=res1_h).status_code == 409
    _resolve(client, admin_h, cid)
    assert client.post(f"/api/complaints/{cid}/feedback", json=fb, headers=res2_h).status_code == 403
    assert client.post(f"/api/complaints/{cid}/feedback", json={**fb, "rating": 9}, headers=res1_h).status_code == 422
    assert client.post(f"/api/complaints/{cid}/feedback", json=fb, headers=res1_h).status_code == 201
    assert client.post(f"/api/complaints/{cid}/feedback", json=fb, headers=res1_h).status_code == 409
    assert client.get(f"/api/complaints/{cid}", headers=res1_h).json()["resolutions"][0]["feedback"]["rating"] == 4


def test_reopen_request_approve_and_decline(client, res1_h, admin_h):
    cid = submit(client, res1_h, "Tap leak", "Kitchen tap is leaking badly").json()["id"]
    reason = {"reason": "The leak started again the same evening"}
    assert client.post(f"/api/complaints/{cid}/reopen", json=reason, headers=res1_h).status_code == 409  # not resolved
    _resolve(client, admin_h, cid)
    assert client.post(f"/api/complaints/{cid}/reopen", json={"reason": "bad"}, headers=res1_h).status_code == 422
    assert client.post(f"/api/complaints/{cid}/reopen", json=reason, headers=res1_h).status_code == 200
    assert client.patch(f"/api/complaints/{cid}/status", json={"status": "Open"}, headers=admin_h).status_code == 409
    declined = client.patch(f"/api/complaints/{cid}/reopen-decision", json={"approve": False, "note": "Different issue"}, headers=admin_h).json()
    assert declined["status"] == "Resolved" and not declined["reopen_requested"]
    client.post(f"/api/complaints/{cid}/reopen", json=reason, headers=res1_h)
    ok = client.patch(f"/api/complaints/{cid}/reopen-decision", json={"approve": True}, headers=admin_h).json()
    assert ok["status"] == "Open" and ok["reopen_count"] == 1
    events = [t["event"] for t in ok["timeline"]]
    assert events == ["submitted", "work_started", "resolved", "reopen_requested", "reopen_rejected", "reopen_requested", "reopened"]
    assert _resolve(client, admin_h, cid).status_code == 200
    assert len(client.get(f"/api/complaints/{cid}", headers=admin_h).json()["resolutions"]) == 2


# ---------- Admin search / filters ----------
def test_admin_search_and_filters(client, res1_h, res2_h, admin_h):
    submit(client, res1_h, "Lift stuck", "The lift is not working at all", building="Block A", floor="3")
    submit(client, res2_h, "Garbage", "Garbage not collected for three days", building="Block B")
    c = lambda **p: client.get("/api/complaints", params=p, headers=admin_h).json()
    assert len(c()) == 2
    assert [x["category"] for x in c(category="Lift")] == ["Lift"]
    assert len(c(status="Open")) == 2 and c(status="Resolved") == []
    assert len(c(q="garbage")) == 1
    assert client.get("/api/complaints", params={"category": "Bogus"}, headers=admin_h).status_code == 422


# ---------- Analytics from real data ----------
def test_analytics_avg_resolution_and_pending_over_3_days(client, res1_h, admin_h):
    a = submit(client, res1_h, "Old one", "Garbage not collected for days").json()["id"]
    b = submit(client, res1_h, "Fixed one", "Kitchen tap is leaking badly").json()["id"]
    submit(client, res1_h, "New one", "Corridor light is not working").json()
    _resolve(client, admin_h, b)
    db = SessionLocal()
    now = utcnow()
    ca, cb = db.get(Complaint, a), db.get(Complaint, b)
    ca.created_at = now - timedelta(days=5)
    cb.created_at = now - timedelta(hours=10); cb.resolved_at = now - timedelta(hours=4)  # 6 hours to resolve
    db.commit(); db.close()
    s = client.get("/api/analytics", headers=admin_h).json()
    assert s["avg_resolution_hours"] == 6.0
    assert s["pending_over_3_days"]["count"] == 1 and s["pending_over_3_days"]["items"][0]["id"] == a
    assert s["pending_over_3_days"]["items"][0]["overdue"] is True
    assert dict((x["status"], x["count"]) for x in s["by_status"]) == {"Open": 2, "In Progress": 0, "Resolved": 1}


def test_recurring_detection_and_building_analytics(client, res1_h, admin_h):
    submit(client, res1_h, "Lift not working", "The lift is not working again", building="Block A", floor="3")
    d = submit(client, res1_h, "Lift not working", "The lift is not working today", building="Block A", floor="3").json()
    other = submit(client, res1_h, "Garbage pile", "Garbage not collected", building="Block A", floor="3").json()
    got = {x["id"]: x for x in client.get("/api/complaints", headers=admin_h).json()}
    assert got[d["id"]]["recurring"] is True and got[d["id"]]["recurring_count"] == 1
    assert got[other["id"]]["recurring"] is False
    s = client.get("/api/analytics", headers=admin_h).json()
    assert s["by_building"][0]["building"] == "Block A" and s["by_building"][0]["count"] == 3


def test_urgency_rules_and_categories_endpoints(client, res1_h):
    assert len(client.get("/api/urgency/rules", headers=res1_h).json()["rules"]) >= 8
    assert len(client.get("/api/categories").json()["categories"]) == 6
