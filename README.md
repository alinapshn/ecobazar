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
- [x] Shopping cart API — each user has their own cart in the database ([#18](https://github.com/alinapshn/ecobazar/issues/18))
- [x] Orders API — place an order from the cart and view order history ([#20](https://github.com/alinapshn/ecobazar/issues/20))
- [x] Mock payment — an order's status changes from `new` to `paid`, no real money or card data ([#22](https://github.com/alinapshn/ecobazar/issues/22))
- [x] User profile — users can edit their own name, phone number and image, `PATCH /auth/me` ([#24](https://github.com/alinapshn/ecobazar/issues/24))
- [x] Sign up, sign in and log out on the website, with an avatar menu in the header ([#26](https://github.com/alinapshn/ecobazar/issues/26))
- [x] Simpler header that stays visible while scrolling, and a "Back to top" button ([#28](https://github.com/alinapshn/ecobazar/issues/28))
- [x] The website cart uses the API: the same cart on every device, and a guest cart that moves to the account after sign in ([#31](https://github.com/alinapshn/ecobazar/issues/31))
- [x] Addresses API — users can save several delivery addresses ([#35](https://github.com/alinapshn/ecobazar/issues/35))
- [x] Delivery address in orders — the address is copied into the order, so it never changes later ([#36](https://github.com/alinapshn/ecobazar/issues/36))

**Planned**

- [ ] Checkout and order history on the website
- [ ] Profile page on the website
- [ ] Docker and deployment

## Project Structure

```text
.
├── .github/workflows/      # GitHub Actions (tests.yml)
├── backend/
│   ├── app/
│   │   ├── main.py         # FastAPI app
│   │   ├── database.py     # engine, session, get_db
│   │   ├── models.py       # SQLAlchemy models (CategoryDB, ProductDB, UserDB, CartItemDB, OrderDB, OrderItemDB, AddressDB)
│   │   ├── schemas.py      # Pydantic schemas (request / response)
│   │   ├── security.py     # password hashing, JWT, current user and admin dependencies
│   │   ├── create_admin.py # command-line script: make a user an admin
│   │   └── routers/        # API endpoints (products, categories, auth, cart, orders, addresses)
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
    │   ├── context/        # shared state (auth, products, cart, wishlist, modal)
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
- **cart_items** — `id`, `user_id` → users, `product_id` → products, `quantity`;
  one row per user and product (`UNIQUE (user_id, product_id)`)
- **orders** — `id`, `user_id` → users, `status` (`new` by default / `paid`), `total_cents`, `created_at`,
  `first_name`, `last_name`, `street`, `zip_code`, `city`, `phone_number` — the delivery address, copied when the order is placed
- **order_items** — `id`, `order_id` → orders, `product_id` → products (nullable),
  `product_name`, `price_cents`, `quantity` — name and price are copied when the order is placed,
  so the order history does not change when a product is edited or deleted
- **addresses** — `id`, `user_id` → users, `first_name`, `last_name`, `street`, `zip_code`, `city`, `phone_number`;
  a user can have several addresses

A category cannot be deleted while it still has products (`ON DELETE RESTRICT`).
Cart items are deleted together with their user or product (`ON DELETE CASCADE`).
Addresses are deleted together with their user (`CASCADE`).
A user with orders cannot be deleted (`ON DELETE RESTRICT`); order items are deleted with their order (`CASCADE`);
if a product is deleted, its order items stay and only `product_id` becomes empty (`ON DELETE SET NULL`).
SQLite does not check foreign keys by default, so `database.py` turns this on for every connection.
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

### User profile

`PATCH /auth/me` updates the current user's profile: `first_name`, `last_name`, `phone_number`, `image`.

- Only the fields that were sent are changed; `null` clears a field
- The phone number must be in the international format, for example `+41791234567` (otherwise `422`)
- A phone number that belongs to another user returns `409`
- `email`, `password` and `role` cannot be changed here: these fields are ignored

### Shopping cart

All cart endpoints require a token. The user is always taken from the token,
so everyone sees and changes only their own cart.

| Method | Path | Action |
| :--- | :--- | :--- |
| `GET` | `/cart` | items and the total price (discount prices included) |
| `POST` | `/cart/items` | add a product; if it is already in the cart, the quantity is increased |
| `PATCH` | `/cart/items/{product_id}` | set a new quantity |
| `DELETE` | `/cart/items/{product_id}` | remove a product |

The quantity cannot be higher than the stock (`409`). Adding to the cart does not reduce the stock.

### Orders

All order endpoints require a token. Users see only their own orders:
another user's order returns `404`.

| Method | Path | Action |
| :--- | :--- | :--- |
| `POST` | `/orders` | place an order from everything in the cart, body: `{"address_id": 1}` |
| `GET` | `/orders` | order history, newest first |
| `GET` | `/orders/{order_id}` | one order with its items |
| `POST` | `/orders/{order_id}/pay` | mark an order as paid (mock payment) |

Placing an order checks the stock of every item first. If something is missing, the API
returns `409` and nothing changes. Otherwise, in one transaction, the server calculates the total
(discount prices included), reduces the stock and empties the cart. An empty cart returns `400`.

The delivery address is one of the user's saved addresses. It is copied into the order, so changing
or deleting the address later does not change old orders. An address that does not exist or belongs
to another user returns `404`, and nothing changes.

The payment is a mock: the request has no body, and the API never receives card data.
It only changes the order status from `new` to `paid`. Paying for the same order twice returns `409`.

### Addresses

All address endpoints require a token. Users see and change only their own addresses:
another user's address returns `404`.

| Method | Path | Action |
| :--- | :--- | :--- |
| `GET` | `/addresses` | all saved addresses of the current user |
| `POST` | `/addresses` | add an address |
| `PATCH` | `/addresses/{address_id}` | change only the fields that were sent |
| `DELETE` | `/addresses/{address_id}` | delete an address |

The shop delivers only within Switzerland, so `zip_code` has four digits and does not start with `0`.
The phone number must be in the international format, for example `+41791234567`.
All fields are required: empty values, spaces only and `null` return `422`.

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

**Signing in.** `AuthProvider` keeps the access token and the current user. The token is saved in
`localStorage`, so the user stays signed in after a page reload. When the token expires,
the user is signed out and has to sign in again. New users are signed in right after sign up.

**Cart.** A guest cart is saved in `localStorage`. A signed-in user's cart is on the server.
After sign in the guest products are added to the cart in the account (quantities are summed),
and the guest cart is cleared. If there is not enough stock, a message is shown under the header.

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

Tests cover the product, auth, cart, order and address APIs: registration, login,
profile editing, expired and invalid tokens, admin-only access to product changes (`401` / `403`),
stock limits, cart totals, order placement (stock, discounts, "all or nothing"),
saved order prices and delivery addresses, mock payment and access to another user's cart, orders or addresses.

The same tests run automatically on GitHub Actions for every push to `main`
and every pull request — see the badge at the top.
