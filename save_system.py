# save_system.py
import json
import os
from pathlib import Path
import config
from upgrades import sanitize_upgrades
from trade import sanitize_cargo
from assets import sanitize_portrait_id, sanitize_callsign


def get_default_save_path() -> Path:
    xdg = os.environ.get("XDG_DATA_HOME")
    base = Path(xdg) if xdg else (Path.home() / ".local" / "share")
    return base / "sol_vector" / "save.json"


def save_game(player, sector_id: str, missions=None, path: Path | str | None = None) -> bool:
    save_path = Path(path) if path is not None else get_default_save_path()
    payload = {
        "version": config.VERSION,
        "sector_id": sector_id,
        "pilot_name": sanitize_callsign(getattr(player, "pilot_name", "VALKYRIE")),
        "portrait_id": sanitize_portrait_id(getattr(player, "portrait_id", "p01_valkyrie")),
        "credits": int(player.credits),
        "kills": int(player.kills),
        "trades_completed": int(getattr(player, "trades_completed", 0)),
        "hull": float(player.hull),
        "shield": float(player.shield),
        "fuel": float(player.fuel),
        "torpedoes": int(player.torpedoes),
        "upgrades": sanitize_upgrades(player.upgrades),
        "cargo": sanitize_cargo(getattr(player, "cargo", None)),
        "missions": missions.to_dict() if missions is not None else None,
    }
    try:
        save_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = save_path.with_suffix(".tmp")
        with tmp_path.open("w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        tmp_path.replace(save_path)
        return True
    except OSError:
        return False


def load_game(path: Path | str | None = None) -> dict | None:
    save_path = Path(path) if path is not None else get_default_save_path()
    if not save_path.is_file():
        return None
    try:
        with save_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict) or "sector_id" not in data:
            return None
        data["upgrades"] = sanitize_upgrades(data.get("upgrades"))
        data["cargo"] = sanitize_cargo(data.get("cargo"))
        data["pilot_name"] = sanitize_callsign(data.get("pilot_name"))
        data["portrait_id"] = sanitize_portrait_id(data.get("portrait_id"))
        return data
    except (OSError, json.JSONDecodeError, ValueError):
        return None


def delete_save(path: Path | str | None = None) -> bool:
    save_path = Path(path) if path is not None else get_default_save_path()
    try:
        if save_path.is_file():
            save_path.unlink()
        return True
    except OSError:
        return False
