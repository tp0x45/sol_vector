# entities.py
import math
import numpy as np
from engine3d import (
    Orientation,
    normalize,
    create_coriolis_station_mesh,
    create_jump_buoy_mesh,
    create_raider_mesh,
    create_gunship_mesh,
    create_hauler_mesh,
    create_corvette_mesh,
    create_frigate_mesh,
    create_asteroid_mesh,
)
import config
from meshes_extra import (
    create_dart_mesh,
    create_bomber_mesh,
    create_mining_barge_mesh,
    create_comms_relay_mesh,
    create_derelict_mesh,
)
from trade import default_cargo, sanitize_cargo
from assets import sanitize_portrait_id, sanitize_callsign
from upgrades import (
    default_upgrades,
    sanitize_upgrades,
    compute_ship_stats,
    get_next_upgrade_cost,
    CATALOG_BY_KEY,
)


class PlayerShip:
    def __init__(self):
        self.pos = np.array([0.0, 0.0, -1600.0], dtype=np.float64)
        self.orient = Orientation()
        self.vel = np.array([0.0, 0.0, 0.0], dtype=np.float64)

        self.throttle = 0.0
        self.afterburner = False

        self._smooth_pitch = 0.0
        self._smooth_roll = 0.0
        self._smooth_yaw = 0.0

        self.upgrades = default_upgrades()
        self.max_hull = config.PLAYER_MAX_HULL
        self.max_shield = config.PLAYER_MAX_SHIELD
        self.max_fuel = config.PLAYER_MAX_FUEL
        self.shield_regen = 3.5
        self.max_speed = config.PLAYER_MAX_SPEED
        self.fuel_burn_mult = 1.0
        self.heat_per_shot = 0.075
        self.cool_rate = 0.42
        self.cool_rate_overheat = 0.28
        self.max_torpedoes = 6
        self.lock_rate = 0.75
        self.apply_upgrades()

        self.hull = self.max_hull
        self.shield = self.max_shield
        self.fuel = self.max_fuel

        self.laser_heat = 0.0
        self.laser_overheated = False
        self.fire_cooldown = 0.0
        self.torpedoes = self.max_torpedoes
        self.flares = config.PLAYER_MAX_FLARES
        self.max_flares = config.PLAYER_MAX_FLARES
        self.flare_regen_timer = 0.0
        self.pilot_name = "VALKYRIE"
        self.portrait_id = "p01_valkyrie"
        self.credits = 1250
        self.kills = 0
        self.trades_completed = 0
        self.cargo = default_cargo()
        self.cargo_capacity = config.PLAYER_CARGO_CAPACITY

        self.target = None
        self.lock_progress = 0.0
        self.was_locked = False
        self.docked = False
        self.autopilot = False

    def apply_upgrades(self):
        stats = compute_ship_stats(self.upgrades)
        self.max_hull = stats["max_hull"]
        self.max_shield = stats["max_shield"]
        self.shield_regen = stats["shield_regen"]
        self.max_speed = stats["max_speed"]
        self.fuel_burn_mult = stats["fuel_burn_mult"]
        self.heat_per_shot = stats["heat_per_shot"]
        self.cool_rate = stats["cool_rate"]
        self.cool_rate_overheat = stats["cool_rate_overheat"]
        self.max_torpedoes = stats["max_torpedoes"]
        self.lock_rate = stats["lock_rate"]
        self.cargo_capacity = stats["cargo_capacity"]

    def upgrade_system(self, key: str) -> tuple[bool, str]:
        if key not in CATALOG_BY_KEY:
            return False, "UNKNOWN SYSTEM"
        cur_lvl = self.upgrades[key]
        cost = get_next_upgrade_cost(key, cur_lvl)
        if cost is None:
            return False, f"{CATALOG_BY_KEY[key]['name']} ALREADY AT MAX LEVEL"
        if self.credits < cost:
            return False, f"INSUFFICIENT CREDITS ({self.credits} < {cost} CR)"

        prev_max_hull = self.max_hull
        prev_max_shield = self.max_shield

        self.credits -= cost
        self.upgrades[key] = cur_lvl + 1
        self.apply_upgrades()

        if self.max_hull > prev_max_hull:
            self.hull = min(self.max_hull, self.hull + (self.max_hull - prev_max_hull))
        if self.max_shield > prev_max_shield:
            self.shield = min(self.max_shield, self.shield + (self.max_shield - prev_max_shield))

        return True, f"INSTALLED {CATALOG_BY_KEY[key]['name']} LV.{self.upgrades[key]}"

    def load_from_save(self, data: dict):
        self.upgrades = sanitize_upgrades(data.get("upgrades"))
        self.apply_upgrades()
        self.credits = max(0, int(data.get("credits", 1250)))
        self.pilot_name = sanitize_callsign(data.get("pilot_name"))
        self.portrait_id = sanitize_portrait_id(data.get("portrait_id"))
        self.kills = max(0, int(data.get("kills", 0)))
        self.trades_completed = max(0, int(data.get("trades_completed", 0)))
        self.hull = float(np.clip(data.get("hull", self.max_hull), 1.0, self.max_hull))
        self.shield = float(np.clip(data.get("shield", self.max_shield), 0.0, self.max_shield))
        self.fuel = float(np.clip(data.get("fuel", self.max_fuel), 0.0, self.max_fuel))
        self.torpedoes = int(np.clip(data.get("torpedoes", self.max_torpedoes), 0, self.max_torpedoes))
        self.cargo = sanitize_cargo(data.get("cargo"))

    def match_target_speed(self) -> bool:
        if not self.target or not self.target.alive:
            return False
        tgt_speed = float(np.linalg.norm(self.target.vel))
        self.throttle = float(np.clip(tgt_speed / self.max_speed, 0.0, 1.0))
        return True

    def compute_gimbal_dir(self, muzzle_pos: np.ndarray, gimbal_deg: float | None = None) -> np.ndarray:
        """Return laser firing direction with soft gimbal assist toward locked enemy lead point."""
        fwd = self.orient.forward
        tgt = self.target
        if not tgt or not tgt.alive or tgt.kind != "enemy":
            return fwd

        dist = float(np.linalg.norm(tgt.pos - muzzle_pos))
        if dist > 2600.0 or dist < 1.0:
            return fwd

        tof = dist / config.PLAYER_LASER_SPEED
        lead_pos = tgt.pos + tgt.vel * tof
        to_lead = normalize(lead_pos - muzzle_pos)
        cone = config.PLAYER_LASER_GIMBAL_DEG if gimbal_deg is None else float(gimbal_deg)
        cos_limit = math.cos(math.radians(cone))
        if float(np.dot(fwd, to_lead)) >= cos_limit:
            return to_lead
        return fwd

    def update(self, dt: float, controls: dict):
        if self.docked:
            self.vel[:] = 0.0
            self.throttle = 0.0
            self.autopilot = False
            self._smooth_pitch = 0.0
            self._smooth_roll = 0.0
            self._smooth_yaw = 0.0
            return

        if any(abs(controls[k]) > 0.01 for k in ("pitch", "roll", "yaw", "throttle_delta")):
            self.autopilot = False

        if self.autopilot and self.target and self.target.alive:
            self._run_nav_autopilot(dt)
            self._smooth_pitch = 0.0
            self._smooth_roll = 0.0
            self._smooth_yaw = 0.0
        else:
            fine = config.PLAYER_FINE_AIM_MULT if controls.get("fine_aim", False) else 1.0
            alpha = min(1.0, config.PLAYER_INPUT_SMOOTHING * dt)
            self._smooth_pitch += (controls["pitch"] * fine - self._smooth_pitch) * alpha
            self._smooth_roll += (controls["roll"] * fine - self._smooth_roll) * alpha
            self._smooth_yaw += (controls["yaw"] * fine - self._smooth_yaw) * alpha

            self.orient.pitch(self._smooth_pitch * config.PLAYER_PITCH_RATE * dt)
            self.orient.roll(self._smooth_roll * config.PLAYER_ROLL_RATE * dt)
            self.orient.yaw(self._smooth_yaw * config.PLAYER_YAW_RATE * dt)
            self.throttle = float(np.clip(self.throttle + controls["throttle_delta"] * 0.65 * dt, 0.0, 1.0))

        self.afterburner = controls["afterburner"] and self.fuel > 0.5 and self.throttle > 0.1

        max_spd = self.max_speed * (config.PLAYER_AFTERBURNER_MULT if self.afterburner else 1.0)
        desired_vel = self.orient.forward * (self.throttle * max_spd)

        burn_rate = ((0.10 * self.throttle) + (1.35 if self.afterburner else 0.0)) * self.fuel_burn_mult
        if self.fuel > 0.0:
            self.fuel = max(0.0, self.fuel - burn_rate * dt)
            accel = config.PLAYER_ACCEL * (1.8 if self.afterburner else 1.0)
            diff = desired_vel - self.vel
            dist = np.linalg.norm(diff)
            if dist > 1e-4:
                step = min(dist, accel * dt)
                self.vel += (diff / dist) * step
        else:
            self.afterburner = False
            self.autopilot = False

        self.pos += self.vel * dt

        if self.shield < self.max_shield:
            self.shield = min(self.max_shield, self.shield + self.shield_regen * dt)

        cool_rate = self.cool_rate_overheat if self.laser_overheated else self.cool_rate
        self.laser_heat = max(0.0, self.laser_heat - cool_rate * dt)
        if self.laser_overheated and self.laser_heat <= 0.25:
            self.laser_overheated = False

        self.fire_cooldown = max(0.0, self.fire_cooldown - dt)
        if self.flares < self.max_flares:
            self.flare_regen_timer += dt
            if self.flare_regen_timer >= 12.0:
                self.flare_regen_timer = 0.0
                self.flares += 1

    def _run_nav_autopilot(self, dt: float):
        tgt = self.target
        if tgt.kind == "station":
            rel = self.pos - tgt.pos
            local_rel = tgt.orient.world_to_local(rel)
            lateral = math.hypot(local_rel[0], local_rel[1])
            if local_rel[2] < 180.0:
                # Fly cleanly around the station hull to the front docking corridor
                side = normalize(np.array([local_rel[0], local_rel[1], 0.0]))
                if np.linalg.norm(side) < 0.1:
                    side = np.array([1.0, 0.0, 0.0])
                aim_pt = tgt.pos + tgt.orient.local_to_world(side * 420.0 + np.array([0.0, 0.0, 460.0]))
            elif lateral > 85.0 and local_rel[2] < 420.0:
                # Line up with the central mail-slot axis before final approach
                aim_pt = tgt.pos + tgt.orient.forward * 440.0
            else:
                # Final approach straight into the docking bay slot (120..310m zone)
                aim_pt = tgt.pos + tgt.orient.forward * 155.0
        else:
            aim_pt = tgt.pos

        to_aim = aim_pt - self.pos
        dist = float(np.linalg.norm(to_aim))
        desired_dir = normalize(to_aim)

        local = self.orient.world_to_local(desired_dir)
        turn = 1.65 * dt

        # Note: positive yaw turns RIGHT (+x), negative pitch turns UP (+y)
        if local[2] < 0.0:
            # Target is behind us: turn decisively
            yaw_sign = 1.0 if local[0] >= 0.0 else -1.0
            self.orient.yaw(yaw_sign * turn)
            if abs(local[1]) > 0.02:
                self.orient.pitch(-math.copysign(min(abs(local[1]), turn), local[1]))
        else:
            yaw_err = math.atan2(local[0], max(1e-4, local[2]))
            pitch_err = math.atan2(local[1], max(1e-4, math.hypot(local[0], local[2])))
            if abs(yaw_err) > 0.008:
                self.orient.yaw(math.copysign(min(abs(yaw_err), turn), yaw_err))
            if abs(pitch_err) > 0.008:
                self.orient.pitch(-math.copysign(min(abs(pitch_err), turn), pitch_err))

        # Slow down while turning around so we don't drift away from the target
        if local[2] < 0.25:
            self.throttle = 0.08
        elif dist > 900.0:
            self.throttle = 0.85
        elif dist > 380.0:
            self.throttle = 0.40
        else:
            self.throttle = min(0.16, 65.0 / self.max_speed)

    def apply_damage(self, amount: float):
        if self.shield > 0:
            absorbed = min(self.shield, amount)
            self.shield -= absorbed
            amount -= absorbed
        if amount > 0:
            self.hull = max(0.0, self.hull - amount)


