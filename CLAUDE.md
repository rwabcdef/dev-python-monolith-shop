# CLAUDE.md

Python Monolith Shop: a web shop for development and testing. It has one FastAPI app
(api / services / data layers), a React + MUI SPA, Postgres, Keycloak (OIDC) and nginx,
all running under Docker Compose.

[README.md](README.md) is the full guide: URLs, ports, logins, API overview, database
conventions and how to test. Read it before larger changes.

## Environment

- Windows. Use PowerShell for shell commands. Git Bash also works.
- Docker Desktop must be running for the stack and for the API and Selenium tests.
- There are two venvs: `backend/.venv` for the app and unit tests, and `tests/.venv` for
  the API and Selenium tests.
- Norton Antivirus intercepts TLS on this machine. Docker builds trust it through
  `certs/*.crt`, which is gitignored. See `certs/README.md`.

## Commands

```powershell
docker compose up -d --build              # build + start everything (rebuild after code changes)
docker compose up -d --build app app-test # backend only
docker compose up -d --build nginx        # frontend only (nginx image builds the React app)
docker compose down -v                    # wipe all data incl. Keycloak (re-imports realm + seed)
.\scripts\reset-db.ps1 [shop_db]          # rebuild a shop DB from schema.sql + seed.sql (default shop_test_db)

# Backend unit tests (no Docker needed)
cd backend; .\.venv\Scripts\python -m pytest

# API + Selenium tests (stack must be running; resets shop_test_db first)
cd tests; .\.venv\Scripts\python -m pytest        # or: pytest api / pytest ui
$env:SHOP_UI_HEADLESS="0"                         # watch the browser

# Frontend: type-check + build, or dev server on http://localhost:27405
cd frontend; npm run build
cd frontend; npm run dev

# Regenerate the Postman collection after API changes
python postman/generate_collection.py
```

## Ports

| Port | Use |
|---|---|
| 27402 | nginx serving the operational site (`app` → `shop_db`) |
| 27403 | nginx serving the testing site (`app-test` → `shop_test_db`) |
| 27405 | Vite dev server |
| 27432 | Postgres |
| 27450 | pgAdmin (browser UI for the DBs; server pre-registered in `pgadmin/servers.json`) |
| 27480 | Jenkins (native Windows install, optional; see README "CI with Jenkins") |

Don't use well-known ports, or the ones dev-micro-py-3 uses (80, 5050, 15672).

## Layout

- `backend/app/api/`: routes, `auth.py` (Keycloak JWT), `deps.py` (wires Db →
  repositories → services) and `errors.py` (service errors → HTTP).
- `backend/app/services/`: business rules. No HTTP and no SQL here.
  `order_service.py` holds `ALLOWED_TRANSITIONS`.
- `backend/app/data/`: `db.py` is the Dapper-style helper. `*_repository.py` files hold
  all the SQL. `mappers.py` maps each column to its model field explicitly (row → model
  and model → SQL parameters).
- `backend/app/models.py`: Pydantic models for the service and API layers. Field names
  don't depend on the DB (`Product.CategoryId`, not `PRD_CAT_Id`).
- `backend/tests/unit/`: service tests using the in-memory fakes in `fakes.py`, plus
  API routing tests.
- `frontend/src/`: `api/` (client and types), `auth/` (keycloak-js), `cart/`, `pages/`,
  and `pages/admin/`.
- `db/init/sql/schema.sql` and `seed.sql`: the schema and example data. Both shop DBs
  load them on the first volume start.
- `keycloak/realm-shop.json`: the realm, the `shop-frontend` client, roles and users.
- `tests/`: `conftest.py` (DB reset, tokens), `api/test_api.py` and `ui/test_shop_ui.py`.
- `postman/`: the collection, environments and `generate_collection.py`.
- `Jenkinsfile` + `ci/ci.ps1`: CI pipeline (unit → API → UI) for a native Windows Jenkins.
  It runs its own Compose project `shop-ci` on the same ports, so the dev stack must be
  stopped first. Never point `ci.ps1 -Step down` at the dev project.

