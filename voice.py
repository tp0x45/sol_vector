# voice.py
import time
from pathlib import Path
from assets import get_assets_dir

VOICE_CUES = {
    "missile_lock":     {"speaker": "computer", "text": "Warning. Missile lock.", "cooldown": 4.5, "priority": 3},
    "hull_critical":    {"speaker": "computer", "text": "Hull integrity critical.", "cooldown": 8.0, "priority": 3},
    "shields_low":      {"speaker": "computer", "text": "Shields low.", "cooldown": 8.0, "priority": 2},
    "overheat":         {"speaker": "computer", "text": "Weapon systems overheated.", "cooldown": 6.0, "priority": 2},
    "autopilot_on":     {"speaker": "computer", "text": "Autopilot engaged.", "cooldown": 4.0, "priority": 1},
    "transit_ready":    {"speaker": "computer", "text": "Transit drive ready.", "cooldown": 8.0, "priority": 1},
    "hostile_down":     {"speaker": "command",  "text": "Splash one. Hostile down.", "cooldown": 5.0, "priority": 1},
    "docking_engaged":  {"speaker": "command",  "text": "Docking clamps engaged. Welcome aboard.", "cooldown": 5.0, "priority": 2},
    "clear_launch":     {"speaker": "command",  "text": "Clear to launch. Safe flight, pilot.", "cooldown": 5.0, "priority": 2},
    "convoy_attack":    {"speaker": "command",  "text": "Mayday! Convoy under attack!", "cooldown": 9.0, "priority": 3},
    "mission_complete": {"speaker": "command",  "text": "Mission accomplished. Return to base.", "cooldown": 6.0, "priority": 3},
    "promoted":         {"speaker": "command",  "text": "Congratulations, pilot. You have been promoted.", "cooldown": 6.0, "priority": 3},
}


class VoiceBank:
    """Offline radio-voice player with cooldowns, priority handling, and graceful fallback."""
    def __init__(self, enabled: bool = True, voice_dir: Path | str | None = None):
        self.enabled = bool(enabled)
        self.voice_dir = Path(voice_dir) if voice_dir is not None else (get_assets_dir() / "voice")
        self._sounds = {}
        self._channel = None
        self._last_played = {}
        self._last_global_time = 0.0
        self._global_cooldown = 1.6
        self._mixer_ready = False
        self._load_clips()

    def _load_clips(self):
        try:
            import pygame
            if not pygame.mixer.get_init():
                return
            self._mixer_ready = True
            for cue_id in VOICE_CUES:
                for ext in (".wav", ".ogg"):
                    p = self.voice_dir / f"{cue_id}{ext}"
                    if p.is_file():
                        try:
                            self._sounds[cue_id] = pygame.mixer.Sound(str(p))
                        except pygame.error:
                            pass
                        break
        except Exception:
            self._mixer_ready = False

    @property
    def clip_count(self) -> int:
        return len(self._sounds)

    def set_enabled(self, flag: bool) -> bool:
        self.enabled = bool(flag)
        if not self.enabled and self._channel is not None:
            try:
                self._channel.stop()
            except Exception:
                pass
        return self.enabled

    def toggle(self) -> bool:
        return self.set_enabled(not self.enabled)

    def can_play(self, cue_id: str, now: float | None = None, audio_mode: str = "ALL") -> bool:
        if not self.enabled or audio_mode == "MUTE":
            return False
        if cue_id not in VOICE_CUES:
            return False
        t = time.monotonic() if now is None else now
        meta = VOICE_CUES[cue_id]
        last_cue = self._last_played.get(cue_id, -999.0)
        if (t - last_cue) < meta["cooldown"]:
            return False
        if meta["priority"] < 3 and (t - self._last_global_time) < self._global_cooldown:
            return False
        return True

    def play(self, cue_id: str, audio_mode: str = "ALL", now: float | None = None) -> bool:
        t = time.monotonic() if now is None else now
        if not self.can_play(cue_id, now=t, audio_mode=audio_mode):
            return False

        self._last_played[cue_id] = t
        self._last_global_time = t

        snd = self._sounds.get(cue_id)
        if snd is None or not self._mixer_ready:
            return False

        try:
            if self._channel is not None and self._channel.get_busy():
                if VOICE_CUES[cue_id]["priority"] < 3:
                    return False
                self._channel.stop()
            self._channel = snd.play()
            if self._channel is not None:
                self._channel.set_volume(0.88)
            return True
        except Exception:
            return False
