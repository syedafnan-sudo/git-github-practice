"""FastAPI application and endpoints."""

import tempfile
from pathlib import Path
from typing import Optional

import requests
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse

from .client import fetch_users
from .config import SUPPORTED_FORMATS, logger
from .models import CitySummary, Health, Message, User, UsersResponse
from .storage import save_data
from .transform import filter_users, summarize_users, transform_users

DESCRIPTION = """
Day 9 - Python API and Data Handling.

Fetches users from a public REST API (JSONPlaceholder), cleans and transforms
them, and serves them with filtering, search, summary statistics and file
export (JSON, CSV, Excel).
"""

TAGS_METADATA = [
    {"name": "System", "description": "Service status and health checks."},
    {"name": "Users", "description": "Query the transformed user data."},
    {"name": "Export", "description": "Download the data as JSON, CSV or Excel."},
]

app = FastAPI(
    title="Day 9 Users API",
    description=DESCRIPTION,
    version="2.1.0",
    openapi_tags=TAGS_METADATA,
)

UPSTREAM_ERROR = {502: {"description": "Upstream users API unavailable"}}


def _load_clean_users() -> list[dict]:
    try:
        return transform_users(fetch_users(use_cache=True))
    except requests.RequestException as exc:
        logger.error("Upstream API failure: %s", exc)
        raise HTTPException(status_code=502, detail="Upstream users API unavailable")


@app.get("/", response_model=Message, tags=["System"], summary="Service banner")
def home():
    return {"message": "Day 9 API is running successfully!"}


@app.get("/health", response_model=Health, tags=["System"], summary="Health check")
def health():
    return {"status": "ok"}


@app.get("/users", response_model=UsersResponse, tags=["Users"],
         summary="List users", responses=UPSTREAM_ERROR)
def get_users(
    city: Optional[str] = Query(None, description="Exact city name"),
    search: Optional[str] = Query(None, description="Name or username contains"),
    limit: Optional[int] = Query(None, ge=1, le=100),
):
    users = filter_users(_load_clean_users(), city=city, search=search, limit=limit)
    return {"count": len(users), "users": users}


@app.get("/users/summary", response_model=CitySummary, tags=["Users"],
         summary="User counts per city", responses=UPSTREAM_ERROR)
def users_summary():
    return summarize_users(_load_clean_users())


@app.get("/users/{user_id}", response_model=User, tags=["Users"],
         summary="Get one user",
         responses={404: {"description": "User not found"}, **UPSTREAM_ERROR})
def get_user(user_id: int):
    for user in _load_clean_users():
        if user["id"] == user_id:
            return user
    raise HTTPException(status_code=404, detail=f"User {user_id} not found")


@app.get("/export/{fmt}", tags=["Export"], summary="Download users as a file",
         response_class=FileResponse,
         responses={400: {"description": "Unsupported format"}, **UPSTREAM_ERROR})
def export_users(fmt: str, city: Optional[str] = Query(None, description="Exact city name")):
    """Generate and download `users.json`, `users.csv` or `users.xlsx`."""
    if fmt not in SUPPORTED_FORMATS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported format '{fmt}'. Use one of {list(SUPPORTED_FORMATS)}",
        )
    users = filter_users(_load_clean_users(), city=city)
    export_dir = Path(tempfile.mkdtemp(prefix="day9_export_"))
    (path,) = save_data(users, output_dir=export_dir, formats=(fmt,))
    return FileResponse(path, filename=path.name)
