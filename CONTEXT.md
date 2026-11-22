# SOL VECTOR — PROJECT CONTEXT & ARCHITECTURE HANDOFF

**Author:** Tomo Popović (developed in collaboration with Google Gemini)  
**Current Version:** `v0.1.5`  
**Tech Stack:** Python 3.10+, `pygame-ce` (2D vector rasterizer & input/mixer), `numpy` (3D vector math & procedural audio synthesis)  
**License:** MIT  

---

## 1. Core Vision & Aesthetic Direction
**Sol Vector** is a cross-platform 3D wireframe space combat, flight, and orbital navigation simulation inspired by:
* ***Elite* (1984):** Backface-culled 3D wireframe silhouettes, rotating Coriolis space stations with rectangular mail-slot docking bays, and the iconic 3D "lollipop" scanner.
* ***Wing Commander* (1990):** Mission-driven campaign structure, ship upgrades, and tactical HUD clarity.
* ***The Expanse*:** Hard-sci-fi Solar System setting prior to interstellar gates—focusing on reaction mass (`MASS`) management, Epstein-style burns, and navigating orbital transit lanes between Earth/Luna, Mars, the Asteroid Belt, and the Jovian moons.

### Key Design Rules
1. **Zero External Binary Assets:** All 3D meshes are procedural code (`engine3d.py`), all sound effects are procedurally synthesized in memory (`sound.py`), and all UI is rendered via crisp vector primitives and bold monospace fonts (`hud.py`).
2. **Configurable Resolution:** Supports live switching (`F11`) between `800×600`, `1024×768`, and `1280×960` with dynamic focal length and HUD edge-alignment.
3. **Dual Control Scheme:** Full parity between standard `WASD`/Arrow flight keys and the Numeric Keypad (`KP8/2/4/6/7/9`, `KP+/-`, `KP0`, `KP.`).

---

## 2. Current Codebase Architecture (`v0.1.5`)

```text
sol_vector/
├── main.py              # Game loop, state machine (Flight, Paused, Docked, Dead), collision & input
├── config.py            # Resolution presets, high-contrast phosphor palette, ship & AI tuning
├── engine3d.py          # Orthonormal basis Orientation, Rodrigues rotation, backface culling, meshes
├── entities.py          # PlayerShip, CoriolisStation, JumpBuoy, EnemyRaider, Asteroid, Projectile
├── solar_map.py         # 7-sector directed graph of the Solar System with fuel costs & threat levels
├── hud.py               # Wireframe renderer, Elite 3D radar, Nav-Compass, F1 help manual, dock UI
├── sound.py             # Procedural 16-bit PCM synth audio via NumPy + pygame.sndarray
├── build.sh             # PyInstaller single-file compilation script
├── install_desktop.sh   # Linux desktop launcher (~/.local/bin & .desktop) installer
├── README.md            # Developer setup, venv/pip instructions, PyInstaller & licensing
├── MANUAL.md            # In-universe Pilot's Field Manual with vector diagrams (docs/images/)
└── CONTEXT.md           # This architectural handoff document
```

### Module Breakdown & Key Mechanics
* **3D Engine (`engine3d.py`):**
  * Uses a right-handed orthonormal basis (`right`, `up`, `forward`) updated via Rodrigues' rotation formula to completely avoid gimbal lock.
  * `WireframeMesh` stores vertices and counter-clockwise outward faces with precomputed face normals. `draw_wireframe_entity()` culls backfaces (`dot(world_normal, to_cam) <= 0`) and deduplicates shared edges so wireframes look like solid-hidden-line models.
* **Flight & Entities (`entities.py`):**
  * **Assisted Newtonian Flight:** Throttle sets target velocity vector along `orient.forward`; inertial damping smoothly accelerates/decelerates the ship while consuming reaction mass (`MASS`). If `MASS == 0`, the ship coasts on pure inertia.
  * **Coriolis Station Docking:** `check_docking()` verifies the player is within the front mail-slot corridor (`120m <= z <= 310m`, `lateral <= 110m`), nose aligned (`dot >= 0.85`), and velocity `<= 85 m/s`.
  * **Nav-Computer Autopilot (`C`):** Automatically steers toward the currently locked target (`Station` or `JumpBuoy`) and regulates throttle down to `< 85 m/s` for automatic station docking or gate approach. Disengages immediately upon manual flight input.
* **Sol System Maze (`solar_map.py`):**
  * 7 interconnected orbital sectors: `LUNA`, `MARS`, `EROS`, `CERES` (starting sector), `VESTA`, `GANYMEDE`, and `EUROPA`.
  * Each sector spawns its named Coriolis station, procedural asteroids, patrolling `EnemyRaider` ships, and octagonal `JumpBuoy` transit gates (`J` to jump when within `260m` and sufficient `MASS`).
* **Procedural Audio (`sound.py`):**
  * Generates 9 stereo 16-bit synth effects at startup (`laser`, `torpedo`, `hit`, `explosion`, `shield_hit`, `lock`, `ui`, `dock`, `jump`).

---

## 3. What Is Implemented vs. Planned for v0.2

### Completed in `v0.1.5`
- [x] Backface-culled 3D wireframe engine with starfield, Coriolis stations, jump gates, raiders, and asteroids.
- [x] *Elite*-style 3D lollipop scanner + center Nav-Compass ring (solid dot ahead, hollow circle behind).
- [x] Pulse lasers (with thermal heat lockout & white target lead-prediction circle) and guided torpedoes (with lock-on ring & audio chime).
- [x] Manual & Nav-Computer (`C`) Coriolis station docking with refuel, hull repair, and torpedo rearm terminal.
- [x] 7-sector Sol System transit network (`N` waypoint selector, `J` jump gate activation).
- [x] `F1` Pause & Tactical Flight Manual overlay, `F11` resolution cycling, full Numeric Keypad support, and procedural synth audio.
- [x] PyInstaller build script, Linux desktop installer, MIT `LICENSE`, `.gitignore`, `README.md`, and illustrated `MANUAL.md`.

### Roadmap for `v0.2` (Next Development Phase)
1. **Ship Upgrades & Outfitting at Stations:** Spend earned credits (`CR`) on heavier deflector shields, upgraded Epstein thrusters (higher top speed / lower `MASS` burn), faster laser cooling sinks, and an automated Docking Computer.
2. ***Wing Commander*-Style Mission Board:** Accept structured contracts while docked (e.g., *Escort Freighter to Ganymede*, *Clear Pirate Blockade at Vesta*, *Reconnaissance in Eros Labyrinth*) with briefing/debriefing screens and dynamic mission waypoints.
3. **Visual Solar System Map Screen (`M` or `Tab` Map View):** An interactive 2D/3D vector star-chart overlay showing all 7 Sol sectors, current position, fuel range rings, and active mission objectives.
4. **New Wireframe Vessel Classes:** Heavy pirate gunships, UNN/MCRN patrol corvettes, and cargo haulers with distinct silhouettes and AI behaviors.

---

## 4. Instructions for Resuming in a New Chat Session
When starting a new session to continue development:
1. Upload or paste this `CONTEXT.md` file along with the current Python source files (`main.py`, `entities.py`, `hud.py`, `solar_map.py`, `config.py`, `engine3d.py`, `sound.py`).
2. Specify which **v0.2** feature to implement first (e.g., *"Let's implement the Station Upgrade Shop and Mission Board in v0.2"*).
3. Maintain the established coding conventions: decoupled modules, NumPy vector math, zero external binary sound/model dependencies, and dynamic right-edge HUD alignment.