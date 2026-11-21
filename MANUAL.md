# SOL VECTOR — PILOT'S FIELD MANUAL
### *Inner Planets to the Jovian Ice Rings — Flight Operations & Tactical Doctrine*

---

## PART I: DISPATCH FROM CERES ORBIT

**2314 AD. Humanity has mastered the fusion torch, yet the stars remain out of reach.**

Every ton of steel, water, and reaction mass moves along the narrow orbital lanes between **Earth/Luna**, **Mars**, the **Main Asteroid Belt**, and the **moons of Jupiter**. There are no alien wormholes—only octagonal **Epstein Transit Beacons** anchored at Lagrange points and orbital transfer windows, guiding ships through the dark between stations.

You command a light interceptor-corvette out of **Ceres Orbital Hub**. Pirate syndicates and rogue Belt raiders have begun blockading the refinery spurs around **Vesta** and running ambushes through the **Eros Asteroid Labyrinth**, cutting off critical shipments bound for **Ganymede** and **Europa**. Your orders are simple: keep the transit lanes open, manage your reaction mass carefully, dock to rearm and repair, and survive the outer dark.

---

## PART II: COCKPIT SYSTEMS & THE 3D SCANNER

Your canopy projects a high-contrast phosphor wireframe overlay designed for zero-latency spatial awareness during high-G burns.

![Cockpit HUD and Elite 3D Scanner](docs/images/hud_diagram.png)

### 1. Reading the *Elite* 3D Lollipop Scanner (Bottom-Center)
Unlike flat 2D radars, your scanner projects a tilted horizontal reference plane around your ship:
* **Blip Position on the Ellipse:** Shows left/right (`X`) and ahead/behind (`Z`) bearing within `4,500 m`.
* **Vertical Lollipop Stem:** A stem rising **above** the ellipse means the contact is above your nose (`+Y`); a stem hanging **below** means it is beneath your keel (`-Y`).
* **Color Codes:**
  * **Cyan:** Orbital Docking Stations
  * **Amber:** Silicate Asteroids & Hyperspace Transit Gates
  * **Red:** Hostile Belt Raiders & Active Torpedoes
  * **White Ring:** Your currently locked target

### 2. The Nav-Compass Ring (Center Reticle)
Around your center crosshair sits a circular directional ring with a moving indicator dot:
* **Solid Dot:** Your locked target is in the forward hemisphere ahead of your nose—steer toward the dot to bring it into your sights.
* **Hollow Ring:** Your locked target is **behind** you—pull hard on pitch (`W`/`S`) until the hollow ring turns solid.

### 3. Ship Telemetry & Status Bars (Bottom-Left)
* **`SHLD` (Cyan):** Deflector shield charge. Regenerates automatically at `3.5%/s` between hits.
* **`HULL` (Green/Red):** Structural hull integrity. If `HULL` reaches `0%`, your ship suffers a fatal breach.
* **`MASS` (Amber):** Reaction mass reserves for your Epstein drive. Every throttle burn and Transit Gate jump consumes `MASS`. If `MASS` hits `0%`, your engines cut out and you drift on inertia.
* **`HEAT` (Amber/Red):** Pulse laser thermal load. Sustained fire builds heat; hitting `100%` triggers a thermal lockout until barrels cool back below `25%`.

---

## PART III: NAVIGATING THE SOL SYSTEM MAZE

The Solar System is structured as a network of **7 orbital sectors** linked by **Transit Gates**. Jumping between sectors consumes reaction mass (`MASS`), so always check your fuel gauge before burning for the outer planets.

![Sol System Sector Maze](docs/images/sol_sector_map.png)

### How to Travel Between Planets & Moons
1. **Select a Waypoint (`N`):** Press **`N`** (Nav-Computer) to cycle exclusively between the local **Docking Station** and outgoing **Transit Gates**.
2. **Engage Auto-Pilot (`C`) or Fly Manually:** Press **`C`** to let the Nav-Computer align your nose and regulate your approach speed automatically, or fly manually using the Nav-Compass dot.
3. **Trigger the Transit Jump (`J`):** Once within **`260 m`** of a Transit Gate (confirmed by the cyan HUD prompt), press **`J`** to execute the interplanetary burn.

