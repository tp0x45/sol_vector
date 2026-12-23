# Changelog

All notable changes to **Sol Vector** are documented in this file.

## [v0.3.0] - 2026-12-23
### Added
- **New Wireframe Vessel Classes (`engine3d.py`, `entities.py`):**
  - **Syndicate Gunship (`EnemyGunship`):** Heavy twin-hull enemy with 125 hull, dual-barrel cannon bursts, and 900 CR bounty.
  - **Cargo Hauler (`CargoHauler`):** Ambient neutral freighters orbiting sector stations.
  - **Patrol Corvette (`PatrolCorvette`):** Friendly Solar Directorate patrol ships that orbit stations and engage nearby hostile raiders.
- **Virtual-Joystick Mouse Steering (`F3`):** Toggle proportional mouse pitch/yaw steering with left-click lasers, right-click torpedoes, and scroll-wheel throttle.
- **Procedural Fusion Torch Engine Hum (`sound.py`):** Seamless looping low-frequency synth hum that scales dynamically with throttle and afterburner.
- **Expanded Unit Tests:** Added tests for new vessel meshes/classes (`12` passing tests total).

### Changed
- Updated `README.md`, `MANUAL.md`, and `CONTEXT.md` for `v0.3.0`.

## [v0.2.5] - 2026-12-23
### Added
- **4-Act Solar System Campaign (`missions.py`):** 5 connected operations spanning Ceres, Vesta, Eros, Mars, and Europa.
- **Station `[ MISSIONS ]` Tab** and **Interactive 2D Sol System Map (`G` / `F2`)**.
- **Tactical Radio Comms Bar** and campaign persistence in `save.json`.

## [v0.2.0] - 2026-12-23
### Added
- **Station Outfitting (`upgrades.py`):** 5 upgrade tracks (Levels 1–4) and tabbed Station Terminal (`SERVICES` / `OUTFITTING`).
- **Persistent Save System (`save_system.py`):** Atomic JSON auto-save in `~/.local/share/sol_vector/save.json`.

## [v0.1.6] - 2026-12-23
### Added
- Gimbaled pulse lasers (`6.5°` cone), Match Target Speed (`X`), Fine-Aim (`Shift`), rotational input smoothing, segment-sphere collisions, 3D near-plane clipping, hit-marker, explosion sparks, and `pytest` suite.

### Fixed
- Fixed right-handed basis inversion on station launch, `status_timer` for HUD banners, deterministic asteroid seeding (`zlib.crc32`), and two-stage station autopilot approach.

## [v0.1.5] - 2026-11-22
- Initial feature-complete prototype with 3D wireframe engine, 7-sector Sol transit network, Coriolis docking, Nav-Autopilot, procedural audio, PyInstaller build script, and illustrated `MANUAL.md`.
