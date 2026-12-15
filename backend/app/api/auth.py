from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..core.deps import get_current_user
from ..database.session import get_db
from ..models.user import User
from ..schemas.user import LoginRequest, TokenResponse, UserCreate, UserResponse
from ..services.auth_service import authenticate_user, create_user, create_admin_if_needed
from ..core.security import create_access_token

router = APIRouter(prefix="/auth", tags=["auth"])


def to_user_response(user: User) -> UserResponse:
    role = user.role.value if hasattr(user.role, "value") else str(user.role)
    return UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        role=role,
        is_active=user.is_active,
    )


@router.post("/login", response_model=TokenResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, req.username, req.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Невірне ім'я користувача або пароль")
    token = create_access_token(data={"sub": user.username, "role": user.role.value})
    return TokenResponse(access_token=token)


@router.post("/register", response_model=UserResponse, status_code=201)
def register(req: UserCreate, db: Session = Depends(get_db)):
    user = create_user(db, req.username, req.email, req.full_name, req.password, req.role)
    return to_user_response(user)


@router.get("/me", response_model=UserResponse)
def get_me(current: User = Depends(get_current_user)):
    return to_user_response(current)
