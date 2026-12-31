"""Settings and constants shared across the project."""

import logging
from pathlib import Path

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
