"""Test setup: uses a throw-away SQLite database + temp upload folder so tests never touch MySQL."""
import os, sys, tempfile
from pathlib import Path

_tmp = tempfile.mkdtemp(prefix="clearnest_test_")
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/test.db"
os.environ["SECRET_KEY"] = "test-secret-key-not-for-production"
os.environ["UPLOAD_DIR"] = f"{_tmp}/uploads"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, SessionLocal, engine
from app.models import User
from app.security import hash_password

ADMIN = ("admin@test.local", "AdminPass123!")
RES1 = ("res1@test.local", "ResidentPass1!")
RES2 = ("res2@test.local", "ResidentPass2!")


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine); Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    db.add(User(name="Admin", email=ADMIN[0], password_hash=hash_password(ADMIN[1]), role="admin"))
    db.add(User(name="Resident One", email=RES1[0], password_hash=hash_password(RES1[1]), role="resident", building="Block A", floor="3"))
    db.add(User(name="Resident Two", email=RES2[0], password_hash=hash_password(RES2[1]), role="resident", building="Block B", floor="1"))
    db.commit(); db.close()
    with TestClient(app) as c:
        yield c


def login(client, creds):
    r = client.post("/api/auth/login", data={"username": creds[0], "password": creds[1]})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture()
def admin_h(client): return login(client, ADMIN)
@pytest.fixture()
def res1_h(client): return login(client, RES1)
@pytest.fixture()
def res2_h(client): return login(client, RES2)


def submit(client, headers, title, description, **extra):
    return client.post("/api/complaints", data={"title": title, "description": description, **extra}, headers=headers)
