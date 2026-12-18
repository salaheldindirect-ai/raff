"""Configuration and persistent user settings for Raff (رفّ المحفوظات)."""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(
    os.environ.get("RAFF_DATA_DIR")
    or os.environ.get("SAVEVAULT_DATA_DIR")
    or str(ROOT_DIR / "data")
)
_LEGACY_DB = DATA_DIR / "savevault.db"
_DEFAULT_DB = DATA_DIR / "raff.db"
DB_PATH = Path(
    os.environ.get("RAFF_DB_PATH")
    or os.environ.get("SAVEVAULT_DB_PATH")
    or str(_LEGACY_DB if (_LEGACY_DB.exists() and not _DEFAULT_DB.exists()) else _DEFAULT_DB)
)
MEDIA_DIR = Path(
    os.environ.get("RAFF_MEDIA_DIR")
    or os.environ.get("SAVEVAULT_MEDIA_DIR")
    or str(ROOT_DIR / "media")
)
FRONTEND_DIR = ROOT_DIR / "frontend"
SETTINGS_PATH = DATA_DIR / "settings.json"

DEFAULT_SETTINGS: dict[str, Any] = {
    "ai_mode": "search",  # "agent" | "ollama" | "search"
    "agent_cli": "auto",  # "auto" | "claude" | "codex" | "opencode" | "gemini"
    "ollama_url": "http://localhost:11434",
    "ollama_model": "llama3.1:8b",
    "whisper_model": "small",
    "download_video_default": False,
    "rate_limit_delay_min": 5.0,
    "rate_limit_delay_max": 10.0,
}


def ensure_dirs() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)


def load_settings() -> dict[str, Any]:
    ensure_dirs()
    settings = dict(DEFAULT_SETTINGS)
    if SETTINGS_PATH.exists():
        try:
            saved = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                settings.update(saved)
        except (OSError, json.JSONDecodeError):
            pass
    return settings


def save_settings(updates: dict[str, Any]) -> dict[str, Any]:
    current = load_settings()
    for k, v in updates.items():
        if k in DEFAULT_SETTINGS:
            current[k] = v
    SETTINGS_PATH.write_text(
        json.dumps(current, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return current


def detect_available_clis() -> dict[str, bool]:
    return {
        "claude": shutil.which("claude") is not None,
        "codex": shutil.which("codex") is not None,
        "opencode": shutil.which("opencode") is not None,
        "gemini": shutil.which("gemini") is not None,
        "ollama": shutil.which("ollama") is not None,
    }
