
import csv
import secrets
from pathlib import Path

from .database import SessionLocal
from .models import User
from .security import hash_password


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CSV_PATH = PROJECT_ROOT / "resident_activation_codes.csv"

LEGACY_RESIDENTS = {
    "resident@clearnest.local": ("Block A", "3", "A-302"),
    "resident2@clearnest.local": ("Block B", "1", "B-104"),
}


def main():
    if CSV_PATH.exists():
        raise RuntimeError(
            "resident_activation_codes.csv already exists. "
            "Please contact us before running again."
        )

    db = SessionLocal()
    csv_created = False

    try:
        admin = db.query(User).filter(
            User.email == "admin@clearnest.local"
        ).first()

        if not admin or admin.role != "admin" or not admin.is_active:
            raise RuntimeError("Active admin account not found.")

        legacy_users = {}

        for email, expected in LEGACY_RESIDENTS.items():
            user = db.query(User).filter(User.email == email).first()

            if not user or user.role != "resident":
                raise RuntimeError(f"Legacy account not found: {email}")

            actual = (user.building, user.floor, user.flat)
            if actual != expected:
                raise RuntimeError(f"Unexpected flat assignment for {email}")

            legacy_users[email] = user

        residents = []

        for block in "ABCD":
            for floor in range(1, 5):
                for flat_number in range(1, 5):
                    flat = f"{block}-{floor}{flat_number:02d}"
                    login_id = (
                        f"{block.lower()}{floor}{flat_number:02d}"
                        "@clearnest.local"
                    )

                    residents.append({
                        "login_id": login_id,
                        "building": f"Block {block}",
                        "floor": str(floor),
                        "flat": flat,
                        "code": secrets.token_urlsafe(24),
                    })

        login_ids = [r["login_id"] for r in residents]

        existing = db.query(User).filter(
            User.email.in_(login_ids)
        ).all()

        if existing:
            raise RuntimeError(
                "Some new resident login IDs already exist. "
                "No changes have been made."
            )

        target_flats = {r["flat"] for r in residents}

        for user in db.query(User).filter(User.role == "resident").all():
            if (
                user.flat in target_flats
                and user.email not in LEGACY_RESIDENTS
            ):
                raise RuntimeError(
                    f"Flat {user.flat} is already assigned to {user.email}"
                )

        # Archive old demo accounts; preserve their complaint history.
        for user in legacy_users.values():
            user.email = f"legacy-{user.id}@clearnest.local"
            user.is_active = False
            user.activation_code_hash = None
            user.activated_at = None
            user.building = None
            user.floor = None
            user.flat = None

        # Create the 64 pre-assigned resident accounts.
        for resident in residents:
            db.add(User(
                name=f"Resident {resident['flat']}",
                email=resident["login_id"],
                password_hash=hash_password(secrets.token_urlsafe(48)),
                role="resident",
                building=resident["building"],
                floor=resident["floor"],
                flat=resident["flat"],
                is_active=False,
                activation_code_hash=hash_password(resident["code"]),
                activated_at=None,
            ))

        # Save one-time activation codes for the admin.
        with CSV_PATH.open("x", newline="", encoding="utf-8") as file:
            csv_created = True
            writer = csv.DictWriter(
                file,
                fieldnames=[
                    "login_id",
                    "activation_code",
                    "building",
                    "floor",
                    "flat",
                ],
            )
            writer.writeheader()

            for resident in residents:
                writer.writerow({
                    "login_id": resident["login_id"],
                    "activation_code": resident["code"],
                    "building": resident["building"],
                    "floor": resident["floor"],
                    "flat": resident["flat"],
                })

        db.commit()

        print("SUCCESS: 64 resident accounts created.")
        print("Old demo accounts archived; complaint history preserved.")
        print("Admin account unchanged.")
        print("Activation codes saved in resident_activation_codes.csv")

    except Exception:
        db.rollback()

        if csv_created and CSV_PATH.exists():
            CSV_PATH.unlink()

        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
