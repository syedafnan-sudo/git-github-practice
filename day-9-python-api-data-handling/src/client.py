"""HTTP client: fetches raw users with retries and a short-lived cache."""

import time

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
