
from app.database.connection import SessionLocal
from app.services.auth_service import authenticate_user


db = SessionLocal()

try:
    user = authenticate_user(
        db=db,
        email="mo.arafa0000@gmail.com",
        password=input("Enter your Admin password: ")
    )

    if user:
        print("\nLogin successful!")
        print("Name:", user.full_name)
        print("Role:", user.role)
        print("Active:", user.is_active)
    else:
        print("\nInvalid email or password.")

finally:
    db.close()
