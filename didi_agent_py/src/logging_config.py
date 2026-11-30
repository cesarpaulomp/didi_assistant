"""Structured single-line JSON logging for didi_agent_py."""
from __future__ import annotations

import json
import logging
import sys
from typing import Any

logger = logging.getLogger("didi")

EVENT_PREFIX = "event="


def configure_logging(level: int = logging.INFO) -> None:
    """Send structured logs to stderr; keep print() output untouched."""
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.handlers.clear()
    logger.addHandler(handler)
    logger.setLevel(level)
    logger.propagate = False


def log_event(event: str, **fields: Any) -> None:
    """Log one event as a single line of JSON: `event="name" {json}`."""
    logger.info(EVENT_PREFIX + event + " " + json.dumps(fields, ensure_ascii=False, default=str))
