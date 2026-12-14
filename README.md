# Python Monolith Shop

A small but complete web shop for **development and testing**: browse a catalogue, use a
cart, place and pay orders, and run an admin area. Login goes through Keycloak.

| Part | Technology |
|---|---|
| Backend | Python 3.13, FastAPI, SQLAlchemy Core with hand-written SQL (Dapper-style), PyJWT |
| Frontend | React 19, TypeScript, MUI (Material UI) only, Vite, keycloak-js |
| Infrastructure | docker compose: nginx, Postgres 17, Keycloak 26, app (plus app-test) |
| Tests | pytest unit tests, pytest HTTP API tests, Selenium UI tests, Postman collection |

## Quick start

```powershell
docker compose up -d --build
```

The first start takes about a minute while Keycloak imports the realm.

| URL | What it is |
|---|---|
| http://localhost:27402 | The shop, using the **operational** database `shop_db` |
| http://localhost:27403 | The same shop, using the **testing** database `shop_test_db` |
| http://localhost:27402/api/docs | Swagger UI (`/api/redoc` and `/api/openapi.json` also work) |
| http://localhost:27402/auth/admin | Keycloak admin console (master realm, `admin` / `admin`) |
| `localhost:27432` | Postgres (`shop` / `shop`), with databases `shop_db`, `shop_test_db` and `keycloak_db` |
| http://localhost:27450 | pgAdmin (no login). The server "Shop Postgres" is pre-registered; its password is `shop` |

### Users in the `shop` realm

| User | Password | Roles |
|---|---|---|
| `admin` | `admin123` | shop-admin, shop-customer |
| `customer1` | `customer123` | shop-customer |
| `customer2` | `customer123` | shop-customer |

New users can register from the login page and get `shop-customer` automatically.

### Ports

All ports are in the 274xx range. They avoid the well-known ports and the ones that
`dev-micro-py-3` uses (80, 5050 and 15672). To change them, copy `.env.example` to `.env`.
If you change the HTTP ports, also update the redirect URIs in `keycloak/realm-shop.json`
and the Postman environments.

| Port | Use |
|---|---|
| 27402 | nginx serving the operational site |
| 27403 | nginx serving the testing site |
| 27405 | Vite dev server (`npm run dev`) |
| 27432 | Postgres, bound to 127.0.0.1 only |
| 27450 | pgAdmin, bound to 127.0.0.1 only |

## Architecture

```
browser ──► nginx :27402 ──┬─ /        React build (static files)
            nginx :27403 ──┤  /api/*   app       (:27402)  or  app-test (:27403)
                           └─ /auth/*  keycloak
app / app-test ──► db (Postgres): shop_db / shop_test_db
keycloak       ──► db (Postgres): keycloak_db
```

`app` and `app-test` run the same image. Only `DATABASE_URL` and `APP_ENV` differ between them.
`GET /api/health` reports which database a container uses.

### Backend layers (`backend/app`)

| Layer | Folder | Responsibility |
|---|---|---|
| API | `api/` | Routing, request/response models, Keycloak bearer-token auth, and mapping errors to HTTP status codes |
| Service | `services/` | Business rules such as stock checks, the order status lifecycle and linking Keycloak users to customers. No HTTP, no SQL. |
| Data | `data/` | Repositories that hold all the SQL |

`api/deps.py` wires the layers per request: `Db` → repositories → services. Each request runs
in one transaction. It commits on success and rolls back on any error, so a failed order takes
no stock.

### Writing your own SQL (Dapper-style)

SQLAlchemy does not force you to use its ORM. This project uses only SQLAlchemy **Core**:
`text()` statements with named parameters. Each result row goes through a mapper function
from `data/mappers.py`, which builds the model. `data/db.py` is about 40 lines:

```python
products = db.query(ProductMapper.from_row,
    f'{_SELECT} WHERE p."PRD_CAT_Id" = :cat_id ORDER BY p."PRD_Name"',
    cat_id=3)                                  # -> list[Product]
product  = db.query_one(ProductMapper.from_row, f'{_SELECT} WHERE p."PRD_Id" = :id', id=1)  # -> Product | None
count    = db.scalar('SELECT COUNT(*) FROM "Product"')
rows     = db.execute('UPDATE "Product" SET ... WHERE ...', ...)     # -> affected row count
```

`:name` marks a parameter, so write casts as `CAST(x AS int)` rather than `x::int`.

### Models and mappers

