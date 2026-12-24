# SOL VECTOR — PROJECT CONTEXT & ARCHITECTURE HANDOFF

**Author:** Tomo Popović (developed in collaboration with Google Gemini)  
**Current Version:** `v0.8.3`  
**Tech Stack:** Python 3.10+, `pygame-ce`, `numpy`  
**License:** MIT  

---

## Completed in `v0.8.3`
- [x] **Illustrated Intro Slides (`assets/intro/`):** 4 painted 90s sci-fi briefing illustrations integrated into `draw_intro_overlay()`.
- [x] **Illustrated Mission Briefings (`assets/missions/`):** 6 tactical illustrations integrated into the `[ MISSIONS ]` tab for all 5 campaign acts and local Escort/Bounty contracts.
- [x] **Lightweight Asset Pipeline (`assets.py`):** Lazy-loaded, scaled `480×360` JPEGs (~450 KB total) with PyInstaller bundling (`build.sh`).
- [x] **Companion Docs & Tests:** Updated `README.md`, `CHANGELOG.md`, `CONTEXT.md`, and `30` passing `pytest` tests.

## Next Roadmap Milestone (`v0.9.0`)
- Campaign Victory / Debrief screen after Act IV at Europa (pilot portrait, final rank, combat & trade stats), dispatcher portrait next to briefings, and refreshed `MANUAL.md` screenshots before `v1.0.0`.
