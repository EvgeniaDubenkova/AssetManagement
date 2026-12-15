from typing import Optional

from sqlalchemy.orm import Session

from ..models.user import User, UserRole
from ..core.security import hash_password, verify_password, create_access_token


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    return db.query(User).filter(User.username == username).first()


def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    user = get_user_by_username(db, username)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def create_user(db: Session, username: str, email: str, full_name: str, password: str, role: str = "USER") -> User:
    user = User(
        id=username,
        username=username,
        email=email,
        full_name=full_name,
        hashed_password=hash_password(password),
        role=UserRole(role),
        is_active="yes",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def create_admin_if_needed(db: Session, admin_password: str):
    existing = db.query(User).filter(User.role == UserRole.ADMIN).first()
    if not existing:
        create_user(
            db,
            username="admin",
            email="admin@enterprise.ua",
            full_name="Адміністратор",
            password=admin_password,
            role="ADMIN",
        )
