# engine3d.py
import math
import numpy as np


def normalize(v: np.ndarray) -> np.ndarray:
    norm = np.linalg.norm(v)
    return v / norm if norm > 1e-8 else v


class Orientation:
    def __init__(self):
        self.right = np.array([1.0, 0.0, 0.0], dtype=np.float64)
        self.up = np.array([0.0, 1.0, 0.0], dtype=np.float64)
        self.forward = np.array([0.0, 0.0, 1.0], dtype=np.float64)

    def _rotate_axis(self, axis: np.ndarray, angle: float):
        if abs(angle) < 1e-9:
            return
        c = math.cos(angle)
        s = math.sin(angle)
        k = normalize(axis)

        def rodrigues(v):
            return v * c + np.cross(k, v) * s + k * np.dot(k, v) * (1.0 - c)

        self.right = normalize(rodrigues(self.right))
        self.up = normalize(rodrigues(self.up))
        self.forward = normalize(np.cross(self.right, self.up))
        self.up = normalize(np.cross(self.forward, self.right))

    def pitch(self, angle: float):
        self._rotate_axis(self.right, angle)

    def yaw(self, angle: float):
        self._rotate_axis(self.up, angle)

    def roll(self, angle: float):
        self._rotate_axis(self.forward, angle)

    def world_to_local(self, vec: np.ndarray) -> np.ndarray:
        return np.array([
            np.dot(vec, self.right),
            np.dot(vec, self.up),
            np.dot(vec, self.forward),
        ], dtype=np.float64)

    def local_to_world(self, vec: np.ndarray) -> np.ndarray:
        return (
            self.right * vec[0]
            + self.up * vec[1]
            + self.forward * vec[2]
        )


class WireframeMesh:
    def __init__(self, vertices, faces, double_sided=False):
        self.vertices = np.array(vertices, dtype=np.float64)
        self.faces = faces
        self.double_sided = double_sided

        self.face_normals = []
        for f in faces:
            v0, v1, v2 = self.vertices[f[0]], self.vertices[f[1]], self.vertices[f[2]]
            normal = normalize(np.cross(v1 - v0, v2 - v0))
            self.face_normals.append(normal)


def clip_segment_near(p1_local: np.ndarray, p2_local: np.ndarray, near_clip: float = 1.0):
    """Clip a 3D line segment in camera-local space against z = near_clip."""
    z1, z2 = p1_local[2], p2_local[2]
    if z1 < near_clip and z2 < near_clip:
        return None
    if z1 >= near_clip and z2 >= near_clip:
        return p1_local, p2_local
    t = (near_clip - z1) / (z2 - z1)
    inter = p1_local + t * (p2_local - p1_local)
    if z1 < near_clip:
        return inter, p2_local
    return p1_local, inter


def project_local_point(local: np.ndarray, width: int, height: int, focal_length: float, near_clip: float = 1.0):
    z = local[2]
    if z < near_clip:
        return None
    sx = (width * 0.5) + (local[0] * focal_length) / z
    sy = (height * 0.5) - (local[1] * focal_length) / z
    return (sx, sy, z)


def project_point(cam_pos: np.ndarray, cam_orient: Orientation, world_pt: np.ndarray,
                  width: int, height: int, focal_length: float):
    rel = world_pt - cam_pos
    local = cam_orient.world_to_local(rel)
    return project_local_point(local, width, height, focal_length, near_clip=1.0)


def segment_sphere_hit(p0: np.ndarray, p1: np.ndarray, center: np.ndarray, radius: float) -> bool:
    """Return True if the line segment [p0, p1] intersects the sphere (center, radius)."""
    d = p1 - p0
    seg_len_sq = float(np.dot(d, d))
    if seg_len_sq < 1e-12:
        return float(np.linalg.norm(p0 - center)) <= radius
    t = float(np.dot(center - p0, d)) / seg_len_sq
    t = max(0.0, min(1.0, t))
    closest = p0 + t * d
    return float(np.linalg.norm(closest - center)) <= radius


def build_starfield(count=350, seed=42) -> np.ndarray:
    rng = np.random.default_rng(seed)
    pts = rng.normal(size=(count, 3))
    norms = np.linalg.norm(pts, axis=1, keepdims=True)
    return pts / np.maximum(norms, 1e-8)


