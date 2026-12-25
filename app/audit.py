"""Structured, machine-readable audit logging."""

import json
import logging
from datetime import datetime, timezone
from typing import Any


def configure_logging() -> logging.Logger:
    logger = logging.getLogger("safe_agent")
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        logger.propagate = False
    return logger


logger = configure_logging()


def audit(event: str, **fields: Any) -> None:
    """Emit a single JSON object; never log database contents or secrets."""
    payload = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event": event,
        **fields,
    }
    logger.info(json.dumps(payload, default=str, sort_keys=True))
