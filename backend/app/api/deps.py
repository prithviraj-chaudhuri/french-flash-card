from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_engine


def get_session() -> Iterator[Session | None]:
    database_url = get_settings().database_url
    if not database_url:
        yield None
        return
    with Session(get_engine(database_url)) as session:
        yield session


SessionDep = Annotated[Session | None, Depends(get_session)]