The models in `models.py` don't use the database names. The column `PRD_CAT_Id` is the field
`Product.CategoryId`. The models are what the services work with and what the API returns, so
the API JSON and `frontend/src/api/types.ts` use the model names too.

`data/mappers.py` is the only place the two sets of names meet. It has one static class per
entity, and each class maps every field explicitly, one line each:

```python
class ProductMapper:
    @staticmethod
    def from_row(row) -> Product:            # result row -> model
        return Product(Id=row["PRD_Id"], CategoryId=row["PRD_CAT_Id"], ...)

    @staticmethod
    def to_params(data: ProductIn) -> dict:  # model -> SQL parameters
        return {"PRD_CAT_Id": data.CategoryId, "PRD_Sku": data.Sku, ...}
```

The keys of `to_params` are the column names, and the SQL uses them as parameters
(`VALUES (:PRD_CAT_Id, :PRD_Sku, ...)`). `tests/unit/test_mappers.py` checks every mapping.

### Database conventions

Tables are PascalCase and singular. Each column name starts with a 3-letter table prefix.
Foreign keys are named `<owner prefix>_<referenced prefix>_Id`.

| Table | Columns |
|---|---|
| `Category` | `CAT_Id`, `CAT_Name`, `CAT_Desc`, `CAT_CreatedAt` |
| `Product` | `PRD_Id`, `PRD_CAT_Id`, `PRD_Sku`, `PRD_Name`, `PRD_Desc`, `PRD_Price`, `PRD_Stock`, `PRD_ImageUrl`, `PRD_IsActive`, `PRD_CreatedAt`, `PRD_UpdatedAt` |
| `Customer` | `CUS_Id`, `CUS_KeycloakId`, `CUS_Email`, `CUS_FirstName`, `CUS_LastName`, `CUS_Phone`, `CUS_Address`, `CUS_CreatedAt` |
| `Order` | `ORD_Id`, `ORD_CUS_Id`, `ORD_Number`, `ORD_Status`, `ORD_Total`, `ORD_ShipAddress`, `ORD_CreatedAt` |
| `OrderItem` | `ORI_Id`, `ORI_ORD_Id`, `ORI_PRD_Id`, `ORI_Quantity`, `ORI_UnitPrice`, `ORI_LineTotal` |

