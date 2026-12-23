import math
import numpy as np
from engine3d import Orientation, clip_segment_near, segment_sphere_hit, normalize
from entities import PlayerShip, CoriolisStation, EnemyRaider
import config


def test_orientation_stays_right_handed_and_orthonormal():
    o = Orientation()
    o.pitch(0.7)
    o.yaw(-1.1)
    o.roll(0.45)
    # Check unit lengths
    assert abs(np.linalg.norm(o.right) - 1.0) < 1e-6
    assert abs(np.linalg.norm(o.up) - 1.0) < 1e-6
    assert abs(np.linalg.norm(o.forward) - 1.0) < 1e-6
    # Check right-handedness: cross(right, up) == forward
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

    # Completely behind near plane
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
    # Place enemy 3 degrees off-axis (inside 6.5 deg gimbal cone)
    angle = math.radians(3.0)
    enemy = EnemyRaider("Test Raider", pos=(math.sin(angle) * 500.0, 0.0, math.cos(angle) * 500.0))
    player.target = enemy

    aim = player.compute_gimbal_dir(player.pos)
    expected = normalize(enemy.pos - player.pos)
    assert np.allclose(aim, expected, atol=1e-5)

    # Place enemy 20 degrees off-axis (outside gimbal cone)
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
    assert abs(player.throttle - (210.0 / config.PLAYER_MAX_SPEED)) < 1e-6


def test_coriolis_docking_conditions():
    station = CoriolisStation(pos=(0.0, 0.0, 0.0))
    player = PlayerShip()
    # Station faces -Z by default (yaw(pi))
    player.pos = station.pos + station.orient.forward * 200.0
    player.orient.forward = -station.orient.forward.copy()
    player.vel = player.orient.forward * 50.0
    ok, msg = station.check_docking(player)
    assert ok is True
    assert "ENGAGED" in msg

    # Too fast
    player.vel = player.orient.forward * 120.0
    ok_fast, msg_fast = station.check_docking(player)
    assert ok_fast is False
    assert "REDUCE SPEED" in msg_fast
