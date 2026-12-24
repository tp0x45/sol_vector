# sound.py
import numpy as np
import pygame

AUDIO_MODES = ("ALL", "SFX ONLY", "MUTE")


class SoundBank:
    def __init__(self, sample_rate=22050):
        self.enabled = False
        self.sample_rate = sample_rate
        self.sounds = {}
        self.mode_idx = 0  # 0=ALL, 1=SFX ONLY, 2=MUTE
        self._engine_channel = None
        self._engine_sound = None

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=sample_rate, size=-16, channels=2, buffer=512)
            self._build_sounds()
            self.enabled = True
        except pygame.error:
            self.enabled = False

    @property
    def mode(self) -> str:
        return AUDIO_MODES[self.mode_idx]

    def set_mode(self, mode_name: str) -> str:
        if mode_name in AUDIO_MODES:
            self.mode_idx = AUDIO_MODES.index(mode_name)
            if self.mode != "ALL" and self._engine_channel is not None:
                self._engine_channel.set_volume(0.0)
        return self.mode

    def cycle_mode(self) -> str:
        self.mode_idx = (self.mode_idx + 1) % len(AUDIO_MODES)
        if self.mode != "ALL" and self._engine_channel is not None:
            self._engine_channel.set_volume(0.0)
        return self.mode

    def _to_sound(self, mono: np.ndarray) -> pygame.mixer.Sound:
        mono = np.clip(mono, -1.0, 1.0)
        pcm = (mono * 32767.0).astype(np.int16)
        stereo = np.column_stack((pcm, pcm))
        return pygame.sndarray.make_sound(stereo)

    def _build_sounds(self):
        sr = self.sample_rate
        rng = np.random.default_rng(7)

        # Cockpit-simulated laser pulse (crisp tactical synth)
        t = np.linspace(0, 0.11, int(sr * 0.11), endpoint=False)
        freq = np.linspace(920.0, 240.0, len(t))
        wave = np.sin(2.0 * np.pi * np.cumsum(freq) / sr) * np.exp(-t * 23.0) * 0.32
        self.sounds["laser"] = self._to_sound(wave)

        # Torpedo launch (hull vibration thump + ignition sweep)
        t = np.linspace(0, 0.34, int(sr * 0.34), endpoint=False)
        noise = rng.normal(0, 1, len(t))
        sweep = np.sin(2.0 * np.pi * np.linspace(190.0, 62.0, len(t)) * t)
        wave = (noise * 0.18 + sweep * 0.52) * np.exp(-t * 6.2) * 0.48
        self.sounds["torpedo"] = self._to_sound(wave)

        # Tactical hit confirmation ping
        t = np.linspace(0, 0.085, int(sr * 0.085), endpoint=False)
        wave = (np.sin(2.0 * np.pi * 1320.0 * t) + 0.45 * np.sin(2.0 * np.pi * 1980.0 * t)) * np.exp(-t * 36.0) * 0.30
        self.sounds["hit"] = self._to_sound(wave)

        # Muffled vacuum/hull-conducted explosion
        t = np.linspace(0, 0.58, int(sr * 0.58), endpoint=False)
        noise = rng.normal(0, 1, len(t))
        rumble = np.sin(2.0 * np.pi * 54.0 * t) + 0.4 * np.sin(2.0 * np.pi * 88.0 * t)
        wave = (noise * 0.32 + rumble * 0.60) * np.exp(-t * 5.0) * 0.62
        self.sounds["explosion"] = self._to_sound(wave)

        # Shield / hull impact thud
        t = np.linspace(0, 0.19, int(sr * 0.19), endpoint=False)
        wave = (
            np.sin(2.0 * np.pi * np.linspace(380.0, 95.0, len(t)) * t) * 0.7
            + np.sin(2.0 * np.pi * 65.0 * t) * 0.3
        ) * np.exp(-t * 13.0) * 0.42
        self.sounds["shield_hit"] = self._to_sound(wave)

        # Torpedo lock chime
        t = np.linspace(0, 0.14, int(sr * 0.14), endpoint=False)
        wave = (np.sin(2.0 * np.pi * 1046.0 * t) + 0.4 * np.sin(2.0 * np.pi * 1568.0 * t)) * np.exp(-t * 18.0) * 0.28
        self.sounds["lock"] = self._to_sound(wave)

        # UI click
        t = np.linspace(0, 0.045, int(sr * 0.045), endpoint=False)
        wave = np.sin(2.0 * np.pi * 880.0 * t) * np.exp(-t * 60.0) * 0.22
        self.sounds["ui"] = self._to_sound(wave)

        # Docking clamps
        t = np.linspace(0, 0.28, int(sr * 0.28), endpoint=False)
        wave = (np.sin(2.0 * np.pi * 320.0 * t) + np.sin(2.0 * np.pi * 480.0 * t)) * np.exp(-t * 8.0) * 0.28
        self.sounds["dock"] = self._to_sound(wave)

        # Transit jump harmonic sweep
        t = np.linspace(0, 0.75, int(sr * 0.75), endpoint=False)
        freq = np.linspace(120.0, 760.0, len(t))
        wave = np.sin(2.0 * np.pi * np.cumsum(freq) / sr) * np.sin(np.pi * t / 0.75) * 0.38
        self.sounds["jump"] = self._to_sound(wave)

        # Subtle low-frequency hull-conducted fusion torch hum (seamless 1.0s loop)
        t = np.linspace(0, 1.0, sr, endpoint=False)
        hum = (
            0.58 * np.sin(2.0 * np.pi * 52.0 * t)
            + 0.28 * np.sin(2.0 * np.pi * 104.0 * t)
            + 0.14 * np.sin(2.0 * np.pi * 156.0 * t)
        ) * 0.14
        self._engine_sound = self._to_sound(hum)

    def play(self, name: str):
        if not self.enabled or self.mode == "MUTE":
            return
        snd = self.sounds.get(name)
        if snd is not None:
            snd.play()

    def update_engine_hum(self, throttle: float, afterburner: bool, active: bool):
        if not self.enabled or self._engine_sound is None:
            return
        if self.mode != "ALL" or not active or throttle <= 0.02:
            if self._engine_channel is not None:
                self._engine_channel.set_volume(0.0)
            return

        if self._engine_channel is None or not self._engine_channel.get_busy():
            self._engine_channel = self._engine_sound.play(loops=-1)

        if self._engine_channel is not None:
            vol = min(1.0, 0.10 + throttle * 0.42 + (0.32 if afterburner else 0.0))
            self._engine_channel.set_volume(vol)
