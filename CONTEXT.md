# SOL VECTOR — PROJECT CONTEXT & ARCHITECTURE HANDOFF

**Author:** Tomo Popović (developed in collaboration with Google Gemini)  
**Current Version:** `v0.1.6`  
**Tech Stack:** Python 3.10+, `pygame-ce` (2D vector rasterizer & input/mixer), `numpy` (3D vector math & procedural audio synthesis)  
**License:** MIT  

---

## 1. Core Vision & Aesthetic Direction
**Sol Vector** is a cross-platform 3D wireframe space combat, flight, and orbital navigation simulation built as an original hard-sci-fi Solar System setting (2314 AD) inspired by classic 1980s/1990s vector space sims:
* Backface-culled 3D wireframe silhouettes, rotating Coriolis space stations with rectangular mail-slot docking bays, and a 3D "lollipop" scanner.
* Mission-driven campaign structure, ship upgrades, and tactical HUD clarity.
* Hard-sci-fi Solar System logistics prior to interstellar travel—focusing on reaction mass (`MASS`) management, high-efficiency fusion torch drives, and orbital transit lanes between Earth/Luna, Mars, the Asteroid Belt, and the Jovian moons.

### Key Design Rules
1. **Zero External Binary Assets:** All 3D meshes are procedural code (`engine3d.py`), all sound effects are procedurally synthesized in memory (`sound.py`), and all UI is rendered via crisp vector primitives and bold monospace fonts (`hud.py`).
2. **Original IP:** Avoid third-party franchise terms (e.g., use *Fusion Torch Drive*, *Orbital Transit Beacons*, *Solar Directorate*, *Belt Syndicates*).
3. **Configurable Resolution:** Live switching (`F11`) between `800×600`, `1024×768`, and `1280×960`.
4. **Dual Control Scheme:** Full parity between `WASD`/Arrows and Numeric Keypad, plus `Shift` fine-aim and `X` Match Target Speed.

---

## 2. Changes Completed in `v0.1.6` (Combat & Polish)
- [x] **Gimbaled Pulse Lasers (`6.5°` cone):** Automatic lead-point convergence when enemy is inside the inner gimbal ring.
- [x] **Match Target Speed (`X`) & Fine-Aim (`Shift`) + Input Smoothing:** Dramatically improves keyboard dogfighting feel.
- [x] **Segment-Sphere Collision Detection:** Prevents fast laser bolts from tunneling through raiders.
- [x] **3D Near-Plane Edge Clipping (`clip_segment_near`):** Eliminates wireframe popping during close station docking.
- [x] **Combat Feedback:** Hit-marker (`X`) on reticle, enemy white hit-flash, and procedural explosion sparks.
- [x] **Bugfixes:** Fixed right-handed basis inversion on station launch, added `status_timer` for HUD banners, deterministic asteroid seeding via `zlib.crc32`, ship-asteroid/station hull collisions, and two-stage station autopilot approach.
- [x] **Automated Unit Tests (`tests/test_sol_vector.py`):** `pytest` coverage for 3D math, clipping, collisions, gimbal aim, and docking logic.

---

## 3. Roadmap for `v0.2` (Next Development Phase)
1. **Ship Upgrades & Outfitting at Stations (`v0.2.0`):** Spend credits (`CR`) on heavier deflector shields, upgraded fusion torch thrusters, laser cooling sinks, and larger torpedo bays, plus `save.json` persistence.
2. **Mission Board & Original 4-Act Campaign (`v0.2.5`):** Structured contracts at stations with brief/debrief screens and tactical radio comms.
3. **Visual Solar System Map Screen (`G` or `F2`):** Interactive 2D vector star-chart overlay showing all 7 Sol sectors, fuel costs, and active mission objectives.
4. **New Wireframe Vessel Classes (`v0.3.0`):** Heavy pirate gunships, patrol corvettes, and cargo haulers.