class SpaceEntity:
    def __init__(self, name: str, kind: str, pos, mesh, color, radius: float):
        self.name = name
        self.kind = kind
        self.pos = np.array(pos, dtype=np.float64)
        self.vel = np.zeros(3, dtype=np.float64)
        self.orient = Orientation()
        self.mesh = mesh
        self.color = color
        self.radius = radius
        self.alive = True
        self.hull = 100.0
        self.max_hull = 100.0
        self.hit_flash = 0.0
        self.dmg_mult = 1.0
        self.fire_rate_mult = 1.0
        self.turn_mult = 1.0


class CoriolisStation(SpaceEntity):
    def __init__(self, name="Ceres Orbital Hub", pos=(0.0, 0.0, 900.0)):
        super().__init__(
            name=name,
            kind="station",
            pos=pos,
            mesh=create_coriolis_station_mesh(220.0),
            color=config.HUD_CYAN,
            radius=220.0,
        )
        self.orient.yaw(math.pi)
        self.roll_rate = 0.28

    def update(self, dt: float):
        self.orient.roll(self.roll_rate * dt)

    def check_docking(self, player: PlayerShip) -> tuple[bool, str]:
        rel = player.pos - self.pos
        local = self.orient.world_to_local(rel)
        dist_z = local[2]
        lateral_dist = math.hypot(local[0], local[1])

        if dist_z < 120.0 or dist_z > 310.0 or lateral_dist > 110.0:
            return False, ""

        speed = float(np.linalg.norm(player.vel))
        alignment = float(np.dot(player.orient.forward, -self.orient.forward))

        if alignment < 0.85:
            return False, "DOCKING: ALIGN NOSE WITH BAY SLOT"
        if speed > 85.0:
            return False, f"DOCKING: REDUCE SPEED ({int(speed)} > 85 m/s)"

        return True, "DOCKING CLAMPS ENGAGED"


