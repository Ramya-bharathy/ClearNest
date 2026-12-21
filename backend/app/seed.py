"""Creates demo accounts. Passwords come from backend/.env (never hardcoded).
Run from backend/:  python -m app.seed
"""
from .config import settings
from .database import Base, SessionLocal, engine
from .models import User
from .security import hash_password


def seed():
    if not settings.SEED_ADMIN_PASSWORD or not settings.SEED_RESIDENT_PASSWORD:
        raise SystemExit("Set SEED_ADMIN_PASSWORD and SEED_RESIDENT_PASSWORD in backend/.env first.")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    accounts = [
        ("ClearNest Admin", settings.SEED_ADMIN_EMAIL, settings.SEED_ADMIN_PASSWORD, "admin", None, None, None),
        ("Asha Rao", "resident@clearnest.local", settings.SEED_RESIDENT_PASSWORD, "resident", "Block A", "3", "A-302"),
        ("Ravi Kumar", "resident2@clearnest.local", settings.SEED_RESIDENT_PASSWORD, "resident", "Block B", "1", "B-104"),
    ]
    for name, email, pw, role, b, f, flat in accounts:
        if not db.query(User).filter(User.email == email).first():
            db.add(User(name=name, email=email, password_hash=hash_password(pw), role=role, building=b, floor=f, flat=flat))
            print("created", role, email)
        else:
            print("exists ", email)
    db.commit(); db.close()


if __name__ == "__main__":
    seed()
