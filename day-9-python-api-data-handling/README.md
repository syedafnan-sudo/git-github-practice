# Day 9 - Python API and Data Handling

Fetches users from a public REST API ([JSONPlaceholder](https://jsonplaceholder.typicode.com/users)),
transforms them, saves them as **JSON / CSV / Excel**, and serves them through a **FastAPI** service
with interactive documentation.

## Features
- Resilient HTTP client (timeouts, retries with backoff, short-lived cache)
- Data transformation and filtering (city, name search, limit)
- File export to JSON, CSV and Excel (CLI and API download)
- FastAPI with typed Pydantic models, tagged endpoints, examples and error responses
- Command-line interface and structured logging
- Unit tests with mocked network calls

## Project structure
```
src/
  main.py          App setup and entry point only (uvicorn src.main:app)
  metadata.py      Swagger / ReDoc title, description and tags
  activity.py      In-memory request counters for the admin activity graph
  routers/
    public.py      No key: banner, health
    dashboard.py   Serves the sign-in page and the three dashboards
    auth.py        /whoami
    viewer.py      Compact JSON and HTML table
    analyst.py     Full JSON, statistics, CSV / Excel downloads
    admin.py       Everything, JSON export, cache refresh
  dashboard/
    index.html     Sign-in page (/dashboard)
    viewer.html    Viewer dashboard
    analyst.html   Analyst dashboard
    admin.html     Admin dashboard
    common.css     Shared styles (inlined into each page)
    common.js      Shared helpers (inlined into each page)
  security.py      API-key authentication and role checks
  service.py       Shared helpers (load users, build downloads)
  config.py        Settings, API keys and constants
  models.py        Pydantic response models
  client.py        HTTP fetching with retries and cache
  transform.py     Transform, filter and summarize users
  storage.py       Save to JSON, CSV and Excel
  cli.py           Command-line interface
tests/test_main.py Unit and API tests
output/            Generated users.json / users.csv / users.xlsx
requirements.txt   Dependencies
```

## Dashboards
Open http://127.0.0.1:8000/dashboard, enter an API key and click **Connect**.
Each key opens its **own dashboard** (a separate page and URL):

| Key | Dashboard | Shows |
|---|---|---|
| `viewer-key` | `/dashboard/viewer` | Summary tiles, users-by-city chart, ID / name / city table |
| `analyst-key` | `/dashboard/analyst` | Adds city and name filters, username and email columns, CSV / Excel export |
| `admin-key` | `/dashboard/admin` | Adds API request counts (total, denied, by interface), JSON export and Refresh data |

The pages hold no data; they call the role APIs with your key (kept in the browser
session), so each role sees only what it is allowed to. A key opened on the wrong
dashboard is sent to its own, and **Sign out** clears the key.
Hover (or tab to) a bar for its count and share. Use **Theme** to switch light / dark.

## Setup
```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

## Run the API
```bash
uvicorn src.main:app --reload
```
Open http://127.0.0.1:8000/docs (Swagger UI) or http://127.0.0.1:8000/redoc.

## Roles and endpoints
Send your key in the `X-API-Key` header. In Swagger UI click **Authorize** and paste it.
Higher roles can use everything a lower role can.

| Role | Demo key | Interface |
|---|---|---|
| Public | none | `GET /`, `GET /health`, `GET /dashboard` and `/dashboard/{viewer,analyst,admin}` (pages only, no data) |
| Any key | any | `GET /whoami` shows your role |
| Viewer | `viewer-key` | `GET /viewer/users` (id, name, city as JSON), `GET /viewer/users/html` (HTML table) |
| Analyst | `analyst-key` | `GET /analyst/users` (full records; `city`, `search`, `limit`), `GET /analyst/users/summary`, `GET /analyst/users/{id}`, `GET /analyst/export/{csv\|xlsx}` |
| Admin | `admin-key` | `GET /admin/users`, `GET /admin/export/{json\|csv\|xlsx}`, `GET /admin/activity` (request counts since server start), `POST /admin/cache/refresh` |

Errors: `400` unsupported format, `401` missing/invalid key, `403` role not allowed,
`404` unknown user, `502` upstream API unavailable.

The demo keys are for local learning only. To set your own, define
`DAY9_API_KEYS="mykey1:viewer,mykey2:analyst,mykey3:admin"` before starting the server.

Example:
```bash
curl -H "X-API-Key: analyst-key" "http://127.0.0.1:8000/analyst/users?city=Pune"
```

## Run the CLI
```bash
python -m src.main                          # save all formats to output/
python -m src.main --city Pune              # filter before saving
python -m src.main --formats json csv -v    # selected formats, verbose logs
```

## Run the tests
```bash
python -m unittest tests.test_main
```
