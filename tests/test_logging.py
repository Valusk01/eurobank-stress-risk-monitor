"""Tests for logging utilities."""

import logging

from src.utils.logging import configure_logging, get_logger


def test_get_logger_returns_logger() -> None:
    """get_logger should return a standard Logger instance."""
    logger = get_logger("tests.example")
    assert isinstance(logger, logging.Logger)


def test_configure_logging_sets_level() -> None:
    """configure_logging should configure the root logger level."""
    configure_logging("DEBUG")
    root_logger = logging.getLogger()
    assert root_logger.level == logging.DEBUG
