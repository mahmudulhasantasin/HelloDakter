from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user
from app.core.logging import mask_phone
from app.core.security import create_access_token, hash_password, verify_password
from app.db.database import get_db
from app.db.models import User, UserProfile
from app.schemas.auth import (
    LoginRequest,
    ProfileUpdateRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _load_user(db: Session, user_id: str) -> User:
    return (
        db.query(User)
        .options(joinedload(User.profile))
        .filter(User.id == user_id)
        .first()
    )


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An account with this email already exists")

    user = User(
        email=email,
        full_name=payload.full_name.strip(),
        hashed_password=hash_password(payload.password),
        role="operator",
    )
    user.profile = UserProfile(
        preferred_language=payload.preferred_language,
        district=payload.district.strip(),
        data_consent=True,
    )
    db.add(user)
    db.commit()

    loaded = _load_user(db, user.id)
    token = create_access_token(loaded.id, {"role": loaded.role})
    return TokenResponse(access_token=token, user=UserResponse.model_validate(loaded))


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    user = db.query(User).options(joinedload(User.profile)).filter(User.email == email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is disabled")

    token = create_access_token(user.id, {"role": user.role})
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    loaded = _load_user(db, current_user.id)
    return UserResponse.model_validate(loaded)


@router.patch("/profile", response_model=UserResponse)
def update_profile(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user = _load_user(db, current_user.id)
    if user.profile is None:
        user.profile = UserProfile(user_id=user.id)
        db.add(user.profile)

    if payload.full_name is not None:
        user.full_name = payload.full_name.strip()
    if payload.preferred_language is not None:
        user.profile.preferred_language = payload.preferred_language
    if payload.district is not None:
        user.profile.district = payload.district.strip()
    if payload.emergency_contact is not None:
        user.profile.emergency_contact_masked = mask_phone(payload.emergency_contact) if payload.emergency_contact.strip() else ""
    if payload.data_consent is not None:
        user.profile.data_consent = payload.data_consent

    db.commit()
    return UserResponse.model_validate(_load_user(db, user.id))