class JumpBuoy(SpaceEntity):
    def __init__(self, dest_id: str, dest_name: str, fuel_cost: int, pos):
        super().__init__(
            name=f"TRANSIT GATE: {dest_id}",
            kind="gate",
            pos=pos,
            mesh=create_jump_buoy_mesh(95.0),
            color=config.HUD_AMBER,
            radius=110.0,
        )
        self.dest_id = dest_id
        self.dest_name = dest_name
        self.fuel_cost = fuel_cost

    def update(self, dt: float):
        self.orient.roll(-0.45 * dt)


class EnemyRaider(SpaceEntity):
    def __init__(self, name: str, pos, ai_seed=0):
        super().__init__(
            name=name,
            kind="enemy",
            pos=pos,
            mesh=create_raider_mesh(22.0),
            color=config.HUD_RED,
            radius=config.ENEMY_HIT_RADIUS,
        )
        self.hull = 60.0
        self.max_hull = 60.0
        self.fire_timer = 1.8 + (ai_seed % 3) * 0.5
        self.state = "ATTACK"
        self.evade_timer = 0.0
        self.bounty = 450

    def update(self, dt: float, player: PlayerShip, projectiles: list):
        if not self.alive:
            return
        if self.hit_flash > 0.0:
            self.hit_flash = max(0.0, self.hit_flash - dt)

        to_player = player.pos - self.pos
        dist = float(np.linalg.norm(to_player))
        dir_to_player = normalize(to_player)

        if self.state == "EVADE":
            self.evade_timer -= dt
            desired_dir = normalize(-dir_to_player + self.orient.up * 0.45)
            if self.evade_timer <= 0:
                self.state = "ATTACK"
        else:
            desired_dir = dir_to_player
            if dist < 340.0:
                self.state = "EVADE"
                self.evade_timer = 3.2

        local_target = self.orient.world_to_local(desired_dir)
        turn_rate = config.ENEMY_TURN_RATE * self.turn_mult * dt
        if abs(local_target[0]) > 0.04:
            self.orient.yaw(math.copysign(min(abs(local_target[0]), turn_rate), local_target[0]))
        if abs(local_target[1]) > 0.04:
            self.orient.pitch(math.copysign(min(abs(local_target[1]), turn_rate), local_target[1]))

        speed = config.ENEMY_ATTACK_SPEED if self.state == "ATTACK" else config.ENEMY_EVADE_SPEED
        self.vel = self.orient.forward * speed
        self.pos += self.vel * dt

        self.fire_timer -= dt
        aim_dot = float(np.dot(self.orient.forward, dir_to_player))
        if self.state == "ATTACK" and dist < 1700.0 and aim_dot > 0.94 and self.fire_timer <= 0.0:
            self.fire_timer = 1.65 / self.fire_rate_mult
            bolt_pos = self.pos + self.orient.forward * 34.0
            bolt_vel = self.orient.forward * 1050.0 + self.vel * 0.25
            projectiles.append(Projectile(bolt_pos, bolt_vel, owner="enemy", damage=8.0 * self.dmg_mult))


