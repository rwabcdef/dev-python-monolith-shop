#!/bin/bash
# Rebuild a shop database from db/init/sql (schema + example data).
#   scripts/reset-db.sh            -> shop_test_db
#   scripts/reset-db.sh shop_db    -> operational database
set -euo pipefail
DB="${1:-shop_test_db}"
cd "$(dirname "$0")/.."
for f in schema.sql seed.sql; do
  docker compose exec -T db psql -v ON_ERROR_STOP=1 -q -U shop -d "$DB" -f "/docker-entrypoint-initdb.d/sql/$f"
done
echo "Reset $DB"
