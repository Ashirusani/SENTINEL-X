from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.user import User


def bootstrap_super_admin():
    print("=== SENTINEL-X Super Admin Bootstrap ===")

    email = input("Enter the registered administrator email: ").strip().lower()

    if not email:
        print("ERROR: Email is required.")
        return

    confirmation = input(
        f"Type the exact email '{email}' to confirm promotion: "
    ).strip().lower()

    if confirmation != email:
        print("ERROR: Confirmation does not match. No changes made.")
        return

    db: Session = SessionLocal()

    try:
        # Serialize bootstrap attempts using a PostgreSQL transaction lock.
        db.execute(
            text("SELECT pg_advisory_xact_lock(:lock_id)"),
            {"lock_id": 73519043},
        )

        existing_privileged = (
            db.query(User)
            .filter(User.role.in_(["admin", "super_admin"]))
            .first()
        )

        if existing_privileged:
            print(
                "ERROR: A privileged account already exists. "
                "Bootstrap refused."
            )
            return

        target = (
            db.query(User)
            .filter(User.email == email)
            .with_for_update()
            .first()
        )

        if target is None:
            print("ERROR: Account not found.")
            return

        if not target.is_active:
            print("ERROR: Account is inactive. No changes made.")
            return

        if target.role != "viewer":
            print("ERROR: Target account is not a viewer. No changes made.")
            return

        target.role = "super_admin"
        db.commit()

        print("SUCCESS: Account promoted to super_admin.")
        print(f"Account: {target.email}")
        print(f"Role: {target.role}")

    except Exception:
        db.rollback()
        print("ERROR: Bootstrap failed. Database changes were rolled back.")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    bootstrap_super_admin()