class EnemyGunship(SpaceEntity):
    """Heavy Syndicate Gunship: high hull, slower turn, dual-barrel cannon burst."""
    def __init__(self, name: str, pos, ai_seed=0):
        super().__init__(
            name=name,
            kind="enemy",
            pos=pos,
            mesh=create_gunship_mesh(30.0),
            color=config.HUD_ORANGE,
            radius=config.GUNSHIP_HIT_RADIUS,
        )
        self.hull = 125.0
        self.max_hull = 125.0
        self.fire_timer = 2.0 + (ai_seed % 3) * 0.4
        self.state = "ATTACK"
        self.evade_timer = 0.0
        self.bounty = 900

    def update(self, dt: float, player: PlayerShip, projectiles: list):
        if not self.alive:
            return
        if self.hit_flash > 0.0:
            self.hit_flash = max(0.0, self.hit_flash - dt)

        to_player = player.pos - self.pos
        dist = float(np.linalg.norm(to_player))
        dir_to_player = normalize(to_player)

        if self.state == "EVADE":
            self.evade_timer -= dt
            desired_dir = normalize(-dir_to_player + self.orient.right * 0.5)
            if self.evade_timer <= 0:
                self.state = "ATTACK"
        else:
            desired_dir = dir_to_player
            if dist < 440.0:
                self.state = "EVADE"
                self.evade_timer = 2.8

        local_target = self.orient.world_to_local(desired_dir)
        turn_rate = config.GUNSHIP_TURN_RATE * self.turn_mult * dt
        if abs(local_target[0]) > 0.04:
            self.orient.yaw(math.copysign(min(abs(local_target[0]), turn_rate), local_target[0]))
        if abs(local_target[1]) > 0.04:
            self.orient.pitch(math.copysign(min(abs(local_target[1]), turn_rate), local_target[1]))

        self.vel = self.orient.forward * config.GUNSHIP_SPEED
        self.pos += self.vel * dt

        self.fire_timer -= dt
        aim_dot = float(np.dot(self.orient.forward, dir_to_player))
        if self.state == "ATTACK" and dist < 2000.0 and aim_dot > 0.92 and self.fire_timer <= 0.0:
            self.fire_timer = 1.9 / self.fire_rate_mult
            for wing in (-1.0, 1.0):
                bolt_pos = self.pos + self.orient.forward * 42.0 + self.orient.right * (14.0 * wing)
                bolt_vel = self.orient.forward * 1020.0 + self.vel * 0.2
                projectiles.append(Projectile(bolt_pos, bolt_vel, owner="enemy", damage=10.0 * self.dmg_mult))


