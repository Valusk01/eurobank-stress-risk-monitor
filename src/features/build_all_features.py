"""
Build all analytical feature outputs.
"""

from __future__ import annotations

from src.features.bank_indicators import (
    build_bank_indicators,
    build_credit_quality_indicators,
)
from src.features.macro_indicators import build_macro_indicators
from src.features.sovereign_exposure import build_sovereign_indicators
from src.features.vulnerability_score import build_vulnerability_scores
from src.utils.logging import get_logger

logger = get_logger(__name__)


def build_all_feature_outputs() -> None:
    """
    Build all feature-layer outputs.
    """
    logger.info("Building bank indicators.")
    build_bank_indicators()

    logger.info("Building credit-quality indicators.")
    build_credit_quality_indicators()

    logger.info("Building sovereign exposure indicators.")
    build_sovereign_indicators()

    logger.info("Building macro indicators.")
    build_macro_indicators()

    logger.info("Building vulnerability scores.")
    build_vulnerability_scores()

    logger.info("All feature outputs completed.")


if __name__ == "__main__":
    build_all_feature_outputs()
