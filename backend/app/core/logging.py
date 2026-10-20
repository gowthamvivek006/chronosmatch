"""Logging setup for ChronosMatch."""
import logging
import sys


def setup_logging(log_level: int = logging.INFO) -> logging.Logger:
    """Configure structured logging for backend components."""
    logger = logging.getLogger("chronosmatch")
    if not logger.handlers:
        # Reconfigure stdout to utf-8 if possible to avoid Windows cp1252 encoding errors
        try:
            if hasattr(sys.stdout, "reconfigure"):
                sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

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