class CargoHauler(SpaceEntity):
    """Neutral orbital freighter flying a steady patrol loop near the station."""
    def __init__(self, name: str, center_pos, orbit_radius=1200.0, phase=0.0):
        start = np.array(center_pos, dtype=np.float64) + np.array([math.cos(phase) * orbit_radius, 180.0, math.sin(phase) * orbit_radius])
        super().__init__(
            name=name,
            kind="friendly",
            pos=start,
            mesh=create_hauler_mesh(34.0),
            color=config.HUD_PRIMARY,
            radius=48.0,
        )
        self.center = np.array(center_pos, dtype=np.float64)
        self.orbit_radius = orbit_radius
        self.angle = phase
        self.angular_speed = 0.065

    def update(self, dt: float):
        self.angle += self.angular_speed * dt
        target_pos = self.center + np.array([
            math.cos(self.angle) * self.orbit_radius,
            180.0 * math.sin(self.angle * 0.5),
            math.sin(self.angle) * self.orbit_radius,
        ])
        diff = target_pos - self.pos
        dist = float(np.linalg.norm(diff))
        if dist > 1e-3:
            fwd = diff / dist
            self.orient.forward = fwd
            self.orient.right = normalize(np.cross(np.array([0.0, 1.0, 0.0]), fwd))
            self.orient.up = normalize(np.cross(fwd, self.orient.right))
            self.vel = fwd * min(95.0, dist / max(dt, 1e-3))
            self.pos += self.vel * dt


class PatrolCorvette(SpaceEntity):
    """Friendly Solar Directorate patrol corvette that orbits the station and fires on raiders."""
    def __init__(self, name: str, station_pos):
        start = np.array(station_pos, dtype=np.float64) + np.array([-650.0, 120.0, -450.0])
        super().__init__(
            name=name,
            kind="friendly",
            pos=start,
            mesh=create_corvette_mesh(24.0),
            color=config.HUD_CYAN,
            radius=32.0,
        )
        self.station_pos = np.array(station_pos, dtype=np.float64)
        self.fire_timer = 1.2
        self.orbit_angle = 0.0

    def update(self, dt: float, entities: list, projectiles: list):
        self.orbit_angle += 0.14 * dt
        # Find nearest hostile within 2200m
        nearest_enemy = None
        nearest_dist = 2200.0
        for e in entities:
            if e.alive and e.kind == "enemy":
                d = float(np.linalg.norm(e.pos - self.pos))
                if d < nearest_dist:
                    nearest_dist = d
                    nearest_enemy = e

        if nearest_enemy is not None:
            desired_dir = normalize(nearest_enemy.pos - self.pos)
        else:
            patrol_pt = self.station_pos + np.array([
                math.cos(self.orbit_angle) * 750.0,
                140.0,
                math.sin(self.orbit_angle) * 750.0,
            ])
            desired_dir = normalize(patrol_pt - self.pos)

        local = self.orient.world_to_local(desired_dir)
        turn = 1.15 * dt
        if abs(local[0]) > 0.03:
            self.orient.yaw(math.copysign(min(abs(local[0]), turn), local[0]))
        if abs(local[1]) > 0.03:
            self.orient.pitch(math.copysign(min(abs(local[1]), turn), local[1]))

        self.vel = self.orient.forward * 155.0
        self.pos += self.vel * dt

        self.fire_timer -= dt
        if nearest_enemy is not None and nearest_dist < 1600.0 and self.fire_timer <= 0.0:
            if float(np.dot(self.orient.forward, desired_dir)) > 0.92:
                self.fire_timer = 1.4
                bolt_pos = self.pos + self.orient.forward * 36.0
                bolt_vel = self.orient.forward * 1150.0 + self.vel * 0.2
                projectiles.append(Projectile(bolt_pos, bolt_vel, owner="friendly", damage=10.0))


class Asteroid(SpaceEntity):
    def __init__(self, name: str, pos, radius: float, seed: int):
        super().__init__(
            name=name,
            kind="asteroid",
            pos=pos,
            mesh=create_asteroid_mesh(radius, seed=seed),
            color=config.HUD_AMBER,
            radius=radius,
        )
        self.hull = 9999.0
        self.spin = np.array([0.12, 0.18, 0.08])

    def update(self, dt: float):
        self.orient.pitch(self.spin[0] * dt)
        self.orient.yaw(self.spin[1] * dt)
        self.orient.roll(self.spin[2] * dt)


class Projectile:
    def __init__(self, pos, vel, owner: str, damage: float, is_torpedo=False, target=None):
        self.pos = np.array(pos, dtype=np.float64)
        self.prev_pos = self.pos.copy()
        self.vel = np.array(vel, dtype=np.float64)
        self.owner = owner
        self.damage = damage
        self.is_torpedo = is_torpedo
        self.target = target
        self.life = 5.5 if is_torpedo else 2.4
        self.alive = True

    def update(self, dt: float):
        self.life -= dt
        if self.life <= 0:
            self.alive = False
            return

        self.prev_pos = self.pos.copy()

        if self.is_torpedo and self.target is not None and self.target.alive:
            to_tgt = normalize(self.target.pos - self.pos)
            spd = float(np.linalg.norm(self.vel))
            cur_dir = normalize(self.vel)
            turn_gain = 1.65 if self.owner == 'enemy' else 3.5
            min_spd = 460.0 if self.owner == 'enemy' else 820.0
            new_dir = normalize(cur_dir + to_tgt * turn_gain * dt)
            self.vel = new_dir * max(spd, min_spd)

        self.pos += self.vel * dt


