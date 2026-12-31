"""Pure data functions: transform, filter and summarize users."""

from typing import Optional

import pandas as pd

from .config import SAMPLE_USERS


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
