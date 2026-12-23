# Changelog

All notable changes to **Sol Vector** are documented in this file.

## [v0.5.0] - 2026-12-23
### Added
- **Repeatable Local Side Contracts (`missions.py`, `entities.py`, `main.py`):**
  - **Convoy Escort Contracts:** Launch with `CONVOY-1` (`EscortFreighter`) and protect it from raiders until it reaches the sector's transit gate (`750 CR`).
  - **Gunship Bounty Contracts:** Hunt heavy Syndicate Gunships in the local sector (`950 CR`).
- **6th Upgrade Track — Expanded Cargo Bay (`upgrades.py`):** Upgrade cargo hold from `12t -> 16t -> 20t -> 24t` in `[ OUTFITTING ]` (`[6]`).
- **Vessel Recognition Chart (`docs/images/vessels_roster.png`):** Procedurally rendered 3D wireframe silhouettes of all 4 vessel classes added to `MANUAL.md`.
- **Real-Scale Solar System Chart (`docs/images/real_solar_system.jpg`):** Added astronomical orbital transit diagram (Sun to Jovian moons, `1.00–5.20 AU`) and real-world celestial reference table to `MANUAL.md`.
- **Expanded Story & Lore in `MANUAL.md`:** Detailed background of the 2314 AD Solar System, factions, and 4-Act campaign arc.
- **Expanded Unit Tests:** Added tests for `cargo_bay` upgrade scaling and Escort/Bounty side contracts (`17` passing tests total).

## [v0.4.0] - 2026-12-23
- Added animated Title Screen, Orbital Commodity Trading (`trade.py` + `[ MARKET ]` tab), depth-dimmed wireframes, intuitive Cursor-Follow mouse steering with `F4` Invert-Y toggle and deadzone response curve.

## [v0.3.0] - 2026-12-23
- Added `EnemyGunship`, `CargoHauler`, `PatrolCorvette`, Virtual-Joystick Mouse Steering (`F3`), and procedural fusion torch engine hum (`sound.py`).

## [v0.2.5] - 2026-12-23
- Added 4-Act Solar System campaign (`missions.py`), Station `[ MISSIONS ]` tab, 2D Sol System Map (`G` / `F2`), and Tactical Radio Comms bar.

## [v0.2.0] - 2026-12-23
- Added Station Outfitting (`upgrades.py`, 5 systems x 4 levels) and atomic JSON save system (`save_system.py`).

## [v0.1.6] - 2026-12-23
- Added gimbaled pulse lasers (`6.5°`), Match Target Speed (`X`), Fine-Aim (`Shift`), segment-sphere collisions, 3D near-plane clipping, hit-marker, explosion sparks, and `pytest` suite.

## [v0.1.5] - 2026-11-22
- Initial feature-complete prototype.
