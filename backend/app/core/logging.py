"""Logging setup for ChronosMatch."""
import logging
import sys


def setup_logging(log_level: int = logging.INFO) -> logging.Logger:
    """Configure structured logging for backend components."""
    logger = logging.getLogger("chronosmatch")
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-7s | %(name)s:%(module)s:%(lineno)d - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(log_level)
    return logger


logger = setup_logging()
