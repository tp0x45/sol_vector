# trade.py

COMMODITIES = [
    {"key": "water_ice", "name": "WATER-ICE", "base": 60},
    {"key": "titanium", "name": "TITANIUM ORE", "base": 110},
    {"key": "helium3", "name": "HELIUM-3", "base": 190},
    {"key": "micro_alloys", "name": "MICRO-ALLOYS", "base": 240},
]

COMMODITY_KEYS = [c["key"] for c in COMMODITIES]

# Sector price multipliers: buy low in producer sectors, sell high in consumer sectors
SECTOR_PRICE_MULT = {
    "LUNA":     {"water_ice": 1.45, "titanium": 1.15, "helium3": 0.95, "micro_alloys": 0.70},
    "MARS":     {"water_ice": 1.35, "titanium": 1.10, "helium3": 1.10, "micro_alloys": 0.78},
    "EROS":     {"water_ice": 1.05, "titanium": 0.72, "helium3": 1.15, "micro_alloys": 1.20},
    "CERES":    {"water_ice": 0.80, "titanium": 0.88, "helium3": 1.05, "micro_alloys": 1.15},
    "VESTA":    {"water_ice": 1.00, "titanium": 0.68, "helium3": 1.12, "micro_alloys": 1.25},
    "GANYMEDE": {"water_ice": 0.65, "titanium": 1.20, "helium3": 0.72, "micro_alloys": 1.40},
    "EUROPA":   {"water_ice": 0.58, "titanium": 1.30, "helium3": 0.68, "micro_alloys": 1.48},
}


def default_cargo() -> dict:
    return {k: 0 for k in COMMODITY_KEYS}


def sanitize_cargo(raw: dict | None) -> dict:
    base = default_cargo()
    if not isinstance(raw, dict):
        return base
    for k in base:
        v = raw.get(k, 0)
        if isinstance(v, int) and v > 0:
            base[k] = v
    return base


def total_cargo_tons(cargo: dict) -> int:
    return sum(int(v) for v in cargo.values())


def get_sector_prices(sector_id: str) -> dict:
    mults = SECTOR_PRICE_MULT.get(sector_id, {})
    prices = {}
    for c in COMMODITIES:
        m = mults.get(c["key"], 1.0)
        prices[c["key"]] = int(round(c["base"] * m))
    return prices


def buy_commodity(player, sector_id: str, key: str) -> tuple[bool, str]:
    prices = get_sector_prices(sector_id)
    if key not in prices:
        return False, "UNKNOWN COMMODITY"
    if total_cargo_tons(player.cargo) >= player.cargo_capacity:
        return False, f"CARGO HOLD FULL ({player.cargo_capacity}/{player.cargo_capacity}t)"
    price = prices[key]
    if player.credits < price:
        return False, f"INSUFFICIENT CREDITS ({player.credits} < {price} CR)"
    player.credits -= price
    player.cargo[key] = player.cargo.get(key, 0) + 1
    name = next(c["name"] for c in COMMODITIES if c["key"] == key)
    return True, f"BOUGHT 1t {name} FOR {price} CR"


def sell_commodity(player, sector_id: str, key: str) -> tuple[bool, str]:
    prices = get_sector_prices(sector_id)
    if key not in prices:
        return False, "UNKNOWN COMMODITY"
    if player.cargo.get(key, 0) <= 0:
        return False, "NO CARGO OF THIS TYPE IN HOLD"
    price = prices[key]
    player.cargo[key] -= 1
    player.credits += price
    player.trades_completed = getattr(player, "trades_completed", 0) + 1
    name = next(c["name"] for c in COMMODITIES if c["key"] == key)
    return True, f"SOLD 1t {name} FOR +{price} CR"
