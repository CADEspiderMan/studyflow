from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas import LoginRequest, TokenResponse, UserCreate, UserOut
from app.services.service import login_user_service, register_user_service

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

@router.post(
    "/login",
    response_model = TokenResponse,
    status_code = 200
)
def login_user(
    payload : LoginRequest,
    db : Session = Depends(get_db)
):
    return login_user_service(db , payload)

@router.get(
    "/me",
    response_model = UserOut,

)
def get_my_profile(
    current_user : User = Depends(get_current_user)
):
    return current_user
