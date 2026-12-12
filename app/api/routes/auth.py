
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.schemas.auth import (
    LoginRequest,
    TokenResponse,
    ChangePasswordRequest
)

from app.core.security import (
    create_access_token,
    verify_password,
    hash_password
)

from app.services.auth_service import authenticate_user
from app.core.dependencies import get_current_user
from app.database.models import User
from app.services.audit_service import log_action

router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"]
)



@router.post("/login", response_model=TokenResponse)
def login(
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    user = authenticate_user(
        db=db,
        email=login_data.email,
        password=login_data.password
    )

    # Log failed login attempts
    if user is None:
        log_action(
            db=db,
            action="LOGIN_FAILED",
            details={
                "reason": "Invalid credentials or inactive account"
            }
        )

        db.commit()

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # Generate JWT
    access_token = create_access_token(
        user_id=user.id,
        role=user.role,
        token_version=user.token_version
    )

    # Log successful login
    log_action(
        db=db,
        action="LOGIN",
        user_id=user.id,
        entity_type="USER",
        entity_id=user.id,
        details={
            "role": user.role
        }
    )

    db.commit()

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "must_change_password": user.must_change_password
    }



@router.get("/me")
def get_me(
    current_user: User = Depends(get_current_user)
):
    return {
        "id": current_user.id,
        "full_name": current_user.full_name,
        "role": current_user.role,
        "is_active": current_user.is_active,
        "must_change_password": current_user.must_change_password
    }


@router.post("/change-password")
def change_password(
    password_data: ChangePasswordRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify current password
    if not verify_password(
        password_data.current_password,
        current_user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )

    # Prevent using the same password
    if verify_password(
        password_data.new_password,
        current_user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be different from current password"
        )

    # Hash the new password
    current_user.hashed_password = hash_password(
        password_data.new_password
    )

    # Mark password as changed
    current_user.must_change_password = False

    # Invalidate all previously issued tokens
    current_user.token_version += 1

    log_action(
        db=db,
        action="PASSWORD_CHANGED",
        user_id=current_user.id,
        entity_type="USER",
        entity_id=current_user.id
    )

    db.commit()
    db.refresh(current_user)

    return {
        "message": "Password changed successfully",
        "must_change_password": current_user.must_change_password
    }


@router.post("/logout")
def logout(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    log_action(
        db=db,
        action="LOGOUT",
        user_id=current_user.id,
        entity_type="USER",
        entity_id=current_user.id,
        details={
            "scope": "all_active_sessions"
        }
    )

    # Invalidate all active tokens
    current_user.token_version += 1

    db.commit()

    return {
        "message": "Successfully logged out"
    }
