# sound.py
import numpy as np
import pygame


class SoundBank:
    def __init__(self, sample_rate=22050):
        self.enabled = False
        self.sample_rate = sample_rate
        self.sounds = {}
        self._engine_channel = None
        self._engine_sound = None

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=sample_rate, size=-16, channels=2, buffer=512)
            self._build_sounds()
            self.enabled = True
        except pygame.error:
            self.enabled = False

    def _to_sound(self, mono: np.ndarray) -> pygame.mixer.Sound:
        mono = np.clip(mono, -1.0, 1.0)
        pcm = (mono * 32767.0).astype(np.int16)
        stereo = np.column_stack((pcm, pcm))
        return pygame.sndarray.make_sound(stereo)

    def _build_sounds(self):
        sr = self.sample_rate
        rng = np.random.default_rng(7)

        # Laser pulse
        t = np.linspace(0, 0.11, int(sr * 0.11), endpoint=False)
        freq = np.linspace(980.0, 260.0, len(t))
        wave = np.sin(2.0 * np.pi * np.cumsum(freq) / sr) * np.exp(-t * 22.0) * 0.35
        self.sounds["laser"] = self._to_sound(wave)

        # Torpedo launch
        t = np.linspace(0, 0.32, int(sr * 0.32), endpoint=False)
        noise = rng.normal(0, 1, len(t))
        sweep = np.sin(2.0 * np.pi * np.linspace(220.0, 75.0, len(t)) * t)
        wave = (noise * 0.25 + sweep * 0.45) * np.exp(-t * 6.5) * 0.5
        self.sounds["torpedo"] = self._to_sound(wave)

        # Metallic hit ping
        t = np.linspace(0, 0.09, int(sr * 0.09), endpoint=False)
        wave = (np.sin(2.0 * np.pi * 1350.0 * t) + 0.5 * np.sin(2.0 * np.pi * 2020.0 * t)) * np.exp(-t * 34.0) * 0.32
        self.sounds["hit"] = self._to_sound(wave)

        # Explosion
        t = np.linspace(0, 0.55, int(sr * 0.55), endpoint=False)
        noise = rng.normal(0, 1, len(t))
        rumble = np.sin(2.0 * np.pi * 62.0 * t)
        wave = (noise * 0.55 + rumble * 0.45) * np.exp(-t * 5.2) * 0.65
        self.sounds["explosion"] = self._to_sound(wave)

        # Shield hit
        t = np.linspace(0, 0.18, int(sr * 0.18), endpoint=False)
        wave = np.sin(2.0 * np.pi * np.linspace(480.0, 140.0, len(t)) * t) * np.exp(-t * 14.0) * 0.42
        self.sounds["shield_hit"] = self._to_sound(wave)

        # Torpedo lock chime
        t = np.linspace(0, 0.14, int(sr * 0.14), endpoint=False)
        wave = (np.sin(2.0 * np.pi * 1046.0 * t) + 0.4 * np.sin(2.0 * np.pi * 1568.0 * t)) * np.exp(-t * 18.0) * 0.30
        self.sounds["lock"] = self._to_sound(wave)

        # UI click
        t = np.linspace(0, 0.045, int(sr * 0.045), endpoint=False)
        wave = np.sin(2.0 * np.pi * 880.0 * t) * np.exp(-t * 60.0) * 0.25
        self.sounds["ui"] = self._to_sound(wave)

        # Docking clamps
        t = np.linspace(0, 0.28, int(sr * 0.28), endpoint=False)
        wave = (np.sin(2.0 * np.pi * 320.0 * t) + np.sin(2.0 * np.pi * 480.0 * t)) * np.exp(-t * 8.0) * 0.30
        self.sounds["dock"] = self._to_sound(wave)

        # Transit jump
        t = np.linspace(0, 0.65, int(sr * 0.65), endpoint=False)
        freq = np.linspace(140.0, 820.0, len(t))
        wave = np.sin(2.0 * np.pi * np.cumsum(freq) / sr) * np.sin(np.pi * t / 0.65) * 0.40
        self.sounds["jump"] = self._to_sound(wave)

        # Looping low-frequency fusion torch engine hum (seamless 1.0s loop)
        t = np.linspace(0, 1.0, sr, endpoint=False)
        hum = (
            0.55 * np.sin(2.0 * np.pi * 55.0 * t)
            + 0.30 * np.sin(2.0 * np.pi * 110.0 * t)
            + 0.15 * np.sin(2.0 * np.pi * 165.0 * t)
        ) * 0.16
        self._engine_sound = self._to_sound(hum)

    def play(self, name: str):
        if not self.enabled:
            return
        snd = self.sounds.get(name)
        if snd is not None:
            snd.play()

    def update_engine_hum(self, throttle: float, afterburner: bool, active: bool):
        if not self.enabled or self._engine_sound is None:
            return
        if not active or throttle <= 0.02:
            if self._engine_channel is not None:
                self._engine_channel.set_volume(0.0)
            return

        if self._engine_channel is None or not self._engine_channel.get_busy():
            self._engine_channel = self._engine_sound.play(loops=-1)

        if self._engine_channel is not None:
            vol = min(1.0, 0.12 + throttle * 0.45 + (0.35 if afterburner else 0.0))
            self._engine_channel.set_volume(vol)
