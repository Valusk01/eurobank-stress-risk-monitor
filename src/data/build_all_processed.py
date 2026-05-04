"""
Build all processed analytical outputs and load the DuckDB database.
"""

from __future__ import annotations

import pandas as pd

from src.config import get_settings
from src.data.build_bank_panel import build_bank_panel
from src.data.build_exposure_panel import build_exposure_panel
from src.data.build_macro_panel import (
    build_country_macro_panel,
    build_financial_conditions_panel,
)
from src.data.download_gleif import build_lei_reference
from src.database.load_duckdb import load_processed_tables_to_duckdb
from src.features.build_all_features import build_all_feature_outputs
from src.models.build_all_models import build_all_model_outputs
from src.network.build_all_networks import build_all_network_outputs
from src.reporting.build_all_reports import build_all_reports
from src.utils.logging import get_logger

logger = get_logger(__name__)


def build_all_processed_outputs() -> None:
    """
    Build processed Parquet outputs and the DuckDB analytical database.
    """
    settings = get_settings()
    validation_frames: list[pd.DataFrame] = []

    logger.info("Building bank panel.")
    build_bank_panel()

    logger.info("Building LEI reference table.")
    build_lei_reference(overwrite=False)

    logger.info("Building exposure panel.")
    build_exposure_panel()

    logger.info("Building macro panel.")
    build_country_macro_panel()

    logger.info("Building financial conditions panel.")
    build_financial_conditions_panel()

    logger.info("Building feature layer.")
    build_all_feature_outputs()

    logger.info("Building econometric model layer.")
    build_all_model_outputs()

    logger.info("Building systemic-risk network layer.")
    build_all_network_outputs()

    logger.info("Loading processed outputs to DuckDB.")
    load_processed_tables_to_duckdb()

    logger.info("Building reporting layer.")
    build_all_reports()

    validation_files = sorted(settings.processed_data_dir.glob("*_validation.parquet"))

    for path in validation_files:
        frame = pd.read_parquet(path)
        frame["validation_file"] = path.name
        validation_frames.append(frame)

    if validation_frames:
        quality_report = pd.concat(validation_frames, ignore_index=True)
    else:
        quality_report = pd.DataFrame(
            columns=["check_name", "passed", "message", "row_count", "validation_file"]
        )

    quality_report_path = settings.processed_data_dir / "data_quality_report.parquet"
    quality_report.to_parquet(quality_report_path, index=False)

    logger.info("Wrote data quality report to %s", quality_report_path)

    load_processed_tables_to_duckdb()

    logger.info("All processed outputs completed.")


if __name__ == "__main__":
    build_all_processed_outputs()
