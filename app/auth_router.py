from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import UserCreate, UserOut
from app.service import register_user_service , User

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