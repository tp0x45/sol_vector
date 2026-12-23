# SOL VECTOR — PROJECT CONTEXT & ARCHITECTURE HANDOFF

**Author:** Tomo Popović (developed in collaboration with Google Gemini)  
**Current Version:** `v0.5.0`  
**Tech Stack:** Python 3.10+, `pygame-ce`, `numpy`  
**License:** MIT  

---

## Completed in `v0.5.0`
- [x] **Repeatable Side Contracts (`missions.py`, `entities.py`, `main.py`):** Local **Convoy Escort** (`EscortFreighter` flying station -> gate) and **Gunship Bounty** contracts available alongside the 4-Act campaign.
- [x] **6th Upgrade Track (`upgrades.py`):** `cargo_bay` (*Expanded Cargo Bay*, `12t -> 24t`).
- [x] **Illustrated Manual (`MANUAL.md` + `docs/images/vessels_roster.png`):** Full 2314 AD lore, 4-Act story guide, and procedural 3D wireframe recognition chart of all 4 vessel classes.
- [x] **Companion Docs & Tests:** Updated `README.md`, `MANUAL.md`, `CHANGELOG.md`, `CONTEXT.md`, and `17` passing `pytest` tests.

## Next Roadmap Milestone (`v0.6.0`)
- Syndicate Command Frigate (Act IV boss at Europa), enemy torpedoes + countermeasures (Chaff/Flares), and cockpit hit-shake/flash feedback.
