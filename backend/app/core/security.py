"""JWT helpers. No public route requires authentication yet."""

from datetime import UTC, datetime, timedelta

import jwt

from app.core.config import get_settings

ALGORITHM = "HS256"


def _secret_key() -> str:
    secret = get_settings().secret_key
    if secret is None or not secret.get_secret_value():
        raise RuntimeError("SECRET_KEY is not configured")
    return secret.get_secret_value()


def create_access_token(subject: str) -> str:
    lifetime = timedelta(minutes=get_settings().access_token_expire_minutes)
    payload = {"sub": subject, "exp": datetime.now(UTC) + lifetime}
    return jwt.encode(payload, _secret_key(), algorithm=ALGORITHM)


def decode_access_token(token: str) -> str:
    """Return the token subject, raising ``jwt.InvalidTokenError`` if invalid."""
    payload = jwt.decode(
        token, _secret_key(), algorithms=[ALGORITHM], options={"require": ["exp", "sub"]}
    )
    return payload["sub"]
