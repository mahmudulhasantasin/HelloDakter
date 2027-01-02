import logging
import re
import sys


def mask_phone(phone: str | None) -> str:
    """Mask phone numbers so dashboards/logs never expose full PII."""
    if not phone:
        return "anonymous"
    cleaned = re.sub(r"[^\d+]", "", phone)
    if len(cleaned) <= 6:
        return "***"
    return f"{cleaned[:6]}****{cleaned[-3:]}"


def configure_logging() -> logging.Logger:
    logger = logging.getLogger("hellodakter")
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger


logger = configure_logging()
