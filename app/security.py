from pwdlib import PasswordHash
from datetime import datetime , timedelta , timezone
from dotenv import load_dotenv
from jwt.exceptions import InvalidTokenError

import os
import jwt

load_dotenv()

JWT_SECRET_KEY = os.environ["JWT_SECRET_KEY"]
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)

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
            algorithms = ["HS256"],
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


