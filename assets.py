# assets.py
import os
import sys
from pathlib import Path

PILOT_ROSTER = [
    {"id": "p01_valkyrie", "default_callsign": "VALKYRIE", "file": "portraits/p01_valkyrie.png"},
    {"id": "p02_vortex",   "default_callsign": "VORTEX",   "file": "portraits/p02_vortex.png"},
    {"id": "p03_phoenix",  "default_callsign": "PHOENIX",  "file": "portraits/p03_phoenix.png"},
    {"id": "p04_falcon",   "default_callsign": "FALCON",   "file": "portraits/p04_falcon.png"},
    {"id": "p05_spectre",  "default_callsign": "SPECTRE",  "file": "portraits/p05_spectre.png"},
    {"id": "p06_blade",    "default_callsign": "BLADE",    "file": "portraits/p06_blade.png"},
]

PORTRAIT_IDS = [p["id"] for p in PILOT_ROSTER]
TITLE_BACKDROPS = ["title_2.jpg", "title_1.jpg"]


def get_assets_dir() -> Path:
    if hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / "assets"
    return Path(__file__).resolve().parent / "assets"


def sanitize_portrait_id(pid: str | None) -> str:
    if isinstance(pid, str) and pid in PORTRAIT_IDS:
        return pid
    return PORTRAIT_IDS[0]


def sanitize_callsign(name: str | None) -> str:
    if not isinstance(name, str):
        return "VALKYRIE"
    cleaned = "".join(ch for ch in name.upper().strip() if ch.isalnum() or ch in (" ", "-", "_"))
    cleaned = cleaned[:14].strip()
    return cleaned if cleaned else "VALKYRIE"


class AssetManager:
    """Lazy-loading, scaled image cache with graceful fallback when assets are absent."""
    def __init__(self):
        self.base_dir = get_assets_dir()
        self._raw_cache = {}
        self._scaled_cache = {}

    def _load_raw(self, rel_path: str):
        if rel_path in self._raw_cache:
            return self._raw_cache[rel_path]
        full = self.base_dir / rel_path
        if not full.is_file():
            self._raw_cache[rel_path] = None
            return None
        try:
            import pygame
            surf = pygame.image.load(str(full))
            if pygame.display.get_surface() is not None:
                surf = surf.convert_alpha() if rel_path.endswith(".png") else surf.convert()
            self._raw_cache[rel_path] = surf
            return surf
        except Exception:
            self._raw_cache[rel_path] = None
            return None

    def get_scaled(self, rel_path: str, size: tuple[int, int]):
        key = (rel_path, size)
        if key in self._scaled_cache:
            return self._scaled_cache[key]
        raw = self._load_raw(rel_path)
        if raw is None:
            self._scaled_cache[key] = None
            return None
        import pygame
        scaled = pygame.transform.smoothscale(raw, size)
        self._scaled_cache[key] = scaled
        return scaled

    def get_portrait(self, portrait_id: str, size: tuple[int, int]):
        pid = sanitize_portrait_id(portrait_id)
        entry = next(p for p in PILOT_ROSTER if p["id"] == pid)
        return self.get_scaled(entry["file"], size)

    def get_title_backdrop(self, index: int, size: tuple[int, int]):
        rel = TITLE_BACKDROPS[index % len(TITLE_BACKDROPS)]
        return self.get_scaled(rel, size)
