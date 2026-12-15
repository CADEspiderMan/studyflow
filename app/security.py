from pwdlib import PasswordHash
from datetime import datetime , timedelta , timezone
from dotenv import load_dotenv
from jwt.exceptions import InvalidTokenError
from app.core.config import settings
import os
import jwt

load_dotenv()

JWT_SECRET_KEY = settings.jwt_secret_key
JWT_ALGORITHM = settings.jwt_algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes

password_hash = PasswordHash.recommended()

def hash_password(password : str) -> str:
    return password_hash.hash(password)

def verify_password(
        password : str,
        hashed_password : str
) -> bool:
    return password_hash.verify(password, hashed_password)

def create_access_token(user_id : int) -> str:
    expire = (
        datetime.now(timezone.utc)
        + timedelta(minutes = ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    payload = {
        "sub" : str(user_id),
        "exp" : expire,
    }

    token = jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm = JWT_ALGORITHM,
    )
    return token

#验证JWT
def decode_access_token(token : str) -> int:
    try:
        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms = JWT_ALGORITHM,
            options = {"require" : ["sub" , "exp"]},
        )

        user_id = payload.get("sub")

        if not isinstance(user_id, str) or not user_id.isdecimal():
            raise InvalidTokenError("令牌中的用户ID无效")

        user_id = int(user_id)

        if user_id <= 0:
            raise InvalidTokenError("令牌中的用户ID无效")

        return user_id

    except jwt.PyJWTError:
        raise InvalidTokenError("无效或过期的访问令牌")


