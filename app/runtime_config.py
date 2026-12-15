"""Centralised filesystem and process-local runtime settings.

This module intentionally contains only non-secret configuration defaults.
Secrets and provider credentials remain read at their point of use.
"""
from __future__ import annotations

import os
import threading
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

_TRANSLATION_MODELS: dict = {}
_TRANSLATION_MODEL_LOCK = threading.Lock()

_ACCOUNT_DB = Path(
    os.getenv("BHARATLEGAL_DB_PATH", str(BASE / "bharatlegal.sqlite3"))
)

_PERSISTENT_DATA_DIR = Path("/app/data")
