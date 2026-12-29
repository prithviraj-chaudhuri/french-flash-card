from functools import lru_cache

from sqlalchemy import Engine, create_engine, make_url


@lru_cache
def get_engine(database_url: str) -> Engine:
    is_postgres = make_url(database_url).get_backend_name() == "postgresql"
    return create_engine(
        database_url,
        pool_pre_ping=True,
        # Fail fast so the mock data fallback stays responsive.
        connect_args={"connect_timeout": 3} if is_postgres else {},
    )
