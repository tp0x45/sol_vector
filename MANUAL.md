# SOL VECTOR — PILOT'S FIELD MANUAL
### *Inner Planets to the Jovian Ice Rings — Flight Operations & Tactical Doctrine*

---

## PART I: DISPATCH FROM CERES ORBIT

**2314 AD. Humanity has mastered high-efficiency fusion torch drives, yet the stars remain out of reach.**

Every ton of steel, water, and reaction mass moves along the narrow orbital lanes between **Earth/Luna**, **Mars**, the **Main Asteroid Belt**, and the **moons of Jupiter**. There are no alien wormholes—only octagonal **Orbital Transit Beacons** anchored at Lagrange points and transfer windows, guiding ships through the dark between stations.

You command a light interceptor-corvette out of **Ceres Orbital Hub**. Pirate syndicates and rogue Belt raiders have begun blockading the refinery spurs around **Vesta** and running ambushes through the **Eros Asteroid Labyrinth**, cutting off critical shipments bound for **Ganymede** and **Europa**. Your orders are simple: keep the transit lanes open, upgrade your hull and systems at orbital stations, and survive the outer dark.

---

## PART II: COCKPIT SYSTEMS & THE 3D SCANNER

Your canopy projects a high-contrast phosphor wireframe overlay designed for zero-latency spatial awareness during high-G burns.

![Cockpit HUD and 3D Scanner](docs/images/hud_diagram.png)

### 1. Reading the 3D Lollipop Scanner (Bottom-Center)
Unlike flat 2D radars, your scanner projects a tilted horizontal reference plane around your ship:
* **Blip Position on the Ellipse:** Shows left/right (`X`) and ahead/behind (`Z`) bearing within `4,500 m`.
* **Vertical Lollipop Stem:** A stem rising **above** the ellipse means the contact is above your nose (`+Y`); a stem hanging **below** means it is beneath your keel (`-Y`).
* **Color Codes:**
  * **Cyan:** Orbital Docking Stations
  * **Amber:** Silicate Asteroids & Orbital Transit Gates
  * **Red:** Hostile Belt Raiders & Active Torpedoes
  * **White Ring:** Your currently locked target

### 2. The Nav-Compass Ring & Gimbal Assist (Center Reticle)
* **Nav-Compass Dot:** Solid dot = target ahead; hollow ring = target behind.
* **Gimbal Assist Ring:** When a hostile target's white lead-prediction circle falls inside the subtle inner reticle ring (`6.5°`), your twin pulse lasers automatically converge onto the target's intercept vector.

### 3. Ship Telemetry & Status Bars (Bottom-Left)
* **`SHLD` (Cyan):** Deflector shield charge. Regenerates automatically between hits (upgradeable at stations).
* **`HULL` (Green/Red):** Structural hull integrity. If `HULL` reaches `0%`, your ship suffers a fatal breach.
* **`MASS` (Amber):** Reaction mass reserves for your fusion torch drive. Every throttle burn and Transit Gate jump consumes `MASS`.
* **`HEAT` (Amber/Red):** Pulse laser thermal load. Sustained fire builds heat; hitting `100%` triggers a thermal lockout until barrels cool back below `25%`.

---

## PART III: NAVIGATING THE SOL SYSTEM NETWORK

The Solar System is structured as a network of **7 orbital sectors** linked by **Transit Gates**. Jumping between sectors consumes reaction mass (`MASS`), so always check your fuel gauge before burning for the outer planets.

![Sol System Sector Map](docs/images/sol_sector_map.png)

### How to Travel Between Planets & Moons
1. **Select a Waypoint (`N`):** Press **`N`** (Nav-Computer) to cycle exclusively between the local **Docking Station** and outgoing **Transit Gates**.
2. **Engage Auto-Pilot (`C`) or Fly Manually:** Press **`C`** to let the Nav-Computer align your nose and regulate your approach speed automatically, or fly manually using the Nav-Compass dot.
3. **Trigger the Transit Jump (`J`):** Once within **`260 m`** of a Transit Gate (confirmed by the cyan HUD prompt), press **`J`** to execute the interplanetary burn.

---

## PART IV: DOCKING, OUTFITTING & PILOT PROFILES

Every sector contains a rotating **Coriolis-class orbital station** where you can service your craft and install permanent hardware upgrades.

