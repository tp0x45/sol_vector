# SOL VECTOR — PROJECT CONTEXT & ARCHITECTURE HANDOFF

**Author:** Tomo Popović (developed in collaboration with Google Gemini)  
**Current Version:** `v0.2.5`  
**Tech Stack:** Python 3.10+, `pygame-ce` (2D vector rasterizer & input/mixer), `numpy` (3D vector math & procedural audio synthesis)  
**License:** MIT  

---

## 1. Core Vision & Aesthetic Direction
**Sol Vector** is a cross-platform 3D wireframe space combat, flight, and orbital navigation simulation built as an original hard-sci-fi Solar System setting (2314 AD) with zero external binary assets.

### Key Design Rules
1. **Zero External Binary Assets:** All 3D meshes (`engine3d.py`), sound effects (`sound.py`), and vector UI (`hud.py`) are procedural code.
2. **Original IP:** Avoid third-party franchise terms (use *Fusion Torch Drive*, *Orbital Transit Beacons*, *Solar Directorate*, *Belt Syndicates*).
3. **Companion Docs Per Release:** Every version updates `README.md`, `MANUAL.md`, `CHANGELOG.md`, and `CONTEXT.md`.

---

## 2. Module Map (`v0.2.5`)
```text
sol_vector/
├── main.py              # Game loop, state machine, collisions, input, comms & auto-save
├── config.py            # Resolution presets, phosphor palette, base ship & AI tuning
├── engine3d.py          # Orthonormal Orientation, Rodrigues rotation, near-clipping, meshes
├── entities.py          # PlayerShip (with upgrades), CoriolisStation, JumpBuoy, Raiders, Asteroids
├── upgrades.py          # 5-track ship upgrade catalog (Lv 1–4) & derived stat calculator
├── missions.py          # 4-Act campaign (5 operations) & MissionManager state/serialization
├── save_system.py       # Atomic JSON save/load (~/.local/share/sol_vector/save.json)
├── solar_map.py         # 7-sector directed graph of the Solar System
├── hud.py               # Wireframe renderer, 3D radar, Sol System 2D map, Station Terminal UI
├── sound.py             # Procedural 16-bit PCM synth audio via NumPy + pygame.sndarray
└── tests/
    └── test_sol_vector.py  # Automated unit tests (3D math, combat, upgrades, missions, save/load)
```

---

## 3. Completed in `v0.2.5` (Campaign, Comms & Sol System Map)
- [x] **4-Act Original Campaign (`missions.py`):** 5 connected operations across Ceres, Vesta, Eros, Mars, and Europa.
- [x] **Station `[ MISSIONS ]` Tab:** Accept contracts, claim rewards, or abort missions while docked.
- [x] **Interactive 2D Sol System Map (`G` / `F2`):** Displays all 7 sectors, links, `MASS` costs, `[YOU]`, and `[OBJ]`.
- [x] **Tactical Radio Comms Bar:** Live top-center HUD dispatches.
- [x] **Save Integration:** Campaign progress saved in `save.json` (backwards-compatible with `v0.2.0`).

---

## 4. Roadmap for Next Release (`v0.3.0`)
1. **New Wireframe Vessel Classes:** Heavy syndicate gunships (higher hull, dual bursts), patrol corvettes, and cargo haulers (escort missions).
2. **Optional Virtual-Joystick Mouse Steering:** Toggleable mouse-flight mode for players who prefer mouse aim.
3. **Procedural Engine Hum:** Subtle dynamic throttle-linked engine audio in `sound.py`.
