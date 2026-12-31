"""Dashboard pages: a sign-in page plus one separate dashboard per role.

The pages hold no data. They call the role APIs with the key entered on the
sign-in page, and each page sends a key of the wrong role to its own dashboard.
"""

from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

# The pages are web UI, not API endpoints, so they are hidden from the API docs.
router = APIRouter(include_in_schema=False)

DASHBOARD_DIR = Path(__file__).resolve().parent.parent / "dashboard"


def render_page(name: str) -> str:
    """Return a page with the shared CSS and JS inlined."""
    read = lambda filename: (DASHBOARD_DIR / filename).read_text(encoding="utf-8")
    page = read(f"{name}.html")
    return (page.replace("/*COMMON_CSS*/", read("common.css"))
                .replace("/*COMMON_JS*/", read("common.js")))


@router.get("/dashboard", response_class=HTMLResponse,
            summary="Sign in; your key opens your role's dashboard")
def dashboard_login():
    return render_page("index")


@router.get("/dashboard/viewer", response_class=HTMLResponse,
            summary="Viewer dashboard")
def dashboard_viewer():
    return render_page("viewer")


@router.get("/dashboard/analyst", response_class=HTMLResponse,
            summary="Analyst dashboard")
def dashboard_analyst():
    return render_page("analyst")


@router.get("/dashboard/admin", response_class=HTMLResponse,
            summary="Admin dashboard")
def dashboard_admin():
    return render_page("admin")
