"""Shared helpers used by the role routers."""

import tempfile
from pathlib import Path
from typing import Optional

import requests
from fastapi import HTTPException
from fastapi.responses import FileResponse

from .client import fetch_users
from .config import SUPPORTED_FORMATS, logger
from .storage import save_data
from .transform import filter_users, transform_users

UPSTREAM_ERROR = {502: {"description": "Upstream users API unavailable"}}
AUTH_ERRORS = {
    401: {"description": "Missing or invalid API key"},
    403: {"description": "Role not allowed"},
}


def load_clean_users() -> list[dict]:
    try:
        return transform_users(fetch_users(use_cache=True))
    except requests.RequestException as exc:
        logger.error("Upstream API failure: %s", exc)
        raise HTTPException(status_code=502, detail="Upstream users API unavailable")


def build_export(fmt: str, allowed: tuple, city: Optional[str]) -> FileResponse:
    """Create a download for `fmt` (must be in `allowed`) in a temp folder."""
    if fmt not in SUPPORTED_FORMATS or fmt not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported format '{fmt}'. Use one of {list(allowed)}",
        )
    users = filter_users(load_clean_users(), city=city)
    export_dir = Path(tempfile.mkdtemp(prefix="day9_export_"))
    (path,) = save_data(users, output_dir=export_dir, formats=(fmt,))
    return FileResponse(path, filename=path.name)
