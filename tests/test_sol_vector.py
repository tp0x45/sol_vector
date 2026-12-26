import math
import tempfile
from pathlib import Path
import numpy as np
from engine3d import (
    Orientation,
    clip_segment_near,
    segment_sphere_hit,
    normalize,
    map_mouse_axis,
    compute_depth_color,
    create_gunship_mesh,
    create_hauler_mesh,
    create_corvette_mesh,
    create_frigate_mesh,
    create_planet_mesh,
    shade_face_color,
)
from entities import (
    PlayerShip,
    CoriolisStation,
    JumpBuoy,
    EnemyRaider,
    EnemyGunship,
    SyndicateFrigate,
    CargoHauler,
    EscortFreighter,
    PatrolCorvette,
    CountermeasureFlare,
    Projectile,
)
from upgrades import compute_ship_stats, get_next_upgrade_cost, MAX_UPGRADE_LEVEL
from missions import MissionManager, CAMPAIGN_MISSIONS
from intro import IntroSequence, INTRO_SLIDES
from planets import BackgroundPlanet, SECTOR_CELESTIALS
from trade import buy_commodity, sell_commodity, get_sector_prices, total_cargo_tons
from save_system import save_game, load_game, delete_save
from settings import load_settings, save_settings, default_settings
from ranks import compute_pilot_rank, compute_pilot_score
from assets import PILOT_ROSTER, INTRO_ART, MISSION_ART, sanitize_portrait_id, sanitize_callsign, resolve_mission_art_path
from voice import VoiceBank, VOICE_CUES
import config


def test_orientation_stays_right_handed_and_orthonormal():
    o = Orientation()
    o.pitch(0.7)
    o.yaw(-1.1)
    o.roll(0.45)
    assert abs(np.linalg.norm(o.right) - 1.0) < 1e-6
    assert abs(np.linalg.norm(o.up) - 1.0) < 1e-6
    assert abs(np.linalg.norm(o.forward) - 1.0) < 1e-6
    assert np.allclose(np.cross(o.right, o.up), o.forward, atol=1e-6)


def test_clip_segment_near_plane():
    p1 = np.array([0.0, 0.0, -5.0])
    p2 = np.array([0.0, 10.0, 5.0])
    res = clip_segment_near(p1, p2, near_clip=1.0)
    assert res is not None
    c1, c2 = res
    assert abs(c1[2] - 1.0) < 1e-6
    assert abs(c1[1] - 6.0) < 1e-6
    assert np.allclose(c2, p2)
    assert clip_segment_near(np.array([0.0, 0.0, -5.0]), np.array([1.0, 1.0, 0.5]), near_clip=1.0) is None


def test_segment_sphere_hit():
    p0 = np.array([0.0, 0.0, 0.0])
    p1 = np.array([0.0, 0.0, 100.0])
    center = np.array([5.0, 0.0, 50.0])
    assert segment_sphere_hit(p0, p1, center, radius=10.0) is True
    assert segment_sphere_hit(p0, p1, center, radius=3.0) is False


def test_gimbal_aim_assists_within_cone():
    player = PlayerShip()
    player.pos = np.array([0.0, 0.0, 0.0])
    angle = math.radians(3.0)
    enemy = EnemyRaider("Test Raider", pos=(math.sin(angle) * 500.0, 0.0, math.cos(angle) * 500.0))
    player.target = enemy

    aim = player.compute_gimbal_dir(player.pos)
    expected = normalize(enemy.pos - player.pos)
    assert np.allclose(aim, expected, atol=1e-5)

    far_angle = math.radians(20.0)
    enemy.pos = np.array([math.sin(far_angle) * 500.0, 0.0, math.cos(far_angle) * 500.0])
    aim_far = player.compute_gimbal_dir(player.pos)
    assert np.allclose(aim_far, player.orient.forward, atol=1e-5)


