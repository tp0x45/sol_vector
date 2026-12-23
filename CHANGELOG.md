# Changelog

All notable changes to **Sol Vector** are documented in this file.

## [v0.2.5] - 2026-12-23
### Added
- **4-Act Solar System Campaign (`missions.py`):** 5 connected operations spanning Ceres, Vesta, Eros, Mars, and Europa with briefings, debriefings, and credit rewards.
- **Station `[ MISSIONS ]` Tab:** Accept contracts, track objectives, claim rewards, or abort active missions while docked (`TAB` / `Left` / `Right` to switch tabs).
- **Interactive 2D Sol System Map (`G` or `F2`):** Vector star-chart displaying all 7 sectors, orbital transit links, `MASS` jump costs, current position, and active mission target.
- **Tactical Radio Comms Bar:** Top-center HUD radio feed for station control dispatches and mission updates.
- **Expanded Unit Tests:** Added `MissionManager` and campaign persistence tests (`11` passing tests total).

### Changed
- `save_system.py` now persists campaign progress (`active_mission_id`, `progress`, `completed_ids`) while remaining backwards-compatible with `v0.2.0` save files.
- Updated `README.md`, `MANUAL.md`, and `CONTEXT.md`.

## [v0.2.0] - 2026-12-23
### Added
- **Station Outfitting (`upgrades.py`):** 5 upgrade tracks (Levels 1–4) for Deflector Matrix, Fusion Torch Drive, Thermal Laser Sinks, Extended Torpedo Bay, and Composite Hull Plating.
- **Persistent Save System (`save_system.py`):** Atomic JSON auto-save in `~/.local/share/sol_vector/save.json` on docking, purchases, and transit jumps, plus manual save (`S`).
- **Tabbed Station Terminal:** Switch between `[ SERVICES ]` and `[ OUTFITTING ]` with `TAB`.

## [v0.1.6] - 2026-12-23
### Added
- **Gimbaled Pulse Lasers (`6.5°` cone)**, **Match Target Speed (`X`)**, **Fine-Aim (`Shift`)**, and rotational input smoothing for comfortable keyboard combat.
- **Segment-Sphere Collision Detection** for fast projectiles and ship-asteroid/station hull collisions.
- **3D Near-Plane Edge Clipping** (`clip_segment_near`) for stable close-range docking visuals.
- **Combat Feedback:** Reticle hit-marker (`X`), enemy white hit-flash, and procedural explosion sparks.
- **Automated `pytest` Suite** (`tests/test_sol_vector.py`).

### Fixed
- Fixed right-handed coordinate basis inversion when launching from Coriolis stations.
- Added `status_timer` so HUD status banners remain readable instead of clearing on the next frame.
- Replaced non-deterministic `hash()` with `zlib.crc32()` for repeatable sector asteroid layouts.
- Added two-stage station approach to Nav-Autopilot so it flies around the station when behind the docking bay.
- Standardized original hard-sci-fi terminology across UI and documentation.

## [v0.1.5] - 2026-11-22
- Initial feature-complete prototype with 3D wireframe engine, 7-sector Sol transit network, Coriolis docking, Nav-Autopilot, procedural audio, PyInstaller build script, and illustrated `MANUAL.md`.
