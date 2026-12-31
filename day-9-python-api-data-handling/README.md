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
  main.py          Entry point (uvicorn src.main:app, python -m src.main)
  config.py        Settings and constants
  models.py        Pydantic response models
  client.py        HTTP fetching with retries and cache
  transform.py     Transform, filter and summarize users
  storage.py       Save to JSON, CSV and Excel
  api.py           FastAPI app and endpoints
  cli.py           Command-line interface
tests/test_main.py Unit tests
output/            Generated users.json / users.csv / users.xlsx
requirements.txt   Direct dependencies
```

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

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Service banner |
| GET | `/health` | Health check |
| GET | `/users` | List users; query: `city`, `search`, `limit` |
| GET | `/users/summary` | Total users and count per city |
| GET | `/users/{user_id}` | One user (404 if missing) |
| GET | `/export/{fmt}` | Download `json`, `csv` or `xlsx`; optional `city` |

Errors: `400` unsupported format, `404` unknown user, `502` upstream API unavailable.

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
