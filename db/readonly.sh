
#!/bin/bash
set -e

psql -v ON_ERROR_STOP=1 -v password="$READONLY_PASSWORD" -U "$POSTGRES_USER" -d "$POSTGRES_DB" <<'SQL'
CREATE ROLE usd_readonly LOGIN PASSWORD :'password';
ALTER ROLE usd_readonly SET statement_timeout = '5s';
GRANT SELECT ON usd_twd TO usd_readonly;
SQL