def test_match_target_speed():
    player = PlayerShip()
    enemy = EnemyRaider("Test Raider", pos=(0.0, 0.0, 500.0))
    enemy.vel = np.array([0.0, 0.0, 210.0])
    player.target = enemy
    assert player.match_target_speed() is True
    assert abs(player.throttle - (210.0 / player.max_speed)) < 1e-6


def test_coriolis_docking_conditions():
    station = CoriolisStation(pos=(0.0, 0.0, 0.0))
    player = PlayerShip()
    player.pos = station.pos + station.orient.forward * 200.0
    player.orient.forward = -station.orient.forward.copy()
    player.vel = player.orient.forward * 50.0
    ok, msg = station.check_docking(player)
    assert ok is True
    assert "ENGAGED" in msg

    player.vel = player.orient.forward * 120.0
    ok_fast, msg_fast = station.check_docking(player)
    assert ok_fast is False
    assert "REDUCE SPEED" in msg_fast


def test_ship_upgrades_including_cargo_bay():
    player = PlayerShip()
    player.credits = 6000
    assert player.cargo_capacity == 12

    ok_c, _ = player.upgrade_system("cargo_bay")
    assert ok_c is True
    assert player.cargo_capacity == 16

    ok, _ = player.upgrade_system("shields")
    assert ok is True
    assert player.upgrades["shields"] == 2

    player.credits = 10
    ok_fail, msg_fail = player.upgrade_system("cooling")
    assert ok_fail is False
    assert "INSUFFICIENT" in msg_fail

    assert get_next_upgrade_cost("cargo_bay", MAX_UPGRADE_LEVEL) is None
    stats_max = compute_ship_stats({"cargo_bay": MAX_UPGRADE_LEVEL, "torpedo_bay": MAX_UPGRADE_LEVEL})
    assert stats_max["cargo_capacity"] == 24
    assert stats_max["max_torpedoes"] == 12


def test_mission_lifecycle_and_sector_filtering():
    mm = MissionManager()
    player = PlayerShip()
    start_credits = player.credits

    ok, _ = mm.accept_next_mission()
    assert ok is True
    m1 = mm.get_active_mission()
    assert m1["id"] == CAMPAIGN_MISSIONS[0]["id"]

    completed, comms = mm.record_kill("MARS")
    assert completed is False
    assert comms is None
    assert mm.progress == 0

    completed1, _ = mm.record_kill("CERES")
    assert completed1 is False
    assert mm.progress == 1

    completed2, comms2 = mm.record_kill("CERES")
    assert completed2 is True
    assert comms2 is not None
    assert mm.is_active_complete() is True

    claimed, _ = mm.claim_reward(player)
    assert claimed is True
    assert player.credits == start_credits + m1["reward"]
    assert m1["id"] in mm.completed_ids
    assert mm.get_active_mission() is None

    nxt = mm.get_next_available_mission()
    assert nxt["sector"] == "VESTA"


def test_side_escort_contract_and_freighter_arrival():
    mm = MissionManager()
    player = PlayerShip()
    start_cr = player.credits

    ok, _ = mm.accept_side_contract("CERES")
    assert ok is True
    active = mm.get_active_mission()
    assert active["kind"] == "escort"

    convoy = EscortFreighter("CONVOY-1", start_pos=(0.0, 0.0, 0.0), dest_pos=(0.0, 0.0, 300.0))
    for _ in range(30):
        convoy.update(0.1)
    assert convoy.arrived is True
    assert convoy.alive is False

    done, comms = mm.complete_escort()
    assert done is True
    assert comms is not None
    claimed, _ = mm.claim_reward(player)
    assert claimed is True
    assert player.credits == start_cr + active["reward"]
    assert mm.side_completed_count == 1


