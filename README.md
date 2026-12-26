# SOL VECTOR

![Sol Vector Cover Art](assets/title_2.jpg)

**Sol Vector** is a cross-platform 3D wireframe & flat-shaded space combat, flight, trading, and orbital navigation simulation written in Python (`pygame-ce` + `numpy`). Set in the original **Solar Confederation Era (2482 AD)**, it combines crisp procedural 3D vector graphics and 16-bit synth audio with 1990s-inspired illustrated mission briefings, selectable pilot profiles, and offline tactical radio voice comms.

## Visual Showcase

| Space Dogfight & Combat | Orbital Hangar & Trading |
| :---: | :---: |
| ![Space Dogfight](assets/intro/intro_02_combat.jpg) | ![Orbital Hangar](assets/intro/intro_03_docking.jpg) |

| Helios Transit Gate Jump | Act IV: Europa Flagship Battle |
| :---: | :---: |
| ![Helios Transit Gate](assets/intro/intro_04_transit.jpg) | ![Europa Flagship Battle](assets/missions/act4_europa.jpg) |

| Cockpit HUD & 3D Lollipop Scanner | Helios Sol System Transit Map |
| :---: | :---: |
| ![Cockpit HUD Diagram](docs/images/hud_diagram.png) | ![Sol System Sector Map](docs/images/sol_sector_map.png) |

## Inspirations
Sol Vector is an original love letter to classic space-flight simulations and grand science fiction, drawing inspiration from:
* ***Elite* (1984):** Backface-culled wireframe vessels, rotating Coriolis stations, and the 3D lollipop scanner.
* ***Wing Commander* (1990):** Tactical HUD clarity, illustrated campaign briefings, radio voice callouts, and ship progression.
* ***Star Wars*, *The Expanse*, and *Foundation*:** Interplanetary orbital logistics, hard-sci-fi frontier politics, and high-stakes starfighter dogfights.

## Key Features (`v0.9.8`)
* **Tactical Radio Voice & Cockpit Warnings (`F7`):** 12 offline radio-filtered voice cues (*Missile lock, Shields low, Hull critical, Overheat, Autopilot engaged, Transit drive ready, Hostile down, Docking clamps engaged, Clear to launch, Convoy under attack, Mission accomplished, Promoted*) with cooldowns, priority handling, and persistent `F7` ON/OFF toggle (`tools/generate_voices.py`).
* **Illustrated Intro & Mission Briefings (90s Sci-Fi Style):** Dedicated painted artwork for all 4 Intro slides, all 5 campaign operations (Ceres, Vesta, Eros, Mars, Europa), and local Convoy Escort/Bounty contracts (~450 KB total optimized).
* **Pilot Profile Creation & Custom Artwork:** Toggleable sci-fi cover art (`[B]`) and a 6-pilot portrait roster (*Valkyrie, Vortex, Phoenix, Falcon, Spectre, Blade*) with custom callsign entry saved to `save.json` and displayed inside the Station Terminal & Campaign Victory debrief.
* **Dual 3D Render Mode (`F5`) & Sector Planets:** Switch live between **Classic Wireframe** and **Solid Flat-Shaded 3D** with solar directional lighting, plus rotating background planets & moons (Luna, Mars, Ceres, Vesta, Eros, Jupiter) in every sector.
* **Classic Retro Feel & Accessible Controls:** Preserves the *Elite*-inspired 3D lollipop radar and full Keyboard/Numpad parity alongside optional Cursor-Follow Mouse Flight (`F3` / `F4`), reliable Nav-Computer Auto-Pilot (`C`), and `ESC` Pause Menu (`Resume / Title / Quit`).
* **3 Difficulty Presets (`F8`):** Switch live between **`CADET`** (relaxed), **`PILOT`** (standard), and **`ACE`** (veteran — tougher enemies, tighter gimbal cone, `+25%` bounty bonus), saved automatically in `settings.json`.
* **4-Act Campaign, Boss Flagship & Dynamic Contracts:** 5 story operations culminating with the `CS-TYPHON` Command Frigate at Europa, plus repeatable Convoy Escort & Gunship Bounty contracts and Countermeasure Flares (`V`).
* **Cockpit Space Audio (`F6`) & Transit-Tunnel Jump Animation:** 3-step audio mode (`ALL / SFX ONLY / MUTE`) with hull-conducted synth vibrations and an octagonal vector transit-tunnel sequence when jumping between sectors (`J`).
* **Pilot Ranks & Persistent Settings (`settings.json`):** Progress through 6 career ranks (*Cadet → Sol Vector Ace*) while resolution (`F11`), 3D render mode (`F5`), mouse Y-axis (`F4`), audio (`F6`), radio voice (`F7`), and difficulty (`F8`) save automatically.
* **Interactive 2D Sol Map (`G` / `F2`) & Auto-Save:** 7 real-world Solar System sectors with atomic JSON persistence (`~/.local/share/sol_vector/save.json`).

