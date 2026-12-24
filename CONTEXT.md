# SOL VECTOR — PROJECT CONTEXT & ARCHITECTURE HANDOFF

**Author:** Tomo Popović (developed in collaboration with Google Gemini)  
**Current Version:** `v0.8.1`  
**Tech Stack:** Python 3.10+, `pygame-ce`, `numpy`  
**License:** MIT  

---

## Completed in `v0.8.1`
- [x] **Pilot Rank System (`ranks.py`):** 6 ranks (*Cadet -> Sol Vector Ace*) driven by kills, completed trades, campaign operations, and side contracts, displayed on Title Screen, HUD, and Station Terminal with promotion commendations.
- [x] **Persistent User Settings (`settings.py`):** Atomic `~/.local/share/sol_vector/settings.json` saving resolution, render mode (`F5`), mouse Y-axis (`F4`), and audio mode (`F6`).
- [x] **Bugfix:** Fixed `draw_intro_overlay()` keyword argument mismatch from `v0.8.0`.
- [x] **Companion Docs & Tests:** Updated `README.md`, `MANUAL.md`, `CHANGELOG.md`, `CONTEXT.md`, and `26` passing `pytest` tests.

## Next Polish Ideas Before `v1.0.0`
- Optional custom Intro slide artwork, refreshed `MANUAL.md` screenshots (Title Screen, Solid 3D, Market, Sol Map), final economy/combat balance pass, and `build.sh` / `install_desktop.sh` verification.
