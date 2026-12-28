# Walmart dbt project

See the [main README](https://github.com/Sujan2396/Walmart_DE_Project#readme) for setup.

- `models/silver_t`: incremental copies of the six source tables
- `models/silver_b`: `obt_b`, one row per order item
- `models/gold/ephemeral`: inputs for the dimension snapshots
- `models/gold/fact`: `fact_orders`, one row per order item
- `snapshots`: five dimensions with SCD Type 2 history
