import time
import logging
import httpx
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from jose.backends import RSAKey
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.config import settings

logger = logging.getLogger("roomio")
bearer_scheme = HTTPBearer()

# JWKS cache with TTL
_jwks_cache: dict = {"keys": [], "fetched_at": 0.0}
_JWKS_TTL = 3600  # 1 hour


def _get_jwks() -> dict:
    now = time.time()
    if now - _jwks_cache["fetched_at"] < _JWKS_TTL and _jwks_cache["keys"]:
        return _jwks_cache
    try:
        response = httpx.get(settings.CLERK_JWKS_URL, timeout=10)
        response.raise_for_status()
        data = response.json()
        _jwks_cache.update({"keys": data["keys"], "fetched_at": now})
        logger.info("JWKS refreshed")
        return _jwks_cache
    except Exception as e:
        logger.error(f"Failed to fetch JWKS: {e}")
        if _jwks_cache["keys"]:
            return _jwks_cache  # serve stale on error
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Auth service unavailable")


def _get_public_key(kid: str) -> RSAKey:
    jwks = _get_jwks()
    for key in jwks["keys"]:
        if key["kid"] == kid:
            return RSAKey(key, algorithm="RS256")
    # Key not found — maybe rotated, force refresh
    _jwks_cache["fetched_at"] = 0.0
    jwks = _get_jwks()
    for key in jwks["keys"]:
        if key["kid"] == kid:
            return RSAKey(key, algorithm="RS256")
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Public key not found")


def verify_clerk_token(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)) -> dict:
    token = credentials.credentials
    try:
        header = jwt.get_unverified_header(token)
        public_key = _get_public_key(header["kid"])
        payload = jwt.decode(token, public_key, algorithms=["RS256"])
        return payload
    except JWTError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))


def get_clerk_id(payload: dict = Depends(verify_clerk_token)) -> str:
    clerk_id = payload.get("sub")
    if not clerk_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")
    return clerk_id


async def get_current_user(
    clerk_id: str = Depends(get_clerk_id),
    db: AsyncSession = Depends(None),  # injected properly via router
):
    """Dependency that returns the authenticated DB user."""
    from app.models.user import User
    result = await db.execute(select(User).where(User.clerk_id == clerk_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user
