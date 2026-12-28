import json
from pathlib import Path
from pydantic import BaseModel, ValidationError


class AppConfig(BaseModel):
    app_name: str
    version: str
    environment: str
    debug: bool


def load_config(file_path="config.json"):
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {file_path}")

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return AppConfig(**data)


def get_app_name(config):
    return config.app_name


def is_debug_enabled(config):
    return config.debug


def get_environment(config):
    return config.environment


def get_version(config):
    return config.version

