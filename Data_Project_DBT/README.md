# Walmart dbt project

Run dbt from the repository root:

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip

export DATABRICKS_TOKEN="<your-databricks-personal-access-token>"
uv sync --project Data_Project_DBT/walmart_project
uv run --project Data_Project_DBT/walmart_project dbt debug --project-dir Data_Project_DBT/walmart_project --profiles-dir Data_Project_DBT
uv run --project Data_Project_DBT/walmart_project dbt build --project-dir Data_Project_DBT/walmart_project --profiles-dir Data_Project_DBT
```

The token must belong to a Databricks user that can access the `walmart`
catalog and its `bronze` schema.