## Quick Start & Downloads

### Option A: Windows Standalone Executable (No Python Required)
1. Open the **[Releases](../../releases)** page on GitHub and download **`sol_vector.exe`** from the latest release.
2. Double-click `sol_vector.exe` to play.
   *(Note: Because this open-source binary is not code-signed, Windows SmartScreen may show a warning on first launch — click **More info → Run anyway**.)*

### Option B: Run from Source — Linux / macOS
Requires **Python 3.10+**.
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

### Option C: Run from Source — Windows (PowerShell or Command Prompt)
Requires **Python 3.10+** (check **"Add Python to PATH"** during installation).
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```
*(In PowerShell, if script execution is restricted, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once or use Command Prompt `cmd`.)*

### Option D: Raspberry Pi (ARM / Raspberry Pi OS)
* **Pi 4 / Pi 5 (64-bit):** Runs smoothly from source using Option B (`800×600` or `1024×768`).
* **Pi 3 / 3B+ / Zero 2 W:** Playable at **`800×600` (`F11`)** in **Classic Wireframe (`F5`)** mode.
* **Older / 32-bit Pis (Pi 2):** Install system packages to avoid slow `numpy` compilation:
  ```bash
  sudo apt install python3-numpy python3-pygame
  python3 -m venv --system-site-packages .venv
  source .venv/bin/activate
  python main.py
  ```
* **Audio tip:** If audio crackles on low-RAM boards, press `F6` for `SFX ONLY` or launch with `SDL_AUDIODRIVER=alsa python main.py`.

### Regenerating Tactical Radio Voice Clips (Optional)
```bash
pip install edge-tts scipy
python tools/generate_voices.py
```
*(Requires `ffmpeg` on `PATH` if regenerating clips; pre-generated clips in `assets/voice/` work offline out of the box.)*

## Running Tests

**Linux / macOS:**
```bash
source .venv/bin/activate
PYTHONPATH=. pytest -v
```

**Windows (PowerShell):**
```powershell
.venv\Scripts\activate
$env:PYTHONPATH="."
pytest -v
```

## Building Standalone Executable

### Linux (Standalone Binary & Desktop Launcher)
```bash
./build.sh
./install_desktop.sh
```

### Windows (Standalone `.exe`)
Run the included Windows build script (or build directly with PyInstaller using `;` for `--add-data`):
```bat
build.bat
```
Output executable: `dist\sol_vector.exe`.

## Roadmap
* **`v1.0.0` (Public Baseline):** Final playtesting of `v0.9.8`, standalone Linux/Windows binary verification, and official `v1.0.0` GitHub Release.
* **`v1.1.0` (Cockpit Immersion):** Embedded bottom cockpit dashboard (3D radar in center recess, physical illuminated gauges, status lamps, optional canopy struts) with `[F9]` Clean/Cockpit toggle.
* **`v1.2.0` (Choose Your Hull):** 3 selectable starter ships (*Interceptor*, *Corvette*, *Heavy Hauler*) during Pilot Registration with distinct base stats, 3D previews, and dashboard accents.
* **`v2.0.0` (Factional Warfare):** Selectable starting faction (**Solar Directorate**, **Belt Freeholders**, or **Outer-Rim Syndicate**) with dynamic IFF, faction docking rules, and branching campaign arcs.

## Documentation
* **[MANUAL.md](MANUAL.md)** — Illustrated Pilot's Field Manual (2482 AD Lore, Pilot Roster, Campaign Dossier, Vessel Chart, Astronomical Map & Command Reference)
* **[CHANGELOG.md](CHANGELOG.md)** — Version history and release notes
* **[CONTEXT.md](CONTEXT.md)** — Architecture overview and development handoff

## AI-Assisted Development & Experimentation
**Sol Vector** is the result of hands-on experimentation with **Google Gemini** and testing the capabilities of generative AI across a complete software engineering and game development workflow. From the custom 3D wireframe/flat-shaded rendering engine, flight physics, campaign structure, and automated `pytest` suite, to the 1990s-inspired sci-fi illustrations (cover art, pilot portraits, intro slides, and mission briefings) and technical documentation, Gemini was used extensively as an interactive development partner under human direction, testing, and curation. Tactical radio voice clips were generated offline using `edge-tts` and processed with `scipy`.

## License
Released under the [MIT License](LICENSE), Copyright (c) 2026 Tomo Popović.

This software (including pre-built executables such as `sol_vector.exe`) is provided **"as is"**, without warranty of any kind, express or implied. In no event shall the author or copyright holders be liable for any claim, damages, or other liability arising from the use of this software. See the [LICENSE](LICENSE) file for full terms.
