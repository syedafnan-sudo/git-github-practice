"""Admin interface: everything analysts have, plus JSON export and cache control."""

from typing import Optional

from fastapi import APIRouter, Depends, Query

from .. import activity, client
from ..config import SUPPORTED_FORMATS, logger
from ..models import ActivitySnapshot, CacheRefresh, UsersResponse
from ..security import require_role
from ..service import AUTH_ERRORS, UPSTREAM_ERROR, build_export, load_clean_users
from ..transform import filter_users

router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
    dependencies=[Depends(require_role("admin"))],
    responses={**AUTH_ERRORS, **UPSTREAM_ERROR},
)


@router.get("/users", response_model=UsersResponse, summary="All user records")
def admin_users(
    city: Optional[str] = Query(None, description="Exact city name"),
    search: Optional[str] = Query(None, description="Name or username contains"),
):
    users = filter_users(load_clean_users(), city=city, search=search)
    return {"count": len(users), "users": users}


@router.get("/export/{fmt}", summary="Download as JSON, CSV or Excel",
            responses={400: {"description": "Unsupported format"}})
def admin_export(
    fmt: str,
    city: Optional[str] = Query(None, description="Exact city name"),
):
    return build_export(fmt, SUPPORTED_FORMATS, city)


@router.get("/activity", response_model=ActivitySnapshot,
            summary="API request counts since the server started")
def api_activity():
    return activity.snapshot()


@router.post("/cache/refresh", response_model=CacheRefresh,
             summary="Clear the cache and reload users from the upstream API")
def refresh_cache():
    client._cache.update(data=None, fetched_at=0.0)
    count = len(load_clean_users())
    logger.info("Cache refreshed by admin (%d users)", count)
    return {"refreshed": True, "users_loaded": count}
