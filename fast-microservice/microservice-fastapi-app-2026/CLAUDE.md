# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Three independent FastAPI services, each with its own Postgres database, wired together by `docker-compose.yml`:

| Service | Port | DB (host port) | Responsibility |
|---|---|---|---|
| `user_service` | 8001 | `user-db` (54321) | signup (always role `user`), login (issues JWT), `/me`, admin `/users` |
| `product_service` | 8002 | `product-db` (54322) | product CRUD; writes are admin-only |
| `order_service` | 8003 | `order-db` (54323) | place orders, list the caller's orders |

Each service is a flat set of modules with the same layout: `main.py` (app + routes), `auth.py` (auth dependencies), `database.py` (engine/session/`get_db`), `models.py` (SQLAlchemy models + `init_db`), `dtos.py` (Pydantic schemas). Modules import each other by bare name (`from database import ...`), so each service must be run from inside its own directory.

There are no tests, linters, migrations or shared library in this repo.

## Commands

```bash
# Run the whole stack
docker compose up --build

# Rebuild/restart a single service after code changes (code is baked into the image; no volume mount or --reload)
docker compose up --build -d product-service

# Run one service locally against its compose DB (from inside the service dir)
docker compose up -d product-db
cd product_service
pip install -r requirements.txt
DATABASE_URL=postgresql+psycopg2://postgres:postgres123@localhost:54322/productdb \
USER_SERVICE_URL=http://localhost:8001 \
uvicorn main:app --reload --port 8002
```

Interactive API docs are at `http://localhost:<port>/docs` for each service.

## Architecture

**Auth flow across services.** `user_service` signs a JWT (HS256, payload `id/username/name/role/exp`) using `JWT_SECRET_KEY` from its `.env`. `product_service` and `order_service` validate a token in two steps: they decode it locally with the same secret, then call `GET {USER_SERVICE_URL}/me` with the token to get the current user as a plain `dict` (not an ORM object). `get_admin_user` checks `role == "admin"`. Signup cannot create admins; promote a user directly in `userdb` (`UPDATE users SET role='admin' WHERE username=...`). As a result:
- `JWT_SECRET_KEY` and `JWT_ALGORITHM` must match in all three `.env` files.
- Clients send the raw token in the `Authorization` header, with no `Bearer ` prefix.
- Every authenticated request in product and order also makes a synchronous `requests` call to `user_service`.

**Order placement** (`order_service/main.py` `place_order`): it inserts the `Orders` row first, then fetches each product from `GET {PRODUCT_SERVICE_URL}/one/{id}` (unauthenticated) and checks stock. On failure it deletes the order row by hand; this is not a transaction. Product name is copied into `OrderItems`, and `OrderItems.price` stores the **line total** (unit price × quantity), not the unit price, so `Orders.total_price` is `sum(item.price)`; product stock is **not** decremented. Orders store `user_id` and `username` copied from the token's user, and there are no cross-database foreign keys.

**Configuration.** Each service calls `load_dotenv()` on its own `.env`, which the Dockerfile copies into the image. Compose sets only `DATABASE_URL`. Real environment variables take precedence over `.env`, so to run outside Docker you override `DATABASE_URL` and the `*_SERVICE_URL` values; the `.env` values use Docker service hostnames (`user-db`, `user-service`, ...).

**Schema management.** `init_db()` (`Base.metadata.create_all`) runs at import time in `main.py`. Model changes to existing tables need a manual `ALTER` or a dropped volume (`docker compose down -v`). Compose `depends_on` does not wait for Postgres readiness, so a service can crash on first boot; if it does, restart it.

## Known quirks (existing behavior; don't assume it's intended)

- `user_service` `/login` *returns* `HTTPException` instead of raising it, so bad credentials come back as a 201 with an error body.
- `product_service` `/update` applies only `title` and `price`; the other DTO fields are ignored. `Products.createdAt` uses `default=datetime.now()`, which is evaluated once at import.
- `product_service/main.py` reuses the function names `create_new_product` and `get_one_product` for different routes.
- `order_service` `/health` response says "From Product API".
- `.env` files with the JWT secret and DB passwords are committed. Don't log the secret or `Authorization` tokens.
