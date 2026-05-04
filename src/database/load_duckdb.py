"""
Load processed Parquet outputs into a DuckDB analytical database.
"""

from __future__ import annotations

from pathlib import Path

import duckdb

from src.config import get_settings
from src.database.schema import ANALYTICAL_TABLES
from src.utils.logging import get_logger

logger = get_logger(__name__)


def load_processed_tables_to_duckdb(
    *,
    processed_data_dir: Path | None = None,
    database_path: Path | None = None,
) -> Path:
    """
    Create or replace DuckDB tables from processed Parquet files.

    Returns
    -------
    Path
        Path to the DuckDB database.
    """
    settings = get_settings()
    processed_base = processed_data_dir or settings.processed_data_dir
    db_path = database_path or settings.database_path

    db_path.parent.mkdir(parents=True, exist_ok=True)

    with duckdb.connect(str(db_path)) as connection:
        for table in ANALYTICAL_TABLES:
            parquet_path = table.parquet_path(processed_base)

            if not parquet_path.exists():
                logger.warning(
                    "Skipping table %s because Parquet file does not exist: %s",
                    table.table_name,
                    parquet_path,
                )
                continue

            logger.info(
                "Creating DuckDB table %s from %s",
                table.table_name,
                parquet_path,
            )

            connection.execute(
                f"""
                CREATE OR REPLACE TABLE {table.table_name} AS
                SELECT * FROM read_parquet(?)
                """,
                [str(parquet_path)],
            )

        connection.execute("""
            CREATE OR REPLACE VIEW available_tables AS
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'main'
            ORDER BY table_name
            """)

    logger.info("DuckDB database written to %s", db_path)
    return db_path


if __name__ == "__main__":
    load_processed_tables_to_duckdb()
