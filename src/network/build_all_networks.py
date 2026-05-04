"""
Build all network-analysis outputs.
"""

from __future__ import annotations

from src.network.build_network import build_network_outputs
from src.network.visualization import build_network_visualizations
from src.utils.logging import get_logger

logger = get_logger(__name__)


def build_all_network_outputs() -> None:
    """
    Build network tables and visualisations.
    """
    logger.info("Building network tables.")
    build_network_outputs()

    logger.info("Building network visualisations.")
    build_network_visualizations()

    logger.info("All network outputs completed.")


if __name__ == "__main__":
    build_all_network_outputs()
