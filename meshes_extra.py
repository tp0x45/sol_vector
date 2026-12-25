# meshes_extra.py
"""Additional procedural 3D meshes for v0.9.5 Living Solar System."""
import math
import numpy as np


def _norm(v: np.ndarray) -> np.ndarray:
    n = float(np.linalg.norm(v))
    return v / n if n > 1e-9 else np.array([0.0, 0.0, 1.0], dtype=np.float64)


class SimpleMesh:
    """Drop-in Mesh-compatible container (vertices, faces, face_normals, double_sided)."""
    def __init__(self, vertices, faces, double_sided: bool = False):
        self.vertices = [np.array(v, dtype=np.float64) for v in vertices]
        self.faces = [list(f) for f in faces]
        self.double_sided = double_sided
        self.face_normals = []
        for f in self.faces:
            v0, v1, v2 = self.vertices[f[0]], self.vertices[f[1]], self.vertices[f[2]]
            self.face_normals.append(_norm(np.cross(v1 - v0, v2 - v0)))


def _extrude_polygon(pts_2d, z0: float, z1: float, scale: float = 1.0):
    n = len(pts_2d)
    verts = [[x * scale, y * scale, z0 * scale] for x, y in pts_2d] + [
        [x * scale, y * scale, z1 * scale] for x, y in pts_2d
    ]
    faces = [list(range(n - 1, -1, -1)), list(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append([i, j, n + j, n + i])
    return SimpleMesh(verts, faces)


def create_dart_mesh(scale: float = 20.0) -> SimpleMesh:
    """Sleek needle-wing Syndicate Dart scout interceptor."""
    s = scale
    verts = [
        [ 0.0,   0.0,   1.65 * s],  # 0 sharp needle nose
        [ 0.22 * s, 0.16 * s, 0.10 * s],  # 1 R canopy
        [-0.22 * s, 0.16 * s, 0.10 * s],  # 2 L canopy
        [ 1.25 * s, -0.05 * s, -0.85 * s], # 3 R swept wingtip
        [-1.25 * s, -0.05 * s, -0.85 * s], # 4 L swept wingtip
        [ 0.0,   0.26 * s, -0.95 * s],  # 5 dorsal tail fin
        [ 0.0,  -0.18 * s, -0.75 * s],  # 6 ventral keel
    ]
    faces = [
        [0, 2, 1], [0, 1, 3], [0, 4, 2],
        [0, 3, 6], [0, 6, 4],
        [1, 2, 5], [1, 5, 3], [2, 4, 5],
        [3, 5, 6], [4, 6, 5],
    ]
    return SimpleMesh(verts, faces)


def create_bomber_mesh(scale: float = 30.0) -> SimpleMesh:
    """Wide twin-pod Syndicate Bomber."""
    s = scale
    verts = [
        [ 0.0,    0.22 * s,  0.95 * s],  # 0 nose top
        [ 0.0,   -0.20 * s,  0.95 * s],  # 1 nose bot
        [ 1.25 * s, 0.18 * s,  0.45 * s],  # 2 R pod front top
        [ 1.25 * s,-0.22 * s,  0.45 * s],  # 3 R pod front bot
        [ 1.25 * s, 0.22 * s, -0.95 * s],  # 4 R pod rear top
        [ 1.25 * s,-0.22 * s, -0.95 * s],  # 5 R pod rear bot
        [-1.25 * s, 0.18 * s,  0.45 * s],  # 6 L pod front top
        [-1.25 * s,-0.22 * s,  0.45 * s],  # 7 L pod front bot
        [-1.25 * s, 0.22 * s, -0.95 * s],  # 8 L pod rear top
        [-1.25 * s,-0.22 * s, -0.95 * s],  # 9 L pod rear bot
        [ 0.0,    0.34 * s, -0.85 * s],  # 10 center rear top
        [ 0.0,   -0.26 * s, -0.85 * s],  # 11 center rear bot
    ]
    faces = [
        [0, 2, 10], [0, 10, 6], [2, 4, 10], [6, 10, 8],
        [1, 11, 3], [1, 7, 11], [3, 11, 5], [7, 9, 11],
        [0, 1, 3, 2], [0, 6, 7, 1],
        [2, 3, 5, 4], [6, 8, 9, 7],
        [4, 5, 11, 10], [8, 10, 11, 9],
    ]
    return SimpleMesh(verts, faces)


def create_mining_barge_mesh(scale: float = 42.0) -> SimpleMesh:
    """Bulky industrial Ice Harvester / Mining Barge."""
    pts = [
        (-0.70, -0.42), (0.70, -0.42), (0.85, 0.0),
        (0.70, 0.42), (-0.70, 0.42), (-0.85, 0.0),
    ]
    return _extrude_polygon(pts, -1.30, 1.10, scale=scale)


def create_comms_relay_mesh(scale: float = 44.0) -> SimpleMesh:
    """Rotating Helios Comms Relay dish & central truss."""
    s = scale
    verts = [
        [0.0, 0.0, 1.35 * s],   # 0 antenna tip
        [0.0, 0.0, -1.20 * s],  # 1 base core
    ]
    n = 8
    for i in range(n):
        a = i * 2.0 * math.pi / n
        verts.append([math.cos(a) * 1.15 * s, math.sin(a) * 1.15 * s, 0.35 * s])
    for i in range(n):
        a = i * 2.0 * math.pi / n
        verts.append([math.cos(a) * 0.32 * s, math.sin(a) * 0.32 * s, -0.35 * s])

    faces = []
    for i in range(n):
        j = (i + 1) % n
        d0, d1 = 2 + i, 2 + j
        b0, b1 = 2 + n + i, 2 + n + j
        faces.append([0, d1, d0])          # dish front cone
        faces.append([d0, d1, b1, b0])     # dish back taper
        faces.append([1, b0, b1])          # lower core
    return SimpleMesh(verts, faces)


def create_derelict_mesh(scale: float = 34.0) -> SimpleMesh:
    """Fractured, asymmetric derelict ship hull."""
    s = scale
    verts = [
        [ 0.15 * s,  0.10 * s,  1.25 * s],  # 0 sheared prow
        [ 0.65 * s,  0.28 * s,  0.30 * s],  # 1 R upper
        [-0.45 * s,  0.22 * s,  0.45 * s],  # 2 L upper
        [ 0.55 * s, -0.32 * s,  0.20 * s],  # 3 R lower
        [-0.55 * s, -0.26 * s,  0.35 * s],  # 4 L lower
        [ 0.85 * s,  0.18 * s, -1.05 * s],  # 5 R stern
        [-0.70 * s,  0.35 * s, -0.80 * s],  # 6 L stern
        [ 0.60 * s, -0.30 * s, -1.10 * s],  # 7 R stern bot
        [-0.65 * s, -0.25 * s, -0.95 * s],  # 8 L stern bot
    ]
    faces = [
        [0, 2, 1], [0, 1, 3], [0, 3, 4], [0, 4, 2],
        [1, 2, 6, 5], [3, 7, 8, 4], [1, 5, 7, 3], [2, 4, 8, 6],
        [5, 6, 8, 7],
    ]
    return SimpleMesh(verts, faces)
