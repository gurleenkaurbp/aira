
from uuid import UUID

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.database import get_db
from app.models.aira_user import AIRAUser


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/token"
)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> AIRAUser:

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )

        user_id = payload.get("sub")

        if not user_id:
            raise credentials_exception

        parsed_user_id = UUID(user_id)

    except (InvalidTokenError, ValueError, TypeError):
        raise credentials_exception

    user = db.scalar(
        select(AIRAUser).where(
            AIRAUser.user_id == parsed_user_id
        )
    )

    if user is None or not user.is_active:
        raise credentials_exception

    return user


from typing import Callable


def require_roles(*allowed_roles: str) -> Callable:

    def role_checker(
        current_user: AIRAUser = Depends(get_current_user)
    ) -> AIRAUser:

        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail="You do not have permission to access this resource"
            )

        return current_user

    return role_checker

