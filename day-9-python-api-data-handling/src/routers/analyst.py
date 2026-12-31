"""Analyst interface: full records, statistics and CSV / Excel downloads."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from ..models import CitySummary, User, UsersResponse
from ..security import require_role
from ..service import AUTH_ERRORS, UPSTREAM_ERROR, build_export, load_clean_users
from ..transform import filter_users, summarize_users

ANALYST_FORMATS = ("csv", "xlsx")

router = APIRouter(
    prefix="/analyst",
    tags=["Analyst"],
    dependencies=[Depends(require_role("analyst"))],
    responses={**AUTH_ERRORS, **UPSTREAM_ERROR},
)


@router.get("/users", response_model=UsersResponse,
            summary="Full user records with filters")
def analyst_users(
    city: Optional[str] = Query(None, description="Exact city name"),
    search: Optional[str] = Query(None, description="Name or username contains"),
    limit: Optional[int] = Query(None, ge=1, le=100),
):
    users = filter_users(load_clean_users(), city=city, search=search, limit=limit)
    return {"count": len(users), "users": users}


@router.get("/users/summary", response_model=CitySummary,
            summary="User counts per city")
def analyst_summary():
    return summarize_users(load_clean_users())


@router.get("/users/{user_id}", response_model=User, summary="Get one user",
            responses={404: {"description": "User not found"}})
def analyst_user(user_id: int):
    for user in load_clean_users():
        if user["id"] == user_id:
            return user
    raise HTTPException(status_code=404, detail=f"User {user_id} not found")


@router.get("/export/{fmt}", summary="Download as CSV or Excel",
            responses={400: {"description": "Unsupported format"}})
def analyst_export(
    fmt: str,
    city: Optional[str] = Query(None, description="Exact city name"),
):
    return build_export(fmt, ANALYST_FORMATS, city)
