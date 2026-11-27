# Corvette Archive: a full-stack CRRUD app

A FastAPI + SQLite backend and a Flask frontend for browsing and managing Corvettes
by generation (C1-C8) and by trim/edition (Base, Z06, ZR1, and so on) with their stats.

```
corvette-crrud/
├── backend/                 FastAPI + SQLModel + SQLite
│   ├── app/
│   │   ├── main.py          app, lifespan (create tables + seed)
│   │   ├── database.py      engine + session dependency
│   │   ├── models.py        tables AND Pydantic schemas
│   │   ├── seed.py          C1-C8 and 28 starter trims
│   │   └── routers/         generations.py, trims.py
│   └── tests/test_api.py    22 pytest tests
└── frontend/                Flask + Jinja (talks to the API over HTTP only)
    ├── app.py
    ├── templates/
    └── static/style.css
```

## Run it

Two terminals, from the repo root.

```bash
# Terminal 1: API on http://127.0.0.1:8000  (interactive docs at /docs)
cd backend
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload

# Terminal 2: website on http://127.0.0.1:5000
cd frontend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

The first API start creates `backend/corvette.db` and seeds it. Delete that file to reset.
If the API runs somewhere else, set `API_URL` before starting Flask.

## Tests and lint

```bash
cd backend
pytest -v
ruff check . && ruff format --check .
```

Tests use a fresh in-memory SQLite database per test, so they never touch `corvette.db`.

## Data model

**Generation**: `id, code (unique), nickname, year_start, year_end (null = still in production), description`
**Trim**: `id, generation_id (FK), name, model_year, engine, horsepower, torque_lb_ft, zero_to_sixty (optional), notes`

Deleting a generation deletes its trims (cascade).

## Endpoints

| Operation | Generations | Trims |
|---|---|---|
| Create (POST) | `POST /generations` | `POST /trims` |
| Read all (GET) | `GET /generations` | `GET /trims?generation_id=` |
| Read one (GET) | `GET /generations/{id}` (includes its trims) | `GET /trims/{id}` |
| Update (PUT) | `PUT /generations/{id}` | `PUT /trims/{id}` |
| Delete (DELETE) | `DELETE /generations/{id}` | `DELETE /trims/{id}` |

`PUT` accepts partial bodies: any field you omit is left unchanged.

Status codes: `201` created, `204` deleted, `404` not found, `409` duplicate generation code,
`422` validation failure (bad types, out-of-range numbers, `year_end` before `year_start`).

## Frontend pages

| Page | URL |
|---|---|
| All generations | `/` |
| Generation page with trims table | `/generations/<id>` |
| All trims (filterable) | `/trims` |
| Trim details | `/trims/<id>` |
| Add / edit generation | `/generations/new`, `/generations/<id>/edit` |
| Add / edit trim | `/trims/new`, `/trims/<id>/edit` |
| Delete | buttons on the detail pages (POST + confirm dialog) |

## Presentation checklist

1. **Code structure**: walk the tree above, run `ruff check .`.
2. **API demo**: open `/docs` and run Create, Read All, Read One, Update, Delete on a trim.
3. **Frontend demo**: do the same five operations through the website.
4. **Interaction proof**: edit something in the site, refresh `/docs` Read One to show the change;
   then change something in `/docs` and refresh the site.
5. **Tests**: run `pytest -v` and point out the five CRRUD tests per model.

## A note on the seed data

Horsepower, torque and 0-60 figures are rounded factory or period-published numbers
and are only starter data. Check anything you plan to present as fact.
