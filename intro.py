# intro.py

INTRO_SLIDES = [
    {
        "tag": "BRIEFING 01 / 04  //  THE SOLAR CONFEDERATION",
        "title": "2482 AD — ORBITAL FRONTIER",
        "mesh_kind": "station",
        "color_key": "HUD_CYAN",
        "lines": [
            "Humanity has mastered the fusion torch, spanning 5.20 AU from",
            "Luna and Mars to the Asteroid Belt and the moons of Jupiter.",
            "",
            "Every ton of Water-Ice, Titanium Ore, and Helium-3 moves along",
            "the Helios Transit Network—octagonal orbital beacons linking",
            "seven fortified hub stations across the Solar System.",
            "",
            "Outer-Rim Syndicates now threaten the Belt corridors. As an",
            "independent corvette captain out of Ceres, your mission is to",
            "keep the lanes open, upgrade your ship, and break the blockade.",
        ],
    },
    {
        "tag": "BRIEFING 02 / 04  //  FLIGHT & TACTICAL COMBAT",
        "title": "COCKPIT CONTROLS & 3D SCANNER",
        "mesh_kind": "corvette",
        "color_key": "HUD_PRIMARY",
        "lines": [
            "KEYBOARD / NUMPAD: [W/S] Pitch, [A/D] Roll, [Q/E] Yaw, [R/F] Thrust.",
            "OPTIONAL MOUSE: Press [F3] to steer with cursor ([F4] Invert-Y).",
            "",
            "GIMBALED LASERS [SPACE]: Keep an enemy's white lead circle inside",
            "the inner reticle ring for automatic intercept convergence.",
            "MATCH SPEED [X] to stay on a target's tail; [SHIFT] for fine aim.",
            "",
            "GUIDED TORPEDOES [M]: Wait for the red lock chime before firing.",
            "COUNTERMEASURE FLARES [V]: Deploy decoys when MISSILE ALERT flashes!",
            "3D LOLLIPOP RADAR: Stems above ellipse = above nose; below = under keel.",
        ],
    },
    {
        "tag": "BRIEFING 03 / 04  //  STATION DOCKING & ECONOMY",
        "title": "CORIOLIS HUBS, OUTFITTING & TRADE",
        "mesh_kind": "hauler",
        "color_key": "HUD_AMBER",
        "lines": [
            "Every sector hosts a rotating Coriolis orbital station.",
            "To dock: Press [N] to target the station, then [C] for Auto-Pilot,",
            "or fly manually into the front mail-slot at <= 85 m/s.",
            "",
            "Inside the Station Terminal, press [TAB] to switch 4 bays:",
            "  * SERVICES   : Refuel MASS, repair hull, rearm torpedoes & flares.",
            "  * OUTFITTING : Upgrade 6 ship systems (Shields, Drive, Cargo...).",
            "  * MARKET     : Buy low in Jovian moons, sell high at Luna/Mars.",
            "  * MISSIONS   : Accept 4-Act Campaign or local Escort/Bounty jobs.",
        ],
    },
    {
        "tag": "BRIEFING 04 / 04  //  INTERPLANETARY NAVIGATION",
        "title": "HOW TO JUMP BETWEEN SECTORS",
        "mesh_kind": "gate",
        "color_key": "HUD_CYAN",
        "lines": [
            "Traveling from Ceres to Vesta, Eros, Mars, or Jupiter is easy:",
            "",
            "  STEP 1: Press [G] (or [F2]) to open the 2D Sol System Map and",
            "          check connected sectors and reaction-mass (MASS) costs.",
            "  STEP 2: In flight, press [N] (Nav-Computer) until you lock onto",
            "          an amber TRANSIT GATE (e.g. TRANSIT GATE: VESTA).",
            "  STEP 3: Press [C] to let Auto-Pilot fly you within 260 m.",
            "  STEP 4: When prompted on HUD, press [J] to engage Transit Drive!",
            "",
            "Your profile auto-saves at every station and transit jump. Good hunting!",
        ],
    },
]


class IntroSequence:
    def __init__(self, slides=None):
        self.slides = slides if slides is not None else INTRO_SLIDES
        self.index = 0
        self.elapsed = 0.0
        self.finished = False

    @property
    def current_slide(self) -> dict:
        return self.slides[self.index]

    @property
    def total_slides(self) -> int:
        return len(self.slides)

    def update(self, dt: float):
        self.elapsed += dt

    def next_slide(self) -> bool:
        """Advance to next slide. Returns True if intro is now finished."""
        if self.index + 1 < len(self.slides):
            self.index += 1
            self.elapsed = 0.0
            return False
        self.finished = True
        return True

    def prev_slide(self):
        if self.index > 0:
            self.index -= 1
            self.elapsed = 0.0

    def skip(self):
        self.finished = True

    def reset(self):
        self.index = 0
        self.elapsed = 0.0
        self.finished = False