def test_side_escort_failure_and_clear():
    mm = MissionManager()
    player = PlayerShip()
    mm.accept_side_contract("CERES")
    failed, comms = mm.fail_escort()
    assert failed is True
    assert comms is not None
    assert mm.failed is True
    assert mm.is_active_complete() is False

    ok, msg = mm.claim_reward(player)
    assert ok is True
    assert "CLEARED" in msg
    assert mm.get_active_mission() is None


def test_mission_abort():
    mm = MissionManager()
    mm.accept_next_mission()
    mm.record_kill("CERES")
    ok, _ = mm.abort_active_mission()
    assert ok is True
    assert mm.get_active_mission() is None
    assert mm.progress == 0


def test_save_and_load_roundtrip_with_missions_and_cargo():
    with tempfile.TemporaryDirectory() as tmpdir:
        save_path = Path(tmpdir) / "save.json"
        p1 = PlayerShip()
        p1.credits = 3400
        p1.kills = 7
        p1.upgrade_system("hull_armor")
        p1.upgrade_system("cargo_bay")
        buy_commodity(p1, "EUROPA", "water_ice")
        p1.torpedoes = 5
        p1.fuel = 68.5

        mm1 = MissionManager()
        mm1.accept_side_contract("VESTA")

        assert save_game(p1, "VESTA", missions=mm1, path=save_path) is True
        loaded = load_game(path=save_path)
        assert loaded is not None
        assert loaded["sector_id"] == "VESTA"

        p2 = PlayerShip()
        p2.load_from_save(loaded)
        mm2 = MissionManager()
        mm2.load_from_dict(loaded.get("missions"))

        assert p2.credits == p1.credits
        assert p2.cargo_capacity == 16
        assert p2.cargo["water_ice"] == 1
        assert mm2.get_active_mission()["kind"] == "escort"

        assert delete_save(path=save_path) is True
        assert load_game(path=save_path) is None


def test_new_vessel_meshes_and_entities():
    for mesh_fn in (create_gunship_mesh, create_hauler_mesh, create_corvette_mesh, create_frigate_mesh):
        m = mesh_fn()
        assert len(m.vertices) >= 9
        assert len(m.faces) >= 8
        assert len(m.face_normals) == len(m.faces)

    gunship = EnemyGunship("Gunship-1", pos=(0.0, 0.0, 1000.0))
    assert gunship.hull == 125.0
    assert gunship.bounty == 900

    hauler = CargoHauler("Freighter-1", center_pos=(0.0, 0.0, 0.0))
    old_pos = hauler.pos.copy()
    hauler.update(0.1)
    assert not np.allclose(hauler.pos, old_pos)


def test_patrol_corvette_engages_nearby_enemy():
    corvette = PatrolCorvette("SD Patrol", station_pos=(0.0, 0.0, 0.0))
    corvette.pos = np.array([0.0, 0.0, 0.0])
    enemy = EnemyRaider("Raider", pos=(0.0, 0.0, 600.0))
    corvette.fire_timer = 0.0
    projectiles = []
    corvette.update(0.1, [corvette, enemy], projectiles)
    assert len(projectiles) == 1
    assert projectiles[0].owner == "friendly"


def test_commodity_trading_profit_route():
    player = PlayerShip()
    start_cr = player.credits
    europa_price = get_sector_prices("EUROPA")["water_ice"]
    luna_price = get_sector_prices("LUNA")["water_ice"]
    assert luna_price > europa_price

    ok_b, _ = buy_commodity(player, "EUROPA", "water_ice")
    assert ok_b is True
    assert total_cargo_tons(player.cargo) == 1
    assert player.credits == start_cr - europa_price

    ok_s, _ = sell_commodity(player, "LUNA", "water_ice")
    assert ok_s is True
    assert total_cargo_tons(player.cargo) == 0
    assert player.credits == start_cr + (luna_price - europa_price)


