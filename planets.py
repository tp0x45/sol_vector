# planets.py
import numpy as np
from engine3d import Orientation, create_planet_mesh

SECTOR_CELESTIALS = {
    "LUNA":     {"name": "LUNA",     "radius": 1400.0, "pos": (-2600.0, -1100.0, 5800.0), "color": (165, 175, 190), "spin": 0.015},
    "MARS":     {"name": "MARS",     "radius": 1950.0, "pos": (2800.0, -1200.0, 6200.0),  "color": (215, 110, 75),  "spin": 0.020},
    "EROS":     {"name": "433 EROS", "radius": 950.0,  "pos": (-2400.0, 900.0, 5200.0),   "color": (185, 155, 110), "spin": 0.032},
    "CERES":    {"name": "1 CERES",  "radius": 1500.0, "pos": (2500.0, -1050.0, 5900.0),  "color": (135, 175, 165), "spin": 0.018},
    "VESTA":    {"name": "4 VESTA",  "radius": 1250.0, "pos": (-2500.0, -900.0, 5600.0),  "color": (195, 165, 120), "spin": 0.024},
    "GANYMEDE": {"name": "JUPITER",  "radius": 2900.0, "pos": (3600.0, 1200.0, 7600.0),   "color": (220, 165, 115), "spin": 0.025},
    "EUROPA":   {"name": "JUPITER",  "radius": 3200.0, "pos": (-3400.0, 1300.0, 7400.0),  "color": (225, 155, 105), "spin": 0.028},
}


class BackgroundPlanet:
    """Distant celestial backdrop anchored in sector space (non-collidable)."""
    def __init__(self, sector_id: str):
        spec = SECTOR_CELESTIALS.get(sector_id, SECTOR_CELESTIALS["CERES"])
        self.name = spec["name"]
        self.kind = "planet"
        self.pos = np.array(spec["pos"], dtype=np.float64)
        self.orient = Orientation()
        self.mesh = create_planet_mesh(radius=spec["radius"], lat_steps=6, lon_steps=12)
        self.color = spec["color"]
        self.spin_rate = spec["spin"]
        self.hit_flash = 0.0
        self.alive = True

    def update(self, dt: float):
        self.orient.yaw(self.spin_rate * dt)
