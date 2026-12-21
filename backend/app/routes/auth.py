
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from ..database import get_db, utcnow
from ..models import User
from ..schemas import ActivateResidentIn, TokenOut, UserOut
from ..security import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/activate", response_model=TokenOut)
def activate_resident(
    data: ActivateResidentIn,
    db: Session = Depends(get_db),
):
    """First-time password setup for a pre-assigned flat account."""

    user = (
        db.query(User)
        .filter(User.email == data.login_id)
        .with_for_update()
        .first()
    )

    if not user or user.role != "resident":
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Invalid assigned resident login ID",
        )

    if user.is_active or not user.activation_code_hash:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "This account is already activated or unavailable",
        )

    user.name = data.name.strip()
    user.password_hash = hash_password(data.password)
    user.is_active = True
    user.activation_code_hash = None
    user.activated_at = utcnow()

    db.commit()
    db.refresh(user)

    return TokenOut(
        access_token=create_access_token(user),
        user=UserOut.model_validate(user),
    )


@router.post("/login", response_model=TokenOut)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = (
        db.query(User)
        .filter(User.email == form.username.strip().lower())
        .first()
    )

    if not user or not verify_password(form.password, user.password_hash):
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Incorrect login ID or password",
        )

    if not user.is_active:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Your account has not been activated yet",
        )

    return TokenOut(
        access_token=create_access_token(user),
        user=UserOut.model_validate(user),
    )


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user
