-- Replaces the vendor image's /docker-entrypoint-initdb.d/mysql-script.sql.
-- The vendor script also creates 'openmetadata_user'/'airflow_user' with
-- public default passwords. Here only the databases are created; the
-- application accounts are created and kept in sync with the environment by
-- the one-shot `om-db-users` service (docker/openmetadata/db-users.sh).
CREATE DATABASE IF NOT EXISTS openmetadata_db;
CREATE DATABASE IF NOT EXISTS airflow_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
