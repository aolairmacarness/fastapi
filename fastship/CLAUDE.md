# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

FastShip is a delivery management system: sellers submit shipments, delivery partners are assigned automatically and update them, and customers get email/SMS notifications, a tracking page and a review form. `backend/` is async FastAPI with Postgres, Redis and Celery; `frontend/` is React 19 with React Router 7.

There are no tests and no linter in either half. The files in `backend/app/tests/` are empty and pytest is not in the requirements.

## Backend commands (from `backend/`)

```bash
pip install -r requirements.txt                    # Dockerfile uses Python 3.13; 3.12 also installs
alembic upgrade head                               # required: app startup does not create tables
fastapi dev app/main.py                            # API on :8000, Scalar docs at /docs
celery -A app.worker.tasks worker --loglevel=info  # sends all email and SMS
alembic revision --autogenerate -m "message"
```

- Needs Postgres and Redis. Every setting in `app/config.py` without a default must be set, including mail and Twilio, or importing the app fails. They are read from `backend/.env`, except `APP_DOMAIN` (used in emailed links), which comes only from the process environment because `AppSettings` has no `model_config`.
- `docker compose up` does not work as committed: `.dockerignore` excludes `.env` and `compose.yaml` does not pass the remaining required settings. The image also excludes migrations, so run Alembic from the host against the compose Postgres on port 5433. Compose Redis is not published to the host.
- `requirements.txt` is UTF-16. Plain `grep` misses matches; keep the encoding when editing.

## Frontend commands (from `frontend/`)

```bash
npm ci --legacy-peer-deps   # plain npm ci fails: react-qr-reader conflicts with React 19
npm run dev                 # :5173, the only origin the backend's CORS allows
npm run typecheck
npm run build
```

`build` and `typecheck` currently fail: `routes/dashboard.tsx` and `components/update-shipment-form.tsx` import `getShipmentsCountForStatus` and `getLatestStatus`, which `app/lib/utils.ts` does not export. Typecheck also reports a type-only import error in `components/ui/sonner.tsx`. The dev server still starts.

## Backend architecture

Routers (`app/api/routers/`) → `Annotated` dependencies (`app/api/dependencies.py`) → services (`app/services/`) → SQLModel tables (`app/database/models.py`). `dependencies.py` is where services get their session and each other. `BaseService._add` and `_update` commit immediately, so a multi-step operation is several transactions, not one.

- **Shipment status is not a column.** `Shipment.status` is the status of the last `ShipmentEvent` in its timeline. Change it through `ShipmentEventService.add`, which also queues the customer notification (except for `in_transit`).
- **Shipment lifecycle:** creating one assigns the first delivery partner that serves the destination zip code and has spare capacity, or returns 406. Moving to `out_for_delivery` stores a code in Redis and sends it to the customer; moving to `delivered` requires that code. Only the assigned partner can update a shipment, and only the seller who created it can cancel it.
- **Sellers and delivery partners** are separate tables with separate OAuth2 schemes. They share `UserService` for signup, email verification, login and password reset. Login is refused until the email is verified, so local signup needs working mail or a manual DB update.
- **Two kinds of token** (`app/utils.py`): JWTs for API access, revoked on logout by blacklisting their `jti`; and signed URL-safe tokens for the links in emails.
- **Redis databases:** 0 is the token blacklist, 1 is delivery codes, 9 is the Celery broker and result backend.
- **Errors:** raise a `FastShipError` subclass from `app/core/exceptions.py`. Handlers are registered from `__subclasses__()`, so subclass it directly. The class docstring becomes the API's `detail` message.
- **Notifications** go through the Celery tasks in `app/worker/tasks.py`, rendering `app/templates/mail_*.html`. `services/notification.py` is an unused `BackgroundTasks` version.
- **Relationships** set an eager `lazy` strategy (`selectin` or `immediate`) because async sessions cannot lazy-load on attribute access. Do the same for new ones.
- **Tags:** the tag endpoints look up existing `tag` rows, and no migration seeds them.
- **Spelling differs:** the model relationship is `servicable_locations`; the request field is `serviceable_zip_codes`. They are mapped by hand on signup only, so the partner update endpoint ignores zip code changes.

## Frontend architecture

- `app/lib/client.ts` is generated from the backend's OpenAPI schema by swagger-typescript-api; do not edit it by hand. Its method names (`api.seller.loginSeller`) come from route function names, which needs `generate_unique_id_function` enabled in the backend's `app/main.py`. That line is commented out, so enable it before regenerating or the methods will be renamed.
- `app/lib/api.ts` wraps that client in a single instance with a hardcoded backend URL. Components call it through TanStack Query; shipment lists use the `["shipments"]` key and single shipments use `[id]`.
- `AuthContext` keeps the token and the user type (`seller` or `partner`) in `localStorage` and passes the token to the API client. Pages do their own access checks by redirecting on `token` and `user`; there is no route-level guard.
- Routes are declared in `app/routes.ts`, not discovered from the file system.