def test_mouse_response_curve_and_deadzone():
    assert map_mouse_axis(0.0) == 0.0
    assert map_mouse_axis(0.05) == 0.0
    assert map_mouse_axis(-0.05) == 0.0
    mid = map_mouse_axis(0.5)
    assert 0.0 < mid < 0.5
    assert abs(map_mouse_axis(1.0) - 1.0) < 1e-6
    assert abs(map_mouse_axis(-1.0) + 1.0) < 1e-6


def test_depth_dimmed_color():
    near_col = compute_depth_color((100, 200, 250), 300.0)
    far_col = compute_depth_color((100, 200, 250), 4500.0)
    assert near_col == (100, 200, 250)
    assert far_col[0] < near_col[0] and far_col[1] < near_col[1] and far_col[2] < near_col[2]


def test_intro_sequence_navigation_and_skip():
    seq = IntroSequence()
    assert seq.total_slides == len(INTRO_SLIDES) == 4
    assert seq.index == 0
    assert seq.finished is False

    assert seq.next_slide() is False
    assert seq.index == 1
    seq.prev_slide()
    assert seq.index == 0

    for _ in range(3):
        assert seq.next_slide() is False
    assert seq.next_slide() is True
    assert seq.finished is True

    seq.reset()
    assert seq.index == 0 and seq.finished is False
    seq.skip()
    assert seq.finished is True


def test_syndicate_frigate_launches_torpedo():
    player = PlayerShip()
    player.pos = np.array([0.0, 0.0, 1200.0])
    frigate = SyndicateFrigate(pos=(0.0, 0.0, 0.0))
    frigate.torp_timer = 0.0
    projectiles = []
    frigate.update(0.1, player, projectiles)
    torps = [p for p in projectiles if p.is_torpedo and p.owner == "enemy"]
    assert len(torps) == 1
    assert torps[0].target is player


def test_countermeasure_flare_decoy_and_lifetime():
    flare = CountermeasureFlare(pos=(0.0, 0.0, 0.0), vel=(0.0, 0.0, -100.0))
    torp = Projectile(pos=(0.0, 0.0, 300.0), vel=(0.0, 0.0, -460.0), owner="enemy", damage=26.0, is_torpedo=True, target=flare)
    torp.update(0.1)
    assert torp.alive is True
    flare.update(4.5)
    assert flare.alive is False


def test_flat_shading_lighting_response():
    light = normalize(np.array([0.0, 0.0, 1.0]))
    lit = shade_face_color((100, 200, 100), np.array([0.0, 0.0, 1.0]), light)
    dark = shade_face_color((100, 200, 100), np.array([0.0, 0.0, -1.0]), light)
    assert lit == (100, 200, 100)
    assert dark[0] < lit[0] and dark[1] < lit[1] and dark[2] < lit[2]


def test_planet_mesh_and_sector_celestials():
    m = create_planet_mesh(radius=1000.0, lat_steps=6, lon_steps=12)
    assert len(m.vertices) > 50
    assert len(m.faces) == len(m.face_normals)
    for sid in ("LUNA", "MARS", "EROS", "CERES", "VESTA", "GANYMEDE", "EUROPA"):
        assert sid in SECTOR_CELESTIALS
        p = BackgroundPlanet(sid)
        old_fwd = p.orient.forward.copy()
        p.update(1.0)
        assert not np.allclose(p.orient.forward, old_fwd)


def test_audio_modes_constant_and_transit_config():
    assert config.TRANSIT_ANIM_DURATION > 0.5
    # Verify AUDIO_MODES tuple order in sound.py source without requiring audio hardware
    sound_path = Path(__file__).resolve().parent.parent / "sound.py"
    text = sound_path.read_text(encoding="utf-8")
    assert 'AUDIO_MODES = ("ALL", "SFX ONLY", "MUTE")' in text


