
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.repository import get_user_by_id
from app.security import InvalidTokenError, decode_access_token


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

    # 1. 检查是否携带 Token
    if credentials is None:
        raise credentials_exception

    # 2. 验证 JWT，获取 user_id
    try:
        user_id = decode_access_token(
            credentials.credentials
        )
    except InvalidTokenError:
        raise credentials_exception

    # 3. 查询数据库中的用户
    user = get_user_by_id(db, user_id)

    # 4. 检查用户是否存在
    if not user:
        raise credentials_exception

    # 5. 检查用户是否被停用
    if user.is_active is False:
        raise credentials_exception

    # 6. 返回当前用户
    return user
