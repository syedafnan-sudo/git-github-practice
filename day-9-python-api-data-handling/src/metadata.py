"""OpenAPI metadata shown in the Swagger / ReDoc docs."""

TITLE = "Day 9 Users API"
VERSION = "4.1.0"

DESCRIPTION = """
Fetches users from a public API (JSONPlaceholder), transforms them, and serves
them through role-based endpoints.

**To try it:** click **Authorize** and enter an API key (demo keys below).

| Role | Key | Access |
|---|---|---|
| Viewer | `viewer-key` | Compact JSON and an HTML table |
| Analyst | `analyst-key` | Viewer access plus full records, statistics and CSV / Excel export |
| Admin | `admin-key` | Analyst access plus JSON export, API activity and cache refresh |

A web dashboard for each role is available at [/dashboard](/dashboard).
"""

TAGS = [
    {"name": "Public", "description": "No API key required."},
    {"name": "Auth", "description": "Check which role your key has."},
    {"name": "Viewer", "description": "Compact JSON and HTML output."},
    {"name": "Analyst", "description": "Full data, statistics and file downloads."},
    {"name": "Admin", "description": "Everything, plus API activity and cache refresh."},
]

# Swagger UI behaviour: collapsed sections, no "Schemas" list, key kept on reload.
SWAGGER_UI_PARAMETERS = {
    "docExpansion": "none",
    "defaultModelsExpandDepth": -1,
    "persistAuthorization": True,
    "displayRequestDuration": True,
    "tryItOutEnabled": True,
}
