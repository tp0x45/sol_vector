# main.py
import math
import os
import sys
import zlib
import numpy as np
import pygame

import config
from engine3d import build_starfield, normalize, segment_sphere_hit, map_mouse_axis
from entities import (
    PlayerShip,
    CoriolisStation,
    JumpBuoy,
    EnemyRaider,
    EnemyDart,
    EnemyGunship,
    EnemyBomber,
    SyndicateFrigate,
    MiningBarge,
    CommsRelay,
    DerelictHulk,
    CargoHauler,
    EscortFreighter,
    PatrolCorvette,
    CountermeasureFlare,
    Asteroid,
    Projectile,
    Spark,
    ExplosionEffect,
    DebrisShard,
    apply_difficulty,
)
from sound import SoundBank
from voice import VoiceBank
from solar_map import SECTORS
from upgrades import UPGRADE_CATALOG
from trade import COMMODITIES, buy_commodity, sell_commodity
from missions import MissionManager
from intro import IntroSequence
from planets import BackgroundPlanet
from save_system import save_game, load_game, delete_save
from settings import load_settings, save_settings
from ranks import compute_pilot_rank
from assets import AssetManager, PILOT_ROSTER, sanitize_callsign
from hud import (
    draw_starfield,
    draw_wireframe_entity,
    draw_projectiles,
    draw_flares,
    draw_sparks,
    draw_explosions,
    draw_hud,
    draw_docked_overlay,
    draw_pause_help_overlay,
    draw_solar_map_overlay,
    draw_title_screen,
    draw_intro_overlay,
    draw_transit_overlay,
    draw_pilot_creator_overlay,
    draw_victory_overlay,
)