class Spark:
    def __init__(self, pos, vel, color, life=0.65):
        self.pos = np.array(pos, dtype=np.float64)
        self.vel = np.array(vel, dtype=np.float64)
        self.color = color
        self.life = life
        self.max_life = life
        self.alive = True

    def update(self, dt: float):
        self.life -= dt
        if self.life <= 0:
            self.alive = False
            return
        self.pos += self.vel * dt


class EscortFreighter(SpaceEntity):
    """Mission-critical Cargo Hauler flying from station toward a target transit gate."""
    def __init__(self, name: str, start_pos, dest_pos):
        super().__init__(
            name=name,
            kind="escort",
            pos=start_pos,
            mesh=create_hauler_mesh(36.0),
            color=config.HUD_WHITE,
            radius=50.0,
        )
        self.dest_pos = np.array(dest_pos, dtype=np.float64)
        self.hull = 160.0
        self.max_hull = 160.0
        self.arrived = False

    def update(self, dt: float):
        if not self.alive or self.arrived:
            return
        if self.hit_flash > 0.0:
            self.hit_flash = max(0.0, self.hit_flash - dt)
        to_dest = self.dest_pos - self.pos
        dist = float(np.linalg.norm(to_dest))
        if dist < 160.0:
            self.arrived = True
            self.alive = False
            return
        fwd = to_dest / dist
        self.orient.forward = fwd
        self.orient.right = normalize(np.cross(np.array([0.0, 1.0, 0.0]), fwd))
        self.orient.up = normalize(np.cross(fwd, self.orient.right))
        self.vel = fwd * 160.0
        self.pos += self.vel * dt


class CountermeasureFlare:
    """Thermal decoy flare deployed via [V] to seduce incoming enemy torpedoes."""
    def __init__(self, pos, vel):
        self.pos = np.array(pos, dtype=np.float64)
        self.vel = np.array(vel, dtype=np.float64)
        self.life = 4.0
        self.alive = True

    def update(self, dt: float):
        self.life -= dt
        if self.life <= 0:
            self.alive = False
            return
        self.pos += self.vel * dt
        self.vel *= max(0.0, 1.0 - 0.8 * dt)


class SyndicateFrigate(SpaceEntity):
    """Act IV Boss Flagship (CS-TYPHON): armored hull, twin lasers & telegraphed torpedoes."""
    def __init__(self, name="CS-TYPHON // COMMAND FRIGATE", pos=(0.0, 120.0, 1900.0)):
        super().__init__(
            name=name,
            kind="enemy",
            pos=pos,
            mesh=create_frigate_mesh(46.0),
            color=config.HUD_RED,
            radius=config.FRIGATE_HIT_RADIUS,
        )
        self.hull = 220.0
        self.max_hull = 220.0
        self.fire_timer = 2.0
        self.torp_timer = 7.5
        self.bounty = 1800
        self.is_boss = True

    def update(self, dt: float, player: PlayerShip, projectiles: list):
        if not self.alive:
            return
        if self.hit_flash > 0.0:
            self.hit_flash = max(0.0, self.hit_flash - dt)

        to_player = player.pos - self.pos
        dist = float(np.linalg.norm(to_player))
        dir_to_player = normalize(to_player)

        local_target = self.orient.world_to_local(dir_to_player)
        turn_rate = config.FRIGATE_TURN_RATE * self.turn_mult * dt
        if abs(local_target[0]) > 0.04:
            self.orient.yaw(math.copysign(min(abs(local_target[0]), turn_rate), local_target[0]))
        if abs(local_target[1]) > 0.04:
            self.orient.pitch(math.copysign(min(abs(local_target[1]), turn_rate), local_target[1]))

        speed = config.FRIGATE_SPEED if dist > 650.0 else config.FRIGATE_SPEED * 0.45
        self.vel = self.orient.forward * speed
        self.pos += self.vel * dt

        self.fire_timer -= dt
        aim_dot = float(np.dot(self.orient.forward, dir_to_player))
        if dist < 2400.0 and aim_dot > 0.90 and self.fire_timer <= 0.0:
            self.fire_timer = 1.85 / self.fire_rate_mult
            for wing in (-1.0, 1.0):
                bolt_pos = self.pos + self.orient.forward * 58.0 + self.orient.right * (24.0 * wing)
                bolt_vel = self.orient.forward * 980.0 + self.vel * 0.15
                projectiles.append(Projectile(bolt_pos, bolt_vel, owner="enemy", damage=10.0 * self.dmg_mult))

        self.torp_timer -= dt
        if dist < 2500.0 and dist > 450.0 and aim_dot > 0.85 and self.torp_timer <= 0.0:
            self.torp_timer = 9.0 / self.fire_rate_mult
            t_pos = self.pos + self.orient.forward * 65.0 - self.orient.up * 12.0
            t_vel = self.orient.forward * 460.0
            projectiles.append(Projectile(t_pos, t_vel, owner="enemy", damage=26.0 * self.dmg_mult, is_torpedo=True, target=player))


