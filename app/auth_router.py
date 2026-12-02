from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.repository import get_user_by_email
from app.schemas import LoginRequest, TokenResponse, UserCreate, UserOut
from app.security import create_access_token, verify_password
from app.service import register_user_service


router = APIRouter(
    prefix="/auth",
    tags=["Auth"],
)

@router.post(
    "/register",
    response_model = UserOut,
    status_code = status.HTTP_201_CREATED,

)
def register_user(
    payload : UserCreate,
    db : Session = Depends(get_db)
):
    user = register_user_service(db , payload)

    return user


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    user = get_user_by_email(db, payload.email)
    if (
        user is None
        or not verify_password(payload.password, user.hashed_password)
        or not user.is_active
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="邮箱或密码无效",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenResponse(access_token=create_access_token(user.id))


@router.get(
    "/me",
    response_model=UserOut,
)
def get_my_profile(
    current_user: User = Depends(get_current_user),
):
    return current_user
