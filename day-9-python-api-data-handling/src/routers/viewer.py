"""Viewer interface: compact JSON and a simple HTML page."""

from html import escape
from typing import Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import HTMLResponse

from ..models import ViewerUser
from ..security import require_role
from ..service import AUTH_ERRORS, UPSTREAM_ERROR, load_clean_users
from ..transform import filter_users

router = APIRouter(
    prefix="/viewer",
    tags=["Viewer"],
    dependencies=[Depends(require_role("viewer"))],
    responses={**AUTH_ERRORS, **UPSTREAM_ERROR},
)


def _viewer_rows(city: Optional[str], limit: Optional[int]) -> list[dict]:
    users = filter_users(load_clean_users(), city=city, limit=limit)
    return [{"id": u["id"], "name": u["name"], "city": u["city"]} for u in users]


@router.get("/users", response_model=list[ViewerUser],
            summary="Compact user list (JSON)")
def viewer_users(
    city: Optional[str] = Query(None, description="Exact city name"),
    limit: Optional[int] = Query(None, ge=1, le=100),
):
    return _viewer_rows(city, limit)


@router.get("/users/html", response_class=HTMLResponse,
            summary="User list as an HTML table")
def viewer_users_html(
    city: Optional[str] = Query(None, description="Exact city name"),
    limit: Optional[int] = Query(None, ge=1, le=100),
):
    rows = "".join(
        f"<tr><td>{u['id']}</td><td>{escape(u['name'])}</td>"
        f"<td>{escape(u['city'])}</td></tr>"
        for u in _viewer_rows(city, limit)
    )
    return (
        "<html><head><title>Users</title><style>"
        "body{font-family:sans-serif;margin:2rem}table{border-collapse:collapse}"
        "th,td{border:1px solid #ccc;padding:6px 12px;text-align:left}"
        "th{background:#f2f2f2}</style></head><body><h2>Users</h2>"
        f"<table><tr><th>ID</th><th>Name</th><th>City</th></tr>{rows}</table>"
        "</body></html>"
    )
