from pathlib import Path

import duckdb
import pandas as pd
from src.database.load_duckdb import load_processed_tables_to_duckdb


def test_load_processed_tables_to_duckdb_loads_existing_parquet(tmp_path: Path) -> None:
    processed_dir = tmp_path / "processed"
    processed_dir.mkdir()

    database_path = tmp_path / "test.duckdb"

    banks = pd.DataFrame(
        {
            "bank_id": ["bank_1"],
            "bank_name": ["Example Bank"],
            "country_code": ["IT"],
            "source_file": ["test.csv"],
        }
    )

    banks.to_parquet(processed_dir / "banks.parquet", index=False)

    load_processed_tables_to_duckdb(
        processed_data_dir=processed_dir,
        database_path=database_path,
    )

    with duckdb.connect(str(database_path)) as connection:
        result = connection.execute("SELECT COUNT(*) FROM banks").fetchone()

    assert result is not None
    assert result[0] == 1
