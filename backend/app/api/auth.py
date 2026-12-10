from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.core.limiter import limiter
from app.core.login_monitor import (
    detect_repeated_failures,
    detect_new_ip,
    detect_rapid_ip_change,
)
from app.core.database import get_db
from app.core.audit import record_audit_event
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.auth import (
    UserRegister,
    UserResponse,
    TokenResponse,
)


router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"],
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_user(
    user_data: UserRegister,
    db: Session = Depends(get_db),
):
    email = str(user_data.email).lower()

    existing_user = (
        db.query(User)
        .filter(User.email == email)
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists",
        )

    new_user = User(
        full_name=user_data.full_name,
        email=email,
        hashed_password=hash_password(user_data.password),
        role="viewer",
    )

    db.add(new_user)

    try:
        db.commit()
        db.refresh(new_user)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to create user account",
        )

    return new_user


@router.post("/login", response_model=TokenResponse)
@limiter.limit("5/minute")
def login_user(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    email = form_data.username.lower()
    now = datetime.now(timezone.utc)

    user = (
        db.query(User)
        .filter(User.email == email)
        .first()
    )

    ip_address = (
        request.client.host
        if request.client is not None
        else None
    )

    if user is None:
        record_audit_event(
            db=db,
            action="LOGIN_FAILED",
            resource="authentication",
            details="Login attempt rejected",
            ip_address=ip_address,
            status="failed",
        )
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        record_audit_event(
            db=db,
            user_id=user.id,
            action="LOGIN_BLOCKED",
            resource="authentication",
            details="Login blocked for inactive account",
            ip_address=ip_address,
            status="blocked",
        )
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if user.locked_until is not None:
        if user.locked_until > now:
            record_audit_event(
                db=db,
                user_id=user.id,
                action="LOGIN_LOCKED",
                resource="authentication",
                details="Login rejected during temporary account lockout",
                ip_address=ip_address,
                status="blocked",
            )
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        user.failed_login_attempts = 0
        user.locked_until = None

    password_valid = verify_password(
        form_data.password,
        user.hashed_password,
    )

    if not password_valid:
        user.failed_login_attempts += 1

        record_audit_event(
            db=db,
            user_id=user.id,
            action="LOGIN_FAILED",
            resource="authentication",
            details="Login attempt rejected",
            ip_address=ip_address,
            status="failed",
        )


        detect_repeated_failures(
            db=db,
            user_id=user.id,
            ip_address=ip_address,
            now=now,
        )

        if user.failed_login_attempts >= 5:
            user.locked_until = now + timedelta(minutes=15)

            record_audit_event(
                db=db,
                user_id=user.id,
                action="ACCOUNT_LOCKED",
                resource="authentication",
                details="Account temporarily locked after five failed login attempts",
                ip_address=ip_address,
                status="blocked",
            )

        db.commit()

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user.failed_login_attempts = 0
    user.locked_until = None
    user.last_login_at = now

    token = create_access_token(user.id)

    detect_new_ip(
        db=db,
        user_id=user.id,
        ip_address=ip_address,
        now=now,
    )

    detect_rapid_ip_change(
        db=db,
        user_id=user.id,
        ip_address=ip_address,
        now=now,
    )

    record_audit_event(
        db=db,
        user_id=user.id,
        action="LOGIN_SUCCESS",
        resource="authentication",
        details="User successfully authenticated",
        ip_address=ip_address,
        status="success",
    )
    db.commit()

    return {
        "access_token": token,
        "token_type": "bearer",
    }


@router.get("/me", response_model=UserResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user),
):
    return current_user
