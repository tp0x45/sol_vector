# SOL VECTOR (v0.1.3)

**Sol Vector** is a cross-platform 3D wireframe space combat, navigation, and orbital docking simulation written in Python. Inspired by *Elite* (1984), *Wing Commander* (1990), and *The Expanse*, it renders backface-culled vector ships, a 3D lollipop scanner, procedural 16-bit synth audio, and a branching Solar System transit network from Earth/Luna through the Asteroid Belt to the Jovian moons.

---

## Project Structure

```text
sol_vector/
├── main.py              # Main game loop, input handler, state machine
├── config.py            # Screen resolutions, color palette, ship & AI tuning
├── engine3d.py          # Orthonormal 3D rotation, backface culling, wireframe meshes
├── entities.py          # Player ship, Coriolis stations, Jump Buoys, AI raiders, weapons
├── solar_map.py         # 7-sector Sol System transit graph & fuel costs
├── hud.py               # Elite 3D scanner, Nav-Compass, cockpit gauges, F1 pause manual
├── sound.py             # Procedural NumPy/Pygame 16-bit synth sound effects
├── requirements.txt     # Python runtime dependencies
├── build.sh             # Standalone binary build script (PyInstaller)
├── install_desktop.sh   # Linux desktop launcher installer
├── README.md            # Installation, compilation & packaging guide
└── MANUAL.md            # Illustrated Pilot's Field Manual & Field Narrative
```

---

## 1. Development Environment Setup (`venv` & `pip`)

Sol Vector requires **Python 3.10+** and only two runtime libraries (`pygame-ce` and `numpy`).

### Linux / macOS
```bash
cd ~/Dropbox/code/sol_vector

# 1. Create an isolated virtual environment
python3 -m venv .venv

# 2. Activate the virtual environment
source .venv/bin/activate

# 3. Upgrade pip and install runtime dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 4. Launch the game
python main.py
```

### Windows (PowerShell)
```powershell
cd C:\path\to\sol_vector
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

---

## 2. Compiling a Standalone Executable (`PyInstaller`)

To package **Sol Vector** into a single standalone binary that runs without requiring a Python environment on the target machine:

### Step 1: Install PyInstaller inside `.venv`
```bash
source .venv/bin/activate
pip install pyinstaller
```

### Step 2: Compile with `build.sh` (or run PyInstaller directly)
Run the included build script:
```bash
chmod +x build.sh
./build.sh
```
Or invoke PyInstaller manually:
```bash
pyinstaller --noconfirm --onefile --windowed --name sol_vector main.py
```
* **Output Binary (Linux/macOS):** `dist/sol_vector`
* **Output Binary (Windows):** `dist\sol_vector.exe`

---

## 3. Creating a System / Desktop Installer (Linux)

To install the compiled binary into `~/.local/bin` and register a desktop application entry (`Sol Vector`) in your application menu:

```bash
chmod +x install_desktop.sh
./install_desktop.sh
```

This script:
1. Builds `dist/sol_vector` via `./build.sh` if it has not been compiled yet.
2. Copies the binary to `~/.local/bin/sol_vector`.
3. Generates an SVG vector icon in `~/.local/share/icons/sol_vector.svg`.
4. Writes `~/.local/share/applications/sol_vector.desktop` so you can launch **Sol Vector** directly from your desktop menu or terminal (`sol_vector`).

---

## 4. Quick Controls Summary

* **`F1`** — Pause simulation & display full in-game Tactical Flight Manual
* **`W/S/A/D/Q/E` or Numeric Keypad (`8/2/4/6/7/9`)** — Pitch, Roll, Yaw
* **`R/F` or `KP+`/`KP-`** — Throttle Up / Down (`Tab` for Afterburner)
* **`Space` or `KP0`** — Fire Twin Pulse Lasers (`M` or `KP.` for Guided Torpedo)
* **`T`** — Cycle All Targets | **`N`** — Nav-Computer (Station / Transit Gates)
* **`C`** — Toggle Nav-Computer Auto-Pilot | **`J`** — Engage Transit Gate Jump
* **`F11`** — Cycle Screen Resolution (`800×600`, `1024×768`, `1280×960`)

---

## Author & Acknowledgments

* **Author:** Tomo Popović
* **Developed with:** Google Gemini (AI-assisted architecture, 3D wireframe math, procedural audio synthesis, and documentation)

---

## License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.
