# SOL VECTOR — PILOT'S FIELD MANUAL
### *Inner Planets to the Jovian Ice Rings — Flight Operations & Tactical Doctrine*

---

## PART I: DISPATCH FROM CERES ORBIT

**2314 AD. Humanity has mastered high-efficiency fusion torch drives, yet the stars remain out of reach.**

Every ton of steel, water, and reaction mass moves along the narrow orbital lanes between **Earth/Luna**, **Mars**, the **Main Asteroid Belt**, and the **moons of Jupiter**. There are no alien wormholes—only octagonal **Orbital Transit Beacons** anchored at Lagrange points and transfer windows, guiding ships through the dark between stations.

You command a light interceptor-corvette out of **Ceres Orbital Hub**. Pirate syndicates and rogue Belt raiders have begun blockading the refinery spurs around **Vesta** and running ambushes through the **Eros Asteroid Labyrinth**, cutting off critical shipments bound for **Ganymede** and **Europa**. Dock at orbital hubs to accept **Campaign Contracts**, upgrade your ship, and reopen the outer dark.

---

## PART II: COCKPIT SYSTEMS & THE 3D SCANNER

Your canopy projects a high-contrast phosphor wireframe overlay designed for zero-latency spatial awareness during high-G burns.

![Cockpit HUD and 3D Scanner](docs/images/hud_diagram.png)

### 1. Reading the 3D Lollipop Scanner (Bottom-Center)
Unlike flat 2D radars, your scanner projects a tilted horizontal reference plane around your ship:
* **Blip Position on the Ellipse:** Shows left/right (`X`) and ahead/behind (`Z`) bearing within `4,500 m`.
* **Vertical Lollipop Stem:** A stem rising **above** the ellipse means the contact is above your nose (`+Y`); a stem hanging **below** means it is beneath your keel (`-Y`).
* **Color Codes:** Cyan = Stations, Amber = Asteroids & Transit Gates, Red = Raiders & Torpedoes, White Ring = Locked Target.

### 2. Nav-Compass, Gimbal Assist & Tactical Comms
* **Nav-Compass Dot:** Solid dot = target ahead; hollow ring = target behind.
* **Gimbal Assist Ring (`6.5°`):** When an enemy's white lead-prediction circle falls inside the subtle inner reticle ring, your twin pulse lasers automatically converge onto the intercept vector.
* **Tactical Comms Bar (Top-Center):** Displays live dispatches from orbital control and mission updates.

---

## PART III: NAVIGATING THE SOL SYSTEM NETWORK

The Solar System is structured as a network of **7 orbital sectors** linked by **Transit Gates**. Press **`G`** (or **`F2`**) during flight to open the interactive **2D Sol System Transit Chart**, showing your current sector (`[YOU]`), active mission target (`[OBJ]`), and `MASS` jump costs.

![Sol System Sector Map](docs/images/sol_sector_map.png)

### How to Travel Between Planets & Moons
1. **Check the Chart (`G` / `F2`):** Plan your route and verify reaction mass (`MASS`) costs.
2. **Select a Waypoint (`N`):** Cycle between the local **Docking Station** and outgoing **Transit Gates**.
3. **Auto-Pilot (`C`) & Jump (`J`):** Press **`C`** to approach automatically; once within **`260 m`** of a gate, press **`J`** to transit.

---

## PART IV: STATION TERMINAL — SERVICES, OUTFITTING & MISSIONS

Every sector contains a rotating **Coriolis-class orbital station**. Once docked, press **`TAB`** (or **`Left` / `Right`**) to switch between the three terminal tabs:

![Coriolis Station Docking Procedure](docs/images/docking_guide.png)

* **`[ SERVICES ]` Tab:** Refuel (`1`, `50 CR`), Repair Hull (`2`, `100 CR`), Rearm +2 Torpedoes (`3`, `150 CR`), Manual Save (`S`).
* **`[ OUTFITTING ]` Tab (Levels 1–4):** Upgrade Deflector Matrix (`1`), Fusion Torch Drive (`2`), Thermal Laser Sinks (`3`), Extended Torpedo Bay (`4`), and Composite Hull Plating (`5`).
* **`[ MISSIONS ]` Tab (4-Act Campaign):** Accept the next operation (`1`), review briefings, claim rewards (`1`) once kills are completed in the target sector, or abort (`2`).
* **Auto-Save:** Your credits, sector, upgrades, and campaign progress auto-save to `~/.local/share/sol_vector/save.json`.

---

## PART V: COMBAT DOCTRINE

* **Gimbaled Pulse Lasers (`Space` / `KP0`):** Keep the enemy's **white lead-prediction circle** inside the inner gimbal ring. Hold **`Shift`** for fine-aim precision, and press **`X`** to match your target's speed.
* **Guided Torpedoes (`M` / `KP.`):** Keep a targeted Raider centered within `2,600 m` until the lock ring turns **red** with an audio chime (`TORPEDO LOCKED [M]`).

---

## PART VI: COMPLETE COMMAND REFERENCE

| System | Primary Keys | Numeric Keypad (`NumLock ON`) | Function |
| :--- | :--- | :--- | :--- |
| **Pause / Manual** | `F1` | — | Pause flight & display tactical keybind manual |
| **Sol System Map** | `G` or `F2` | — | Toggle 2D orbital transit chart & mission objective |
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
| **Station Tabs** | `Tab` / `Left` / `Right` | — | Switch Services / Outfitting / Missions while docked |
| **Display Mode** | `F11` | — | Cycle `800×600`, `1024×768`, and `1280×960` |
| **Combat Drill** | `P` | — | Spawn 2 additional Belt Raiders in current sector |
| **Reload / New / Quit** | `Enter` / `Backspace` / `Esc` | — | Reload save or new career on breach / Exit game |
