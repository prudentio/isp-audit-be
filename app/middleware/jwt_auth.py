from typing import Annotated
from fastapi import Depends, status
from fastapi.security import OAuth2PasswordBearer
import jwt
from app.exceptions import CustomHTTPException
from app.infrastructure.config import settings
from app.schemas.response import CamelModel

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/access-token")
    
class JwtPayload(CamelModel):
    id: str
    username: str
    role: str
    permissions: list[str]
    
async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> JwtPayload:
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        if payload.get("id") is None:
            raise jwt.InvalidTokenError

        return JwtPayload(**payload)

    except jwt.InvalidTokenError:
        raise CustomHTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            message="Unauthorized. Invalid token."
        )