def test_pilot_rank_progression_and_ace():
    r0 = compute_pilot_rank(0, 0, 0, 0)
    assert r0["rank"] == "CADET"
    assert r0["next_rank"] == "ENSIGN"

    r_mid = compute_pilot_rank(kills=12, trades_completed=4, campaign_completed=2, side_completed=0)
    assert r_mid["score"] == 240
    assert r_mid["rank"] == "COMMANDER"
    assert r_mid["next_rank"] == "CAPTAIN"

    # Completing all 5 campaign acts with >=150 score awards SOL VECTOR ACE
    r_ace = compute_pilot_rank(kills=5, trades_completed=0, campaign_completed=5, side_completed=0)
    assert r_ace["rank"] == "SOL VECTOR ACE"
    assert r_ace["next_rank"] is None


def test_settings_persistence_and_sanitization():
    with tempfile.TemporaryDirectory() as tmpdir:
        sp = Path(tmpdir) / "settings.json"
        # Missing file returns defaults
        d = load_settings(path=sp)
        assert d == default_settings()

        saved_ok = save_settings(
            {"res_idx": 2, "solid_mode": True, "mouse_invert_y": True, "audio_mode": "SFX ONLY"},
            path=sp,
        )
        assert saved_ok is True
        loaded = load_settings(path=sp)
        assert loaded["res_idx"] == 2
        assert loaded["solid_mode"] is True
        assert loaded["mouse_invert_y"] is True
        assert loaded["audio_mode"] == "SFX ONLY"

        # Invalid values fall back safely to defaults
        save_settings({"res_idx": 999, "solid_mode": "yes", "audio_mode": "LOUD"}, path=sp)
        sanitized = load_settings(path=sp)
        assert sanitized["res_idx"] == config.DEFAULT_RES_INDEX
        assert sanitized["solid_mode"] is False
        assert sanitized["audio_mode"] == "ALL"


def test_trades_completed_tracked_and_saved():
    with tempfile.TemporaryDirectory() as tmpdir:
        save_path = Path(tmpdir) / "save.json"
        p1 = PlayerShip()
        buy_commodity(p1, "EUROPA", "water_ice")
        sell_commodity(p1, "LUNA", "water_ice")
        assert p1.trades_completed == 1
        save_game(p1, "LUNA", path=save_path)
        loaded = load_game(path=save_path)
        p2 = PlayerShip()
        p2.load_from_save(loaded)
        assert p2.trades_completed == 1


def test_pilot_roster_and_sanitization():
    assert len(PILOT_ROSTER) == 6
    assert sanitize_portrait_id("p03_phoenix") == "p03_phoenix"
    assert sanitize_portrait_id("invalid_id") == "p01_valkyrie"
    assert sanitize_callsign("  nova-7!  ") == "NOVA-7"
    assert sanitize_callsign("   ") == "VALKYRIE"


def test_pilot_profile_name_and_portrait_saved():
    with tempfile.TemporaryDirectory() as tmpdir:
        save_path = Path(tmpdir) / "save.json"
        p1 = PlayerShip()
        p1.pilot_name = "PHOENIX-9"
        p1.portrait_id = "p03_phoenix"
        assert save_game(p1, "CERES", path=save_path) is True
        loaded = load_game(path=save_path)
        p2 = PlayerShip()
        p2.load_from_save(loaded)
        assert p2.pilot_name == "PHOENIX-9"
        assert p2.portrait_id == "p03_phoenix"


def test_intro_and_mission_art_catalog():
    assert len(INTRO_ART) == 4
    for m in CAMPAIGN_MISSIONS:
        rel = resolve_mission_art_path(m)
        assert rel is not None and rel.startswith("missions/")
    assert resolve_mission_art_path({"id": "SIDE_ESCORT_CERES_0", "kind": "escort"}) == MISSION_ART["escort"]
    assert resolve_mission_art_path({"id": "SIDE_BOUNTY_CERES_1", "kind": "bounty"}) == MISSION_ART["bounty"]
    assert resolve_mission_art_path(None) is None


