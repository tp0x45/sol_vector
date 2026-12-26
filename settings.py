# settings.py
import json
import os
from pathlib import Path
import config

VALID_AUDIO_MODES = ("ALL", "SFX ONLY", "MUTE")


def get_settings_path() -> Path:
    base = Path.home() / ".local" / "share" / "sol_vector"
    return base / "settings.json"


def default_settings() -> dict:
    return {
        "res_idx": config.DEFAULT_RES_INDEX,
        "solid_mode": False,
        "mouse_invert_y": False,
        "audio_mode": "ALL",
        "voice_enabled": True,
        "difficulty": config.DEFAULT_DIFFICULTY,
    }


def sanitize_settings(data: dict | None) -> dict:
    out = default_settings()
    if not isinstance(data, dict):
        return out

    res_idx = data.get("res_idx")
    if isinstance(res_idx, int) and not isinstance(res_idx, bool) and 0 <= res_idx < len(config.RESOLUTIONS):
        out["res_idx"] = res_idx

    if isinstance(data.get("solid_mode"), bool):
        out["solid_mode"] = data["solid_mode"]

    if isinstance(data.get("mouse_invert_y"), bool):
        out["mouse_invert_y"] = data["mouse_invert_y"]

    audio_mode = data.get("audio_mode")
    if isinstance(audio_mode, str) and audio_mode in VALID_AUDIO_MODES:
        out["audio_mode"] = audio_mode

    if isinstance(data.get("voice_enabled"), bool):
        out["voice_enabled"] = data["voice_enabled"]

    diff = data.get("difficulty")
    if isinstance(diff, str) and diff in config.DIFFICULTY_ORDER:
        out["difficulty"] = diff

    return out


def load_settings(path: Path | None = None) -> dict:
    p = Path(path) if path is not None else get_settings_path()
    if not p.is_file():
        return default_settings()
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
        return sanitize_settings(raw)
    except Exception:
        return default_settings()


def save_settings(data: dict, path: Path | None = None) -> bool:
    p = Path(path) if path is not None else get_settings_path()
    clean = sanitize_settings(data)
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(clean, indent=2), encoding="utf-8")
        os.replace(tmp, p)
        return True
    except Exception:
        return False
