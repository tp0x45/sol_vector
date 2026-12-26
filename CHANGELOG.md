## [0.9.8] - 2026-12-26 (Difficulty Presets & Mission Reinforcement Fix)
### Added
- **3 Difficulty Presets (`F8`, `config.py`, `entities.py`, `settings.py`):** Toggle live between **`CADET`** (relaxed), **`PILOT`** (standard), and **`ACE`** (veteran: `1.55×` hostile hull, `1.45×` damage, `1.30×` fire/turn rate, `4.0°` gimbal cone, `+25%` bounty bonus). Saved automatically in `settings.json` and shown on the Title Screen, HUD, and Pause Manual.
- **Expanded Unit Tests (`tests/test_sol_vector.py`):** Added tests for difficulty scaling (`apply_difficulty`) and `difficulty` settings persistence (`40` passing tests total).

### Fixed
- **Combat Mission Auto-Reinforcements (`main.py`):** If an active combat contract in the current sector has `0` hostiles remaining (e.g., if a friendly `SD Patrol` destroys a raider), additional Syndicate hostiles now automatically drop out of transit after `2.5s` so contracts can never soft-lock.

## [0.9.7] - 2026-12-25 (Automated Windows Release Workflow & Cross-Platform Docs)
### Added
- **GitHub Actions Windows Release Workflow (`.github/workflows/release-windows.yml`):** Automatically builds a native standalone `sol_vector.exe` on `windows-latest` whenever a `v*` tag is pushed (or on manual dispatch) and attaches it directly to the GitHub Release without storing Actions Artifacts.
- **Clear Cross-Platform Quick Start (`README.md`):** Reorganized download and setup instructions into clear options for Windows (`sol_vector.exe` direct download + SmartScreen note), Linux/macOS (Python source & `./build.sh`), and Windows (Python source & `build.bat`).

## [0.9.6] - 2026-12-25 (Multi-Stage Vector Explosions)
### Added
- **Upgraded Multi-Stage Ship Explosions (`entities.py`, `hud.py`, `main.py`):**
  - **Core Flash & Expanding Shockwave Ring (`ExplosionEffect`):** Brief white/amber core bloom paired with a 12-segment expanding wireframe shockwave ring that shifts from white → amber → dim red.
  - **Tumbling Hull Debris (`DebrisShard`):** Rotating triangular hull fragments ejected from destroyed ships (rendered in Wireframe or Flat-Shaded Solid 3D `[F5]`).
  - **Heavy & Boss Scale-Up:** `EnemyGunship`, `EnemyBomber`, and the `CS-TYPHON` Command Frigate trigger larger shockwaves, more debris shards, and a delayed secondary detonation pop.
- **Expanded Unit Tests (`tests/test_sol_vector.py`):** Added `test_explosion_shockwave_and_debris_lifecycle` (`38` passing tests total).

## [0.9.5] - 2026-12-25 (Living Solar System)
### Added
- **5 New Procedural 3D Ships & Space Objects (`meshes_extra.py`, `entities.py`, `main.py`):**
  - **Syndicate Dart (`EnemyDart`):** Fast, agile needle-wing scout interceptor (`40` hull, `235–265 m/s`, `350 CR` bounty).
  - **Syndicate Bomber (`EnemyBomber`):** Wide twin-pod heavy striker (`110` hull, `115 m/s`, `850 CR` bounty) launching telegraphed guided torpedoes.
  - **Ice Harvester / Mining Barge (`MiningBarge`):** Industrial rig stationed near Ceres, Vesta, and Europa hubs.
  - **Helios Comms Relay (`CommsRelay`):** Rotating dish/truss satellite orbiting Luna, Mars, and Ganymede.
  - **Derelict Hulk (`DerelictHulk`):** Tumbling wreck in Eros and Vesta—fly within `220 m` to auto-scan and recover a one-time `+250 CR` salvage bonus.
- **Expanded Unit Tests (`tests/test_sol_vector.py`):** Added tests for all 5 new procedural meshes, `EnemyDart`, `EnemyBomber` torpedo launch, and `DerelictHulk` proximity salvage (`37` passing tests total).

## [0.9.2] - 2026-12-25 (Pre-Release Public Polish)
### Added
- **Repository Release Hygiene:** Added standalone `LICENSE` (MIT), hardened `.gitignore` (excluding `.venv/`, `dist/`, `build/`, `*.spec`, `*.zip`, and caches), and verified `requirements.txt` (`pygame-ce`, `numpy`) ahead of public repository launch.
- **Version Sync & Tests:** Updated `config.py`, `README.md`, `CONTEXT.md`, and `tests/test_sol_vector.py` to `v0.9.2` for final extended playtesting before `v1.0.0`.

# Changelog

All notable changes to **Sol Vector** are documented in this file.