def create_coriolis_station_mesh(radius=220.0) -> WireframeMesh:
    r = radius
    s = r * 0.65
    d = r * 0.95
    verts = [
        [-s,  s,  d], [ s,  s,  d], [ s, -s,  d], [-s, -s,  d],
        [-r,  0,  0], [ 0,  r,  0], [ r,  0,  0], [ 0, -r,  0],
        [-s,  s, -d], [ s,  s, -d], [ s, -s, -d], [-s, -s, -d],
        [-s * 0.48,  s * 0.24, d + 0.5],
        [ s * 0.48,  s * 0.24, d + 0.5],
        [ s * 0.48, -s * 0.24, d + 0.5],
        [-s * 0.48, -s * 0.24, d + 0.5],
    ]
    faces = [
        [0, 3, 2, 1],
        [8, 9, 10, 11],
        [0, 1, 5], [1, 6, 5], [1, 2, 6], [2, 7, 6],
        [2, 3, 7], [3, 4, 7], [3, 0, 4], [0, 5, 4],
        [9, 8, 5], [9, 5, 6], [10, 9, 6], [10, 6, 7],
        [11, 10, 7], [11, 7, 4], [8, 11, 4], [8, 4, 5],
        [12, 15, 14, 13],
    ]
    return WireframeMesh(verts, faces)


def create_jump_buoy_mesh(radius=95.0) -> WireframeMesh:
    verts = []
    for z in (-25.0, 25.0):
        for i in range(8):
            ang = i * (math.pi / 4.0)
            verts.append([math.cos(ang) * radius, math.sin(ang) * radius, z])
    faces = []
    for i in range(8):
        nxt = (i + 1) % 8
        faces.append([i, nxt, nxt + 8, i + 8])
    return WireframeMesh(verts, faces, double_sided=True)


def create_raider_mesh(scale=22.0) -> WireframeMesh:
    s = scale
    verts = [
        [ 0.0,     0.0,     1.6 * s],
        [-1.3 * s, 0.0,    -0.8 * s],
        [ 1.3 * s, 0.0,    -0.8 * s],
        [ 0.0,     0.42 * s, -0.4 * s],
        [ 0.0,    -0.32 * s, -0.4 * s],
        [-0.55 * s, 0.18 * s, -1.0 * s],
        [ 0.55 * s, 0.18 * s, -1.0 * s],
        [-0.55 * s, -0.18 * s, -1.0 * s],
        [ 0.55 * s, -0.18 * s, -1.0 * s],
    ]
    faces = [
        [0, 3, 1],
        [0, 2, 3],
        [0, 1, 4],
        [0, 4, 2],
        [1, 3, 5],
        [3, 2, 6],
        [3, 6, 5],
        [1, 7, 4],
        [4, 8, 2],
        [4, 7, 8],
        [5, 6, 8, 7],
    ]
    return WireframeMesh(verts, faces)


def create_gunship_mesh(scale=30.0) -> WireframeMesh:
    """Heavy twin-hull Syndicate Gunship wireframe."""
    s = scale
    verts = [
        [ 0.0,      0.15 * s,  1.5 * s],   # 0 nose
        [-1.4 * s,  0.35 * s,  0.4 * s],   # 1 front-left top
        [ 1.4 * s,  0.35 * s,  0.4 * s],   # 2 front-right top
        [-1.4 * s, -0.35 * s,  0.4 * s],   # 3 front-left bot
        [ 1.4 * s, -0.35 * s,  0.4 * s],   # 4 front-right bot
        [-1.6 * s,  0.45 * s, -1.2 * s],   # 5 rear-left top
        [ 1.6 * s,  0.45 * s, -1.2 * s],   # 6 rear-right top
        [-1.6 * s, -0.45 * s, -1.2 * s],   # 7 rear-left bot
        [ 1.6 * s, -0.45 * s, -1.2 * s],   # 8 rear-right bot
    ]
    faces = [
        [0, 2, 1],
        [0, 3, 4],
        [0, 1, 3],
        [0, 4, 2],
        [1, 2, 6, 5],
        [4, 3, 7, 8],
        [1, 5, 7, 3],
        [2, 4, 8, 6],
        [5, 6, 8, 7],
    ]
    return WireframeMesh(verts, faces)


