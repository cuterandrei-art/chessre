"""Configurare centralizata a logging-ului."""
from __future__ import annotations

import logging
import os

_CONFIGURED = False


def get_logger(name: str = "autoart") -> logging.Logger:
    global _CONFIGURED
    if not _CONFIGURED:
        level = os.environ.get("AUTOART_LOG_LEVEL", "INFO").upper()
        logging.basicConfig(
            level=getattr(logging, level, logging.INFO),
            format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        )
        _CONFIGURED = True
    return logging.getLogger(name)