## [v0.8.5] - 2026-12-24
### Added
- **Tactical Radio Voice & Cockpit Warnings (`voice.py`):** Offline radio-filtered voice callout system with 12 cues (*Missile lock, Shields low, Hull critical, Overheat, Autopilot engaged, Transit drive ready, Hostile down, Docking clamps engaged, Clear to launch, Convoy under attack, Mission accomplished, Promoted*), per-cue cooldowns, priority handling, and graceful fallback when audio clips are absent.
- **Voice Toggle (`F7`) & Persistence (`settings.py`):** Live `F7` toggle (`VOICE: ON/OFF`) saved automatically in `settings.json` and displayed on the Title Screen and `F1` Pause Manual.
- **Offline Voice Generator (`tools/generate_voices.py`):** One-time script using `edge-tts` + `scipy` bandpass radio filter (`300–3400 Hz`) and squelch clicks to produce lightweight 16 kHz mono WAVs in `assets/voice/` ready to commit to GitHub and bundle with PyInstaller.
- **Visual `README.md` Refresh:** Added `assets/title_2.jpg` hero banner and a 4-panel visual showcase gallery.
- **Expanded Unit Tests:** Added tests for `VoiceBank` cooldowns, priority, mute/toggle behavior, and `voice_enabled` settings persistence (`34` passing tests total).

## [v0.8.4] - 2026-12-24
### Fixed
- **Nav-Computer Auto-Pilot (`[C]`, `entities.py`):** Fixed inverted vertical pitch sign and added decisive turn-around logic when a target is behind the ship, plus clean mail-slot alignment so `[C]` reliably flies toward and docks at Coriolis stations or approaches Transit Gates within `260 m`.
- **Intro Briefing & Mission Tab Layout (`hud.py`):** Redesigned `[I]` Intro overlay to a top-bottom layout (large, unobstructed briefing artwork on top; word-wrapped text below) and added automatic pixel-width word-wrapping (`wrap_text`) in the `[ MISSIONS ]` tab so text never overlaps artwork.

### Added
- **Campaign Victory / Debrief Screen (`hud.py`, `main.py`):** Completing and claiming Act IV at Europa now displays a celebratory debrief screen with the pilot's portrait, callsign, final rank, combat kills, trades, and credits.
- **Expanded Unit Tests:** Added simulated autopilot convergence tests for both `CoriolisStation` and `JumpBuoy` (`32` passing tests total).

## [v0.8.3] - 2026-12-24
### Added
- **Illustrated Intro Slides (`assets/intro/`):** 4 dedicated 1990s-style painted sci-fi illustrations (Ceres Frontier, Space Dogfight, Coriolis Hangar Bay, Helios Transit Gate) rendered in the right-hand briefing frame during the Intro sequence.
- **Illustrated Mission Briefings (`assets/missions/`):** 6 tactical mission illustrations covering all 5 campaign operations (*Ceres, Vesta, Eros, Mars, Europa*) plus local *Convoy Escort* and *Gunship Bounty* contracts in the Station Terminal `[ MISSIONS ]` tab.
- **Lightweight Asset Optimization:** All 10 briefing images optimized to `480×360` JPEGs (~40–50 KB each, ~450 KB total) with lazy-loading in `assets.py` and automatic fallback to 3D wireframe holograms.
- **Expanded Unit Tests:** Added tests for `INTRO_ART`, `MISSION_ART`, and `resolve_mission_art_path()` (`30` passing tests total).

## [v0.8.2] - 2026-12-24
### Added
- **Pilot Profile Creation Screen (`hud.py`, `main.py`, `assets.py`):** Starting a New Career (`[N]`) opens a registration screen to choose from 6 illustrated pilot portraits (male & female pilots: *Valkyrie*, *Vortex*, *Phoenix*, *Falcon*, *Spectre*, *Blade*) and type a custom **Callsign**—saved in `save.json` and displayed on the Title Screen and Station Terminal.
- **Illustrated Cover Art & Intro Backdrops (`assets/title_1.jpg`, `assets/title_2.jpg`):** Full-bleed sci-fi artwork on the Title Screen (`[B]` to switch covers) and dimmed backdrops during Intro slides.
- **PyInstaller Asset Bundling (`build.sh`):** Updated `build.sh` with `--add-data "assets:assets"` and `sys._MEIPASS` support in `assets.py`.
- **Expanded Unit Tests:** Added tests for `assets.py` portrait/callsign sanitization and pilot profile save round-trips (`28` passing tests total).

