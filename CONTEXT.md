# SOL VECTOR — PROJECT CONTEXT & ARCHITECTURE HANDOFF

**Author:** Tomo Popović (developed in collaboration with Google Gemini)  
**Current Version:** `v0.2.0`  
**Tech Stack:** Python 3.10+, `pygame-ce` (2D vector rasterizer & input/mixer), `numpy` (3D vector math & procedural audio synthesis)  
**License:** MIT  

---

## 1. Core Vision & Aesthetic Direction
**Sol Vector** is a cross-platform 3D wireframe space combat, flight, and orbital navigation simulation built as an original hard-sci-fi Solar System setting (2314 AD) inspired by classic 1980s/1990s vector space sims:
* Backface-culled 3D wireframe silhouettes, rotating Coriolis space stations with rectangular mail-slot docking bays, and a 3D "lollipop" scanner.
* Ship progression, station outfitting, mission-driven campaign structure, and tactical HUD clarity.
* Hard-sci-fi Solar System logistics prior to interstellar travel—focusing on reaction mass (`MASS`) management, high-efficiency fusion torch drives, and orbital transit lanes between Earth/Luna, Mars, the Asteroid Belt, and the Jovian moons.

### Key Design Rules
1. **Zero External Binary Assets:** All 3D meshes are procedural code (`engine3d.py`), all sound effects are procedurally synthesized in memory (`sound.py`), and all UI is rendered via crisp vector primitives and bold monospace fonts (`hud.py`).
2. **Original IP:** Avoid third-party franchise terms (use *Fusion Torch Drive*, *Orbital Transit Beacons*, *Solar Directorate*, *Belt Syndicates*).
3. **Configurable Resolution:** Live switching (`F11`) between `800×600`, `1024×768`, and `1280×960`.
4. **Dual Control Scheme:** Full parity between `WASD`/Arrows and Numeric Keypad, plus `Shift` fine-aim and `X` Match Target Speed.

---

## 2. Module Map (`v0.2.0`)
```text
sol_vector/
├── main.py              # Game loop, state machine, collisions, input, auto-save triggers
├── config.py            # Resolution presets, phosphor palette, base ship & AI tuning
├── engine3d.py          # Orthonormal Orientation, Rodrigues rotation, near-clipping, meshes
├── entities.py          # PlayerShip (with upgrades), CoriolisStation, JumpBuoy, Raiders, Asteroids
├── upgrades.py          # 5-track ship upgrade catalog (Lv 1–4) & derived stat calculator
├── save_system.py       # Atomic JSON save/load (~/.local/share/sol_vector/save.json)
├── solar_map.py         # 7-sector directed graph of the Solar System
├── hud.py               # Wireframe renderer, 3D radar, Nav-Compass, docked Services/Outfitting UI
├── sound.py             # Procedural 16-bit PCM synth audio via NumPy + pygame.sndarray
└── tests/
    └── test_sol_vector.py  # Automated unit tests for 3D math, combat, upgrades & save persistence
```

---

## 3. Changes Completed in `v0.2.0` (Station Outfitting & Persistence)
- [x] **Station Outfitting Terminal (`upgrades.py`, `hud.py`):** Press `TAB` while docked to switch between `[SERVICES]` and `[OUTFITTING]`.
- [x] **5 Upgrade Tracks (Levels 1–4):** Deflector Matrix (`shields`), Fusion Torch Drive (`thrusters`), Thermal Laser Sinks (`cooling`), Extended Torpedo Bay (`torpedo_bay`), and Composite Hull Plating (`hull_armor`).
- [x] **Persistent Pilot Profile (`save_system.py`):** Atomic JSON persistence in `~/.local/share/sol_vector/save.json` with auto-save on docking, purchases, and transit jumps, manual save (`S`), and reload-last-save (`Enter`) vs new-career (`Backspace`) on hull breach.
- [x] **Expanded Unit Tests (`tests/test_sol_vector.py`):** Full coverage of upgrade stat scaling, credit checks, and save/load round-trips.

---

## 4. Roadmap for Next Releases
1. **`v0.2.5` (Campaign & Map):** Mission Board at stations (4-act original Solar System campaign with briefings/debriefings), tactical radio comms bar, and 2D vector Sol System Map overlay (`G` or `F2`).
2. **`v0.3.0` (Vessel Variety & Mouse Flight):** Heavy pirate gunships, patrol corvettes, cargo haulers (escort missions), and optional virtual-joystick mouse steering.
