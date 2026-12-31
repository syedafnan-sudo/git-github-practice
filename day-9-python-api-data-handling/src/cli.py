"""Command-line interface."""

import argparse
import logging
from pathlib import Path
from typing import Optional

import requests

from .client import fetch_users
from .config import OUTPUT_DIR, SUPPORTED_FORMATS, logger
from .storage import save_data
from .transform import filter_users, summarize_users, transform_users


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
