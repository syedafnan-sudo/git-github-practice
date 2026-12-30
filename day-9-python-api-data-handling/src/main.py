"""Day 9: Python API and data handling.

Fetches users from a public API, transforms them, saves them as JSON / CSV /
Excel, and exposes them through a small FastAPI service.

Usage:
    python -m src.main                      # fetch, transform and save all formats
    python -m src.main --formats json csv   # save only selected formats
    python -m src.main --city Pune          # filter by city before saving
    uvicorn src.main:app --reload           # start the API
"""

import argparse
import json
import logging
import sys
import tempfile
import time
from pathlib import Path
from typing import Optional

import pandas as pd
import requests
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

API_URL = "https://jsonplaceholder.typicode.com/users"
REQUEST_TIMEOUT = 10
CACHE_TTL_SECONDS = 60
OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"
SUPPORTED_FORMATS = ("json", "csv", "xlsx")

# Replacement profile data applied on top of the API's user ids.
SAMPLE_USERS = [
    ("Afnan", "afnan", "afnan@example.com", "Bengaluru"),
    ("Vijay", "vijay", "vijay@example.com", "Mysuru"),
    ("Kiran", "kiran", "kiran@example.com", "Mangaluru"),
    ("Rohit", "rohit", "rohit@example.com", "Mumbai"),
    ("Punith", "punith", "punith@example.com", "Pune"),
    ("Rahul", "rahul", "rahul@example.com", "Chennai"),
    ("Navadeep", "navadeep", "navadeep@example.com", "Hyderabad"),
    ("Shreya", "shreya", "shreya@example.com", "Delhi"),
    ("Kumar", "kumar", "kumar@example.com", "Bengaluru"),
    ("Arun", "arun", "arun@example.com", "Kochi"),
]

logger = logging.getLogger("day9")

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


class User(BaseModel):
    model_config = ConfigDict(json_schema_extra={"example": {
        "id": 1, "name": "Afnan", "username": "afnan",
        "email": "afnan@example.com", "city": "Bengaluru",
    }})

    id: int = Field(description="Unique user id")
    name: str
    username: str
    email: str
    city: str


class UsersResponse(BaseModel):
    count: int = Field(description="Number of users returned")
    users: list[User]


class CitySummary(BaseModel):
    total: int
    by_city: dict[str, int]


class Message(BaseModel):
    message: str


class Health(BaseModel):
    status: str


# --------------------------------------------------------------------------
# Fetching
# --------------------------------------------------------------------------
def _build_session() -> requests.Session:
    """Session that retries transient failures with exponential backoff."""
    retry = Retry(
        total=3,
        backoff_factor=0.5,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET",),
    )
    session = requests.Session()
    session.mount("https://", HTTPAdapter(max_retries=retry))
    session.mount("http://", HTTPAdapter(max_retries=retry))
    return session


_session = _build_session()
_cache: dict = {"data": None, "fetched_at": 0.0}


def fetch_users(use_cache: bool = False) -> list[dict]:
    """Fetch raw users from the API, optionally reusing a short-lived cache."""
    now = time.monotonic()
    if use_cache and _cache["data"] is not None:
        if now - _cache["fetched_at"] < CACHE_TTL_SECONDS:
            logger.debug("Serving users from cache")
            return _cache["data"]

    logger.info("Fetching users from %s", API_URL)
    response = _session.get(API_URL, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    data = response.json()

    _cache.update(data=data, fetched_at=now)
    return data


# --------------------------------------------------------------------------
# Transformation
# --------------------------------------------------------------------------
def transform_users(users: list[dict]) -> list[dict]:
    """Pair each API user id with a sample profile and return clean records."""
    return [
        {
            "id": user["id"],
            "name": name,
            "username": username,
            "email": email,
            "city": city,
        }
        for user, (name, username, email, city) in zip(users, SAMPLE_USERS)
    ]


def filter_users(
    users: list[dict],
    city: Optional[str] = None,
    search: Optional[str] = None,
    limit: Optional[int] = None,
) -> list[dict]:
    """Filter by city (exact, case-insensitive) and name/username substring."""
    result = users
    if city:
        result = [u for u in result if u["city"].lower() == city.lower()]
    if search:
        needle = search.lower()
        result = [
            u for u in result
            if needle in u["name"].lower() or needle in u["username"].lower()
        ]
    if limit is not None:
        result = result[:limit]
    return result


def summarize_users(users: list[dict]) -> dict:
    """Return the total count and number of users per city."""
    by_city = pd.Series([u["city"] for u in users], dtype="object").value_counts()
    return {"total": len(users), "by_city": by_city.to_dict()}


# --------------------------------------------------------------------------
# Saving
# --------------------------------------------------------------------------
def save_data(
    users: list[dict],
    output_dir: Path = OUTPUT_DIR,
    formats: tuple = SUPPORTED_FORMATS,
) -> list[Path]:
    """Save users in the requested formats and return the created file paths."""
    unknown = set(formats) - set(SUPPORTED_FORMATS)
    if unknown:
        raise ValueError(f"Unsupported formats: {sorted(unknown)}")

    output_dir.mkdir(parents=True, exist_ok=True)
    dataframe = pd.DataFrame(users)
    created = []

    if "json" in formats:
        path = output_dir / "users.json"
        path.write_text(json.dumps(users, indent=4), encoding="utf-8")
        created.append(path)
    if "csv" in formats:
        path = output_dir / "users.csv"
        dataframe.to_csv(path, index=False)
        created.append(path)
    if "xlsx" in formats:
        path = output_dir / "users.xlsx"
        dataframe.to_excel(path, index=False)
        created.append(path)

    for path in created:
        logger.info("Saved %s", path)
    return created


# --------------------------------------------------------------------------
# API endpoints
# --------------------------------------------------------------------------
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


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------
def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Fetch, transform and save users.")
    parser.add_argument("--formats", nargs="+", choices=SUPPORTED_FORMATS,
                        default=list(SUPPORTED_FORMATS), help="Output formats")
    parser.add_argument("--city", help="Only keep users from this city")
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    parser.add_argument("-v", "--verbose", action="store_true")
    return parser.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    args = parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )

    try:
        users = transform_users(fetch_users())
    except requests.RequestException as exc:
        logger.error("Could not fetch users: %s", exc)
        return 1

    users = filter_users(users, city=args.city)
    if not users:
        logger.warning("No users matched the given filters; nothing saved.")
        return 0

    save_data(users, output_dir=args.output_dir, formats=tuple(args.formats))

    summary = summarize_users(users)
    logger.info("Total users processed: %d", summary["total"])
    logger.info("Users by city: %s", summary["by_city"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