Postgres folds unquoted names to lower case, so the SQL **double-quotes every identifier**,
for example `"Product"."PRD_Name"`. These names stay in the data layer: see
[Models and mappers](#models-and-mappers).

The schema and example data are in `db/init/sql/schema.sql` and `db/init/sql/seed.sql`. Both
shop databases load them the first time the Postgres volume starts. The example data has
5 categories, 24 products (one of them inactive and one out of stock), 5 customers and
5 orders in different states.

To rebuild a database from those files:

```powershell
.\scripts\reset-db.ps1            # shop_test_db
.\scripts\reset-db.ps1 shop_db    # operational
```

On bash, use `scripts/reset-db.sh`. To start completely fresh, including Keycloak, run
`docker compose down -v`.

### Order rules

```
Pending ──► Paid ──► Shipped ──► Delivered
   │          │
   └──────────┴──► Cancelled   (stock is put back)
```

Customers can pay for (simulated) or cancel their own orders. Admins can move any order
along the lifecycle. Asking for another customer's order returns 404.

## API overview

All routes are under `/api`. Details are in Swagger at `/api/docs`.

| Method and path | Who | Purpose |
|---|---|---|
| `GET /health` | anyone | Status and which database is in use |
| `GET /categories`, `GET /categories/{id}` | anyone | |
| `POST/PUT/DELETE /categories[/{id}]` | admin | |
| `GET /products?categoryId&search&page&pageSize&sort&includeInactive` | anyone | Paged result `{items,total,page,pageSize}` |
| `GET /products/{id}` | anyone | |
| `POST/PUT/DELETE /products[/{id}]` | admin | |
| `GET/PUT /me`, `GET /me/token` | user | Own customer profile, and what the API read from the token |
| `GET /customers[/{id}]` | admin | |
| `GET /orders`, `GET /orders/{id}`, `POST /orders` | user | |
| `POST /orders/{id}/pay`, `POST /orders/{id}/cancel` | user (owner) | |
| `GET /admin/orders?status`, `PUT /admin/orders/{id}/status` | admin | |

Status codes: 400 for a broken business rule, 401 for no or invalid token, 403 when the
admin role is missing, 404, 409 for a duplicate, and 422 when validation fails.

## Testing

| Suite | Where | Needs the stack? |
|---|---|---|
| Unit tests (services with fake repositories, and API routing) | `backend/tests/unit` | no |
| API tests (real HTTP with Keycloak tokens) | `tests/api` | yes |
| Selenium UI tests | `tests/ui` | yes, plus Google Chrome |
| Postman collection | `postman/` | yes |

### Unit tests

```powershell
cd backend
python -m venv .venv; .\.venv\Scripts\pip install -r requirements-dev.txt
.\.venv\Scripts\python -m pytest
```

### API and Selenium tests

These always run against the **testing** site (http://localhost:27403, `shop_test_db`).
Before each run, the session **rebuilds `shop_test_db` from the seed files**, so results are
repeatable. It refuses to run if the target is not the testing app.

```powershell
cd tests
python -m venv .venv; .\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python -m pytest            # everything
.\.venv\Scripts\python -m pytest api        # API only
.\.venv\Scripts\python -m pytest ui         # Selenium only
$env:SHOP_UI_HEADLESS="0"; .\.venv\Scripts\python -m pytest ui   # watch the browser
```

| Variable | Default |
|---|---|
| `SHOP_TEST_URL` | `http://localhost:27403` |
| `SHOP_KEYCLOAK_URL` | `http://localhost:27402/auth` |
| `SHOP_TEST_DB_DSN` | `postgresql://shop:shop@localhost:27432/shop_test_db` |
| `SHOP_TEST_RESET_DB` | `1` (set to `0` to keep data between runs) |

The UI has `data-testid` attributes for stable selectors, for example `product-card`,
`add-to-cart`, `cart-count` and `place-order`.

### Postman

1. Import `postman/shop-api.postman_collection.json` and both
   `postman/*.postman_environment.json` files.
2. Select the **Shop - test** environment (port 27403) or **Shop - operational** (port 27402).
3. Send any request.

The collection uses **Bearer `{{access_token}}`**. A collection pre-request script fetches the
token from Keycloak, and refreshes it, for `{{username}}`/`{{password}}`. The default user
is `customer1`. Run *Auth → Get token - admin* to switch to the admin user.

Postman's built-in OAuth 2.0 helper also works. Use client `shop-frontend` (public, PKCE),
the auth URL `http://localhost:27402/auth/realms/shop/protocol/openid-connect/auth`, the
token URL `.../token`, and the callback `https://oauth.pstmn.io/v1/callback`.

To regenerate the collection after changing the API, run `python postman/generate_collection.py`.

## Frontend development

```powershell
docker compose up -d          # backend, db and keycloak
cd frontend
npm install
npm run dev                   # http://localhost:27405, with /api proxied to :27402
```

## Keycloak notes

- The `shop` realm is imported from `keycloak/realm-shop.json`, but **only when the realm does
  not exist yet**. After you edit the file, run `docker compose down -v` (or delete the realm
  in the console) and start again.
- `KC_HOSTNAME` is fixed to `http://localhost:27402/auth`, so every token has the same issuer
  whichever site you used. The app checks the issuer and the RS256 signature. It fetches the
  signing keys over the internal network from `http://keycloak:8080`.
- The `shop-frontend` client allows the password grant ("direct access grants") so that
  Postman and the tests can get tokens. That is fine for a development shop; turn it off for
  anything real.

## Troubleshooting

**`CERTIFICATE_VERIFY_FAILED` during `docker compose build`.** Something on the machine, such
as antivirus web shields or a corporate proxy, intercepts TLS. Put its root certificate in
`certs/` as a `.crt` file and rebuild. `certs/README.md` explains how.

**Login loops, or the browser shows "Invalid redirect uri".** Check that you are on port 27402,
27403 or 27405. Those are the only redirect URIs registered in the realm.

## Project layout

```
backend/            FastAPI app (api / services / data) + unit tests + Dockerfile
frontend/           React + MUI single-page app
nginx/              nginx config + Dockerfile (builds the frontend)
db/init/            Postgres init script, schema.sql, seed.sql
keycloak/           realm-shop.json (realm, client, roles, users)
tests/              API (pytest + requests) and UI (Selenium) tests
postman/            Postman collection, environments and generator
scripts/            reset-db.ps1 / reset-db.sh
certs/              optional extra CA certificates for docker builds
docker-compose.yml
```
