# Wiremit Transfers Service (v1)

A containerized Django and PostgreSQL REST API for creating, inspecting, and cancelling USD transfers with exact `Decimal` fee calculation and relational database constraints.

## Where I Focused and Why

I focused primarily on **Backend** and **Data**:

- **Backend:** Explicit request validation, clear HTTP status codes (`200`, `201`, `400`, `404`, `409`), atomic writes for transfer creation and cancellation, and `Decimal` arithmetic (`ROUND_HALF_UP`) to avoid floating-point rounding bugs.
- **Data:** Normalized PostgreSQL schema (`customers`, `recipients`, `transfers`) using `NUMERIC(12, 2)` for money columns, database `CHECK` constraints, and SQL reporting queries in `queries.sql`.

## Repository Structure

- `schema.sql` — PostgreSQL tables, constraints, and sample data (`3` customers, `4` recipients, `10` transfers).
- `queries.sql` — SQL reporting queries for stale `PENDING` transfers, monthly totals per customer, and customers without transfers.
- `transfers/fees.py` — Transfer fee calculator (`3%` of amount, minimum `USD 2.00`, rounded half-up to `0.01`).
- `transfers/models.py` — `Customer`, `Recipient`, and `Transfer` models (`PENDING`, `PAID`, `FAILED`, `CANCELLED`).
- `transfers/views.py` — Endpoints (`/health`, `/transfers`, `/transfers/{id}`, `/transfers/{id}/cancel`, `/customers/{id}/transfers`).
- `transfers/tests.py` — Unit tests for fee calculation and API endpoint tests.
- `Dockerfile` & `docker-compose.yml` — Container setup for Django and PostgreSQL (`schema.sql` mounted into `/docker-entrypoint-initdb.d/`).
- `.env.example` — Environment variable template with non-secret placeholders.
- `.github/workflows/ci.yml` — GitHub Actions workflow running `python manage.py test` on push and pull requests.

## How to Start the Service

1. Copy `.env.example` to `.env` and set your environment values:
    - PowerShell: `Copy-Item .env.example .env`
    - Bash / macOS / Linux: `cp .env.example .env`
2. Start PostgreSQL and the Django API with one command:

    docker compose up --build

When PostgreSQL initializes a fresh volume, `schema.sql` runs automatically. The API listens on `http://localhost:8000`.

## API Endpoints

- `GET /health` — Checks database connectivity and returns `200` (`{"status": "ok"}`) or `503`.
- `POST /transfers` — Validates `customerId`, `recipientId`, and `amount` (`10.00` to `1000.00` USD), calculates `fee` and `total`, and creates a `PENDING` transfer (`201` or `400`).
- `GET /transfers/{id}` — Returns transfer details (`200`) or `404` if not found.
- `PATCH /transfers/{id}/cancel` — Cancels a `PENDING` transfer (`200`), returns `409` if already non-`PENDING`, or `404` if not found.
- `GET /customers/{id}/transfers` — Lists a customer's transfers newest first (`200`), supports optional `?status=` filtering, or returns `404` if the customer does not exist.

## How to Run the Tests

Run the automated test suite against your configured database (PostgreSQL by default):

    python manage.py test

To run the test suite against SQLite without a running PostgreSQL instance:

- PowerShell: `$env:DB_ENGINE="sqlite"; python manage.py test`
- Bash / macOS / Linux: `DB_ENGINE=sqlite python manage.py test`

## Key Assumptions

- Transfer amounts must be between `USD 10.00` and `USD 1,000.00` inclusive; fees are `3%` of the amount with a `USD 2.00` minimum, rounded half-up to `0.01`, and `total = amount + fee`.
- Only `PENDING` transfers can transition to `CANCELLED` via `PATCH /transfers/{id}/cancel`.
- Monthly customer totals in `queries.sql` group transfers within the current calendar month.

## What I Would Do Next

- Add idempotency keys on `POST /transfers` so client retries cannot create duplicate transfers.
- Add authentication, role-based access control, and structured audit logs for transfer state transitions.
- Serve Django with `gunicorn` behind a reverse proxy for production and add a PostgreSQL service container to GitHub Actions CI.