def create_hauler_mesh(scale=36.0) -> WireframeMesh:
    """Boxy orbital cargo hauler with tapered bridge."""
    s = scale
    verts = [
        [-0.5 * s,  0.4 * s,  1.6 * s],  # 0 bridge FL top
        [ 0.5 * s,  0.4 * s,  1.6 * s],  # 1 bridge FR top
        [ 0.5 * s, -0.4 * s,  1.6 * s],  # 2 bridge FR bot
        [-0.5 * s, -0.4 * s,  1.6 * s],  # 3 bridge FL bot
        [-0.9 * s,  0.65 * s,  0.7 * s], # 4 hull FL top
        [ 0.9 * s,  0.65 * s,  0.7 * s], # 5 hull FR top
        [ 0.9 * s, -0.65 * s,  0.7 * s], # 6 hull FR bot
        [-0.9 * s, -0.65 * s,  0.7 * s], # 7 hull FL bot
        [-0.9 * s,  0.65 * s, -1.6 * s], # 8 hull RL top
        [ 0.9 * s,  0.65 * s, -1.6 * s], # 9 hull RR top
        [ 0.9 * s, -0.65 * s, -1.6 * s], # 10 hull RR bot
        [-0.9 * s, -0.65 * s, -1.6 * s], # 11 hull RL bot
    ]
    faces = [
        [0, 3, 2, 1],
        [0, 1, 5, 4],
        [1, 2, 6, 5],
        [2, 3, 7, 6],
        [3, 0, 4, 7],
        [4, 5, 9, 8],
        [5, 6, 10, 9],
        [6, 7, 11, 10],
        [7, 4, 8, 11],
        [8, 9, 10, 11],
    ]
    return WireframeMesh(verts, faces)


def create_corvette_mesh(scale=26.0) -> WireframeMesh:
    """Sleek Solar Directorate patrol corvette."""
    s = scale
    verts = [
        [ 0.0,      0.0,      2.0 * s],   # 0 needle nose
        [-0.7 * s,  0.3 * s,  0.2 * s],   # 1 mid-L top
        [ 0.7 * s,  0.3 * s,  0.2 * s],   # 2 mid-R top
        [-0.7 * s, -0.3 * s,  0.2 * s],   # 3 mid-L bot
        [ 0.7 * s, -0.3 * s,  0.2 * s],   # 4 mid-R bot
        [-1.3 * s,  0.15 * s, -1.3 * s],  # 5 fin-L
        [ 1.3 * s,  0.15 * s, -1.3 * s],  # 6 fin-R
        [ 0.0,      0.55 * s, -1.2 * s],  # 7 dorsal spine
        [ 0.0,     -0.35 * s, -1.2 * s],  # 8 ventral keel
    ]
    faces = [
        [0, 2, 1],
        [0, 3, 4],
        [0, 1, 3],
        [0, 4, 2],
        [1, 2, 7],
        [1, 7, 5],
        [2, 6, 7],
        [3, 8, 4],
        [3, 5, 8],
        [4, 8, 6],
        [5, 7, 6, 8],
    ]
    return WireframeMesh(verts, faces)


def create_asteroid_mesh(radius=45.0, seed=1) -> WireframeMesh:
    rng = np.random.default_rng(seed)
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    raw = np.array([
        [-1,  phi, 0], [ 1,  phi, 0], [-1, -phi, 0], [ 1, -phi, 0],
        [ 0, -1,  phi], [ 0,  1,  phi], [ 0, -1, -phi], [ 0,  1, -phi],
        [ phi, 0, -1], [ phi, 0,  1], [-phi, 0, -1], [-phi, 0,  1],
    ], dtype=np.float64)
    scales = rng.uniform(0.72, 1.25, size=(len(raw), 1))
    verts = (raw / np.linalg.norm(raw, axis=1, keepdims=True)) * radius * scales
    faces = [
        [0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11],
        [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8],
        [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9],
        [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1],
    ]
    return WireframeMesh(verts, faces)


def compute_depth_color(base_color: tuple[int, int, int], distance: float) -> tuple[int, int, int]:
    """Attenuate wireframe color smoothly with distance for stronger 3D depth perception."""
    factor = 1.0 - float(np.clip((distance - 700.0) / 5200.0, 0.0, 0.65))
    return (
        int(base_color[0] * factor),
        int(base_color[1] * factor),
        int(base_color[2] * factor),
    )


