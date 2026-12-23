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
