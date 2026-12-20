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
| Auth | JWT access tokens (PyJWT), bcrypt password hashing |
| Database | SQLAlchemy 2 (ORM), Alembic (migrations), SQLite locally — PostgreSQL planned |
| Testing | pytest, FastAPI `TestClient`, separate SQLite test database |
| CI | GitHub Actions: tests run on every push to `main` and every pull request |
| Workflow | Git feature branches, GitHub Issues, Pull Requests |

## Progress

**Done**

- [x] Frontend copied from v1: 15 pages (shop, product page, cart, wishlist, checkout, blog …)
- [x] FastAPI app with a `/health` endpoint
- [x] Database connection and session dependency (`get_db`)
- [x] Alembic migrations for `categories`, `products` and `users`
- [x] Seed script: imports 112 products and 17 categories from the v1 JSON
- [x] Product CRUD API — `GET / POST / PATCH / DELETE /products` with validation ([#1](https://github.com/alinapshn/ecobazar/issues/1))
- [x] Category list API — `GET /categories`, sorted by name ([#2](https://github.com/alinapshn/ecobazar/issues/2))
- [x] Automated tests for the product API — 13 tests with pytest ([#3](https://github.com/alinapshn/ecobazar/issues/3))
- [x] CI: tests run automatically with GitHub Actions ([#9](https://github.com/alinapshn/ecobazar/issues/9))
- [x] User registration and login with JWT — `POST /auth/register`, `POST /auth/login`, `GET /auth/me` ([#11](https://github.com/alinapshn/ecobazar/issues/11))
- [x] Admin-only product management — creating, updating and deleting products requires the `admin` role ([#4](https://github.com/alinapshn/ecobazar/issues/4))
- [x] Command-line script to make a user an admin ([#14](https://github.com/alinapshn/ecobazar/issues/14))
- [x] Frontend loads products and categories from the API, with loading and error states ([#16](https://github.com/alinapshn/ecobazar/issues/16))

**Planned**

- [ ] User profile, cart and orders
- [ ] Docker and deployment

## Project Structure

```text
.
├── .github/workflows/      # GitHub Actions (tests.yml)
├── backend/
│   ├── app/
│   │   ├── main.py         # FastAPI app
│   │   ├── database.py     # engine, session, get_db
│   │   ├── models.py       # SQLAlchemy models (CategoryDB, ProductDB, UserDB)
│   │   ├── schemas.py      # Pydantic schemas (request / response)
│   │   ├── security.py     # password hashing, JWT, current user and admin dependencies
│   │   ├── create_admin.py # command-line script: make a user an admin
│   │   └── routers/        # API endpoints (products, categories, auth)
│   ├── alembic/            # database migrations
│   ├── scripts/seed.py     # fills the database with products from JSON
│   ├── tests/              # pytest tests and fixtures (conftest.py)
│   ├── .env.example        # environment variables template
│   ├── pytest.ini
│   └── requirements.txt
└── frontend/               # React app (from ecobazar-v1)
    ├── src/
    │   ├── api/            # requests to the backend API
    │   ├── components/     # shared components
    │   ├── context/        # shared state (products, cart, wishlist, modal)
    │   └── pages/
    └── .env.example        # environment variables template
```

## Database

Prices are stored in **cents** (integers) to avoid floating-point errors.

- **categories** — `id`, `name` (unique)
- **products** — `id`, `name` (unique), `description`, `image`, `category_id` → categories,
  `price_cents`, `discount_price_cents` (nullable), `stock`

- **users** — `id`, `email` (unique), `hashed_password`, `role` (`customer` by default / `admin`),
  `first_name`, `last_name`, `phone_number` (unique), `image` — profile fields are optional

A category cannot be deleted while it still has products (`ON DELETE RESTRICT`).
Passwords are never stored in plain text — only bcrypt hashes.

## Getting Started

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env               # then set your own SECRET_KEY (see below)
alembic upgrade head               # create the tables
python -m scripts.seed             # load products and categories
uvicorn app.main:app --reload
```

API docs (Swagger UI): http://127.0.0.1:8000/docs

Settings live in `backend/.env` (not committed to git):

| Variable | Purpose |
| :--- | :--- |
| `SECRET_KEY` | **Required.** Signs JWT tokens. Generate one with `python -c "import secrets; print(secrets.token_hex(32))"` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token lifetime, default `60` |
| `DATABASE_URL` | Database connection, default `sqlite:///./ecobazar.db` |

### Authentication

1. `POST /auth/register` with `email` and `password` (8+ characters)
2. `POST /auth/login` with the same data → returns `access_token`
3. Send it with protected requests: `Authorization: Bearer <access_token>`
   (in Swagger UI: the **Authorize** button)
4. `GET /auth/me` returns the current user

Viewing products is public. Creating, updating and deleting products
(`POST`, `PATCH`, `DELETE /products`) requires an **admin** token:
without a token the API returns `401`, with a customer's token — `403`.

### Admin access

Registration always creates a `customer`, so there is no way to become an admin through the API.
To make a registered user an admin, run from `backend/`:

```bash
python -m app.create_admin <email>
```

Then log in again with that user — the new token gives admin access.

### Frontend

```bash
cd frontend
npm install

cp .env.example .env               # API address
npm run dev
```

Open http://localhost:5173

The backend must be running too (in a second terminal), because products and categories
come from the API. Without it the shop shows an error message instead of products.

| Variable | Purpose |
| :--- | :--- |
| `VITE_API_URL` | Address of the backend API, `http://localhost:8000` for local development |

The API accepts browser requests only from `http://localhost:5173` (CORS, see `backend/app/main.py`).

## Running Tests

```bash
cd backend
pytest
```

Tests use a separate SQLite database (`test.db`), created empty before each test
and removed after it, so your development database is never changed.

Tests cover the product and auth APIs: registration, login,
expired and invalid tokens, and admin-only access to product changes (`401` / `403`).

The same tests run automatically on GitHub Actions for every push to `main`
and every pull request — see the badge at the top.
