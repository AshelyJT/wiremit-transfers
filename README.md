# Wiremit Transfers Service (v1)

A Django and PostgreSQL REST API for creating, retrieving, and cancelling USD transfers with exact `Decimal` fee calculation.

## Focus & Trade-offs

I focused primarily on **Backend** and **Data**:
- **Backend:** Explicit input validation, clear HTTP status codes (`200`, `201`, `400`, `404`, `409`), atomic writes for transfer creation and cancellation, and `Decimal` arithmetic (`ROUND_HALF_UP`) to avoid floating-point rounding bugs.
- **Data:** Normalized relational schema (`customers`, `recipients`, `transfers`) with `NUMERIC(12, 2)` money fields, database `CHECK` constraints, and SQL reporting queries in `queries.sql`.

## Repository Structure

- `schema.sql` — PostgreSQL tables, constraints, and seed data (`3` customers, `4` recipients, `10` transfers).
- `queries.sql` — SQL queries for stale `PENDING` transfers, monthly totals per customer, and customers with no transfers.
- `transfers/fees.py` — Transfer fee calculator (`3%` of amount, minimum `USD 2.00`, rounded to `0.01`).
- `transfers/models.py` & `transfers/views.py` — Models and endpoints (`/health`, `/transfers`, `/transfers/{id}`, `/transfers/{id}/cancel`, `/customers/{id}/transfers`).
- `transfers/tests.py` — Unit tests for fee calculation and endpoint tests for API workflows.
- `Dockerfile` & `docker-compose.yml` — Container setup for Django and PostgreSQL (`schema.sql` mounted into `/docker-entrypoint-initdb.d/`).
- `.env.example` — Environment variable template (no real secrets committed).
- `.github/workflows/ci.yml` — GitHub Actions workflow running `python manage.py test` on push and pull requests.

## How to Start the Service

1. Copy `.env.example` to `.env` and fill in your local values:
   - PowerShell: `Copy-Item .env.example .env`
   - Bash / macOS / Linux: `cp .env.example .env`
2. Start PostgreSQL and the Django service:
   ```bash
   docker compose up --build