## Rules and invariants

- **Layering.** Routes call services. Services call repositories. Only `data/` has SQL,
  and services never raise `HTTPException`: they raise errors from `services/errors.py`.
- **Hand-written SQL only.** Use SQLAlchemy Core `text()` through `Db.query` /
  `query_one` / `scalar` / `execute`, with `:name` parameters. Never format user input
  into SQL. For dynamic ORDER BY, use a whitelist (see `_ORDER_BY` in
  `product_repository.py`). Write casts as `CAST(x AS t)`, never `x::t`.
- **Naming.** Tables are PascalCase and singular. Columns are `<3-letter prefix>_<Name>`
  (`PRD_Name`). Foreign keys are `<owner>_<ref>_Id` (`PRD_CAT_Id`). Always double-quote
  identifiers in SQL. DB names stay in `data/`. Models, API JSON and frontend types use
  the model names (`Id`, `CategoryId`, `CategoryName`...).
- **Mappers.** Repositories never build models from rows themselves. They pass
  `XxxMapper.from_row` to `Db.query` / `query_one`, and build insert/update parameters with
  `XxxMapper.to_params`, whose keys are the column names (`:PRD_Name`). When a column or
  field changes, update the SQL, `mappers.py` and `tests/unit/test_mappers.py` together.
- **Schema changes.** There are no migrations. Edit `schema.sql` (it drops and recreates
  everything) and `seed.sql`, then run `reset-db.ps1` for both DBs, or `docker compose down -v`.
  Also update `models.py`, the repositories, `mappers.py`, `frontend/src/api/types.ts`, and the tests
  that count seeded rows.
- **One transaction per request** (`get_db`). Stock changes rely on rollback when a
  later step fails. Keep `decrement_stock` atomic (`WHERE "PRD_Stock" >= :qty`).
- **Order status changes** only go through `OrderService._transition`, because
  cancelling puts stock back. `frontend/src/pages/admin/OrdersAdmin.tsx` mirrors
  `ALLOWED_TRANSITIONS`, so keep the two in sync.
- **Auth.** `KC_HOSTNAME` is fixed, so the token issuer is always
  `http://localhost:27402/auth/realms/shop`, even on port 27403. The app fetches JWKS
  from the internal `keycloak:8080`. Don't "fix" this mismatch. The admin role is
  `shop-admin`, and every user gets `shop-customer` through `default-roles-shop`.
- **Keycloak realm** is imported only when it doesn't exist yet. After editing
  `realm-shop.json`, run `docker compose down -v`. Roles referenced by a composite must
  be declared in `roles.realm`, or Keycloak won't start.
- **The tests must only target the testing stack.** `conftest.py` checks `/api/health`
  for `env == "testing"`. Never point the tests at `shop_db`.
- **Selenium selectors** use `data-testid` attributes. If you rename one, update
  `tests/ui/test_shop_ui.py`. MUI buttons render uppercase, so compare their text
  case-insensitively.
- **MUI v9.** Use `Grid` with the `size` prop. Typography takes no system props such as
  `fontWeight`, so put them in `sx`. Use `slotProps` (not `inputProps`/`InputProps`).
  MUI is the only UI library: don't add other CSS frameworks.
- Container-bound files (`*.sh`, `*.sql`, `*.conf`, Dockerfiles) use LF line endings
  (see `.gitattributes`).
- Credentials in `.env.example` and the realm are dev-only. Never commit `.env` or
  `certs/*.crt`.

## Testing notes

- Expected counts in the API and UI tests come from `seed.sql`: 23 active products out of
  24, 5 books, product 6 out of stock, product 16 inactive, and seed order 3 belonging to
  customer2.
- A customer row is linked to its Keycloak user by e-mail on the first authenticated
  call (`CustomerService.get_or_create_for_user`).
- After behaviour changes, run the backend unit tests, rebuild the affected containers,
  then run `tests/` (API + UI).
