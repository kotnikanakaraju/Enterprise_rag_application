"""
Minimal JWT auth logic.
In production, replace the fake user store with your IdP (Okta, Azure AD, Cognito, etc.)
or integrate OAuth2 / SSO.

Uses bcrypt directly (rather than passlib, which is unmaintained and incompatible
with bcrypt >= 4.1) for password hashing.
"""
from datetime import datetime, timedelta, timezone
import bcrypt
import jwt

from common.config import get_settings
from common.exceptions import UnauthorizedError

settings = get_settings()


def _hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def _verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


# Demo in-memory user store: username -> (hashed_password, tenant_id, roles)
_FAKE_USERS_DB = {
    "admin": {
        "hashed_password": _hash_password("admin123"),
        "tenant_id": "tenant-default",
        "roles": ["admin"],
    }
}


def authenticate_user(username: str, password: str) -> dict:
    user = _FAKE_USERS_DB.get(username)
    if not user or not _verify_password(password, user["hashed_password"]):
        raise UnauthorizedError("Invalid username or password")
    return {"username": username, **user}


def create_access_token(username: str, tenant_id: str, roles: list[str]) -> tuple[str, int]:
    expire_minutes = settings.JWT_EXPIRE_MINUTES
    expire = datetime.now(timezone.utc) + timedelta(minutes=expire_minutes)
    payload = {
        "sub": username,
        "tenant_id": tenant_id,
        "roles": roles,
        "exp": expire,
    }
    token = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return token, expire_minutes * 60


def decode_access_token(token: str) -> dict:
    try:
        return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
    except jwt.PyJWTError as e:
        raise UnauthorizedError("Invalid or expired token") from e
