# SOL VECTOR

**Sol Vector** is a cross-platform 3D wireframe space combat, flight, trading, and orbital navigation simulation written in Python (`pygame-ce` + `numpy`). Set in an original hard-sci-fi Solar System (2314 AD), it features zero external binary assets—all 3D meshes, HUD graphics, and 16-bit synth sound effects are generated procedurally in code.

## Key Features (`v0.5.0`)
* **Depth-Dimmed 3D Wireframe Engine:** Gimbal-lock-free orthonormal orientation, near-plane edge clipping, distance-based brightness attenuation, Coriolis stations, transit gates, deterministic asteroid fields, and 4 vessel classes (*Belt Raider*, *Syndicate Gunship*, *Cargo Hauler*, *Patrol Corvette*).
* **4-Act Campaign & Dynamic Side Contracts:** Play through a 5-operation Solar System story campaign **plus repeatable local Escort Convoy & Gunship Bounty contracts** at every orbital hub.
* **Station Terminal (`SERVICES`, `OUTFITTING`, `MARKET`, `MISSIONS`):** Service your ship, upgrade **6 systems** (including *Expanded Cargo Bay* up to `24t`) across 4 levels, and trade 4 regional commodities.
* **Intuitive Mouse Flight (`F3`) & Invert-Y (`F4`):** Cursor-follow steering by default with deadzone ring and smooth quadratic curve, plus full Keyboard & Numeric Keypad parity.
* **Title Screen, 2D Sol Map (`G` / `F2`) & Auto-Save:** Animated 3D launch screen and atomic JSON persistence (`~/.local/share/sol_vector/save.json`).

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
* **[MANUAL.md](MANUAL.md)** — Illustrated Pilot's Field Manual (Lore, Vessel Recognition Chart & Command Reference)
* **[CHANGELOG.md](CHANGELOG.md)** — Version history and release notes
* **[CONTEXT.md](CONTEXT.md)** — Architecture overview and development roadmap

## License
MIT License — Copyright (c) 2026 Tomo Popović. Developed in collaboration with Google Gemini.