class EnemyDart(SpaceEntity):
    """Fast needle-wing Syndicate scout interceptor: low hull, high speed & agility."""
    def __init__(self, name: str, pos, ai_seed=0):
        super().__init__(
            name=name,
            kind="enemy",
            pos=pos,
            mesh=create_dart_mesh(20.0),
            color=config.HUD_RED,
            radius=config.DART_HIT_RADIUS,
        )
        self.hull = 40.0
        self.max_hull = 40.0
        self.fire_timer = 1.4 + (ai_seed % 3) * 0.35
        self.state = "ATTACK"
        self.evade_timer = 0.0
        self.bounty = 350

    def update(self, dt: float, player: PlayerShip, projectiles: list):
        if not self.alive:
            return
        if self.hit_flash > 0.0:
            self.hit_flash = max(0.0, self.hit_flash - dt)

        to_player = player.pos - self.pos
        dist = float(np.linalg.norm(to_player))
        dir_to_player = normalize(to_player)

        if self.state == "EVADE":
            self.evade_timer -= dt
            desired_dir = normalize(-dir_to_player + self.orient.right * 0.55)
            if self.evade_timer <= 0:
                self.state = "ATTACK"
        else:
            desired_dir = dir_to_player
            if dist < 300.0:
                self.state = "EVADE"
                self.evade_timer = 2.4

        local_target = self.orient.world_to_local(desired_dir)
        turn_rate = config.DART_TURN_RATE * self.turn_mult * dt
        if abs(local_target[0]) > 0.04:
            self.orient.yaw(math.copysign(min(abs(local_target[0]), turn_rate), local_target[0]))
        if abs(local_target[1]) > 0.04:
            self.orient.pitch(math.copysign(min(abs(local_target[1]), turn_rate), local_target[1]))

        speed = config.DART_ATTACK_SPEED if self.state == "ATTACK" else config.DART_EVADE_SPEED
        self.vel = self.orient.forward * speed
        self.pos += self.vel * dt

        self.fire_timer -= dt
        aim_dot = float(np.dot(self.orient.forward, dir_to_player))
        if self.state == "ATTACK" and dist < 1550.0 and aim_dot > 0.94 and self.fire_timer <= 0.0:
            self.fire_timer = 1.35 / self.fire_rate_mult
            bolt_pos = self.pos + self.orient.forward * 28.0
            bolt_vel = self.orient.forward * 1120.0 + self.vel * 0.25
            projectiles.append(Projectile(bolt_pos, bolt_vel, owner="enemy", damage=6.5 * self.dmg_mult))


class EnemyBomber(SpaceEntity):
    """Heavy Syndicate Bomber: wide twin-pod striker armed with telegraphed torpedoes."""
    def __init__(self, name: str, pos, ai_seed=0):
        super().__init__(
            name=name,
            kind="enemy",
            pos=pos,
            mesh=create_bomber_mesh(30.0),
            color=config.HUD_ORANGE,
            radius=config.BOMBER_HIT_RADIUS,
        )
        self.hull = 110.0
        self.max_hull = 110.0
        self.fire_timer = 2.4 + (ai_seed % 3) * 0.4
        self.torp_timer = 6.5 + (ai_seed % 2) * 2.0
        self.bounty = 850

    def update(self, dt: float, player: PlayerShip, projectiles: list):
        if not self.alive:
            return
        if self.hit_flash > 0.0:
            self.hit_flash = max(0.0, self.hit_flash - dt)

        to_player = player.pos - self.pos
        dist = float(np.linalg.norm(to_player))
        dir_to_player = normalize(to_player)

        local_target = self.orient.world_to_local(dir_to_player)
        turn_rate = config.BOMBER_TURN_RATE * self.turn_mult * dt
        if abs(local_target[0]) > 0.04:
            self.orient.yaw(math.copysign(min(abs(local_target[0]), turn_rate), local_target[0]))
        if abs(local_target[1]) > 0.04:
            self.orient.pitch(math.copysign(min(abs(local_target[1]), turn_rate), local_target[1]))

        self.vel = self.orient.forward * config.BOMBER_SPEED
        self.pos += self.vel * dt

        aim_dot = float(np.dot(self.orient.forward, dir_to_player))
        self.fire_timer -= dt
        if dist < 1900.0 and aim_dot > 0.92 and self.fire_timer <= 0.0:
            self.fire_timer = 2.2 / self.fire_rate_mult
            bolt_pos = self.pos + self.orient.forward * 40.0
            bolt_vel = self.orient.forward * 960.0 + self.vel * 0.2
            projectiles.append(Projectile(bolt_pos, bolt_vel, owner="enemy", damage=9.0 * self.dmg_mult))

        self.torp_timer -= dt
        if 480.0 < dist < 2300.0 and aim_dot > 0.86 and self.torp_timer <= 0.0:
            self.torp_timer = 9.5 / self.fire_rate_mult
            t_pos = self.pos + self.orient.forward * 46.0 - self.orient.up * 8.0
            t_vel = self.orient.forward * 450.0
            projectiles.append(Projectile(t_pos, t_vel, owner="enemy", damage=22.0 * self.dmg_mult, is_torpedo=True, target=player))


