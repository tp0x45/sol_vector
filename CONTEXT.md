# SOL VECTOR — PROJECT CONTEXT & ARCHITECTURE HANDOFF

**Author:** Tomo Popović (developed in collaboration with Google Gemini)  
**Current Version:** `v0.8.2`  
**Tech Stack:** Python 3.10+, `pygame-ce`, `numpy`  
**License:** MIT  

---

## Completed in `v0.8.2`
- [x] **Pilot Profile Creation (`assets.py`, `hud.py`, `main.py`):** Choose from 6 illustrated male & female pilot portraits and enter a custom Callsign on New Career (`[N]`), persisted in `save.json` and shown in the Station Terminal.
- [x] **Illustrated Cover Art (`assets/title_1.jpg`, `assets/title_2.jpg`):** Toggleable (`[B]`) full-bleed sci-fi art on Title Screen & Intro slides with PyInstaller `--add-data "assets:assets"` support.
- [x] **Companion Docs & Tests:** Updated `README.md`, `MANUAL.md`, `CHANGELOG.md`, `CONTEXT.md`, `build.sh`, and `28` passing `pytest` tests.
