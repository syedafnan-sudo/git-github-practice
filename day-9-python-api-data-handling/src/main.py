"""Day 9 entry point.

Project layout:
    config.py     settings and constants
    models.py     Pydantic response models
    client.py     HTTP fetching with retries and cache
    transform.py  transform / filter / summarize users
    storage.py    save to JSON, CSV and Excel
    api.py        FastAPI app and endpoints
    cli.py        command-line interface

Usage:
    python -m src.main                      # fetch, transform and save all formats
    python -m src.main --formats json csv   # save only selected formats
    python -m src.main --city Pune          # filter by city before saving
    uvicorn src.main:app --reload           # start the API
"""

import sys

from .api import app  # noqa: F401  (exposed for `uvicorn src.main:app`)
from .cli import main

if __name__ == "__main__":
    sys.exit(main())
