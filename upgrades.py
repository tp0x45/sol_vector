# upgrades.py
import config

MAX_UPGRADE_LEVEL = 4

UPGRADE_CATALOG = [
    {
        "key": "shields",
        "name": "DEFLECTOR MATRIX",
        "costs": [0, 600, 1200, 2200],
        "desc": "+35 SHLD CAP, +1.5/s REGEN",
    },
    {
        "key": "thrusters",
        "name": "FUSION TORCH DRIVE",
        "costs": [0, 700, 1400, 2500],
        "desc": "+45 m/s MAX SPD, -13% MASS BURN",
    },
    {
        "key": "cooling",
        "name": "THERMAL LASER SINKS",
        "costs": [0, 550, 1100, 2000],
        "desc": "FASTER COOLING, LOWER HEAT/SHOT",
    },
    {
        "key": "torpedo_bay",
        "name": "EXTENDED TORPEDO BAY",
        "costs": [0, 500, 1000, 1800],
        "desc": "+2 TORP CAPACITY, FASTER LOCK",
    },
    {
        "key": "hull_armor",
        "name": "COMPOSITE HULL PLATING",
        "costs": [0, 650, 1300, 2300],
        "desc": "+40 MAX HULL INTEGRITY",
    },
    {
        "key": "cargo_bay",
        "name": "EXPANDED CARGO BAY",
        "costs": [0, 450, 950, 1750],
        "desc": "+4t CARGO HOLD CAPACITY (MAX 24t)",
    },
]

CATALOG_BY_KEY = {item["key"]: item for item in UPGRADE_CATALOG}


def default_upgrades() -> dict:
    return {item["key"]: 1 for item in UPGRADE_CATALOG}


def sanitize_upgrades(raw: dict | None) -> dict:
    base = default_upgrades()
    if not isinstance(raw, dict):
        return base
    for k in base:
        val = raw.get(k, 1)
        if isinstance(val, int):
            base[k] = max(1, min(MAX_UPGRADE_LEVEL, val))
    return base


def get_next_upgrade_cost(key: str, current_level: int) -> int | None:
    item = CATALOG_BY_KEY.get(key)
    if not item or current_level >= MAX_UPGRADE_LEVEL:
        return None
    return item["costs"][current_level]


def compute_ship_stats(upgrades: dict) -> dict:
    u = sanitize_upgrades(upgrades)
    sh_lvl = u["shields"] - 1
    th_lvl = u["thrusters"] - 1
    cl_lvl = u["cooling"] - 1
    tp_lvl = u["torpedo_bay"] - 1
    hl_lvl = u["hull_armor"] - 1
    cg_lvl = u["cargo_bay"] - 1

    fuel_burn_table = [1.0, 0.87, 0.74, 0.62]
    heat_shot_table = [0.075, 0.065, 0.056, 0.048]

    return {
        "max_hull": config.PLAYER_MAX_HULL + hl_lvl * 40.0,
        "max_shield": config.PLAYER_MAX_SHIELD + sh_lvl * 35.0,
        "shield_regen": 3.5 + sh_lvl * 1.5,
        "max_speed": config.PLAYER_MAX_SPEED + th_lvl * 45.0,
        "fuel_burn_mult": fuel_burn_table[th_lvl],
        "heat_per_shot": heat_shot_table[cl_lvl],
        "cool_rate": 0.42 + cl_lvl * 0.14,
        "cool_rate_overheat": 0.28 + cl_lvl * 0.10,
        "max_torpedoes": 6 + tp_lvl * 2,
        "lock_rate": 0.75 + tp_lvl * 0.20,
        "cargo_capacity": config.PLAYER_CARGO_CAPACITY + cg_lvl * 4,
    }
