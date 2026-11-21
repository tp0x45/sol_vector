# sound.py
import numpy as np
import pygame


class SoundBank:
    def __init__(self):
        self.enabled = False
        self.sample_rate = 44100
        self.sounds = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=self.sample_rate, size=-16, channels=2, buffer=512)
            self.enabled = True
            self._build_all()
        except pygame.error:
            self.enabled = False

    def _to_sound(self, mono: np.ndarray, volume: float = 0.35) -> pygame.mixer.Sound:
        mono = np.clip(mono * volume, -1.0, 1.0)
        samples = (mono * 32767).astype(np.int16)
        stereo = np.column_stack((samples, samples))
        return pygame.sndarray.make_sound(stereo)

    def _build_all(self):
        sr = self.sample_rate
        rng = np.random.default_rng(7)

        # 1. Pulse Laser
        t = np.linspace(0, 0.11, int(sr * 0.11), endpoint=False)
        freq = 1150.0 * np.exp(-16.0 * t) + 180.0
        phase = 2.0 * np.pi * np.cumsum(freq) / sr
        env = np.exp(-22.0 * t)
        wave = (0.65 * np.sin(phase) + 0.35 * np.sign(np.sin(phase))) * env
        self.sounds["laser"] = self._to_sound(wave, 0.22)

        # 2. Torpedo Launch
        t = np.linspace(0, 0.42, int(sr * 0.42), endpoint=False)
        noise = np.convolve(rng.normal(0, 1, size=len(t)), np.ones(18) / 18.0, mode="same")
        thump = np.sin(2.0 * np.pi * (110.0 * np.exp(-6.0 * t) + 42.0) * t)
        env = np.sin(np.pi * np.minimum(t / 0.42, 1.0)) * np.exp(-3.5 * t)
        self.sounds["torpedo"] = self._to_sound((0.6 * noise + 0.4 * thump) * env, 0.35)

        # 3. Enemy Hit Ping
        t = np.linspace(0, 0.08, int(sr * 0.08), endpoint=False)
        ping = np.sin(2.0 * np.pi * 1480.0 * t) + 0.5 * np.sin(2.0 * np.pi * 2220.0 * t)
        self.sounds["hit"] = self._to_sound(ping * np.exp(-35.0 * t), 0.25)

        # 4. Explosion
        t = np.linspace(0, 0.65, int(sr * 0.65), endpoint=False)
        rumble = np.convolve(rng.normal(0, 1, size=len(t)), np.ones(45) / 45.0, mode="same") * 3.5
        sub = np.sin(2.0 * np.pi * (65.0 * np.exp(-3.0 * t) + 25.0) * t)
        self.sounds["explosion"] = self._to_sound((0.75 * rumble + 0.25 * sub) * np.exp(-4.8 * t), 0.42)

        # 5. Shield Impact
        t = np.linspace(0, 0.16, int(sr * 0.16), endpoint=False)
        buzz = np.sin(2.0 * np.pi * 140.0 * t) * np.sin(2.0 * np.pi * 32.0 * t)
        self.sounds["shield_hit"] = self._to_sound(buzz * np.exp(-14.0 * t), 0.32)

        # 6. Torpedo Lock Chime
        t1 = np.linspace(0, 0.07, int(sr * 0.07), endpoint=False)
        t2 = np.linspace(0, 0.11, int(sr * 0.11), endpoint=False)
        c1 = np.sin(2.0 * np.pi * 880.0 * t1) * np.exp(-15.0 * t1)
        c2 = np.sin(2.0 * np.pi * 1320.0 * t2) * np.exp(-12.0 * t2)
        self.sounds["lock"] = self._to_sound(np.concatenate([c1, c2]), 0.24)

        # 7. UI / Nav Click
        t = np.linspace(0, 0.035, int(sr * 0.035), endpoint=False)
        self.sounds["ui"] = self._to_sound(np.sin(2.0 * np.pi * 760.0 * t) * np.exp(-45.0 * t), 0.16)

        # 8. Docking Clamps Chord
        t = np.linspace(0, 0.35, int(sr * 0.35), endpoint=False)
        chord = (
            np.sin(2.0 * np.pi * 220.0 * t)
            + 0.6 * np.sin(2.0 * np.pi * 330.0 * t)
            + 0.4 * np.sin(2.0 * np.pi * 440.0 * t)
        )
        self.sounds["dock"] = self._to_sound(chord * np.exp(-6.5 * t), 0.28)

        # 9. Jump Gate Transit Sweep
        t = np.linspace(0, 0.85, int(sr * 0.85), endpoint=False)
        sweep_freq = 140.0 + 780.0 * (t / 0.85) ** 2
        sweep_phase = 2.0 * np.pi * np.cumsum(sweep_freq) / sr
        env = np.sin(np.pi * (t / 0.85))
        self.sounds["jump"] = self._to_sound(np.sin(sweep_phase) * env, 0.32)

    def play(self, name: str):
        if self.enabled and name in self.sounds:
            self.sounds[name].play()
