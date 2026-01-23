import logging
from typing import Any


def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    return logging.getLogger(__name__)


def format_error_message(error: Exception) -> str:
    error_type = type(error).__name__
    error_msg = str(error)
    return f"{error_type}: {error_msg}"


def validate_score(score: Any) -> bool:
    try:
        float(score)
        return True
    except (ValueError, TypeError):
        return False
