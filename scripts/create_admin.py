
from getpass import getpass

from sqlalchemy.exc import IntegrityError

from app.database.connection import SessionLocal
from app.database.models import User
from app.core.security import hash_password


def create_admin():
    db = SessionLocal()

    try:
        print("\n=== Sanad - Create Admin Account ===\n")

        full_name = input("Full Name: ").strip()
        email = input("Email: ").strip().lower()

        if not full_name or not email:
            print("Error: Name and email are required.")
            return

        existing_user = db.query(User).filter(
            User.email == email
        ).first()

        if existing_user:
            print("Error: This email is already registered.")
            return

        password = getpass("Password: ")
        confirm_password = getpass("Confirm Password: ")

        if password != confirm_password:
            print("Error: Passwords do not match.")
            return

        if len(password) < 12:
            print("Error: Password must be at least 12 characters.")
            return

        new_admin = User(
            full_name=full_name,
            email=email,
            hashed_password=hash_password(password),
            role="admin",
            is_active=True
        )

        db.add(new_admin)
        db.commit()
        db.refresh(new_admin)

        print("\nAdmin account created successfully!")
        print(f"ID: {new_admin.id}")
        print(f"Name: {new_admin.full_name}")
        print(f"Email: {new_admin.email}")
        print(f"Role: {new_admin.role}")

    except IntegrityError:
        db.rollback()
        print("Error: This email may already be registered.")

    except Exception as error:
        db.rollback()
        print(f"An unexpected error occurred: {error}")

    finally:
        db.close()


if __name__ == "__main__":
    create_admin()
