"""Saving users to JSON, CSV and Excel files."""

import json
from pathlib import Path

import pandas as pd

from .config import OUTPUT_DIR, SUPPORTED_FORMATS, logger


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
