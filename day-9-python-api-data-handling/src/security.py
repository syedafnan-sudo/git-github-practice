"""API-key authentication and role-based access control."""

import hmac
from typing import Optional

from fastapi import Depends, HTTPException, Security
from fastapi.security import APIKeyHeader

from . import config

api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False,
    description="Demo keys: viewer-key, analyst-key, admin-key",
)


def get_role(api_key: Optional[str] = Security(api_key_header)) -> str:
    """Return the role for the supplied API key or raise 401."""
    if not api_key:
        raise HTTPException(
            status_code=401,
            detail="Missing API key. Send it in the X-API-Key header.",
            headers={"WWW-Authenticate": "ApiKey"},
        )
    for known_key, role in config.API_KEYS.items():
        if hmac.compare_digest(api_key.encode(), known_key.encode()):
            return role
    raise HTTPException(
        status_code=401,
        detail="Invalid API key.",
        headers={"WWW-Authenticate": "ApiKey"},
    )


def require_role(minimum: str):
    """Dependency factory: allow the given role or any higher role."""

    def checker(role: str = Depends(get_role)) -> str:
        if config.ROLE_LEVEL[role] < config.ROLE_LEVEL[minimum]:
            raise HTTPException(
                status_code=403,
                detail=f"'{minimum}' role or higher required (you are '{role}').",
            )
        return role

    return checker
