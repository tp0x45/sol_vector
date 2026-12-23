# SOL VECTOR — PROJECT CONTEXT & ARCHITECTURE HANDOFF

**Author:** Tomo Popović (developed in collaboration with Google Gemini)  
**Current Version:** `v0.3.0`  
**Tech Stack:** Python 3.10+, `pygame-ce` (2D vector rasterizer & input/mixer), `numpy` (3D vector math & procedural audio synthesis)  
**License:** MIT  

---

## 1. Core Vision & Aesthetic Direction
**Sol Vector** is a cross-platform 3D wireframe space combat, flight, and orbital navigation simulation built as an original hard-sci-fi Solar System setting (2314 AD) with zero external binary assets.

---

## 2. Completed in `v0.3.0` (Vessel Variety, Mouse Flight & Engine Audio)
- [x] **New Wireframe Vessel Classes:** `EnemyGunship` (heavy twin-hull, 125 HP, dual bursts, 900 CR), `CargoHauler` (ambient freighters), and `PatrolCorvette` (friendly station defenders engaging raiders).
- [x] **Virtual-Joystick Mouse Steering (`F3`):** Proportional mouse pitch/yaw with LMB lasers, RMB torpedoes, and scroll-wheel throttle.
- [x] **Procedural Engine Hum (`sound.py`):** Seamless looping fusion torch hum dynamically scaled by throttle and afterburner.
- [x] **Companion Docs & Tests:** Updated `README.md`, `MANUAL.md`, `CHANGELOG.md`, `CONTEXT.md`, and expanded `pytest` suite (`12` tests).

---

## 3. Potential Future Ideas (`v0.4.0+`)
1. **Escort & Cargo Trading Contracts:** Protect a `CargoHauler` to a transit gate or buy/sell commodities (Water-Ice, Titanium, He-3) between Inner Planets and the Belt.
2. **Depth-Dimmed Wireframes & Vectorized NumPy Renderer:** Distance-based line brightness and matrix-batched vertex transforms for larger fleet battles.
3. **Title Screen & Settings Menu:** Dedicated launch screen with Continue / New Career / Controls / Resolution options.
