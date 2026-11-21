# solar_map.py
SECTORS = {
    "LUNA": {
        "name": "EARTH / LUNA ORBIT",
        "station": "Tranquility Orbital Ring",
        "threat": "LOW (UNN PATROL)",
        "raiders": 1,
        "asteroids": 4,
        "links": [
            {"to": "MARS", "fuel_cost": 18, "label": "Hohmann Corridor -> Mars"},
            {"to": "EROS", "fuel_cost": 22, "label": "Inner Belt Drift -> Eros"},
        ],
    },
    "MARS": {
        "name": "MARS / PHOBOS DOCKS",
        "station": "Olympus Fleet Anchorage",
        "threat": "MODERATE (MCRN BORDER)",
        "raiders": 2,
        "asteroids": 6,
        "links": [
            {"to": "LUNA", "fuel_cost": 18, "label": "Inner Transfer -> Luna"},
            {"to": "CERES", "fuel_cost": 20, "label": "Belt Mainline -> Ceres"},
            {"to": "VESTA", "fuel_cost": 16, "label": "South Belt Spur -> Vesta"},
        ],
    },
    "EROS": {
        "name": "EROS ASTEROID LABYRINTH",
        "station": "Eros Spin-Station",
        "threat": "HIGH (OPA AMBUSH ZONE)",
        "raiders": 3,
        "asteroids": 14,
        "links": [
            {"to": "LUNA", "fuel_cost": 22, "label": "Inner Return -> Luna"},
            {"to": "CERES", "fuel_cost": 15, "label": "Silicate Ridge -> Ceres"},
        ],
    },
    "CERES": {
        "name": "BELT // CERES ORBIT",
        "station": "Ceres Orbital Hub",
        "threat": "MODERATE (BELT RAIDERS)",
        "raiders": 2,
        "asteroids": 10,
        "links": [
            {"to": "MARS", "fuel_cost": 20, "label": "Mars Corridor -> Phobos"},
            {"to": "EROS", "fuel_cost": 15, "label": "Rock-Hopper Lane -> Eros"},
            {"to": "VESTA", "fuel_cost": 14, "label": "Mid-Belt Vector -> Vesta"},
            {"to": "GANYMEDE", "fuel_cost": 28, "label": "Outer Burn -> Ganymede"},
        ],
    },
    "VESTA": {
        "name": "VESTA REFINERY BELT",
        "station": "Vesta Foundry Station",
        "threat": "HIGH (PIRATE BLOCKADE)",
        "raiders": 3,
        "asteroids": 12,
        "links": [
            {"to": "MARS", "fuel_cost": 16, "label": "Inner Burn -> Mars"},
            {"to": "CERES", "fuel_cost": 14, "label": "Belt Mainline -> Ceres"},
            {"to": "EUROPA", "fuel_cost": 26, "label": "Jovian Sling -> Europa"},
        ],
    },
    "GANYMEDE": {
        "name": "JUPITER // GANYMEDE MIRRORS",
        "station": "Ganymede Agri-Dome Hub",
        "threat": "MODERATE (JOVIAN PATROL)",
        "raiders": 2,
        "asteroids": 8,
        "links": [
            {"to": "CERES", "fuel_cost": 28, "label": "Inward Burn -> Ceres"},
            {"to": "EUROPA", "fuel_cost": 12, "label": "Jovian Moon Hop -> Europa"},
        ],
    },
    "EUROPA": {
        "name": "JUPITER // EUROPA ICE RING",
        "station": "Conamara Sub-Ice Relay",
        "threat": "EXTREME (BLACK-OPS CORVETTES)",
        "raiders": 4,
        "asteroids": 15,
        "links": [
            {"to": "VESTA", "fuel_cost": 26, "label": "Inward Burn -> Vesta"},
            {"to": "GANYMEDE", "fuel_cost": 12, "label": "Jovian Moon Hop -> Ganymede"},
        ],
    },
}
