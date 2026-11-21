# entities.py
import math
import numpy as np
from engine3d import (
    Orientation,
    normalize,
    create_coriolis_station_mesh,
    create_jump_buoy_mesh,
    create_raider_mesh,
    create_asteroid_mesh,
)
import config


class PlayerShip:
    def __init__(self):
        self.pos = np.array([0.0, 0.0, -1600.0], dtype=np.float64)
        self.orient = Orientation()
        self.vel = np.array([0.0, 0.0, 0.0], dtype=np.float64)

        self.throttle = 0.0
        self.afterburner = False

        self.hull = config.PLAYER_MAX_HULL
        self.max_hull = config.PLAYER_MAX_HULL
        self.shield = config.PLAYER_MAX_SHIELD
        self.max_shield = config.PLAYER_MAX_SHIELD
        self.fuel = config.PLAYER_MAX_FUEL
        self.max_fuel = config.PLAYER_MAX_FUEL

        self.laser_heat = 0.0
        self.laser_overheated = False
        self.fire_cooldown = 0.0
        self.torpedoes = 6
        self.credits = 1250
        self.kills = 0

        self.target = None
        self.lock_progress = 0.0
        self.was_locked = False
        self.docked = False
        self.autopilot = False

    def update(self, dt: float, controls: dict):
        if self.docked:
            self.vel[:] = 0.0
            self.throttle = 0.0
            self.autopilot = False
            return

        if any(abs(controls[k]) > 0.01 for k in ("pitch", "roll", "yaw", "throttle_delta")):
            self.autopilot = False

        if self.autopilot and self.target and self.target.alive:
            self._run_nav_autopilot(dt)
        else:
            self.orient.pitch(controls["pitch"] * config.PLAYER_PITCH_RATE * dt)
            self.orient.roll(controls["roll"] * config.PLAYER_ROLL_RATE * dt)
            self.orient.yaw(controls["yaw"] * config.PLAYER_YAW_RATE * dt)
            self.throttle = float(np.clip(self.throttle + controls["throttle_delta"] * 0.65 * dt, 0.0, 1.0))

        self.afterburner = controls["afterburner"] and self.fuel > 0.5 and self.throttle > 0.1

        max_spd = config.PLAYER_MAX_SPEED * (config.PLAYER_AFTERBURNER_MULT if self.afterburner else 1.0)
        desired_vel = self.orient.forward * (self.throttle * max_spd)

        burn_rate = (0.10 * self.throttle) + (1.35 if self.afterburner else 0.0)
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
            self.shield = min(self.max_shield, self.shield + 3.5 * dt)

        cool_rate = 0.28 if self.laser_overheated else 0.42
        self.laser_heat = max(0.0, self.laser_heat - cool_rate * dt)
        if self.laser_overheated and self.laser_heat <= 0.25:
            self.laser_overheated = False

        self.fire_cooldown = max(0.0, self.fire_cooldown - dt)

    def _run_nav_autopilot(self, dt: float):
        tgt = self.target
        if tgt.kind == "station":
            aim_pt = tgt.pos + tgt.orient.forward * 220.0
        else:
            aim_pt = tgt.pos

        to_aim = aim_pt - self.pos
        dist = float(np.linalg.norm(to_aim))
        desired_dir = normalize(to_aim)

        local = self.orient.world_to_local(desired_dir)
        turn = 1.35 * dt
        if abs(local[0]) > 0.01:
            self.orient.yaw(math.copysign(min(abs(local[0]), turn), local[0]))
        if abs(local[1]) > 0.01:
            self.orient.pitch(math.copysign(min(abs(local[1]), turn), local[1]))

        if dist > 900.0:
            self.throttle = 0.85
        elif dist > 350.0:
            self.throttle = 0.35
        else:
            self.throttle = 0.16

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
        turn_rate = config.ENEMY_TURN_RATE * dt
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
            self.fire_timer = 1.65
            bolt_pos = self.pos + self.orient.forward * 34.0
            bolt_vel = self.orient.forward * 1050.0 + self.vel * 0.25
            projectiles.append(Projectile(bolt_pos, bolt_vel, owner="enemy", damage=8.0))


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

        if self.is_torpedo and self.target is not None and self.target.alive:
            to_tgt = normalize(self.target.pos - self.pos)
            spd = float(np.linalg.norm(self.vel))
            cur_dir = normalize(self.vel)
            new_dir = normalize(cur_dir + to_tgt * 3.5 * dt)
            self.vel = new_dir * max(spd, 820.0)

        self.pos += self.vel * dt