class MiningBarge(SpaceEntity):
    """Ambient industrial Ice Harvester / Mining Barge parked near belt hubs."""
    def __init__(self, name: str, pos):
        super().__init__(
            name=name,
            kind="friendly",
            pos=pos,
            mesh=create_mining_barge_mesh(42.0),
            color=config.HUD_PRIMARY,
            radius=58.0,
        )

    def update(self, dt: float):
        self.orient.roll(0.10 * dt)


class CommsRelay(SpaceEntity):
    """Rotating Helios Comms Relay satellite orbiting inner/Jovian hubs."""
    def __init__(self, name: str, pos):
        super().__init__(
            name=name,
            kind="friendly",
            pos=pos,
            mesh=create_comms_relay_mesh(44.0),
            color=config.HUD_CYAN,
            radius=52.0,
        )

    def update(self, dt: float):
        self.orient.yaw(0.32 * dt)
        self.orient.roll(0.14 * dt)


class DerelictHulk(SpaceEntity):
    """Tumbling derelict wreck in Eros/Vesta; fly within 220m to recover salvage CR."""
    def __init__(self, name: str, pos, reward_cr: int = config.SALVAGE_REWARD_CR):
        super().__init__(
            name=name,
            kind="salvage",
            pos=pos,
            mesh=create_derelict_mesh(34.0),
            color=config.HUD_AMBER,
            radius=44.0,
        )
        self.salvaged = False
        self.reward_cr = reward_cr

    def update(self, dt: float):
        self.orient.pitch(0.15 * dt)
        self.orient.yaw(0.22 * dt)
        self.orient.roll(0.09 * dt)

    def try_salvage(self, player: PlayerShip) -> tuple[bool, int]:
        if self.salvaged:
            return False, 0
        dist = float(np.linalg.norm(player.pos - self.pos))
        if dist <= config.SALVAGE_SCAN_RANGE:
            self.salvaged = True
            self.color = config.HUD_DIM
            player.credits += self.reward_cr
            return True, self.reward_cr
        return False, 0


class ExplosionEffect:
    """Expanding wireframe shockwave ring + brief core flash for ship destructions."""
    def __init__(self, pos, color=config.HUD_AMBER, max_radius: float = 110.0, duration: float = 0.48, delay: float = 0.0):
        self.pos = np.array(pos, dtype=np.float64)
        self.color = color
        self.max_radius = float(max_radius)
        self.duration = float(duration)
        self.delay = float(delay)
        self.age = 0.0
        self.alive = True

    @property
    def progress(self) -> float:
        if self.duration <= 1e-6:
            return 1.0
        return float(np.clip(self.age / self.duration, 0.0, 1.0))

    @property
    def radius(self) -> float:
        p = self.progress
        # Fast initial expansion, easing out
        return self.max_radius * (1.0 - (1.0 - p) ** 2)

    def update(self, dt: float):
        if self.delay > 0.0:
            self.delay = max(0.0, self.delay - dt)
            return
        self.age += dt
        if self.age >= self.duration:
            self.alive = False


class DebrisShard:
    """Tumbling triangular hull fragment ejected from a destroyed ship."""
    def __init__(self, pos, vel, color=config.HUD_AMBER, size: float = 12.0, life: float = 1.15, rng=None):
        self.pos = np.array(pos, dtype=np.float64)
        self.vel = np.array(vel, dtype=np.float64)
        self.color = color
        self.life = float(life)
        self.max_life = float(life)
        self.alive = True
        self.orient = Orientation()
        r = rng if rng is not None else np.random.default_rng()
        self.spin = r.uniform(-4.5, 4.5, size=3)
        s = float(size)
        self.local_tri = [
            np.array([0.0, s * 0.85, 0.0], dtype=np.float64),
            np.array([-s * 0.70, -s * 0.55, s * 0.25], dtype=np.float64),
            np.array([s * 0.75, -s * 0.45, -s * 0.25], dtype=np.float64),
        ]

    def update(self, dt: float):
        self.life -= dt
        if self.life <= 0.0:
            self.alive = False
            return
        self.pos += self.vel * dt
        self.orient.pitch(float(self.spin[0]) * dt)
        self.orient.yaw(float(self.spin[1]) * dt)
        self.orient.roll(float(self.spin[2]) * dt)


def apply_difficulty(enemy: SpaceEntity, difficulty: str = config.DEFAULT_DIFFICULTY):
    """Scale hostile hull, damage, fire rate, agility, and bounty for CADET/PILOT/ACE."""
    preset = config.DIFFICULTY_PRESETS.get(difficulty, config.DIFFICULTY_PRESETS[config.DEFAULT_DIFFICULTY])
    enemy.max_hull = round(enemy.max_hull * preset["hp_mult"], 1)
    enemy.hull = enemy.max_hull
    enemy.dmg_mult = preset["dmg_mult"]
    enemy.fire_rate_mult = preset["fire_rate_mult"]
    enemy.turn_mult = preset["turn_mult"]
    if hasattr(enemy, "bounty"):
        enemy.bounty = int(round(enemy.bounty * preset["bounty_mult"]))
    return enemy