def map_mouse_axis(offset_norm: float, deadzone: float = 0.08) -> float:
    """Apply deadzone and smooth quadratic response curve to normalized mouse offset [-1, 1]."""
    clamped = float(np.clip(offset_norm, -1.0, 1.0))
    mag = abs(clamped)
    if mag <= deadzone:
        return 0.0
    scaled = (mag - deadzone) / (1.0 - deadzone)
    curved = 0.35 * scaled + 0.65 * (scaled * scaled)
    return math.copysign(curved, clamped)


def create_frigate_mesh(scale=48.0) -> WireframeMesh:
    """Heavy Syndicate Command Frigate (CS-TYPHON class) wireframe."""
    s = scale
    verts = [
        [ 0.0,      0.10 * s,  2.2 * s],   # 0 prow
        [-0.9 * s,  0.42 * s,  0.9 * s],   # 1 fwd-L top
        [ 0.9 * s,  0.42 * s,  0.9 * s],   # 2 fwd-R top
        [-0.9 * s, -0.38 * s,  0.9 * s],   # 3 fwd-L bot
        [ 0.9 * s, -0.38 * s,  0.9 * s],   # 4 fwd-R bot
        [-1.8 * s,  0.22 * s, -0.2 * s],   # 5 port wing pod
        [ 1.8 * s,  0.22 * s, -0.2 * s],   # 6 stbd wing pod
        [-1.1 * s,  0.55 * s, -1.5 * s],   # 7 aft-L top
        [ 1.1 * s,  0.55 * s, -1.5 * s],   # 8 aft-R top
        [-1.1 * s, -0.45 * s, -1.5 * s],   # 9 aft-L bot
        [ 1.1 * s, -0.45 * s, -1.5 * s],   # 10 aft-R bot
    ]
    faces = [
        [0, 2, 1],
        [0, 3, 4],
        [0, 1, 3],
        [0, 4, 2],
        [1, 2, 8, 7],
        [4, 3, 9, 10],
        [1, 7, 5],
        [1, 5, 3],
        [3, 5, 9],
        [5, 7, 9],
        [2, 6, 8],
        [2, 4, 6],
        [4, 10, 6],
        [6, 10, 8],
        [7, 8, 10, 9],
    ]
    return WireframeMesh(verts, faces)


def shade_face_color(base_color: tuple[int, int, int], world_normal: np.ndarray, light_dir: np.ndarray) -> tuple[int, int, int]:
    """Compute flat-shaded polygon color from face normal and directional solar light."""
    intensity = 0.24 + 0.76 * max(0.0, float(np.dot(world_normal, light_dir)))
    return (
        min(255, int(base_color[0] * intensity)),
        min(255, int(base_color[1] * intensity)),
        min(255, int(base_color[2] * intensity)),
    )


def create_planet_mesh(radius=1800.0, lat_steps=6, lon_steps=12) -> WireframeMesh:
    """Create a low-poly UV sphere mesh for distant background planets and moons."""
    verts = [[0.0, radius, 0.0]]  # 0: north pole
    for i in range(1, lat_steps):
        phi = math.pi * i / lat_steps
        y = radius * math.cos(phi)
        r_ring = radius * math.sin(phi)
        for j in range(lon_steps):
            theta = 2.0 * math.pi * j / lon_steps
            verts.append([r_ring * math.cos(theta), y, r_ring * math.sin(theta)])
    verts.append([0.0, -radius, 0.0])  # last: south pole
    south_idx = len(verts) - 1

    faces = []
    # Top cap
    for j in range(lon_steps):
        nxt = (j + 1) % lon_steps
        faces.append([0, 1 + nxt, 1 + j])

    # Middle bands
    for i in range(lat_steps - 2):
        ring_a = 1 + i * lon_steps
        ring_b = 1 + (i + 1) * lon_steps
        for j in range(lon_steps):
            nxt = (j + 1) % lon_steps
            faces.append([ring_a + j, ring_a + nxt, ring_b + nxt, ring_b + j])

    # Bottom cap
    last_ring = 1 + (lat_steps - 2) * lon_steps
    for j in range(lon_steps):
        nxt = (j + 1) % lon_steps
        faces.append([south_idx, last_ring + j, last_ring + nxt])

    return WireframeMesh(verts, faces)