---

## PART IV: DOCKING & STATION OPERATIONS

Every sector contains a rotating **Coriolis-class orbital station** where you can replenish reaction mass, weld hull plating, and reload torpedoes.

![Coriolis Station Docking Procedure](docs/images/docking_guide.png)

### Manual & Assisted Docking Checklist
1. Press **`N`** until the sector station (e.g., *Ceres Orbital Hub*) is targeted in **cyan**.
2. Approach the front face bearing the rotating rectangular **mail-slot** entrance.
3. Align your nose straight into the docking corridor (`W/S/Q/E`) and throttle down (`F` or `KP-`) to **`85 m/s` or slower**—or press **`C`** to let the Nav-Computer fly the final approach automatically.
4. Once inside the corridor at safe speed, docking clamps engage automatically and open the **Station Service Terminal**:
   * **`1` (or `KP1`):** Refuel Reaction Mass to 100% (`50 CR`)
   * **`2` (or `KP2`):** Repair Hull Plating to 100% (`100 CR`)
   * **`3` (or `KP3`):** Rearm +2 Guided Torpedoes (`150 CR`)
   * **`Enter`:** Release clamps and launch back into orbit

---

## PART V: COMBAT DOCTRINE

* **Lead Your Shots:** Pulse laser bolts travel at `1,250 m/s`. When targeting an enemy Raider (`T`), steer your crosshair onto the **white lead-prediction circle** ahead of the ship rather than the hull itself. Listen for the high-pitched metallic **hit ping** confirming impacts.
* **Guided Torpedoes (`M`):** Keep a targeted Raider centered in front of your nose within `2,600 m`. An amber lock ring will shrink onto the target and turn **red** with an audio chime (`TORPEDO LOCKED [M]`). A single guided torpedo (`65` damage) destroys a standard Belt Raider.

---

## PART VI: COMPLETE COMMAND REFERENCE

| System | Primary Keys | Numeric Keypad (`NumLock ON`) | Function |
| :--- | :--- | :--- | :--- |
| **Pause / Manual** | `F1` | — | Pause flight & display tactical keybind manual |
| **Pitch Up / Down** | `W` / `S` or `Up` / `Down` | `KP 8` / `KP 2` | Rotate nose up or down |
| **Roll Left / Right** | `A` / `D` or `Left` / `Right` | `KP 4` / `KP 6` | Bank / roll around longitudinal axis |
| **Yaw Left / Right** | `Q` / `E` | `KP 7` / `KP 9` | Flat rudder turn left or right |
| **Throttle** | `R` (Up) / `F` (Down) | `KP +` / `KP -` or `KP 5` | Adjust main Epstein drive thrust |
| **Afterburner** | `Tab` | — | `1.85x` emergency boost (high `MASS` burn) |
| **Pulse Lasers** | `Space` | `KP 0` | Fire twin forward pulse lasers |
| **Guided Torpedo** | `M` | `KP .` (Del) | Launch homing torpedo (or dumbfire if unlocked) |
| **Target Cycle** | `T` | — | Cycle all contacts (Raiders, Stations, Gates) |
| **Nav-Computer** | `N` | — | Cycle navigation waypoints (Station & Transit Gates) |
| **Nav Auto-Pilot** | `C` | — | Toggle automated alignment & approach to target |
| **Transit Jump** | `J` | — | Jump to destination sector (within `260 m` of Gate) |
| **Display Mode** | `F11` | — | Cycle `800×600`, `1024×768`, and `1280×960` |
| **Combat Drill** | `P` | — | Spawn 2 additional Belt Raiders in current sector |
| **Restart / Quit** | `Backspace` / `Esc` | — | Restart after hull breach / Exit game |