def test_intro_and_mission_art_files_exist():
    assets_root = Path(__file__).resolve().parent.parent / "assets"
    for rel in INTRO_ART:
        assert (assets_root / rel).is_file()
    for rel in set(MISSION_ART.values()):
        assert (assets_root / rel).is_file()


def test_autopilot_flies_toward_jump_gate_even_from_behind():
    player = PlayerShip()
    player.pos = np.array([0.0, 0.0, 0.0])
    # Place gate behind and above the player
    gate = JumpBuoy("VESTA", "Vesta", 20, pos=(400.0, 500.0, -1200.0))
    player.target = gate
    player.autopilot = True
    start_dist = float(np.linalg.norm(gate.pos - player.pos))

    neutral_ctrl = {"pitch": 0.0, "roll": 0.0, "yaw": 0.0, "throttle_delta": 0.0, "afterburner": False, "fine_aim": False}
    for _ in range(180):
        player.update(0.05, neutral_ctrl)

    end_dist = float(np.linalg.norm(gate.pos - player.pos))
    assert end_dist < start_dist * 0.45


def test_autopilot_approaches_and_docks_at_station():
    station = CoriolisStation("Ceres Hub", pos=(0.0, 0.0, 950.0))
    player = PlayerShip()
    player.pos = np.array([300.0, 260.0, -400.0])
    player.target = station
    player.autopilot = True

    neutral_ctrl = {"pitch": 0.0, "roll": 0.0, "yaw": 0.0, "throttle_delta": 0.0, "afterburner": False, "fine_aim": False}
    docked = False
    for _ in range(450):
        player.update(0.05, neutral_ctrl)
        ok, _ = station.check_docking(player)
        if ok:
            docked = True
            break

    assert docked is True


def test_voice_bank_cooldown_priority_and_toggle():
    vb = VoiceBank(enabled=True)
    assert len(VOICE_CUES) >= 12
    assert vb.can_play("hostile_down", now=10.0, audio_mode="ALL") is True
    assert vb.can_play("hostile_down", now=10.0, audio_mode="MUTE") is False

    # Simulate playing a low-priority cue
    vb.play("hostile_down", audio_mode="ALL", now=10.0)
    # Same cue blocked during its cooldown
    assert vb.can_play("hostile_down", now=11.0, audio_mode="ALL") is False
    # Another low-priority cue blocked during global cooldown
    assert vb.can_play("autopilot_on", now=10.5, audio_mode="ALL") is False
    # High-priority cue (missile_lock) bypasses global cooldown
    assert vb.can_play("missile_lock", now=10.5, audio_mode="ALL") is True

    # Toggling voice off blocks all cues
    assert vb.toggle() is False
    assert vb.can_play("missile_lock", now=20.0, audio_mode="ALL") is False


def test_settings_persists_voice_enabled():
    with tempfile.TemporaryDirectory() as tmpdir:
        sp = Path(tmpdir) / "settings.json"
        save_settings({"voice_enabled": False}, path=sp)
        loaded = load_settings(path=sp)
        assert loaded["voice_enabled"] is False
        save_settings({"voice_enabled": "invalid"}, path=sp)
        sanitized = load_settings(path=sp)
        assert sanitized["voice_enabled"] is True


def test_app_icons_and_rc_version():
    assert config.VERSION == "0.9.8"
    assert Path("assets/icon.png").exists() or Path("sol_vector/assets/icon.png").exists()
    assert Path("assets/icon.ico").exists() or Path("sol_vector/assets/icon.ico").exists()


