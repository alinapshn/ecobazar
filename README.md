# Ecobazar — Organic Grocery Store (Full-Stack)

[![Tests](https://github.com/alinapshn/ecobazar/actions/workflows/tests.yml/badge.svg)](https://github.com/alinapshn/ecobazar/actions/workflows/tests.yml)

> 🚧 **Status: in active development.** This is my diploma project.
> The frontend comes from the first, frontend-only prototype:
> **[alinapshn/ecobazar-v1](https://github.com/alinapshn/ecobazar-v1)** (archived).
> Now I am building a real backend for it with FastAPI, step by step.

An online store for organic food: a **React** frontend and a **FastAPI** REST API
with a real database, so products, cart and orders no longer live in static JSON files.

## Tech Stack

| Area | Tools |
| :--- | :--- |
| Frontend | React 19, React Router 7, Vite 7, SCSS |
| Backend | Python, FastAPI, Pydantic v2 |
| Database | SQLAlchemy 2 (ORM), Alembic (migrations), SQLite locally — PostgreSQL planned |
| Testing | pytest, FastAPI `TestClient`, separate SQLite test database |
| CI | GitHub Actions: tests run on every push to `main` and every pull request |
| Workflow | Git feature branches, GitHub Issues, Pull Requests |

## Progress

**Done**

- [x] Frontend copied from v1: 15 pages (shop, product page, cart, wishlist, checkout, blog …)
- [x] FastAPI app with a `/health` endpoint
- [x] Database connection and session dependency (`get_db`)
- [x] Alembic migrations for `categories` and `products`
- [x] Seed script: imports 112 products and 17 categories from the v1 JSON
- [x] Product CRUD API — `GET / POST / PATCH / DELETE /products` with validation ([#1](https://github.com/alinapshn/ecobazar/issues/1))
- [x] Category list API — `GET /categories`, sorted by name ([#2](https://github.com/alinapshn/ecobazar/issues/2))
- [x] Automated tests for the product API — 13 tests with pytest ([#3](https://github.com/alinapshn/ecobazar/issues/3))
- [x] CI: tests run automatically with GitHub Actions ([#9](https://github.com/alinapshn/ecobazar/issues/9))

**Planned**

- [ ] Admin-only product management ([#4](https://github.com/alinapshn/ecobazar/issues/4))
- [ ] Connect the frontend to the API instead of static JSON
- [ ] Users, authentication, cart and orders
- [ ] Docker and deployment

## Project Structure

```text
.
├── .github/workflows/      # GitHub Actions (tests.yml)
├── backend/
│   ├── app/
│   │   ├── main.py         # FastAPI app
│   │   ├── database.py     # engine, session, get_db
│   │   ├── models.py       # SQLAlchemy models (CategoryDB, ProductDB)
│   │   ├── schemas.py      # Pydantic schemas (request / response)
│   │   └── routers/        # API endpoints (products, categories)
│   ├── alembic/            # database migrations
│   ├── scripts/seed.py     # fills the database with products from JSON
│   ├── tests/              # pytest tests and fixtures (conftest.py)
│   ├── pytest.ini
│   └── requirements.txt
└── frontend/               # React app (from ecobazar-v1)
```

## Database

Prices are stored in **cents** (integers) to avoid floating-point errors.

- **categories** — `id`, `name` (unique)
- **products** — `id`, `name` (unique), `description`, `image`, `category_id` → categories,
  `price_cents`, `discount_price_cents` (nullable), `stock`

A category cannot be deleted while it still has products (`ON DELETE RESTRICT`).

## Getting Started

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

alembic upgrade head               # create the tables
python -m scripts.seed             # load products and categories
uvicorn app.main:app --reload
```

API docs (Swagger UI): http://127.0.0.1:8000/docs

By default the app uses a local SQLite file `ecobazar.db`.
To use another database, set `DATABASE_URL` in `backend/.env`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## Running Tests

```bash
cd backend
pytest
```

Tests use a separate SQLite database (`test.db`), created empty before each test
and removed after it, so your development database is never changed.

The same tests run automatically on GitHub Actions for every push to `main`
and every pull request — see the badge at the top.
