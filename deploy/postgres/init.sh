#!/bin/sh
# Creates the role the API connects as. Runs once, when the database is first created.
# The role owns no tables and cannot bypass row-level security.
set -e
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
    -v app_password="${ABHIYANTA_APP_PASSWORD:?must be set}" <<'SQL'
create role abhiyanta_app login password :'app_password'
    nosuperuser nocreatedb nocreaterole nobypassrls;
SQL
