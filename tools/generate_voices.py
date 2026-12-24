#!/usr/bin/env python3
"""
Generate tactical radio voice clips for Sol Vector into assets/voice/*.wav.

Usage (from project root with .venv activated):
    pip install edge-tts scipy
    python tools/generate_voices.py

Requires `ffmpeg` on PATH to decode edge-tts MP3 output to PCM WAV, then applies
a 300-3400 Hz cockpit radio bandpass filter + subtle squelch click and saves
compact 16 kHz mono 16-bit WAV files (~35-55 KB each) ready to commit to GitHub.
"""
import asyncio
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
from voice import VOICE_CUES

VOICES = {
    "computer": ("en-US-AriaNeural", "+6%", "+0Hz"),
    "command":  ("en-US-GuyNeural",  "+4%", "-4Hz"),
}


def apply_radio_filter(samples: np.ndarray, sr: int) -> np.ndarray:
    """Apply classic 300-3400 Hz cockpit radio bandpass + subtle squelch click."""
    try:
        from scipy.signal import butter, sosfilt
        sos = butter(4, [300.0, 3400.0], btype="bandpass", fs=sr, output="sos")
        filtered = sosfilt(sos, samples)
    except ImportError:
        filtered = samples

    # Soft radio overdrive / compression
    filtered = np.tanh(filtered * 1.45) * 0.78

    # Subtle radio squelch click at start & end
    rng = np.random.default_rng(42)
    click_len = int(sr * 0.025)
    click = rng.normal(0.0, 0.14, click_len) * np.hanning(click_len)
    gap = np.zeros(int(sr * 0.03), dtype=np.float64)
    out = np.concatenate([click, gap, filtered, gap, click * 0.8])
    peak = float(np.max(np.abs(out))) or 1.0
    if peak > 0.92:
        out = out * (0.92 / peak)
    return out


async def generate_all():
    try:
        import edge_tts
    except ImportError:
        print("ERROR: edge-tts is not installed. Run: pip install edge-tts scipy")
        sys.exit(1)

    if not shutil.which("ffmpeg"):
        print("ERROR: ffmpeg not found on PATH. Install via: sudo apt install ffmpeg")
        sys.exit(1)

    out_dir = PROJECT_ROOT / "assets" / "voice"
    out_dir.mkdir(parents=True, exist_ok=True)
    target_sr = 16000

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        for cue_id, meta in VOICE_CUES.items():
            voice_name, rate, pitch = VOICES[meta["speaker"]]
            mp3_path = tmp / f"{cue_id}.mp3"
            raw_wav = tmp / f"{cue_id}_raw.wav"
            final_wav = out_dir / f"{cue_id}.wav"

            print(f"Generating [{cue_id}] ({meta['speaker']}): {meta['text']}")
            comm = edge_tts.Communicate(meta["text"], voice=voice_name, rate=rate, pitch=pitch)
            await comm.save(str(mp3_path))

            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3_path), "-ac", "1", "-ar", str(target_sr), str(raw_wav)],
                check=True,
            )

            with wave.open(str(raw_wav), "rb") as wf:
                pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0

            radio = apply_radio_filter(pcm, target_sr)
            pcm_out = np.clip(radio * 32767.0, -32767, 32767).astype(np.int16)

            with wave.open(str(final_wav), "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(target_sr)
                wf.writeframes(pcm_out.tobytes())

            print(f"  -> {final_wav.relative_to(PROJECT_ROOT)} ({final_wav.stat().st_size // 1024} KB)")

    print("\nDone! All tactical radio voice clips saved in assets/voice/.")


if __name__ == "__main__":
    asyncio.run(generate_all())