class Game:
    def __init__(self):
        pygame.init()
        self.user_settings = load_settings()
        self.sfx = SoundBank()
        self.sfx.set_mode(self.user_settings["audio_mode"])
        self.voice = VoiceBank(enabled=self.user_settings["voice_enabled"])
        self.res_idx = self.user_settings["res_idx"]
        self.width, self.height = config.RESOLUTIONS[self.res_idx]
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption(f"SOL VECTOR // v{config.VERSION}")
        self.assets = AssetManager()
        try:
            _icon_candidates = [
                self.assets._resolve("icon.png"),
                self.assets._resolve("assets/icon.png"),
                "assets/icon.png",
            ]
            for _icon_path in _icon_candidates:
                if _icon_path and os.path.exists(_icon_path):
                    pygame.display.set_icon(pygame.image.load(_icon_path))
                    break
        except Exception:
            pass

        self.clock = pygame.time.Clock()
        self._update_fonts()

        self.star_dirs = build_starfield(380)
        self.backdrop_idx = 0
        self.in_title = True
        self.in_creator = False
        self.creator_portrait_idx = 0
        self.creator_name_buf = PILOT_ROSTER[0]['default_callsign']
        self.in_intro = False
        self.intro_seq = IntroSequence()
        self.anim_time = 0.0
        self.paused = False
        self.show_map = False
        self.show_victory = False
        self.mouse_flight = False
        self.mouse_invert_y = self.user_settings["mouse_invert_y"]
        self.solid_mode = self.user_settings["solid_mode"]
        self.difficulty = self.user_settings["difficulty"]
        self.reinforce_timer = 0.0
        self._last_rank = "CADET"
        self.transit_timer = 0.0
        self.transit_dest_id = None
        self.transit_dest_name = ''
        self.status_msg = ""
        self.status_timer = 0.0
        self.comms_msg = ""
        self.comms_timer = 0.0
        self.hit_marker_timer = 0.0
        self.hit_flash_timer = 0.0
        self.shake_timer = 0.0
        self.dock_tab = "services"
        self.dock_msg = ""
        self.sparks = []
        self.flares = []
        self.explosions = []
        self.debris = []
        self.player = PlayerShip()
        self.missions = MissionManager()

        self.saved_profile = load_game()
        self.load_sector("CERES", initial=True)

    @property
    def focal_length(self) -> float:
        return (self.width * 0.5) / math.tan(math.radians(config.FOV_DEG * 0.5))

    def set_status(self, msg: str, duration: float = 2.6):
        self.status_msg = msg
        self.status_timer = duration

    def set_comms(self, msg: str, duration: float = 4.5):
        self.comms_msg = msg
        self.comms_timer = duration

    def _update_fonts(self):
        if self.width <= 800:
            self.font = pygame.font.SysFont("monospace", 16, bold=True)
            self.small_font = pygame.font.SysFont("monospace", 13, bold=True)
        else:
            self.font = pygame.font.SysFont("monospace", 18, bold=True)
            self.small_font = pygame.font.SysFont("monospace", 15, bold=True)

    def start_career(self, new_game: bool = False, play_intro: bool = False, pilot_name: str | None = None, portrait_id: str | None = None):
        if new_game:
            delete_save()
            self.saved_profile = None
            self.missions = MissionManager()
            self.load_sector("CERES", initial=True)
            if pilot_name:
                self.player.pilot_name = sanitize_callsign(pilot_name)
            if portrait_id:
                self.player.portrait_id = portrait_id
            save_game(self.player, self.sector_id, self.missions)
            self.set_comms(f"CERES CONTROL: Welcome aboard, {self.player.pilot_name}. Check [MISSIONS] at hub.", 5.0)
        elif self.saved_profile and self.saved_profile.get("sector_id") in SECTORS:
            self.load_sector(self.saved_profile["sector_id"], initial=True)
            self.player.load_from_save(self.saved_profile)
            self.missions.load_from_dict(self.saved_profile.get("missions"))
            self.set_status(f"PROFILE LOADED // {self.sector_info['name']}", duration=3.0)
        else:
            self.load_sector("CERES", initial=True)
            self.set_comms("CERES CONTROL: Dock at hub and check [MISSIONS] for first assignment.", 5.0)
        self._last_rank = self.get_rank_info()['rank']
        self.in_title = False
        if play_intro:
            self.intro_seq.reset()
            self.in_intro = True
        else:
            self.in_intro = False
        self.sfx.play("dock")

    def _persist_settings(self):
        save_settings({
            "res_idx": self.res_idx,
            "solid_mode": self.solid_mode,
            "mouse_invert_y": self.mouse_invert_y,
            "audio_mode": self.sfx.mode,
            "voice_enabled": self.voice.enabled,
            "difficulty": self.difficulty,
        })

    def get_rank_info(self) -> dict:
        return compute_pilot_rank(
            kills=self.player.kills,
            trades_completed=getattr(self.player, "trades_completed", 0),
            campaign_completed=len(self.missions.completed_ids),
            side_completed=self.missions.side_completed_count,
        )

    def _get_saved_rank_name(self) -> str | None:
        if not self.saved_profile:
            return None
        m_data = self.saved_profile.get("missions") or {}
        comp_ids = m_data.get("completed_ids") or []
        side_cnt = m_data.get("side_completed_count", 0)
        info = compute_pilot_rank(
            kills=self.saved_profile.get("kills", 0),
            trades_completed=self.saved_profile.get("trades_completed", 0),
            campaign_completed=len(comp_ids) if isinstance(comp_ids, list) else 0,
            side_completed=side_cnt if isinstance(side_cnt, int) else 0,
        )
        return info["rank"]

    def _check_rank_promotion(self):
        cur = self.get_rank_info()["rank"]
        if cur != self._last_rank:
            self._last_rank = cur
            self.set_comms(f"DIRECTORATE COMMENDATION: PROMOTED TO {cur}!", duration=5.5)
            self.sfx.play("lock")
            self.voice.play("promoted", audio_mode=self.sfx.mode)

    def cycle_resolution(self):
        self.res_idx = (self.res_idx + 1) % len(config.RESOLUTIONS)
        self.width, self.height = config.RESOLUTIONS[self.res_idx]
        self.screen = pygame.display.set_mode((self.width, self.height))
        self._update_fonts()
        self._persist_settings()
        self.sfx.play("ui")

    def spawn_explosion(self, pos: np.ndarray, color=config.HUD_AMBER, count=18, scale: float = 1.0, heavy: bool = False):
        rng = np.random.default_rng()
        for _ in range(count):
            d = normalize(rng.normal(size=3))
            spd = float(rng.uniform(120.0, 420.0 * max(1.0, scale * 0.85)))
            self.sparks.append(Spark(pos, d * spd, color, life=float(rng.uniform(0.35, 0.85))))

        # Expanding shockwave ring + core flash
        self.explosions.append(ExplosionEffect(pos, color=color, max_radius=105.0 * scale, duration=0.45 + 0.12 * scale))
        if heavy:
            offset = rng.uniform(-22.0, 22.0, size=3)
            self.explosions.append(ExplosionEffect(pos + offset, color=config.HUD_RED, max_radius=145.0 * scale, duration=0.58, delay=0.22))

        # Tumbling hull debris triangles
        shard_count = max(3, int(round(4 * scale)))
        for _ in range(shard_count):
            d = normalize(rng.normal(size=3))
            spd = float(rng.uniform(70.0, 220.0))
            self.debris.append(
                DebrisShard(
                    pos, d * spd, color=color,
                    size=float(rng.uniform(8.0, 14.0) * scale),
                    life=float(rng.uniform(0.95, 1.40)),
                    rng=rng,
                )
            )

    def deploy_flare(self):
        if self.player.flares <= 0:
            self.set_status("NO COUNTERMEASURE FLARES REMAINING", 1.5)
            self.sfx.play("ui")
            return
        self.player.flares -= 1
        f_pos = self.player.pos - self.player.orient.forward * 24.0 - self.player.orient.up * 8.0
        f_vel = self.player.vel * 0.35 - self.player.orient.forward * 140.0
        flare = CountermeasureFlare(f_pos, f_vel)
        self.flares.append(flare)

        # Seduce any incoming enemy torpedoes within decoy range
        decoyed = 0
        for p in self.projectiles:
            if p.alive and p.owner == "enemy" and p.is_torpedo:
                if float(np.linalg.norm(p.pos - self.player.pos)) <= config.FLARE_DECOY_RANGE:
                    p.target = flare
                    decoyed += 1
        if decoyed > 0:
            self.set_status(f"FLARES DEPLOYED — {decoyed} TORPEDO DECOYED!", 2.0)
        else:
            self.set_status(f"FLARE DEPLOYED ({self.player.flares} LEFT)", 1.4)
        self.sfx.play("ui")

    def _spawn_escort_convoy(self):
        gates = [e for e in self.entities if e.alive and e.kind == "gate"]
        if not gates:
            return
        dest_gate = gates[0]
        start_pos = self.station.pos + self.station.orient.forward * 480.0
        convoy = EscortFreighter("CONVOY-1", start_pos, dest_gate.pos)
        self.entities.append(convoy)
        self.player.target = convoy
        self.spawn_raider_wave(2, silent=True, include_gunship=False)
        active_m = self.missions.get_active_mission()
        if active_m:
            self.set_comms(active_m["comms_enter"], duration=5.5)

    def load_sector(self, sector_id: str, initial=False):
        if initial:
            self.player = PlayerShip()
        else:
            self.player.pos = np.array([0.0, 0.0, -1600.0], dtype=np.float64)
            self.player.orient.__init__()
            self.player.vel[:] = 0.0
            self.player.throttle = 0.25
            self.player.autopilot = False
            self.player.lock_progress = 0.0

        self.sector_id = sector_id
        self.sector_info = SECTORS[sector_id]
        self.planet = BackgroundPlanet(sector_id)
        self.station = CoriolisStation(self.sector_info["station"], pos=(0.0, 0.0, 950.0))
        self.entities = [self.station]
        self.projectiles = []
        self.sparks = []
        self.flares = []
        self.explosions = []
        self.debris = []
        self.reinforce_timer = 0.0
        self.set_status(f"ARRIVED: {self.sector_info['name']}", duration=3.0)

        self.entities.append(CargoHauler(f"{sector_id} Freighter", self.station.pos, orbit_radius=1250.0, phase=0.8))
        self.entities.append(PatrolCorvette(f"SD Patrol {sector_id[:3]}", self.station.pos))
        if sector_id in ("CERES", "VESTA", "EUROPA"):
            self.entities.append(MiningBarge(f"{sector_id} Ice Harvester", self.station.pos + np.array([920.0, -140.0, 480.0])))
        if sector_id in ("LUNA", "MARS", "GANYMEDE"):
            self.entities.append(CommsRelay(f"Helios Relay {sector_id[:3]}", self.station.pos + np.array([-880.0, 260.0, 520.0])))
        if sector_id in ("EROS", "VESTA"):
            self.entities.append(DerelictHulk(f"Derelict Hulk {sector_id[:3]}-7", self.station.pos + np.array([-1150.0, -220.0, -350.0])))

        links = self.sector_info["links"]
        for idx, link in enumerate(links):
            angle = (idx - (len(links) - 1) * 0.5) * 0.85
            gx = math.sin(angle) * 2100.0
            gy = ((idx % 2) * 2 - 1) * 260.0
            gz = 1600.0 + math.cos(angle) * 900.0
            gate = JumpBuoy(link["to"], link["label"], link["fuel_cost"], pos=(gx, gy, gz))
            self.entities.append(gate)

        seed = zlib.crc32(sector_id.encode("utf-8")) & 0xFFFFFFFF
        rng = np.random.default_rng(seed)
        for i in range(self.sector_info["asteroids"]):
            pos = rng.uniform(-2500.0, 2500.0, size=3)
            if np.linalg.norm(pos - self.station.pos) < 600.0:
                pos[0] += 950.0
            self.entities.append(Asteroid(f"Rock-{i+1:02d}", pos, radius=float(rng.uniform(35, 75)), seed=i + 10))

        raider_count = self.sector_info["raiders"]
        active_m = self.missions.get_active_mission()
        if active_m and active_m["sector"] == sector_id and not self.missions.is_active_complete() and not self.missions.failed:
            if active_m.get("kind") == "escort":
                self._spawn_escort_convoy()
            else:
                needed = active_m["kills_required"] - self.missions.progress
                raider_count = max(raider_count, needed)
                self.set_comms(active_m["comms_enter"], duration=5.0)
                if active_m["id"] == "ACT4_EUROPA":
                    # Spawn Act IV Syndicate Command Frigate + extra friendly wingman
                    self.entities.append(apply_difficulty(SyndicateFrigate("CS-TYPHON // FRIGATE", pos=(0.0, 140.0, 2100.0)), self.difficulty))
                    self.entities.append(PatrolCorvette("SD Wingman-2", self.station.pos + np.array([600.0, 0.0, 0.0])))

        include_gunship = sector_id in ("VESTA", "EROS", "MARS", "GANYMEDE", "EUROPA") or (
            active_m is not None and active_m.get("kind") == "bounty" and active_m["sector"] == sector_id
        )
        self.spawn_raider_wave(raider_count, silent=True, include_gunship=include_gunship)
        self.player.target = self.station

    def spawn_raider_wave(self, count=2, silent=False, include_gunship=False):
        rng = np.random.default_rng()
        for i in range(count):
            offset = rng.uniform(-1100.0, 1100.0, size=3)
            offset[2] = abs(offset[2]) + 1100.0
            if include_gunship and i == count - 1:
                if self.sector_id in ("MARS", "GANYMEDE", "EUROPA") and (len(self.entities) % 2 == 0):
                    ship = EnemyBomber(f"Syndicate Bomber {len(self.entities)}", self.player.pos + offset, ai_seed=i)
                else:
                    ship = EnemyGunship(f"Syndicate Gunship {len(self.entities)}", self.player.pos + offset, ai_seed=i)
            elif i % 3 == 1:
                ship = EnemyDart(f"Syndicate Dart {len(self.entities)}", self.player.pos + offset, ai_seed=i)
            else:
                ship = EnemyRaider(f"Belt Raider {len(self.entities)}", self.player.pos + offset, ai_seed=i)
            apply_difficulty(ship, self.difficulty)
            self.entities.append(ship)
        if not silent:
            self.sfx.play("ui")

    def cycle_target(self):
        candidates = [e for e in self.entities if e.alive and e.kind in ("enemy", "escort", "station", "gate", "friendly", "salvage")]
        if not candidates:
            self.player.target = None
            return
        if self.player.target not in candidates:
            self.player.target = candidates[0]
        else:
            idx = (candidates.index(self.player.target) + 1) % len(candidates)
            self.player.target = candidates[idx]
        self.player.lock_progress = 0.0
        self.player.was_locked = False
        self.sfx.play("ui")

    def cycle_nav_computer(self):
        nav_points = [e for e in self.entities if e.alive and e.kind in ("station", "gate")]
        if not nav_points:
            return
        if self.player.target not in nav_points:
            self.player.target = nav_points[0]
        else:
            idx = (nav_points.index(self.player.target) + 1) % len(nav_points)
            self.player.target = nav_points[idx]
        self.player.lock_progress = 0.0
        self.sfx.play("ui")

    def try_jump_gate(self):
        tgt = self.player.target
        if not tgt or tgt.kind != "gate":
            self.set_status("NAV-COMP: SELECT A TRANSIT GATE [N] FIRST")
            self.sfx.play("ui")
            return
        dist = float(np.linalg.norm(tgt.pos - self.player.pos))
        if dist > 260.0:
            self.set_status(f"TRANSIT GATE OUT OF RANGE ({int(dist)}m > 260m) - USE [C] AUTOPILOT")
            self.sfx.play("ui")
            return
        if self.player.fuel < tgt.fuel_cost:
            self.set_status(f"INSUFFICIENT REACTION MASS ({int(self.player.fuel)}% < {tgt.fuel_cost}%)")
            self.sfx.play("ui")
            return

        self.player.fuel -= tgt.fuel_cost
        self.sfx.play("jump")
        self.transit_timer = config.TRANSIT_ANIM_DURATION
        self.transit_dest_id = tgt.dest_id
        self.transit_dest_name = SECTORS[tgt.dest_id]["name"]

    def handle_docked_key(self, key):
        p = self.player
        tab_order = ["services", "outfitting", "market", "missions"]

        if key == pygame.K_TAB or key == pygame.K_RIGHT:
            idx = (tab_order.index(self.dock_tab) + 1) % len(tab_order)
            self.dock_tab = tab_order[idx]
            self.dock_msg = ""
            self.sfx.play("ui")
            return
        if key == pygame.K_LEFT:
            idx = (tab_order.index(self.dock_tab) - 1) % len(tab_order)
            self.dock_tab = tab_order[idx]
            self.dock_msg = ""
            self.sfx.play("ui")
            return

        if key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            save_game(self.player, self.sector_id, self.missions)
            p.docked = False
            p.pos = self.station.pos + self.station.orient.forward * 360.0
            p.orient.right = self.station.orient.right.copy()
            p.orient.up = self.station.orient.up.copy()
            p.orient.forward = self.station.orient.forward.copy()
            p.throttle = 0.35
            p.vel = p.orient.forward * (p.max_speed * 0.35)
            self.set_status("LAUNCH CLEARED // SAFE FLIGHT", duration=2.2)
            self.voice.play("clear_launch", audio_mode=self.sfx.mode)

            active_m = self.missions.get_active_mission()
            has_convoy = any(e.alive and e.kind == "escort" for e in self.entities)
            if active_m and active_m.get("kind") == "escort" and active_m["sector"] == self.sector_id and not self.missions.is_active_complete() and not self.missions.failed and not has_convoy:
                self._spawn_escort_convoy()

            self.sfx.play("dock")
            self.voice.play("docking_engaged", audio_mode=self.sfx.mode)
            return

        if self.dock_tab == "services":
            if key in (pygame.K_1, pygame.K_KP1):
                if p.fuel >= p.max_fuel:
                    self.dock_msg = "REACTION MASS ALREADY FULL"
                elif p.credits < 50:
                    self.dock_msg = "INSUFFICIENT CREDITS (NEED 50 CR)"
                else:
                    p.credits -= 50
                    p.fuel = p.max_fuel
                    save_game(p, self.sector_id, self.missions)
                    self.dock_msg = "REACTION MASS REPLENISHED TO 100%"
                self.sfx.play("ui")
            elif key in (pygame.K_2, pygame.K_KP2):
                if p.hull >= p.max_hull:
                    self.dock_msg = "HULL PLATING ALREADY AT 100%"
                elif p.credits < 100:
                    self.dock_msg = "INSUFFICIENT CREDITS (NEED 100 CR)"
                else:
                    p.credits -= 100
                    p.hull = p.max_hull
                    save_game(p, self.sector_id, self.missions)
                    self.dock_msg = "HULL PLATING REPAIRED TO 100%"
                self.sfx.play("ui")
            elif key in (pygame.K_3, pygame.K_KP3):
                if p.torpedoes >= p.max_torpedoes and p.flares >= p.max_flares:
                    self.dock_msg = "ORDNANCE BAYS ALREADY FULL"
                elif p.credits < 150:
                    self.dock_msg = "INSUFFICIENT CREDITS (NEED 150 CR)"
                else:
                    p.credits -= 150
                    p.torpedoes = min(p.max_torpedoes, p.torpedoes + 2)
                    p.flares = p.max_flares
                    save_game(p, self.sector_id, self.missions)
                    self.dock_msg = f"ORDNANCE REARMED (TORP {p.torpedoes}/{p.max_torpedoes}, FLARES FULL)"
                self.sfx.play("ui")
            elif key == pygame.K_s:
                ok = save_game(p, self.sector_id, self.missions)
                self.dock_msg = "PILOT PROFILE SAVED" if ok else "SAVE FAILED"
                self.sfx.play("ui")
        elif self.dock_tab == "outfitting":
            slot_keys = {
                pygame.K_1: 0, pygame.K_KP1: 0,
                pygame.K_2: 1, pygame.K_KP2: 1,
                pygame.K_3: 2, pygame.K_KP3: 2,
                pygame.K_4: 3, pygame.K_KP4: 3,
                pygame.K_5: 4, pygame.K_KP5: 4,
                pygame.K_6: 5, pygame.K_KP6: 5,
            }
            if key in slot_keys:
                idx = slot_keys[key]
                if idx < len(UPGRADE_CATALOG):
                    ok, msg = p.upgrade_system(UPGRADE_CATALOG[idx]["key"])
                    self.dock_msg = msg
                    if ok:
                        save_game(p, self.sector_id, self.missions)
                    self.sfx.play("ui")
        elif self.dock_tab == "market":
            buy_keys = {
                pygame.K_1: 0, pygame.K_KP1: 0,
                pygame.K_2: 1, pygame.K_KP2: 1,
                pygame.K_3: 2, pygame.K_KP3: 2,
                pygame.K_4: 3, pygame.K_KP4: 3,
            }
            sell_keys = {
                pygame.K_5: 0, pygame.K_KP5: 0,
                pygame.K_6: 1, pygame.K_KP6: 1,
                pygame.K_7: 2, pygame.K_KP7: 2,
                pygame.K_8: 3, pygame.K_KP8: 3,
            }
            if key in buy_keys:
                ok, msg = buy_commodity(p, self.sector_id, COMMODITIES[buy_keys[key]]["key"])
                self.dock_msg = msg
                if ok:
                    save_game(p, self.sector_id, self.missions)
                self.sfx.play("ui")
            elif key in sell_keys:
                ok, msg = sell_commodity(p, self.sector_id, COMMODITIES[sell_keys[key]]["key"])
                self.dock_msg = msg
                if ok:
                    self._check_rank_promotion()
                    save_game(p, self.sector_id, self.missions)
                self.sfx.play("ui")
        else:
            if key in (pygame.K_1, pygame.K_KP1):
                if self.missions.get_active_mission():
                    claimed_id = self.missions.get_active_mission().get('id')
                    ok, msg = self.missions.claim_reward(p)
                    if ok:
                        self._check_rank_promotion()
                        if claimed_id == 'ACT4_EUROPA':
                            self.show_victory = True
                else:
                    ok, msg = self.missions.accept_next_mission()
                    if ok:
                        m = self.missions.get_active_mission()
                        if m and m["sector"] == self.sector_id:
                            alive_enemies = sum(1 for e in self.entities if e.alive and e.kind == "enemy")
                            if alive_enemies < m["kills_required"]:
                                self.spawn_raider_wave(m["kills_required"] - alive_enemies, silent=True)
                self.dock_msg = msg
                if ok:
                    save_game(p, self.sector_id, self.missions)
                self.sfx.play("ui")
            elif key in (pygame.K_2, pygame.K_KP2):
                if self.missions.get_active_mission():
                    ok, msg = self.missions.abort_active_mission()
                else:
                    ok, msg = self.missions.accept_side_contract(self.sector_id)
                    if ok:
                        m = self.missions.get_active_mission()
                        if m and m.get("kind") == "bounty":
                            self.spawn_raider_wave(2, silent=True, include_gunship=True)
                self.dock_msg = msg
                if ok:
                    save_game(p, self.sector_id, self.missions)
                self.sfx.play("ui")

    def run(self):
        while True:
            dt = min(self.clock.tick(config.FPS) / 1000.0, 0.05)
            self.anim_time += dt

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.MOUSEWHEEL and self.mouse_flight and not self.in_title and not self.in_intro and not self.paused and not self.show_map and not self.player.docked:
                    self.player.throttle = float(np.clip(self.player.throttle + event.y * 0.08, 0.0, 1.0))
                elif event.type == pygame.MOUSEBUTTONDOWN and self.mouse_flight and not self.in_title and not self.in_intro and not self.paused and not self.show_map and not self.player.docked and self.player.hull > 0:
                    if event.button == 3 and self.player.torpedoes > 0:
                        self.fire_torpedo()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_F11:
                        self.cycle_resolution()
                        continue
                    if event.key == pygame.K_F5:
                        self.solid_mode = not self.solid_mode
                        self._persist_settings()
                        self.set_status('RENDER MODE: SOLID FLAT-SHADED 3D' if self.solid_mode else 'RENDER MODE: CLASSIC WIREFRAME', 2.0)
                        self.sfx.play('ui')
                        continue
                    if event.key == pygame.K_F6:
                        mode = self.sfx.cycle_mode()
                        self._persist_settings()
                        self.set_status(f'AUDIO MODE: {mode}', 1.8)
                        self.sfx.play('ui')
                        continue
                    if event.key == pygame.K_F7:
                        v_on = self.voice.toggle()
                        self._persist_settings()
                        if v_on:
                            n_clips = self.voice.clip_count
                            msg = f'RADIO VOICE: ON ({n_clips} CLIPS)' if n_clips > 0 else 'RADIO VOICE: ON (NO CLIPS IN assets/voice/)'
                        else:
                            msg = 'RADIO VOICE: OFF'
                        self.set_status(msg, 2.2)
                        self.sfx.play('ui')
                        continue
                    if event.key == pygame.K_F8:
                        idx = (config.DIFFICULTY_ORDER.index(self.difficulty) + 1) % len(config.DIFFICULTY_ORDER)
                        self.difficulty = config.DIFFICULTY_ORDER[idx]
                        self._persist_settings()
                        self.set_status(f'DIFFICULTY: {self.difficulty} (APPLIES TO NEW HOSTILES & GIMBAL)', 2.4)
                        self.sfx.play('ui')
                        continue
                    if event.key == pygame.K_F4:
                        self.mouse_invert_y = not self.mouse_invert_y
                        self._persist_settings()
                        mode = "INVERTED (FLIGHT SIM)" if self.mouse_invert_y else "CURSOR-FOLLOW (INTUITIVE)"
                        self.set_status(f"MOUSE Y-AXIS: {mode}", 2.2)
                        self.sfx.play("ui")
                        continue

                    if self.show_victory:
                        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_ESCAPE):
                            self.show_victory = False
                            self.sfx.play('ui')
                        continue

                    if self.in_intro:
                        if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_RIGHT):
                            if self.intro_seq.next_slide():
                                self.in_intro = False
                            self.sfx.play("ui")
                        elif event.key == pygame.K_LEFT:
                            self.intro_seq.prev_slide()
                            self.sfx.play("ui")
                        elif event.key == pygame.K_ESCAPE:
                            self.intro_seq.skip()
                            self.in_intro = False
                            self.sfx.play("ui")
                        continue

                    if self.in_creator:
                        if event.key == pygame.K_ESCAPE:
                            self.in_creator = False
                            self.in_title = True
                            self.sfx.play("ui")
                        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                            entry = PILOT_ROSTER[self.creator_portrait_idx]
                            chosen_name = sanitize_callsign(self.creator_name_buf or entry["default_callsign"])
                            self.in_creator = False
                            self.start_career(new_game=True, play_intro=True, pilot_name=chosen_name, portrait_id=entry["id"])
                        elif event.key == pygame.K_LEFT:
                            self.creator_portrait_idx = (self.creator_portrait_idx - 1) % len(PILOT_ROSTER)
                            self.creator_name_buf = PILOT_ROSTER[self.creator_portrait_idx]["default_callsign"]
                            self.sfx.play("ui")
                        elif event.key == pygame.K_RIGHT:
                            self.creator_portrait_idx = (self.creator_portrait_idx + 1) % len(PILOT_ROSTER)
                            self.creator_name_buf = PILOT_ROSTER[self.creator_portrait_idx]["default_callsign"]
                            self.sfx.play("ui")
                        elif event.key == pygame.K_BACKSPACE:
                            self.creator_name_buf = self.creator_name_buf[:-1]
                        elif event.unicode and (event.unicode.isalnum() or event.unicode in (" ", "-", "_")):
                            if len(self.creator_name_buf) < 14:
                                self.creator_name_buf += event.unicode.upper()
                        continue

                    if self.in_title:
                        if event.key == pygame.K_ESCAPE:
                            pygame.quit()
                            sys.exit()
                        elif event.key == pygame.K_b:
                            self.backdrop_idx = (self.backdrop_idx + 1) % 2
                            self.sfx.play("ui")
                        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                            self.start_career(new_game=False, play_intro=False)
                        elif event.key == pygame.K_i:
                            self.start_career(new_game=False, play_intro=True)
                        elif event.key == pygame.K_n:
                            self.in_title = False
                            self.in_creator = True
                            self.creator_portrait_idx = 0
                            self.creator_name_buf = PILOT_ROSTER[0]["default_callsign"]
                            self.sfx.play("ui")
                        continue

                    if self.paused:
                        if event.key in (pygame.K_ESCAPE, pygame.K_F1):
                            self.paused = False
                            self.sfx.play("ui")
                        elif event.key == pygame.K_t:
                            save_game(self.player, self.sector_id, self.missions)
                            self.saved_profile = load_game()
                            self.paused = False
                            self.show_map = False
                            self.in_title = True
                            self.sfx.play("ui")
                        elif event.key == pygame.K_q:
                            save_game(self.player, self.sector_id, self.missions)
                            pygame.quit()
                            sys.exit()
                        continue

                    if event.key == pygame.K_ESCAPE:
                        if self.show_map:
                            self.show_map = False
                        else:
                            self.paused = True
                        self.sfx.play("ui")
                    elif event.key == pygame.K_F1:
                        self.paused = not self.paused
                        self.show_map = False
                        self.sfx.play("ui")
                    elif event.key in (pygame.K_g, pygame.K_F2) and not self.player.docked and self.player.hull > 0:
                        self.show_map = not self.show_map
                        self.paused = False
                        self.sfx.play("ui")
                    elif event.key == pygame.K_F3:
                        self.mouse_flight = not self.mouse_flight
                        self.set_status("MOUSE STEERING: ON (LMB=LASER, RMB=TORP)" if self.mouse_flight else "MOUSE STEERING: OFF", 2.2)
                        self.sfx.play("ui")
                    elif self.show_map:
                        continue
                    elif self.player.docked:
                        self.handle_docked_key(event.key)
                    elif self.player.hull <= 0:
                        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                            self.saved_profile = load_game()
                            self.start_career(new_game=False, play_intro=False)
                        elif event.key == pygame.K_BACKSPACE:
                            self.start_career(new_game=True, play_intro=False)
                    else:
                        if event.key == pygame.K_t:
                            self.cycle_target()
                        elif event.key == pygame.K_n:
                            self.cycle_nav_computer()
                        elif event.key == pygame.K_c:
                            if self.player.target and self.player.target.alive:
                                self.player.autopilot = not self.player.autopilot
                                state = f"ENGAGED -> {self.player.target.name.upper()}" if self.player.autopilot else "DISENGAGED"
                                self.set_status(f"NAV AUTOPILOT: {state}", 1.8)
                                if self.player.autopilot:
                                    self.voice.play("autopilot_on", audio_mode=self.sfx.mode)
                                self.sfx.play("ui")
                            else:
                                self.set_status("NAV AUTOPILOT: SELECT A TARGET [N] OR [T] FIRST", 1.8)
                                self.sfx.play("ui")
                        elif event.key == pygame.K_x:
                            if self.player.match_target_speed():
                                self.set_status(f"MATCHED SPEED: {int(self.player.throttle * self.player.max_speed)} m/s", 1.8)
                                self.sfx.play("ui")
                        elif event.key == pygame.K_v:
                            self.deploy_flare()
                        elif event.key == pygame.K_j:
                            self.try_jump_gate()
                        elif event.key == pygame.K_p:
                            self.spawn_raider_wave(2, include_gunship=True)
                        elif event.key in (pygame.K_m, pygame.K_KP_PERIOD) and self.player.torpedoes > 0:
                            self.fire_torpedo()

            if self.transit_timer > 0.0:
                self.transit_timer = max(0.0, self.transit_timer - dt)
                self.sfx.update_engine_hum(0.0, False, active=False)
                if self.transit_timer == 0.0 and self.transit_dest_id:
                    dest = self.transit_dest_id
                    self.transit_dest_id = None
                    self.load_sector(dest, initial=False)
                    save_game(self.player, self.sector_id, self.missions)
            elif self.in_title or self.in_creator or self.in_intro:
                self.planet.update(dt)
                self.station.update(dt)
                if self.in_intro:
                    self.intro_seq.update(dt)
                self.sfx.update_engine_hum(0.0, False, active=False)
            elif self.player.docked:
                self.planet.update(dt)
                self.station.update(dt)
                self.sfx.update_engine_hum(0.0, False, active=False)
            else:
                in_flight = not self.paused and not self.show_map and self.player.hull > 0
                if in_flight:
                    self.update_flight(dt)
                self.sfx.update_engine_hum(self.player.throttle, self.player.afterburner, active=in_flight)

            self.render()

    def fire_torpedo(self):
        p = self.player
        p.torpedoes -= 1
        tgt = p.target if (p.target and p.target.alive and p.lock_progress >= 1.0) else None
        t_pos = p.pos + p.orient.forward * 22.0 - p.orient.up * 4.0
        t_vel = p.orient.forward * 820.0 + p.vel * 0.3
        self.projectiles.append(Projectile(t_pos, t_vel, owner="player", damage=65.0, is_torpedo=True, target=tgt))
        self.sfx.play("torpedo")

    def update_flight(self, dt: float):
        if self.status_timer > 0.0:
            self.status_timer = max(0.0, self.status_timer - dt)
            if self.status_timer == 0.0:
                self.status_msg = ""

        if self.comms_timer > 0.0:
            self.comms_timer = max(0.0, self.comms_timer - dt)
            if self.comms_timer == 0.0:
                self.comms_msg = ""

        if self.hit_marker_timer > 0.0:
            self.hit_marker_timer = max(0.0, self.hit_marker_timer - dt)
        if self.hit_flash_timer > 0.0:
            self.hit_flash_timer = max(0.0, self.hit_flash_timer - dt)
        if self.shake_timer > 0.0:
            self.shake_timer = max(0.0, self.shake_timer - dt)

        keys = pygame.key.get_pressed()

        pitch_up = keys[pygame.K_w] or keys[pygame.K_UP] or keys[pygame.K_KP8]
        pitch_dn = keys[pygame.K_s] or keys[pygame.K_DOWN] or keys[pygame.K_KP2]
        roll_r = keys[pygame.K_d] or keys[pygame.K_RIGHT] or keys[pygame.K_KP6]
        roll_l = keys[pygame.K_a] or keys[pygame.K_LEFT] or keys[pygame.K_KP4]
        yaw_r = keys[pygame.K_e] or keys[pygame.K_KP9]
        yaw_l = keys[pygame.K_q] or keys[pygame.K_KP7]
        thr_up = keys[pygame.K_r] or keys[pygame.K_KP_PLUS]
        thr_dn = keys[pygame.K_f] or keys[pygame.K_KP_MINUS] or keys[pygame.K_KP5]
        fire_laser = keys[pygame.K_SPACE] or keys[pygame.K_KP0]
        fine_aim = bool(keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT])

        pitch_in = (1.0 if pitch_up else 0.0) - (1.0 if pitch_dn else 0.0)
        yaw_in = (1.0 if yaw_r else 0.0) - (1.0 if yaw_l else 0.0)

        if self.mouse_flight and not self.player.autopilot:
            mx, my = pygame.mouse.get_pos()
            dx_norm = (mx - self.width * 0.5) / (self.width * 0.35)
            dy_norm = (my - self.height * 0.5) / (self.height * 0.35)
            if self.mouse_invert_y:
                dy_norm = -dy_norm
            yaw_in = float(np.clip(yaw_in + map_mouse_axis(dx_norm), -1.0, 1.0))
            pitch_in = float(np.clip(pitch_in + map_mouse_axis(dy_norm), -1.0, 1.0))
            if pygame.mouse.get_pressed()[0]:
                fire_laser = True

        controls = {
            "pitch": pitch_in,
            "roll": (1.0 if roll_r else 0.0) - (1.0 if roll_l else 0.0),
            "yaw": yaw_in,
            "throttle_delta": (1.0 if thr_up else 0.0) - (1.0 if thr_dn else 0.0),
            "afterburner": bool(keys[pygame.K_TAB]),
            "fine_aim": fine_aim,
        }

        self.player.update(dt, controls)

        if fire_laser and not self.player.laser_overheated and self.player.fire_cooldown <= 0.0:
            self.player.fire_cooldown = 0.16
            self.player.laser_heat = min(1.0, self.player.laser_heat + self.player.heat_per_shot)
            if self.player.laser_heat >= 1.0:
                self.player.laser_overheated = True
                self.voice.play("overheat", audio_mode=self.sfx.mode)

            for wing in (-1.0, 1.0):
                muzzle = self.player.pos + self.player.orient.forward * 18.0 + self.player.orient.right * (6.0 * wing)
                gimbal_deg = config.DIFFICULTY_PRESETS[self.difficulty]['gimbal_deg']
                aim_dir = self.player.compute_gimbal_dir(muzzle, gimbal_deg=gimbal_deg)
                vel = aim_dir * config.PLAYER_LASER_SPEED + self.player.vel * 0.25
                self.projectiles.append(Projectile(muzzle, vel, owner="player", damage=12.0))
            self.sfx.play("laser")

        tgt = self.player.target
        if tgt and tgt.alive and tgt.kind == "enemy":
            to_tgt = normalize(tgt.pos - self.player.pos)
            dist = float(np.linalg.norm(tgt.pos - self.player.pos))
            if np.dot(self.player.orient.forward, to_tgt) > 0.90 and dist < 2600.0:
                self.player.lock_progress = min(1.0, self.player.lock_progress + self.player.lock_rate * dt)
                if self.player.lock_progress >= 1.0 and not self.player.was_locked:
                    self.player.was_locked = True
                    self.sfx.play("lock")
            else:
                self.player.lock_progress = max(0.0, self.player.lock_progress - 0.8 * dt)
                if self.player.lock_progress < 1.0:
                    self.player.was_locked = False
        else:
            self.player.lock_progress = 0.0
            self.player.was_locked = False

        self.planet.update(dt)

        for ent in self.entities:
            if not ent.alive:
                continue
            if ent.kind in ("station", "gate", "asteroid"):
                ent.update(dt)
            elif ent.kind == "salvage":
                ent.update(dt)
                ok_s, cr_s = ent.try_salvage(self.player)
                if ok_s:
                    self.set_status(f"SALVAGE RECOVERED: {ent.name.upper()} (+{cr_s} CR)", duration=3.0)
                    self.sfx.play("lock")
            elif ent.kind == "escort":
                ent.update(dt)
                if ent.arrived:
                    ok, comms = self.missions.complete_escort()
                    if ok and comms:
                        self.set_comms(comms, duration=6.0)
                        self.sfx.play("jump")
                        self.voice.play("mission_complete", audio_mode=self.sfx.mode)
            elif ent.kind == "enemy":
                ent.update(dt, self.player, self.projectiles)
            elif ent.kind == "friendly":
                if isinstance(ent, PatrolCorvette):
                    ent.update(dt, self.entities, self.projectiles)
                else:
                    ent.update(dt)

        docked, msg = self.station.check_docking(self.player)
        if msg:
            self.set_status(msg, duration=0.4)
        elif self.player.target and self.player.target.kind == "gate":
            g_dist = float(np.linalg.norm(self.player.target.pos - self.player.pos))
            if g_dist < 260.0:
                self.set_status(f"IN GATE PROXIMITY: PRESS [J] TO TRANSIT ({self.player.target.fuel_cost}% MASS)", duration=0.3)
                self.voice.play("transit_ready", audio_mode=self.sfx.mode)

        if docked:
            self.player.docked = True
            self.player.autopilot = False
            self.dock_tab = "missions" if (self.missions.is_active_complete() or self.missions.failed) else "services"
            self.dock_msg = "DOCKED // PROFILE AUTO-SAVED"
            save_game(self.player, self.sector_id, self.missions)
            self.sfx.play("dock")
            self.voice.play("docking_engaged", audio_mode=self.sfx.mode)
            return

        for ent in self.entities:
            if not ent.alive or ent.kind not in ("asteroid", "station"):
                continue
            rel = self.player.pos - ent.pos
            dist = float(np.linalg.norm(rel))
            min_dist = ent.radius + config.PLAYER_RADIUS
            if ent.kind == "station":
                local_rel = ent.orient.world_to_local(rel)
                if local_rel[2] > 110.0 and math.hypot(local_rel[0], local_rel[1]) < 115.0:
                    continue
                min_dist = ent.radius * 0.82 + config.PLAYER_RADIUS

            if dist < min_dist and dist > 1e-4:
                push = rel / dist
                self.player.pos = ent.pos + push * (min_dist + 4.0)
                impact_spd = float(np.linalg.norm(self.player.vel))
                self.player.vel = push * max(60.0, impact_spd * 0.45)
                dmg = max(8.0, impact_spd * 0.08)
                self.player.apply_damage(dmg)
                self.hit_flash_timer = 0.18
                self.shake_timer = 0.22
                self.set_status(f"COLLISION WARNING: {ent.name.upper()}", duration=1.5)
                self.sfx.play("shield_hit")
                if self.player.hull <= 0:
                    self.sfx.play("explosion")

        for f in self.flares:
            f.update(dt)

        for proj in self.projectiles:
            if not proj.alive:
                continue
            proj.update(dt)

            if proj.owner == "enemy":
                if segment_sphere_hit(proj.prev_pos, proj.pos, self.player.pos, 18.0):
                    proj.alive = False
                    self.player.apply_damage(proj.damage)
                    self.hit_flash_timer = 0.14
                    self.shake_timer = 0.18
                    self.sfx.play("shield_hit")
                    if self.player.hull <= 0:
                        self.sfx.play("explosion")
                    elif self.player.hull / self.player.max_hull < 0.30:
                        self.voice.play("hull_critical", audio_mode=self.sfx.mode)
                    elif self.player.shield / self.player.max_shield < 0.25:
                        self.voice.play("shields_low", audio_mode=self.sfx.mode)
                    continue
                for ent in self.entities:
                    if ent.alive and ent.kind == "escort":
                        if segment_sphere_hit(proj.prev_pos, proj.pos, ent.pos, ent.radius):
                            proj.alive = False
                            ent.hull -= proj.damage
                            ent.hit_flash = 0.1
                            self.voice.play("convoy_attack", audio_mode=self.sfx.mode)
                            if ent.hull <= 0:
                                ent.alive = False
                                self.spawn_explosion(ent.pos, color=config.HUD_RED, count=24)
                                self.sfx.play("explosion")
                                ok, comms = self.missions.fail_escort()
                                if ok and comms:
                                    self.set_comms(comms, duration=6.0)
                            break
            else:
                # Allow player lasers to intercept incoming enemy torpedoes!
                if proj.owner == "player" and not proj.is_torpedo:
                    intercepted = False
                    for ep in self.projectiles:
                        if ep.alive and ep.owner == "enemy" and ep.is_torpedo:
                            if segment_sphere_hit(proj.prev_pos, proj.pos, ep.pos, 26.0):
                                ep.alive = False
                                proj.alive = False
                                self.spawn_explosion(ep.pos, color=config.HUD_CYAN, count=10)
                                self.set_status("INCOMING TORPEDO INTERCEPTED!", 1.5)
                                self.sfx.play("hit")
                                intercepted = True
                                break
                    if intercepted:
                        continue

                for ent in self.entities:
                    if not ent.alive or ent.kind in ("station", "gate", "friendly", "escort", "salvage"):
                        continue
                    if segment_sphere_hit(proj.prev_pos, proj.pos, ent.pos, ent.radius):
                        proj.alive = False
                        if ent.kind == "enemy":
                            ent.hull -= proj.damage
                            ent.hit_flash = 0.09
                            if proj.owner == "player":
                                self.hit_marker_timer = 0.12
                            if ent.hull <= 0:
                                ent.alive = False
                                is_boss = getattr(ent, "is_boss", False)
                                is_heavy = is_boss or isinstance(ent, (EnemyGunship, EnemyBomber))
                                exp_scale = 1.85 if is_boss else (1.35 if is_heavy else 1.0)
                                self.spawn_explosion(ent.pos, color=config.HUD_AMBER, count=30 if is_boss else (24 if is_heavy else 18), scale=exp_scale, heavy=is_heavy)
                                self.sfx.play("explosion")
                                if proj.owner == "player":
                                    self.player.credits += ent.bounty
                                    self.player.kills += 1
                                    self._check_rank_promotion()
                                    self.set_status(f"DESTROYED {ent.name.upper()} (+{ent.bounty} CR)", duration=2.4)
                                    completed, comms = self.missions.record_kill(self.sector_id)
                                    if completed and comms:
                                        self.set_comms(comms, duration=6.0)
                                        self.voice.play("mission_complete", audio_mode=self.sfx.mode)
                                    else:
                                        self.voice.play("hostile_down", audio_mode=self.sfx.mode)
                                if self.player.target == ent:
                                    self.cycle_target()
                            else:
                                if proj.owner == "player":
                                    self.sfx.play("hit")
                        break

        for s in self.sparks:
            s.update(dt)
        for ex in self.explosions:
            ex.update(dt)
        for sh in self.debris:
            sh.update(dt)

        self.entities = [e for e in self.entities if e.alive]
        self.projectiles = [p for p in self.projectiles if p.alive]
        self.sparks = [s for s in self.sparks if s.alive]
        self.flares = [f for f in self.flares if f.alive]
        self.explosions = [ex for ex in self.explosions if ex.alive]
        self.debris = [sh for sh in self.debris if sh.alive]

        # Auto-spawn reinforcements if an active combat mission in this sector has 0 hostiles left
        active_m = self.missions.get_active_mission()
        if (
            active_m
            and active_m["sector"] == self.sector_id
            and active_m.get("kind") != "escort"
            and not self.missions.is_active_complete()
            and not self.missions.failed
        ):
            alive_enemies = sum(1 for e in self.entities if e.alive and e.kind == "enemy")
            if alive_enemies == 0:
                self.reinforce_timer += dt
                if self.reinforce_timer >= 2.5:
                    self.reinforce_timer = 0.0
                    needed = max(1, active_m["kills_required"] - self.missions.progress)
                    inc_heavy = (active_m.get("kind") == "bounty") or (self.sector_id in ("VESTA", "EROS", "MARS", "GANYMEDE", "EUROPA"))
                    self.spawn_raider_wave(min(needed, 3), silent=False, include_gunship=inc_heavy)
                    self.set_comms("SENSORS: Additional Syndicate hostiles dropping out of transit!", duration=4.5)
            else:
                self.reinforce_timer = 0.0

    def _get_missile_warning_dist(self):
        closest = None
        for p in self.projectiles:
            if p.alive and p.owner == "enemy" and p.is_torpedo and p.target is self.player:
                d = float(np.linalg.norm(p.pos - self.player.pos))
                if closest is None or d < closest:
                    closest = d
        if closest is not None:
            self.voice.play("missile_lock", audio_mode=self.sfx.mode)
        return closest

    def render(self):
        self.screen.fill(config.BG_COLOR)

        shake = (0, 0)
        if self.shake_timer > 0.0:
            amp = 3
            shake = (int(math.sin(self.anim_time * 95.0) * amp), int(math.cos(self.anim_time * 110.0) * amp))

        if self.transit_timer > 0.0:
            prog = 1.0 - (self.transit_timer / config.TRANSIT_ANIM_DURATION)
            draw_transit_overlay(self.screen, self.font, self.small_font, self.transit_dest_name, prog, self.width, self.height)
            pygame.display.flip()
            return

        draw_starfield(self.screen, self.star_dirs, self.player.orient, self.width, self.height, self.focal_length)

        draw_wireframe_entity(
            self.screen, self.player.pos, self.player.orient,
            self.planet, self.width, self.height, self.focal_length,
            shake=shake, solid_mode=self.solid_mode,
        )

        visible = sorted(
            [e for e in self.entities if e.alive],
            key=lambda e: np.linalg.norm(e.pos - self.player.pos),
            reverse=True,
        )
        for ent in visible:
            draw_wireframe_entity(
                self.screen, self.player.pos, self.player.orient,
                ent, self.width, self.height, self.focal_length, shake=shake,
                solid_mode=self.solid_mode,
            )

        if self.in_title:
            draw_title_screen(
                self.screen, self.font, self.small_font,
                has_save=(self.saved_profile is not None),
                width=self.width, height=self.height,
                mouse_invert_y=self.mouse_invert_y,
                anim_time=self.anim_time,
                solid_mode=self.solid_mode,
                audio_mode=self.sfx.mode,
                voice_enabled=self.voice.enabled,
                difficulty=self.difficulty,
                saved_rank=self._get_saved_rank_name(),
                saved_name=(self.saved_profile.get('pilot_name') if self.saved_profile else None),
                assets=self.assets,
                backdrop_idx=self.backdrop_idx,
            )
            pygame.display.flip()
            return

        if self.in_creator:
            draw_pilot_creator_overlay(
                self.screen, self.font, self.small_font,
                self.creator_portrait_idx, self.creator_name_buf,
                self.width, self.height, assets=self.assets, backdrop_idx=self.backdrop_idx,
            )
            pygame.display.flip()
            return

        if self.in_intro:
            draw_intro_overlay(
                self.screen, self.font, self.small_font,
                self.intro_seq, self.width, self.height,
                anim_time=self.anim_time,
                solid_mode=self.solid_mode,
                assets=self.assets,
                backdrop_idx=self.backdrop_idx,
            )
            pygame.display.flip()
            return

        draw_projectiles(
            self.screen, self.projectiles, self.player.pos, self.player.orient,
            self.width, self.height, self.focal_length
        )
        draw_flares(
            self.screen, self.flares, self.player.pos, self.player.orient,
            self.width, self.height, self.focal_length
        )
        draw_sparks(
            self.screen, self.sparks, self.player.pos, self.player.orient,
            self.width, self.height, self.focal_length
        )
        draw_explosions(
            self.screen, self.explosions, self.debris, self.player.pos, self.player.orient,
            self.width, self.height, self.focal_length, solid_mode=self.solid_mode
        )

        draw_hud(
            self.screen, self.font, self.small_font,
            self.player, self.entities, self.projectiles,
            self.sector_info,
            self.width, self.height, self.focal_length,
            msg_banner=self.status_msg,
            hit_marker_timer=self.hit_marker_timer,
            comms_msg=self.comms_msg,
            active_mission=self.missions.get_active_mission(),
            mission_progress=self.missions.progress,
            mission_failed=self.missions.failed,
            mouse_flight=self.mouse_flight,
            mouse_invert_y=self.mouse_invert_y,
            hit_flash_timer=self.hit_flash_timer,
            missile_warning_dist=self._get_missile_warning_dist(),
            solid_mode=self.solid_mode,
            pilot_rank=self.get_rank_info()['rank'],
            difficulty=self.difficulty,
        )

        if self.paused:
            draw_pause_help_overlay(
                self.screen, self.font, self.small_font, self.sector_id, self.sector_info, self.width, self.height,
                active_mission=self.missions.get_active_mission(),
                mission_progress=self.missions.progress,
                mission_failed=self.missions.failed,
            )
        elif self.show_map:
            draw_solar_map_overlay(
                self.screen, self.font, self.small_font,
                SECTORS, self.sector_id, self.player,
                self.missions.get_active_mission(),
                self.width, self.height,
            )
        elif self.show_victory:
            draw_victory_overlay(
                self.screen, self.font, self.small_font,
                self.player, self.get_rank_info(), self.missions,
                self.width, self.height, assets=self.assets,
            )
        elif self.player.docked:
            draw_docked_overlay(
                self.screen, self.font, self.small_font,
                self.player, self.sector_id, self.sector_info, self.width, self.height,
                dock_tab=self.dock_tab, dock_msg=self.dock_msg,
                mission_mgr=self.missions, anim_time=self.anim_time,
                rank_info=self.get_rank_info(),
                assets=self.assets,
            )
        elif self.player.hull <= 0:
            over = self.font.render("HULL BREACH // SHIP DESTROYED", True, config.HUD_RED)
            sub = self.small_font.render("[ENTER] RELOAD LAST SAVE   |   [BACKSPACE] START NEW CAREER", True, config.HUD_WHITE)
            self.screen.blit(over, (self.width // 2 - over.get_width() // 2, self.height // 2 - 48))
            self.screen.blit(sub, (self.width // 2 - sub.get_width() // 2, self.height // 2 - 16))

        pygame.display.flip()


if __name__ == "__main__":
    Game().run()