def test_living_solar_system_meshes_and_entities():
    from meshes_extra import (
        create_dart_mesh,
        create_bomber_mesh,
        create_mining_barge_mesh,
        create_comms_relay_mesh,
        create_derelict_mesh,
    )
    from entities import EnemyDart, EnemyBomber, MiningBarge, CommsRelay, DerelictHulk

    for fn in (create_dart_mesh, create_bomber_mesh, create_mining_barge_mesh, create_comms_relay_mesh, create_derelict_mesh):
        m = fn()
        assert len(m.vertices) >= 7
        assert len(m.faces) == len(m.face_normals)

    dart = EnemyDart("Dart-1", pos=(0.0, 0.0, 600.0))
    assert dart.hull == 40.0 and dart.bounty == 350

    player = PlayerShip()
    player.pos = np.array([0.0, 0.0, 1200.0])
    bomber = EnemyBomber("Bomber-1", pos=(0.0, 0.0, 0.0))
    bomber.torp_timer = 0.0
    projs = []
    bomber.update(0.1, player, projs)
    assert any(p.is_torpedo and p.owner == "enemy" for p in projs)

    barge = MiningBarge("Barge", pos=(100.0, 0.0, 0.0))
    relay = CommsRelay("Relay", pos=(200.0, 0.0, 0.0))
    barge.update(0.5)
    relay.update(0.5)


def test_derelict_hulk_proximity_salvage():
    from entities import DerelictHulk
    player = PlayerShip()
    start_cr = player.credits
    hulk = DerelictHulk("Hulk-1", pos=(0.0, 0.0, 500.0))
    player.pos = np.array([0.0, 0.0, 0.0])
    ok_far, cr_far = hulk.try_salvage(player)
    assert ok_far is False and cr_far == 0

    player.pos = np.array([0.0, 0.0, 400.0])
    ok_near, cr_near = hulk.try_salvage(player)
    assert ok_near is True and cr_near == config.SALVAGE_REWARD_CR
    assert player.credits == start_cr + config.SALVAGE_REWARD_CR

    # Second scan yields nothing
    ok_again, _ = hulk.try_salvage(player)
    assert ok_again is False


def test_explosion_shockwave_and_debris_lifecycle():
    from entities import ExplosionEffect, DebrisShard
    exp = ExplosionEffect(pos=(0.0, 0.0, 500.0), max_radius=120.0, duration=0.5, delay=0.2)
    exp.update(0.1)
    assert exp.delay > 0.0 and exp.age == 0.0 and exp.alive is True
    exp.update(0.15)
    assert exp.delay == 0.0
    exp.update(0.25)
    assert exp.radius > 50.0 and exp.alive is True
    exp.update(0.30)
    assert exp.alive is False

    sh = DebrisShard(pos=(0.0, 0.0, 500.0), vel=(100.0, 0.0, 0.0), life=1.0)
    start_pos = sh.pos.copy()
    sh.update(0.2)
    assert not np.allclose(sh.pos, start_pos)
    assert sh.alive is True
    sh.update(0.9)
    assert sh.alive is False


def test_difficulty_scaling_and_presets():
    from entities import apply_difficulty
    r_cadet = apply_difficulty(EnemyRaider("R-C", pos=(0.0, 0.0, 500.0)), "CADET")
    r_ace = apply_difficulty(EnemyRaider("R-A", pos=(0.0, 0.0, 500.0)), "ACE")
    assert r_ace.max_hull > r_cadet.max_hull
    assert r_ace.dmg_mult > r_cadet.dmg_mult
    assert r_ace.bounty > r_cadet.bounty
    assert config.DIFFICULTY_PRESETS["ACE"]["gimbal_deg"] < config.DIFFICULTY_PRESETS["CADET"]["gimbal_deg"]


def test_settings_persists_difficulty():
    with tempfile.TemporaryDirectory() as tmpdir:
        sp = Path(tmpdir) / "settings.json"
        save_settings({"difficulty": "ACE"}, path=sp)
        loaded = load_settings(path=sp)
        assert loaded["difficulty"] == "ACE"
        save_settings({"difficulty": "IMPOSSIBLE"}, path=sp)
        sanitized = load_settings(path=sp)
        assert sanitized["difficulty"] == config.DEFAULT_DIFFICULTY
