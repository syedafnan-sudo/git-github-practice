"""In-memory request counters that feed the admin dashboard's activity graph.

Counts reset when the server restarts; nothing is written to disk.
"""

import threading
from collections import Counter
from datetime import datetime, timezone

from fastapi import FastAPI, Request

# (path prefix, interface name); the first match wins, anything else is "Public".
GROUPS = (
    ("/viewer", "Viewer"),
    ("/analyst", "Analyst"),
    ("/admin", "Admin"),
    ("/dashboard", "Dashboard"),
    ("/whoami", "Auth"),
    ("/docs", "Docs"),
    ("/redoc", "Docs"),
    ("/openapi.json", "Docs"),
)
# The graph's own data feed is not counted, so watching it does not inflate it.
IGNORED_PATHS = {"/admin/activity"}

_lock = threading.Lock()
_by_interface: Counter = Counter()
_by_status: Counter = Counter()
_started = datetime.now(timezone.utc)


def classify(path: str) -> str:
    for prefix, name in GROUPS:
        if path == prefix or path.startswith(prefix + "/"):
            return name
    return "Public"


def record(path: str, status: int) -> None:
    if path in IGNORED_PATHS:
        return
    with _lock:
        _by_interface[classify(path)] += 1
        _by_status[f"{status // 100}xx"] += 1
        if status in (401, 403):
            _by_status["denied"] += 1


def snapshot() -> dict:
    with _lock:
        return {
            "since": _started.isoformat(),
            "total": sum(_by_interface.values()),
            "denied": _by_status["denied"],
            "by_interface": dict(_by_interface),
            "by_status": {k: v for k, v in _by_status.items() if k != "denied"},
        }


def reset() -> None:
    global _started
    with _lock:
        _by_interface.clear()
        _by_status.clear()
        _started = datetime.now(timezone.utc)


def register(app: FastAPI) -> None:
    @app.middleware("http")
    async def track_requests(request: Request, call_next):
        response = await call_next(request)
        record(request.url.path, response.status_code)
        return response
