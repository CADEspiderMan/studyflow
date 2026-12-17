from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jwt.exceptions import InvalidTokenError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.repository import get_user_by_id
from app.security import decode_access_token

from app.clients.ai_client import AIClient
from app.services.ai_service import AIService
from app.core.config import settings

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无法验证身份凭证",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise credentials_exception

    try:
        user_id = decode_access_token(credentials.credentials)
    except InvalidTokenError:
        raise credentials_exception

    user = get_user_by_id(db, user_id)

    if not user:
        raise credentials_exception

    if user.is_active is False:
        raise credentials_exception
    return user

def get_ai_service() -> AIService:
    ai_client = AIClient(
        api_key = settings.ai_api_key,
        base_url = settings.ai_base_url,
        model = settings.ai_model
    )

    return AIService(ai_client)