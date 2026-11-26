import csv
import os
from pathlib import Path
from urllib.parse import urlparse

import psycopg2


TABLE_FILES = {
    "customers.csv": "customers",
    "stores.csv": "stores",
    "products.csv": "products",
    "employees.csv": "employees",
    "orders.csv": "orders",
    "order_items.csv": "order_items",
}


def read_env_file(path):
    values = {}
    if not path.is_file():
        return values

    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip("\"'")
    return values


def get_connection_url(project_root):
    env_values = read_env_file(project_root / ".env")
    connection_url = (
        os.environ.get("DATABASE_URL_UNPOOLED")
        or env_values.get("DATABASE_URL_UNPOOLED")
        or os.environ.get("DATABASE_URL")
        or env_values.get("DATABASE_URL")
    )
    if not connection_url:
        raise RuntimeError(
            "Set DATABASE_URL_UNPOOLED or DATABASE_URL in the environment or project .env file"
        )

    parsed_url = urlparse(connection_url)
    database_name = parsed_url.path.split("?", 1)[0].strip("/")
    if database_name != "walmart_db":
        raise RuntimeError(
            f"Expected database 'walmart_db', but connection targets '{database_name}'"
        )
    if parsed_url.hostname and "-pooler" in parsed_url.hostname:
        raise RuntimeError(
            "Use the direct (unpooled) connection string for this COPY load"
        )
    return connection_url


def count_csv_rows(path):
    with path.open("r", newline="", encoding="utf-8-sig") as source:
        reader = csv.reader(source)
        if next(reader, None) is None:
            raise ValueError(f"CSV file is empty or missing a header: {path}")
        return sum(1 for _ in reader)


def main():
    dataset_dir = Path(__file__).resolve().parent
    data_dir = dataset_dir / "data"
    project_root = dataset_dir.parent
    expected_counts = {}

    for filename in TABLE_FILES:
        csv_path = data_dir / filename
        if not csv_path.is_file():
            raise FileNotFoundError(f"Missing CSV file: {csv_path}")
        expected_counts[filename] = count_csv_rows(csv_path)

    connection_url = get_connection_url(project_root)
    connection = psycopg2.connect(connection_url)
    try:
        with connection:
            with connection.cursor() as cursor:
                for table in TABLE_FILES.values():
                    cursor.execute(f"SELECT count(*) FROM raw.{table}")
                    if cursor.fetchone()[0] != 0:
                        raise RuntimeError(
                            f"raw.{table} is not empty; refusing to risk duplicate rows"
                        )

                for filename, table in TABLE_FILES.items():
                    csv_path = data_dir / filename
                    with csv_path.open(
                        "r", newline="", encoding="utf-8-sig"
                    ) as source:
                        cursor.copy_expert(
                            f"COPY raw.{table} FROM STDIN "
                            "WITH (FORMAT CSV, HEADER TRUE)",
                            source,
                        )

                for filename, table in TABLE_FILES.items():
                    cursor.execute(f"SELECT count(*) FROM raw.{table}")
                    actual_count = cursor.fetchone()[0]
                    expected_count = expected_counts[filename]
                    if actual_count != expected_count:
                        raise RuntimeError(
                            f"Row count mismatch for raw.{table}: "
                            f"expected {expected_count}, found {actual_count}"
                        )
    finally:
        connection.close()

    for filename, table in TABLE_FILES.items():
        print(f"Loaded {expected_counts[filename]} rows from {filename} into raw.{table}")


if __name__ == "__main__":
    main()
