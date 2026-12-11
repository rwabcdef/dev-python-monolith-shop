#!/bin/bash
# Runs once, on first start of an empty Postgres volume.
# Creates the operational, testing and Keycloak databases, then loads the
# schema and example data into both shop databases.
set -euo pipefail

SQL_DIR=/docker-entrypoint-initdb.d/sql

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname postgres <<-EOSQL
    CREATE DATABASE "${SHOP_DB:-shop_db}";
    CREATE DATABASE "${SHOP_TEST_DB:-shop_test_db}";
    CREATE DATABASE "${KEYCLOAK_DB:-keycloak_db}";
EOSQL

for db in "${SHOP_DB:-shop_db}" "${SHOP_TEST_DB:-shop_test_db}"; do
    echo "Loading schema and example data into $db"
    psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$db" -f "$SQL_DIR/schema.sql"
    psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$db" -f "$SQL_DIR/seed.sql"
done
