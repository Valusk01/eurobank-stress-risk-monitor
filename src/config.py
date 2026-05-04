"""Project configuration for the EuroBank Stress & Systemic Risk Monitor."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    """Application settings loaded from defaults and environment variables."""

    app_title: str = "EuroBank Stress & Systemic Risk Monitor"
    log_level: str = "INFO"

    project_root: Path = Field(default=PROJECT_ROOT)

    data_dir: Path = Field(default=PROJECT_ROOT / "data")
    raw_data_dir: Path = Field(default=PROJECT_ROOT / "data" / "raw")
    interim_data_dir: Path = Field(default=PROJECT_ROOT / "data" / "interim")
    processed_data_dir: Path = Field(default=PROJECT_ROOT / "data" / "processed")

    output_dir: Path = Field(default=PROJECT_ROOT / "outputs")
    figures_dir: Path = Field(default=PROJECT_ROOT / "outputs" / "figures")
    tables_dir: Path = Field(default=PROJECT_ROOT / "outputs" / "tables")
    reports_dir: Path = Field(default=PROJECT_ROOT / "outputs" / "reports")

    database_path: Path = Field(
        default=PROJECT_ROOT / "data" / "processed" / "eurobank_monitor.duckdb"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """Return cached project settings."""
    return Settings()
