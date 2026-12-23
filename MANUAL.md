# SOL VECTOR — PILOT'S FIELD MANUAL
### *Inner Planets to the Jovian Ice Rings — Flight Operations & Tactical Doctrine*

---

## PART I: DISPATCH FROM CERES ORBIT

**2314 AD. Humanity has mastered high-efficiency fusion torch drives, yet the stars remain out of reach.**

Every ton of steel, water, and reaction mass moves along the narrow orbital lanes between **Earth/Luna**, **Mars**, the **Main Asteroid Belt**, and the **moons of Jupiter**. Commercial **Cargo Haulers** and **Solar Directorate Patrol Corvettes** ply the corridors around orbital hubs, while **Belt Raiders** and heavy **Syndicate Gunships** ambush transit lanes. Dock at orbital hubs to accept **Campaign Contracts**, upgrade your ship, and reopen the outer dark.

---

## PART II: COCKPIT SYSTEMS, VESSEL CLASSES & 3D SCANNER

![Cockpit HUD and 3D Scanner](docs/images/hud_diagram.png)

### 1. Vessel Identification (IFF)
* **Belt Raider (Red):** Agile light interceptor (`60` hull, `450 CR` bounty).
* **Syndicate Gunship (Orange):** Heavy twin-hull attacker (`125` hull, twin cannon bursts, `900 CR` bounty).
* **Patrol Corvette (Cyan):** Friendly Directorate escort that orbits stations and engages nearby hostiles.
* **Cargo Hauler (Green):** Neutral orbital freighter running supply loops around hubs.

### 2. Mouse Flight Mode (`F3`)
Press **`F3`** at any time to toggle **Virtual-Joystick Mouse Steering**:
* Move the cursor away from the center reticle to pitch and yaw proportionally.
* **Left Click:** Fire gimbaled pulse lasers.
* **Right Click:** Launch guided torpedo.
* **Scroll Wheel:** Adjust main fusion torch throttle.

---

## PART III: NAVIGATING THE SOL SYSTEM NETWORK

Press **`G`** (or **`F2`**) during flight to open the interactive **2D Sol System Transit Chart**, showing your current sector (`[YOU]`), active mission target (`[OBJ]`), and `MASS` jump costs.

![Sol System Sector Map](docs/images/sol_sector_map.png)

---

## PART IV: STATION TERMINAL — SERVICES, OUTFITTING & MISSIONS

Once docked at any Coriolis station, press **`TAB`** (or **`Left` / `Right`**) to switch between **`[ SERVICES ]`**, **`[ OUTFITTING ]`**, and **`[ MISSIONS ]`**.

![Coriolis Station Docking Procedure](docs/images/docking_guide.png)

* **Auto-Save:** Credits, sector, upgrades, and campaign progress auto-save to `~/.local/share/sol_vector/save.json`.

---

## PART V: COMPLETE COMMAND REFERENCE

| System | Primary Keys | Numeric Keypad / Mouse | Function |
| :--- | :--- | :--- | :--- |
| **Pause / Manual** | `F1` | — | Pause flight & display tactical keybind manual |
| **Sol System Map** | `G` or `F2` | — | Toggle 2D orbital transit chart & mission objective |
| **Mouse Flight** | `F3` | Mouse + LMB/RMB/Wheel | Toggle virtual-joystick mouse steering |
| **Pitch Up / Down** | `W` / `S` or `Up` / `Down` | `KP 8` / `KP 2` | Rotate nose up or down |
| **Roll Left / Right** | `A` / `D` or `Left` / `Right` | `KP 4` / `KP 6` | Bank / roll around longitudinal axis |
| **Yaw Left / Right** | `Q` / `E` | `KP 7` / `KP 9` | Flat rudder turn left or right |
| **Fine-Aim** | `Shift` (hold) | — | Reduce turn sensitivity by 55% for precision aim |
| **Throttle** | `R` (Up) / `F` (Down) | `KP +` / `KP -` / Wheel | Adjust main fusion torch thrust |
| **Match Speed** | `X` | — | Match throttle to locked target's velocity |
| **Torch Boost** | `Tab` | — | `1.85x` emergency boost (high `MASS` burn) |
| **Pulse Lasers** | `Space` | `KP 0` / Left Click | Fire twin gimbaled pulse lasers |
| **Guided Torpedo** | `M` | `KP .` / Right Click | Launch homing torpedo (or dumbfire if unlocked) |
| **Target Cycle** | `T` | — | Cycle all contacts |
| **Nav-Computer** | `N` | — | Cycle navigation waypoints (Station & Transit Gates) |
| **Nav Auto-Pilot** | `C` | — | Toggle automated alignment & approach to target |
| **Transit Jump** | `J` | — | Jump to destination sector (within `260 m` of Gate) |
| **Station Tabs** | `Tab` / `Left` / `Right` | — | Switch Services / Outfitting / Missions while docked |
| **Display Mode** | `F11` | — | Cycle `800×600`, `1024×768`, and `1280×960` |
| **Combat Drill** | `P` | — | Spawn Raider + Syndicate Gunship wave |
| **Reload / New / Quit** | `Enter` / `Backspace` / `Esc` | — | Reload save or new career on breach / Exit game |
