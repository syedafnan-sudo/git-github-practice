"""Entry point.

    uvicorn src.main:app --reload     # start the API and dashboard
    python -m src.main --help         # command-line interface
"""

import sys

from fastapi import FastAPI

from . import activity, metadata
from .cli import main
from .routers import admin, analyst, auth, dashboard, public, viewer


def create_app() -> FastAPI:
    app = FastAPI(
        title=metadata.TITLE,
        description=metadata.DESCRIPTION,
        version=metadata.VERSION,
        openapi_tags=metadata.TAGS,
        swagger_ui_parameters=metadata.SWAGGER_UI_PARAMETERS,
    )
    for module in (public, dashboard, auth, viewer, analyst, admin):
        app.include_router(module.router)
    activity.register(app)
    return app


app = create_app()

if __name__ == "__main__":
    sys.exit(main())
