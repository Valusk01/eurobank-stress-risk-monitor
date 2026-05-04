"""
Build all reporting outputs.
"""

from __future__ import annotations

from src.reporting.financial_stability_brief import generate_financial_stability_brief
from src.utils.logging import get_logger

logger = get_logger(__name__)


def build_all_reports() -> None:
    """
    Build all report artefacts.
    """
    logger.info("Building Financial Stability Brief.")
    generate_financial_stability_brief()
    logger.info("All reporting outputs completed.")


if __name__ == "__main__":
    build_all_reports()
