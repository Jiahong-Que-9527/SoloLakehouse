#!/bin/sh
# Create or update the OpenMetadata and Airflow MySQL application accounts
# from environment variables. Runs on every `compose up` (idempotent), so it
# also rotates accounts on an existing om-mysql data directory that was first
# initialised with the vendor defaults (openmetadata_password / airflow_pass).
set -eu

: "${MYSQL_ROOT_PASSWORD:?MYSQL_ROOT_PASSWORD is required}"
: "${OM_DB_USER:?OM_DB_USER is required}"
: "${OM_DB_PASSWORD:?OM_DB_PASSWORD is required}"
: "${AIRFLOW_DB_USER:?AIRFLOW_DB_USER is required}"
: "${AIRFLOW_DB_PASSWORD:?AIRFLOW_DB_PASSWORD is required}"

for value in "$OM_DB_PASSWORD" "$AIRFLOW_DB_PASSWORD"; do
  case "$value" in
    openmetadata_password|airflow_pass|password|admin)
      echo "Refusing a public vendor default as a MySQL application password." >&2
      exit 1 ;;
  esac
done

# SQL string literal escaping: backslash first, then single quote.
sql_quote() {
  printf "%s" "$1" | sed -e 's/\/\\/g' -e "s/'/''/g"
}

om_user=$(sql_quote "$OM_DB_USER")
om_pass=$(sql_quote "$OM_DB_PASSWORD")
af_user=$(sql_quote "$AIRFLOW_DB_USER")
af_pass=$(sql_quote "$AIRFLOW_DB_PASSWORD")

export MYSQL_PWD="$MYSQL_ROOT_PASSWORD"
mysql --host="${OM_MYSQL_HOST:-om-mysql}" --user=root <<SQL
CREATE DATABASE IF NOT EXISTS openmetadata_db;
CREATE DATABASE IF NOT EXISTS airflow_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS '${om_user}'@'%' IDENTIFIED BY '${om_pass}';
ALTER USER '${om_user}'@'%' IDENTIFIED BY '${om_pass}';
CREATE USER IF NOT EXISTS '${af_user}'@'%' IDENTIFIED BY '${af_pass}';
ALTER USER '${af_user}'@'%' IDENTIFIED BY '${af_pass}';
GRANT ALL PRIVILEGES ON openmetadata_db.* TO '${om_user}'@'%' WITH GRANT OPTION;
GRANT PROCESS, USAGE ON *.* TO '${om_user}'@'%';
GRANT ALL PRIVILEGES ON airflow_db.* TO '${af_user}'@'%' WITH GRANT OPTION;
FLUSH PRIVILEGES;
SQL
echo "om-db-users: application accounts are in sync with the environment."
