# settings.py
import json
import os
from pathlib import Path
import config

VALID_AUDIO_MODES = ("ALL", "SFX ONLY", "MUTE")


def get_default_settings_path() -> Path:
    xdg = os.environ.get("XDG_DATA_HOME")
    base = Path(xdg) if xdg else (Path.home() / ".local" / "share")
    return base / "sol_vector" / "settings.json"


def default_settings() -> dict:
    return {
        "res_idx": config.DEFAULT_RES_INDEX,
        "solid_mode": False,
        "mouse_invert_y": False,
        "audio_mode": "ALL",
        "voice_enabled": True,
    }


def sanitize_settings(raw: dict | None) -> dict:
    base = default_settings()
    if not isinstance(raw, dict):
        return base

    res_idx = raw.get("res_idx", base["res_idx"])
    if isinstance(res_idx, int) and 0 <= res_idx < len(config.RESOLUTIONS):
        base["res_idx"] = res_idx

    if isinstance(raw.get("solid_mode"), bool):
        base["solid_mode"] = raw["solid_mode"]

    if isinstance(raw.get("mouse_invert_y"), bool):
        base["mouse_invert_y"] = raw["mouse_invert_y"]

    audio_mode = raw.get("audio_mode")
    if isinstance(audio_mode, str) and audio_mode in VALID_AUDIO_MODES:
        base["audio_mode"] = audio_mode

    if isinstance(raw.get("voice_enabled"), bool):
        base["voice_enabled"] = raw["voice_enabled"]

    return base


def load_settings(path: Path | str | None = None) -> dict:
    settings_path = Path(path) if path is not None else get_default_settings_path()
    if not settings_path.is_file():
        return default_settings()
    try:
        with settings_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        return sanitize_settings(data)
    except (OSError, json.JSONDecodeError, ValueError):
        return default_settings()


def save_settings(settings_dict: dict, path: Path | str | None = None) -> bool:
    settings_path = Path(path) if path is not None else get_default_settings_path()
    payload = sanitize_settings(settings_dict)
    try:
        settings_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = settings_path.with_suffix(".tmp")
        with tmp_path.open("w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        tmp_path.replace(settings_path)
        return True
    except OSError:
        return False
