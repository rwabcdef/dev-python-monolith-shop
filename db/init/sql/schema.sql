-- =============================================================================
-- Shop schema.  Re-runnable: drops and recreates every table.
--
-- Naming convention: tables are PascalCase singular, columns are
-- <3-letter table prefix>_<PascalCase name>, e.g. "Product"."PRD_Name".
-- Postgres folds unquoted identifiers to lower case, so every identifier is
-- double-quoted to keep that format.  Foreign keys are named
-- <owner prefix>_<referenced prefix>_Id, e.g. "PRD_CAT_Id".
-- =============================================================================

DROP TABLE IF EXISTS "OrderItem" CASCADE;
DROP TABLE IF EXISTS "Order"     CASCADE;
DROP TABLE IF EXISTS "Customer"  CASCADE;
DROP TABLE IF EXISTS "Product"   CASCADE;
DROP TABLE IF EXISTS "Category"  CASCADE;

CREATE TABLE "Category" (
    "CAT_Id"        INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    "CAT_Name"      VARCHAR(100)  NOT NULL UNIQUE,
    "CAT_Desc"      VARCHAR(500),
    "CAT_CreatedAt" TIMESTAMPTZ   NOT NULL DEFAULT now()
);

CREATE TABLE "Product" (
    "PRD_Id"        INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    "PRD_CAT_Id"    INTEGER       NOT NULL REFERENCES "Category"("CAT_Id"),
    "PRD_Sku"       VARCHAR(30)   NOT NULL UNIQUE,
    "PRD_Name"      VARCHAR(200)  NOT NULL,
    "PRD_Desc"      TEXT,
    "PRD_Price"     NUMERIC(10,2) NOT NULL CHECK ("PRD_Price" >= 0),
    "PRD_Stock"     INTEGER       NOT NULL DEFAULT 0 CHECK ("PRD_Stock" >= 0),
    "PRD_ImageUrl"  VARCHAR(500),
    "PRD_IsActive"  BOOLEAN       NOT NULL DEFAULT TRUE,
    "PRD_CreatedAt" TIMESTAMPTZ   NOT NULL DEFAULT now(),
    "PRD_UpdatedAt" TIMESTAMPTZ   NOT NULL DEFAULT now()
);
CREATE INDEX "IX_Product_CAT_Id" ON "Product"("PRD_CAT_Id");

CREATE TABLE "Customer" (
    "CUS_Id"         INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    "CUS_KeycloakId" VARCHAR(64)  UNIQUE,          -- Keycloak "sub", linked on first login
    "CUS_Email"      VARCHAR(200) NOT NULL UNIQUE,
    "CUS_FirstName"  VARCHAR(100) NOT NULL,
    "CUS_LastName"   VARCHAR(100) NOT NULL,
    "CUS_Phone"      VARCHAR(30),
    "CUS_Address"    VARCHAR(500),
    "CUS_CreatedAt"  TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE "Order" (
    "ORD_Id"          INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    "ORD_CUS_Id"      INTEGER       NOT NULL REFERENCES "Customer"("CUS_Id"),
    "ORD_Number"      VARCHAR(20)   NOT NULL UNIQUE,
    "ORD_Status"      VARCHAR(20)   NOT NULL DEFAULT 'Pending'
                      CHECK ("ORD_Status" IN ('Pending','Paid','Shipped','Delivered','Cancelled')),
    "ORD_Total"       NUMERIC(12,2) NOT NULL DEFAULT 0,
    "ORD_ShipAddress" VARCHAR(500)  NOT NULL,
    "ORD_CreatedAt"   TIMESTAMPTZ   NOT NULL DEFAULT now()
);
CREATE INDEX "IX_Order_CUS_Id" ON "Order"("ORD_CUS_Id");

CREATE TABLE "OrderItem" (
    "ORI_Id"        INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    "ORI_ORD_Id"    INTEGER       NOT NULL REFERENCES "Order"("ORD_Id") ON DELETE CASCADE,
    "ORI_PRD_Id"    INTEGER       NOT NULL REFERENCES "Product"("PRD_Id"),
    "ORI_Quantity"  INTEGER       NOT NULL CHECK ("ORI_Quantity" > 0),
    "ORI_UnitPrice" NUMERIC(10,2) NOT NULL,
    "ORI_LineTotal" NUMERIC(12,2) NOT NULL
);
CREATE INDEX "IX_OrderItem_ORD_Id" ON "OrderItem"("ORI_ORD_Id");
