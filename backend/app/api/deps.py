from collections.abc import Iterator
from functools import lru_cache
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import Engine, create_engine, make_url
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import decode_access_token


@lru_cache
def get_engine(database_url: str) -> Engine:
    is_postgres = make_url(database_url).get_backend_name() == "postgresql"
    return create_engine(
        database_url,
        pool_pre_ping=True,
        # Fail fast so the mock data fallback stays responsive.
        connect_args={"connect_timeout": 3} if is_postgres else {},
    )


def get_session() -> Iterator[Session | None]:
    database_url = get_settings().database_url
    if not database_url:
        yield None
        return
    with Session(get_engine(database_url)) as session:
        yield session


SessionDep = Annotated[Session | None, Depends(get_session)]


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(HTTPBearer())],
) -> str:
    try:
        return decode_access_token(credentials.credentials)
    except jwt.InvalidTokenError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from error


CurrentUserDep = Annotated[str, Depends(get_current_user)]
