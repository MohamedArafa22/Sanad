
from sqlalchemy.orm import Session

from app.database.models import User
from app.core.security import verify_password


def authenticate_user(
    db: Session,
    email: str,
    password: str
) -> User | None:
    """
    Authenticate an employee using email and password.
    """

    email = email.strip().lower()

    user = db.query(User).filter(
        User.email == email
    ).first()

    # Check if the user exists
    if user is None:
        return None

    # Check if the account is active
    if not user.is_active:
        return None

    # Verify the password
    if not verify_password(password, user.hashed_password):
        return None

    return user
