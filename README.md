# Walmart Data Engineering Project

An end-to-end data pipeline that loads Walmart retail data into PostgreSQL/Neon,
transforms it with dbt, and schedules the workflow with Apache Airflow.

## Stack

- PostgreSQL / Neon
- dbt
- Apache Airflow
- Databricks
- Docker and Docker Compose
- Python

## Repository layout

- `walmart_dataset/`: source CSV files, PostgreSQL DDL, and the CSV loader
- `Data_Project_DBT/walmart_project/`: dbt models, snapshots, seeds, and tests
- `Data_Project_DBT/airflow_dbt_project/`: Dockerized Airflow deployment and DAGs
- `Data_Project_DBT/profiles.yml`: dbt Databricks profile

## Prerequisites

- Python 3.12+
- Docker Desktop
- A PostgreSQL or Neon database
- A Databricks workspace and access token
- `uv` for Python environment management

## Local setup

Create the project environment file from the template:

```bash
cp .env.example .env
```

Fill in `DATABASE_URL_UNPOOLED`, `DATABRICKS_HOST`, and `DATABRICKS_TOKEN`.
Never commit `.env` or credentials.

Install the Python dependencies:

```bash
uv sync
```

Initialize the database schema and load the source data:

```bash
psql "$DATABASE_URL_UNPOOLED" -f walmart_dataset/ddl/walmart_schema.sql
python walmart_dataset/load_data.py
```

Verify and run dbt:

```bash
uv run dbt debug --project-dir Data_Project_DBT/walmart_project --profiles-dir Data_Project_DBT
uv run dbt build --project-dir Data_Project_DBT/walmart_project --profiles-dir Data_Project_DBT
```

## Airflow

Create `Data_Project_DBT/airflow_dbt_project/.env` from its example and set
generated Fernet and JWT secrets:

```bash
cp Data_Project_DBT/airflow_dbt_project/.env.example \
  Data_Project_DBT/airflow_dbt_project/.env

python3 -c 'from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())'
python3 -c 'import secrets; print(secrets.token_urlsafe(32))'
```

Start the Airflow stack:

```bash
cd Data_Project_DBT/airflow_dbt_project
docker compose up --build
```

Airflow is exposed at `http://localhost:8081`.

## Security

- `.env` files are ignored by Git.
- `.env.example` files contain placeholders only.
- Rotate any credential that was previously committed.
- Use environment variables or a secrets manager for production deployments.