![Coriolis Station Docking Procedure](docs/images/docking_guide.png)

### Station Terminal Tabs (`TAB` to switch)
* **`[ SERVICES ]` Tab:**
  * **`1`:** Refuel Reaction Mass to 100% (`50 CR`)
  * **`2`:** Repair Hull Plating to 100% (`100 CR`)
  * **`3`:** Rearm +2 Guided Torpedoes (`150 CR`, up to bay capacity)
  * **`S`:** Manually save your pilot profile (`~/.local/share/sol_vector/save.json`)
* **`[ OUTFITTING ]` Tab (Levels 1–4):**
  * **`1` Deflector Matrix:** Raises shield capacity (`+35/lv`) and recharge rate (`+1.5/s`).
  * **`2` Fusion Torch Drive:** Increases top speed (`+45 m/s`) and cuts reaction mass consumption.
  * **`3` Thermal Laser Sinks:** Faster barrel cooling and reduced heat per pulse.
  * **`4` Extended Torpedo Bay:** Expands capacity (`6 -> 8 -> 10 -> 12`) and accelerates lock-on.
  * **`5` Composite Hull Plating:** Reinforces structural hull integrity (`+40/lv`).
* **Auto-Save:** Your credits, sector, ship condition, and installed upgrades are saved automatically whenever you dock, make a purchase, or transit between sectors. If destroyed, press **`Enter`** to reload your last save or **`Backspace`** to start a new career.

---

## PART V: COMBAT DOCTRINE

* **Gimbaled Pulse Lasers (`Space` / `KP0`):** Keep the enemy's **white lead-prediction circle** inside the inner gimbal ring (`6.5°`). Hold **`Shift`** for fine-aim precision, and press **`X`** to match your target's speed so you can stay on their tail.
* **Guided Torpedoes (`M` / `KP.`):** Keep a targeted Raider centered in front of your nose within `2,600 m`. An amber lock ring will shrink onto the target and turn **red** with an audio chime (`TORPEDO LOCKED [M]`).

---

## PART VI: COMPLETE COMMAND REFERENCE

| System | Primary Keys | Numeric Keypad (`NumLock ON`) | Function |
| :--- | :--- | :--- | :--- |
| **Pause / Manual** | `F1` | — | Pause flight & display tactical keybind manual |
| **Pitch Up / Down** | `W` / `S` or `Up` / `Down` | `KP 8` / `KP 2` | Rotate nose up or down |
| **Roll Left / Right** | `A` / `D` or `Left` / `Right` | `KP 4` / `KP 6` | Bank / roll around longitudinal axis |
| **Yaw Left / Right** | `Q` / `E` | `KP 7` / `KP 9` | Flat rudder turn left or right |
| **Fine-Aim** | `Shift` (hold) | — | Reduce turn sensitivity by 55% for precision aim |
| **Throttle** | `R` (Up) / `F` (Down) | `KP +` / `KP -` or `KP 5` | Adjust main fusion torch thrust |
| **Match Speed** | `X` | — | Match throttle to locked target's velocity |
| **Torch Boost** | `Tab` | — | `1.85x` emergency boost (high `MASS` burn) |
| **Pulse Lasers** | `Space` | `KP 0` | Fire twin gimbaled pulse lasers |
| **Guided Torpedo** | `M` | `KP .` (Del) | Launch homing torpedo (or dumbfire if unlocked) |
| **Target Cycle** | `T` | — | Cycle all contacts (Raiders, Stations, Gates) |
| **Nav-Computer** | `N` | — | Cycle navigation waypoints (Station & Transit Gates) |
| **Nav Auto-Pilot** | `C` | — | Toggle automated alignment & approach to target |
| **Transit Jump** | `J` | — | Jump to destination sector (within `260 m` of Gate) |
| **Station Tabs** | `Tab` / `Left` / `Right` | — | Switch between Services and Outfitting while docked |
| **Display Mode** | `F11` | — | Cycle `800×600`, `1024×768`, and `1280×960` |
| **Combat Drill** | `P` | — | Spawn 2 additional Belt Raiders in current sector |
| **Reload / New / Quit** | `Enter` / `Backspace` / `Esc` | — | Reload save or new career on breach / Exit game |
