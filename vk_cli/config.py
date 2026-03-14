"""Конфигурация: путь к файлу с токеном и загрузка/сохранение."""

import json
import os
from pathlib import Path

CONFIG_DIR = Path(os.environ.get("XDG_CONFIG_HOME", os.path.expanduser("~/.config"))) / "vk-cli"
CONFIG_FILE = CONFIG_DIR / "config.json"


def ensure_config_dir() -> Path:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    return CONFIG_DIR


def load_config() -> dict:
    if not CONFIG_FILE.exists():
        return {}
    try:
        with open(CONFIG_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {}


def save_config(data: dict) -> None:
    ensure_config_dir()
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def get_token() -> str | None:
    """Токен: сначала из env VK_TOKEN, иначе из config.json."""
    token = os.environ.get("VK_TOKEN", "").strip()
    if token:
        return token
    cfg = load_config()
    return cfg.get("access_token") or None


def set_token(token: str) -> None:
    cfg = load_config()
    cfg["access_token"] = token
    save_config(cfg)
