# SOL VECTOR

**Sol Vector** is a cross-platform 3D wireframe space combat, flight, and orbital navigation simulation written in Python (`pygame-ce` + `numpy`). Set in an original hard-sci-fi Solar System (2314 AD), it features zero external binary assets—all 3D meshes, HUD graphics, and 16-bit synth sound effects are generated procedurally in code.

## Key Features (`v0.2.5`)
* **Backface-Culled 3D Wireframe Engine:** Gimbal-lock-free orthonormal orientation, near-plane edge clipping, rotating Coriolis stations, octagonal transit gates, raiders, and deterministic asteroid fields.
* **Tactical Combat & Flight:** Gimbaled pulse lasers (`6.5°` assist cone), guided torpedoes with lock-on chime, Match Target Speed (`X`), Fine-Aim (`Shift`), and 3D lollipop scanner.
* **Station Terminal (`SERVICES`, `OUTFITTING`, `MISSIONS`):** Refuel/repair/rearm, upgrade 5 ship systems across 4 levels, and accept a 4-Act Solar System campaign with tactical radio comms.
* **Interactive 2D Sol System Map (`G` / `F2`):** View all 7 orbital sectors, transit fuel costs, current location, and active mission objectives.
* **Persistent Pilot Profile:** Atomic JSON auto-save in `~/.local/share/sol_vector/save.json`.
* **Live Resolution Cycling (`F11`):** `800×600`, `1024×768`, and `1280×960` with full Numeric Keypad parity.

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Running Tests

```bash
source .venv/bin/activate
PYTHONPATH=. pytest -v
```

## Building Standalone Binary & Linux Desktop Launcher

```bash
./build.sh
./install_desktop.sh
```

## Documentation
* **[MANUAL.md](MANUAL.md)** — In-universe Pilot's Field Manual & complete command reference
* **[CHANGELOG.md](CHANGELOG.md)** — Version history and release notes
* **[CONTEXT.md](CONTEXT.md)** — Architecture overview and development roadmap

## License
MIT License — Copyright (c) 2026 Tomo Popović. Developed in collaboration with Google Gemini.