## [v0.8.1] - 2026-12-24
### Added
- **Pilot Rank Progression (`ranks.py`):** 6 career ranks (`CADET`, `ENSIGN`, `LIEUTENANT`, `COMMANDER`, `CAPTAIN`, `SOL VECTOR ACE`) calculated from kills, completed commodity trades, campaign operations, and side contracts—displayed on the Title Screen, cockpit HUD, and Station Terminal with live promotion comms.
- **Persistent Settings (`settings.py`):** Atomic JSON persistence (`~/.local/share/sol_vector/settings.json`) for resolution (`F11`), 3D render mode (`F5`), mouse Y-axis (`F4`), and cockpit audio mode (`F6`).
- **Expanded Unit Tests:** Added tests for `ranks.py`, `settings.py`, and `trades_completed` save persistence (`26` passing tests total).

### Fixed
- Fixed `draw_intro_overlay()` unexpected keyword argument (`audio_mode`) when opening the Intro Briefing in `v0.8.0`.

## [v0.8.0] - 2026-12-24
### Added
- **Cockpit-Simulated Space Audio & 3-Step Audio Toggle (`F6`):** Refined muffled hull-conducted explosion/impact synthesis in `sound.py` and added live `F6` cycling between `ALL`, `SFX ONLY` (mutes engine hum), and `MUTE`.
- **Vector Transit-Tunnel Jump Animation (`hud.py`, `main.py`):** Engaging a Transit Gate (`J`) now plays a 1.15s expanding octagonal vector tunnel and warp-streak sequence before arriving in the destination sector.
- **Expanded Unit Tests:** Added audio mode cycling tests (`23` passing tests total).

## [v0.7.5] - 2026-12-24
### Added
- **Dual 3D Render Mode (`F5`):** Live toggle between **Classic Wireframe** and **Solid Flat-Shaded 3D** (painter's algorithm + directional solar lighting via `shade_face_color`).
- **Sector Background Planets & Moons (`planets.py`):** Distant rotating 3D celestial bodies in every sector (Luna, Mars, 433 Eros, 1 Ceres, 4 Vesta, and Jupiter above Ganymede & Europa).
- **Expanded Unit Tests:** Added tests for `create_planet_mesh`, `shade_face_color`, and `BackgroundPlanet` (`23` passing tests total).

## [v0.7.0] - 2026-12-24
### Added
- **Stylized Startup / Title Screen (`hud.py`):** Retro vector emblem, subtle scanline bezel, live rotating 3D Corvette hologram, and `[I]` Intro Briefing launch option.
- **Animated Intro Mode (`intro.py`, `hud.py`, `main.py`):** 4-slide animated orientation sequence (auto-plays on New Career or via `[I]`, skippable with `ESC`) introducing the **2482 AD Solar Confederation** lore, controls, station docking, and step-by-step **Interplanetary Transit Jump** guide.
- **Upgraded Docked Station Terminal (`hud.py`):** Framed hangar UI with highlighted active tab bar and live rotating 3D hull hologram in `[ SERVICES ]`.
- **Tactical Countermeasures & Act IV Flagship (`entities.py`, `main.py`):** Countermeasure Flares (`V`) to decoy incoming torpedoes, laser torpedo interception, subtle cockpit hit-shake/flash, and the `CS-TYPHON` Syndicate Command Frigate boss in Act IV at Europa.
- **Inspirations Section (`README.md`) & 2482 AD Era Refresh:** Updated lore and documentation across `README.md`, `MANUAL.md`, `CHANGELOG.md`, and `CONTEXT.md`.
- **Expanded Unit Tests:** `21` passing `pytest` tests covering `IntroSequence`, flare decoys, `SyndicateFrigate`, and all core systems.

## [v0.5.0] - 2026-12-23
- Added repeatable local Escort Convoy & Gunship Bounty contracts, 6th upgrade track (`cargo_bay`), `vessels_roster.png`, and `real_solar_system.jpg` astronomical chart in `MANUAL.md`.

## [v0.4.0] - 2026-12-23
- Added Title Screen, Orbital Commodity Trading (`trade.py` + `[ MARKET ]`), depth-dimmed wireframes, and intuitive Cursor-Follow mouse steering (`F3` / `F4`).

## [v0.3.0] - 2026-12-23
- Added `EnemyGunship`, `CargoHauler`, `PatrolCorvette`, Mouse Steering (`F3`), and procedural fusion torch engine hum.

## [v0.2.5] - 2026-12-23
- Added 4-Act Campaign (`missions.py`), Station `[ MISSIONS ]` tab, 2D Sol System Map (`G` / `F2`), and Tactical Radio Comms bar.

## [v0.2.0] - 2026-12-23
- Added Station Outfitting (`upgrades.py`) and atomic JSON save system (`save_system.py`).

## [v0.1.6] - 2026-12-23
- Added gimbaled pulse lasers (`6.5°`), Match Target Speed (`X`), Fine-Aim (`Shift`), segment-sphere collisions, near-plane clipping, hit-marker, sparks, and `pytest` suite.

## [v0.1.5] - 2026-11-22
- Initial feature-complete prototype.
