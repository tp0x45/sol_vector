# SOL VECTOR — PROJECT CONTEXT & ARCHITECTURE HANDOFF

**Author:** Tomo Popović (developed in collaboration with Google Gemini)  
**Current Version:** `v0.9.8`  
**Tech Stack:** Python 3.10+, `pygame-ce`, `numpy`  
**License:** MIT  

---

## Architecture Overview
- **`main.py`**: Main loop, event routing (`Title -> Pilot Creator -> Intro -> Flight / Docked / Map / Pause / Victory`), combat & collision handling, auto-save triggers.
- **`engine3d.py`**: Right-handed 3D `Orientation` basis, near-plane segment clipping, perspective projection, depth-dimming, flat-shading (`shade_face_color`), and procedural meshes (Coriolis station, Jump Buoy, Raider, Gunship, Hauler, Corvette, Command Frigate, Asteroid, Planet).
- **`meshes_extra.py`**: Procedural 3D meshes for the `v0.9.5` Living Solar System roster (Syndicate Dart, Syndicate Bomber, Mining Barge, Helios Comms Relay, Derelict Hulk).
- **`entities.py`**: `PlayerShip` (gimbaled lasers, Nav-Computer `[C]` autopilot with mail-slot alignment, flares, upgrades, cargo), `CoriolisStation`, `JumpBuoy`, `EnemyRaider`, `EnemyGunship`, `SyndicateFrigate`, `CargoHauler`, `EscortFreighter`, `PatrolCorvette`, `CountermeasureFlare`, `Projectile`, `Spark`.
- **`hud.py`**: Cockpit HUD, 3D *Elite*-style lollipop scanner, 2D Sol System Map, Station Terminal (`SERVICES`, `OUTFITTING`, `MARKET`, `MISSIONS`), top-bottom illustrated Intro overlay with `wrap_text()`, Pilot Registration screen, Transit Tunnel animation, `ESC` Pause Menu, and Campaign Victory Debrief.
- **`assets.py`**: PyInstaller-safe (`sys._MEIPASS`) lazy-loading image cache for cover art (`title_1.jpg`, `title_2.jpg`), 6 pilot portraits (`assets/portraits/`), 4 Intro illustrations (`assets/intro/`), and 6 Mission briefing illustrations (`assets/missions/`), with automatic fallback to 3D wireframe holograms.
- **`sound.py` & `voice.py`**: Procedural 16-bit cockpit synth audio (`F6`: `ALL / SFX ONLY / MUTE`) and offline tactical radio voice system (`F7`: `ON / OFF`, 12 cues in `assets/voice/*.wav` generated via `tools/generate_voices.py` with 300–3400 Hz radio bandpass filter + squelch).
- **`missions.py`, `trade.py`, `upgrades.py`, `ranks.py`, `planets.py`, `solar_map.py`**: 4-Act campaign + repeatable Escort/Bounty contracts, 4-commodity orbital economy, 6×4 ship upgrade tracks, 6 pilot career ranks, rotating sector planets, and 7-sector Sol transit graph.
- **`save_system.py` & `settings.py`**: Atomic JSON persistence (`~/.local/share/sol_vector/save.json` and `settings.json`).

---

## Completed Through `v0.9.8`
- [x] Full 4-Act Campaign (`CERES -> VESTA -> EROS -> MARS -> EUROPA` with `CS-TYPHON` Flagship) + Victory Debrief screen.
- [x] Pilot Profile Registration (6 male & female portraits + custom Callsign) and 6-tier Career Rank progression.
- [x] Retro 1990s painted sci-fi artwork integrated across Title Screen (`[B]`), Intro slides (`[I]`), Mission briefings, `README.md`, and `MANUAL.md`.
- [x] Offline Tactical Radio Voice system (`voice.py`, `F7` toggle, `tools/generate_voices.py`, 12 radio-filtered WAV clips).
- [x] Nav-Computer Auto-Pilot (`[C]`) fixed for vertical pitch, behind-target turns, station mail-slot docking, and mouse-flight (`F3`) compatibility.
- [x] `ESC` Pause Menu with live **Active Mission Dossier** (`Resume / Title Screen / Quit`) and auto-save.
- [x] Custom app icons (`assets/icon.png`, `assets/icon.ico`), `build.sh`/`build.bat`, `install_desktop.sh`, `LICENSE`, `.gitignore`, and `requirements.txt`.
- [x] Escort Convoy speed (`160 m/s`) and live HUD gate-distance tracking (`OBJ:` line).
- [x] `40` passing `pytest` unit tests covering 3D math, combat, docking, autopilot, economy, missions, ranks, assets, voice cooldowns, and atomic save/settings persistence.

## Final Milestone (`v1.0.0`)
- Final end-to-end playthrough & economy/combat balance check, `./build.sh` PyInstaller binary verification (confirming `assets/` including `assets/voice/` bundle cleanly), `./install_desktop.sh` check, and official `v1.0.0` GitHub Release.

## Post-1.0 Roadmap
- **`v1.1.0` (Cockpit Immersion):** Embedded bottom cockpit dashboard with `[F9]` Clean/Cockpit toggle.
- **`v1.2.0` (Choose Your Hull):** 3 selectable starter ship classes (*Interceptor*, *Corvette*, *Heavy Hauler*) at Pilot Registration.
- **`v2.0.0` (Factional Warfare):** Selectable factions with dynamic IFF and branching campaign arcs.
