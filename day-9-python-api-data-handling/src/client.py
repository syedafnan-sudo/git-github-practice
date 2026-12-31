"""HTTP client: fetches raw users with retries and a short-lived cache."""

import threading
import time
from typing import Optional

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .config import API_URL, CACHE_TTL_SECONDS, REQUEST_TIMEOUT, logger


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
_fetch_lock = threading.Lock()


def _fresh_cached() -> Optional[list[dict]]:
    """Return cached users if they are younger than the TTL."""
    if _cache["data"] is not None:
        if time.monotonic() - _cache["fetched_at"] < CACHE_TTL_SECONDS:
            return _cache["data"]
    return None


def fetch_users(use_cache: bool = False) -> list[dict]:
    """Fetch raw users from the API.

    With ``use_cache`` a recent result is reused, concurrent callers share one
    upstream request, and slightly old data is served if the API is down.
    """
    if use_cache:
        cached = _fresh_cached()
        if cached is not None:
            logger.debug("Serving users from cache")
            return cached

    with _fetch_lock:
        if use_cache:
            cached = _fresh_cached()  # another caller may have just refreshed it
            if cached is not None:
                return cached
        try:
            logger.info("Fetching users from %s", API_URL)
            response = _session.get(API_URL, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            data = response.json()
        except requests.RequestException:
            if use_cache and _cache["data"] is not None:
                logger.warning("Upstream API failed; serving cached users")
                return _cache["data"]
            raise
        _cache.update(data=data, fetched_at=time.monotonic())
        return data
