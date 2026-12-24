# SOL VECTOR

**Sol Vector** is a cross-platform 3D wireframe space combat, flight, trading, and orbital navigation simulation written in Python (`pygame-ce` + `numpy`). Set in the original **Solar Confederation Era (2482 AD)**, it features zero external binary assets—all 3D meshes, HUD graphics, and 16-bit synth sound effects are generated procedurally in code.

## Inspirations
Sol Vector is an original love letter to classic space-flight simulations and grand science fiction, drawing inspiration from:
* ***Elite* (1984):** Backface-culled wireframe vessels, rotating Coriolis stations, and the 3D lollipop scanner.
* ***Wing Commander* (1990):** Tactical HUD clarity, campaign briefings, and ship progression.
* ***Star Wars*, *The Expanse*, and *Foundation*:** Interplanetary orbital logistics, hard-sci-fi frontier politics, and high-stakes starfighter dogfights.

## Key Features (`v0.8.4`)
* **Illustrated Intro & Mission Briefings (90s Sci-Fi Style):** Dedicated painted artwork for all 4 Intro slides, all 5 campaign operations (Ceres, Vesta, Eros, Mars, Europa), and local Convoy Escort/Bounty contracts (~450 KB total optimized).
* **Pilot Profile Creation & Custom Artwork:** Illustrated sci-fi cover art (toggleable with `[B]`) and a 6-pilot portrait roster (male & female characters) with custom callsign entry saved to `save.json` and displayed inside the Station Terminal.
* **Stylized Startup Screen & Animated Intro Mode (`[I]`):** Live 3D orbital title screen with rotating corvette hologram plus a 4-slide animated briefing explaining the 2482 AD setting, combat, docking, and interplanetary **Transit Jumps**.
* **Upgraded Station Terminal:** Retro hangar bezel with live rotating 3D hull hologram and 4 tabs (`SERVICES`, `OUTFITTING`, `MARKET`, `MISSIONS`).
* **Dual 3D Render Mode (`F5`) & Sector Planets:** Switch live between **Classic Wireframe** and **Solid Flat-Shaded 3D** with solar directional lighting, plus rotating background planets & moons (Luna, Mars, Ceres, Vesta, Eros, Jupiter) in every sector.
* **Classic Retro Feel & Accessible Controls:** Preserves the *Elite*-inspired 3D lollipop radar and full Keyboard/Numpad parity alongside optional Cursor-Follow Mouse Flight (`F3` / `F4`).
* **4-Act Campaign, Boss Flagship & Dynamic Contracts:** 5 story operations culminating with the `CS-TYPHON` Command Frigate at Europa, plus repeatable Convoy Escort & Gunship Bounty contracts and Countermeasure Flares (`V`).
* **Cockpit Space Audio (`F6`) & Transit-Tunnel Jump Animation:** 3-step audio mode (`ALL / SFX ONLY / MUTE`) with hull-conducted synth vibrations and an octagonal vector transit-tunnel sequence when jumping between sectors (`J`).
* **Pilot Ranks & Persistent Settings (`settings.json`):** Progress through 6 career ranks (*Cadet → Sol Vector Ace*) tracked across combat, trading, and missions, while resolution (`F11`), 3D render mode (`F5`), mouse Y-axis (`F4`), and audio mode (`F6`) save automatically.
* **Interactive 2D Sol Map (`G` / `F2`) & Auto-Save:** 7 real-world Solar System sectors with atomic JSON persistence (`~/.local/share/sol_vector/save.json`).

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
* **[MANUAL.md](MANUAL.md)** — Illustrated Pilot's Field Manual (2482 AD Lore, Vessel Chart, Astronomical Map & Command Reference)
* **[CHANGELOG.md](CHANGELOG.md)** — Version history and release notes
* **[CONTEXT.md](CONTEXT.md)** — Architecture overview and development roadmap

## License
MIT License — Copyright (c) 2026 Tomo Popović. Developed in collaboration with Google Gemini.
