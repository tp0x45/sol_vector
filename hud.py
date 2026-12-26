# hud.py
import math
import pygame
import numpy as np
import config
from engine3d import (
    Orientation,
    project_point,
    project_local_point,
    clip_segment_near,
    normalize,
    compute_depth_color,
    shade_face_color,
    create_coriolis_station_mesh,
    create_corvette_mesh,
    create_hauler_mesh,
    create_jump_buoy_mesh,
)
from upgrades import UPGRADE_CATALOG, MAX_UPGRADE_LEVEL, get_next_upgrade_cost
from trade import COMMODITIES, get_sector_prices, total_cargo_tons
from assets import PILOT_ROSTER

SECTOR_MAP_POS = {
    "LUNA": (0.14, 0.50),
    "MARS": (0.30, 0.36),
    "EROS": (0.46, 0.24),
    "CERES": (0.50, 0.52),
    "VESTA": (0.46, 0.78),
    "GANYMEDE": (0.72, 0.42),
    "EUROPA": (0.86, 0.62),
}

_PREVIEW_MESHES = {
    "station": create_coriolis_station_mesh(95.0),
    "corvette": create_corvette_mesh(34.0),
    "hauler": create_hauler_mesh(36.0),
    "gate": create_jump_buoy_mesh(78.0),
}


def draw_mesh_preview(surface, mesh_kind: str, rect: pygame.Rect, angle: float, color):
    """Render a live rotating 3D wireframe hologram inside a framed UI viewport."""
    pygame.draw.rect(surface, (5, 14, 20), rect)
    pygame.draw.rect(surface, config.HUD_DIM, rect, 1)

    mesh = _PREVIEW_MESHES.get(mesh_kind, _PREVIEW_MESHES["corvette"])
    orient = Orientation()
    orient.yaw(angle)
    orient.pitch(0.32)
    orient.roll(0.18 * math.sin(angle * 0.7))

    cam_dist = 290.0 if mesh_kind == "station" else (240.0 if mesh_kind == "gate" else 195.0)
    cam_pos = np.array([0.0, 0.0, -cam_dist], dtype=np.float64)
    cam_orient = Orientation()
    world_verts = [orient.local_to_world(v) for v in mesh.vertices]

    w, h = rect.width, rect.height
    focal = min(w, h) * 1.15
    drawn_edges = set()
    for idx, face in enumerate(mesh.faces):
        if not mesh.double_sided:
            wn = orient.local_to_world(mesh.face_normals[idx])
            if np.dot(wn, cam_pos - world_verts[face[0]]) <= 0:
                continue
        n = len(face)
        for i in range(n):
            a, b = face[i], face[(i + 1) % n]
            edge = (min(a, b), max(a, b))
            if edge in drawn_edges:
                continue
            drawn_edges.add(edge)
            pa = project_point(cam_pos, cam_orient, world_verts[a], w, h, focal)
            pb = project_point(cam_pos, cam_orient, world_verts[b], w, h, focal)
            if pa and pb:
                x1, y1 = rect.left + pa[0], rect.top + pa[1]
                x2, y2 = rect.left + pb[0], rect.top + pb[1]
                if rect.collidepoint(x1, y1) or rect.collidepoint(x2, y2):
                    pygame.draw.line(surface, color, (x1, y1), (x2, y2), 1)



def wrap_text(text: str, font, max_width: int) -> list[str]:
    """Word-wrap a string to fit within max_width pixels."""
    if not text:
        return [""]
    words = text.split(" ")
    lines = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip() if cur else w
        if font.size(cand)[0] <= max_width or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _draw_corner_brackets(surface, rect: pygame.Rect, color, length=16, thickness=2):
    l, t, r, b = rect.left, rect.top, rect.right, rect.bottom
    pygame.draw.line(surface, color, (l, t), (l + length, t), thickness)
    pygame.draw.line(surface, color, (l, t), (l, t + length), thickness)
    pygame.draw.line(surface, color, (r, t), (r - length, t), thickness)
    pygame.draw.line(surface, color, (r, t), (r, t + length), thickness)
    pygame.draw.line(surface, color, (l, b), (l + length, b), thickness)
    pygame.draw.line(surface, color, (l, b), (l, b - length), thickness)
    pygame.draw.line(surface, color, (r, b), (r - length, b), thickness)
    pygame.draw.line(surface, color, (r, b), (r, b - length), thickness)


_SUN_DIR_NORM = normalize(np.array(config.SUN_DIR, dtype=np.float64))


def draw_wireframe_entity(surface, cam_pos, cam_orient, entity, width, height, focal_length, shake=(0, 0), solid_mode=False):
    world_verts = [entity.pos + entity.orient.local_to_world(v) for v in entity.mesh.vertices]
    local_verts = [cam_orient.world_to_local(wv - cam_pos) for wv in world_verts]

    dist = float(np.linalg.norm(entity.pos - cam_pos))
    is_planet = (getattr(entity, "kind", "") == "planet")
    if entity.hit_flash > 0.0:
        base_color = config.HUD_WHITE
    elif is_planet:
        base_color = entity.color
    else:
        base_color = compute_depth_color(entity.color, dist)
    sx_off, sy_off = shake

    if solid_mode and not entity.mesh.double_sided:
        # Flat-shaded painter's algorithm pass (Frontier: Elite II style)
        poly_queue = []
        for idx, face in enumerate(entity.mesh.faces):
            world_normal = entity.orient.local_to_world(entity.mesh.face_normals[idx])
            to_cam = cam_pos - world_verts[face[0]]
            if np.dot(world_normal, to_cam) <= 0:
                continue

            pts_2d = []
            z_sum = 0.0
            valid = True
            for vi in face:
                lv = local_verts[vi]
                if lv[2] < config.NEAR_CLIP:
                    valid = False
                    break
                proj = project_local_point(lv, width, height, focal_length, near_clip=config.NEAR_CLIP)
                if proj is None:
                    valid = False
                    break
                pts_2d.append((proj[0] + sx_off, proj[1] + sy_off))
                z_sum += proj[2]

            if not valid or len(pts_2d) < 3:
                continue
            avg_z = z_sum / len(pts_2d)
            fill_col = shade_face_color(base_color, world_normal, _SUN_DIR_NORM)
            edge_col = (
                min(255, int(fill_col[0] * 1.25)),
                min(255, int(fill_col[1] * 1.25)),
                min(255, int(fill_col[2] * 1.25)),
            )
            poly_queue.append((avg_z, pts_2d, fill_col, edge_col))

        poly_queue.sort(key=lambda item: item[0], reverse=True)
        for _, pts_2d, fill_col, edge_col in poly_queue:
            pygame.draw.polygon(surface, fill_col, pts_2d)
            if not is_planet:
                pygame.draw.polygon(surface, edge_col, pts_2d, 1)
        return

    drawn_edges = set()
    for idx, face in enumerate(entity.mesh.faces):
        if not entity.mesh.double_sided:
            world_normal = entity.orient.local_to_world(entity.mesh.face_normals[idx])
            to_cam = cam_pos - world_verts[face[0]]
            if np.dot(world_normal, to_cam) <= 0:
                continue

        n = len(face)
        for i in range(n):
            a, b = face[i], face[(i + 1) % n]
            edge = (min(a, b), max(a, b))
            if edge in drawn_edges:
                continue
            drawn_edges.add(edge)

            clipped = clip_segment_near(local_verts[a], local_verts[b], near_clip=config.NEAR_CLIP)
            if clipped is None:
                continue

            pa = project_local_point(clipped[0], width, height, focal_length, near_clip=config.NEAR_CLIP)
            pb = project_local_point(clipped[1], width, height, focal_length, near_clip=config.NEAR_CLIP)
            if pa is None or pb is None:
                continue
            if (pa[0] < -400 and pb[0] < -400) or (pa[0] > width + 400 and pb[0] > width + 400):
                continue
            if (pa[1] < -400 and pb[1] < -400) or (pa[1] > height + 400 and pb[1] > height + 400):
                continue

            pygame.draw.line(
                surface, base_color,
                (pa[0] + sx_off, pa[1] + sy_off),
                (pb[0] + sx_off, pb[1] + sy_off),
                1,
            )


def draw_starfield(surface, star_dirs, cam_orient, width, height, focal_length):
    cx, cy = width * 0.5, height * 0.5
    for d in star_dirs:
        local = cam_orient.world_to_local(d)
        if local[2] <= 0.15:
            continue
        sx = int(cx + (local[0] * focal_length) / local[2])
        sy = int(cy - (local[1] * focal_length) / local[2])
        if 0 <= sx < width and 0 <= sy < height:
            surface.set_at((sx, sy), (155, 175, 195))


def draw_projectiles(surface, projectiles, cam_pos, cam_orient, width, height, focal_length):
    for p in projectiles:
        p1 = project_point(cam_pos, cam_orient, p.pos, width, height, focal_length)
        tail = p.pos - p.vel * (0.045 if p.is_torpedo else 0.025)
        p2 = project_point(cam_pos, cam_orient, tail, width, height, focal_length)
        if p1 and p2:
            if p.is_torpedo:
                col = config.HUD_RED if p.owner == "enemy" else config.HUD_AMBER
            elif p.owner == "player":
                col = config.HUD_WHITE
            elif p.owner == "friendly":
                col = config.HUD_CYAN
            else:
                col = config.HUD_RED
            pygame.draw.line(surface, col, (p1[0], p1[1]), (p2[0], p2[1]), 2 if p.is_torpedo else 1)


def draw_flares(surface, flares, cam_pos, cam_orient, width, height, focal_length):
    for f in flares:
        pt = project_point(cam_pos, cam_orient, f.pos, width, height, focal_length)
        if pt:
            x, y = int(pt[0]), int(pt[1])
            pygame.draw.circle(surface, config.HUD_WHITE, (x, y), 3)
            pygame.draw.circle(surface, config.HUD_AMBER, (x, y), 6, 1)


def draw_sparks(surface, sparks, cam_pos, cam_orient, width, height, focal_length):
    for s in sparks:
        p1 = project_point(cam_pos, cam_orient, s.pos, width, height, focal_length)
        tail = s.pos - s.vel * 0.04
        p2 = project_point(cam_pos, cam_orient, tail, width, height, focal_length)
        if p1 and p2:
            pygame.draw.line(surface, s.color, (p1[0], p1[1]), (p2[0], p2[1]), 1)


def draw_explosions(surface, explosions, debris, cam_pos, cam_orient, width, height, focal_length, solid_mode=False):
    """Render expanding shockwave rings, core flashes, and tumbling hull debris."""
    for exp in explosions:
        if not exp.alive or exp.delay > 0.0:
            continue
        p = exp.progress
        fade = max(0.0, 1.0 - p)
        center_proj = project_point(cam_pos, cam_orient, exp.pos, width, height, focal_length)
        if not center_proj:
            continue
        cx, cy, cz = center_proj
        if cz <= config.NEAR_CLIP:
            continue

        # 1. Brief bright core flash (first 25% of explosion)
        if p < 0.28:
            flash_r = max(3, int((exp.max_radius * 0.45 * (1.0 - p / 0.28) * focal_length) / cz))
            flash_r = min(flash_r, 90)
            pygame.draw.circle(surface, config.HUD_WHITE, (int(cx), int(cy)), flash_r)
            if flash_r > 4:
                pygame.draw.circle(surface, exp.color, (int(cx), int(cy)), int(flash_r * 1.35), 2)

        # 2. Expanding 12-segment wireframe shockwave ring
        ring_r = (exp.radius * focal_length) / cz
        if 3.0 <= ring_r <= max(width, height) * 0.85:
            if p < 0.25:
                ring_col = config.HUD_WHITE
            elif p < 0.60:
                ring_col = (
                    int(exp.color[0] * fade + 40 * fade),
                    int(exp.color[1] * fade),
                    int(exp.color[2] * fade),
                )
            else:
                ring_col = (
                    int(config.HUD_RED[0] * fade),
                    int(config.HUD_RED[1] * fade * 0.7),
                    int(config.HUD_RED[2] * fade * 0.5),
                )
            ring_col = tuple(min(255, max(0, c)) for c in ring_col)
            pts = []
            for k in range(12):
                ang = k * (2.0 * math.pi / 12.0) + p * 0.4
                pts.append((cx + math.cos(ang) * ring_r, cy + math.sin(ang) * ring_r))
            pygame.draw.polygon(surface, ring_col, pts, 2 if p < 0.45 else 1)

    # 3. Tumbling hull debris triangles
    for sh in debris:
        if not sh.alive:
            continue
        fade = max(0.15, sh.life / sh.max_life)
        col = tuple(min(255, max(0, int(c * fade))) for c in sh.color)
        pts_2d = []
        for lv in sh.local_tri:
            wv = sh.pos + sh.orient.local_to_world(lv)
            pt = project_point(cam_pos, cam_orient, wv, width, height, focal_length)
            if pt is None:
                pts_2d = []
                break
            pts_2d.append((pt[0], pt[1]))
        if len(pts_2d) == 3:
            if solid_mode:
                fill_col = tuple(max(0, int(c * 0.65)) for c in col)
                pygame.draw.polygon(surface, fill_col, pts_2d)
                pygame.draw.polygon(surface, col, pts_2d, 1)
            else:
                pygame.draw.polygon(surface, col, pts_2d, 1)


def draw_title_screen(surface, font, small_font, has_save, width, height, mouse_invert_y, anim_time=0.0, solid_mode=False, audio_mode='ALL', voice_enabled=True, difficulty='PILOT', saved_rank=None, saved_name=None, assets=None, backdrop_idx=0):
    cx, cy = width // 2, height // 2
    if assets is not None:
        bg = assets.get_title_backdrop(backdrop_idx, (width, height))
        if bg is not None:
            surface.blit(bg, (0, 0))
            dim = pygame.Surface((width, height), pygame.SRCALPHA)
            dim.fill((4, 10, 16, 130))
            surface.blit(dim, (0, 0))

    box_w = min(780, width - 44)
    box_h = 445
    bx, by = cx - box_w // 2, cy - box_h // 2
    rect = pygame.Rect(bx, by, box_w, box_h)

    panel = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
    panel.fill((4, 12, 18, 224))
    # Subtle retro scanlines inside title card
    for sy in range(0, box_h, 4):
        pygame.draw.line(panel, (12, 30, 38, 60), (0, sy), (box_w, sy), 1)
    surface.blit(panel, (bx, by))
    pygame.draw.rect(surface, config.HUD_DIM, rect, 1)
    _draw_corner_brackets(surface, rect, config.HUD_PRIMARY, length=22, thickness=2)

    # Top vector delta emblem
    emblem = [(cx, by + 16), (cx + 22, by + 48), (cx, by + 40), (cx - 22, by + 48)]
    pygame.draw.polygon(surface, config.HUD_PRIMARY, emblem, 2)
    pygame.draw.line(surface, config.HUD_CYAN, (cx, by + 16), (cx, by + 40), 1)

    title_font = pygame.font.SysFont("monospace", 40 if width > 800 else 32, bold=True)
    t_surf = title_font.render("SOL VECTOR", True, config.HUD_PRIMARY)
    surface.blit(t_surf, (cx - t_surf.get_width() // 2, by + 56))

    pilot_tag = f"  //  {saved_name} ({saved_rank})" if (saved_name and saved_rank) else (f"  //  RANK: {saved_rank}" if saved_rank else "")
    sub = small_font.render(
        f"SOLAR CONFEDERATION  //  {config.ERA_YEAR}  //  v{config.VERSION}{pilot_tag}",
        True, config.HUD_CYAN,
    )
    surface.blit(sub, (cx - sub.get_width() // 2, by + 104))
    pygame.draw.line(surface, config.HUD_DIM, (bx + 28, by + 130), (bx + box_w - 28, by + 130), 1)

    # Left: menu options | Right: live rotating ship hologram
    menu_x = bx + 32
    launch_lbl = "[ENTER] CONTINUE SAVED CAREER" if has_save else "[ENTER] LAUNCH INTO CERES ORBIT"
    inv_lbl = "INVERTED" if mouse_invert_y else "CURSOR-FOLLOW"
    rows = [
        (launch_lbl, config.HUD_WHITE, font),
        ("[I] WATCH INTRO & JUMP BRIEFING", config.HUD_CYAN, small_font),
        ("[N] NEW CAREER (PLAYS INTRO)", config.HUD_AMBER if has_save else config.HUD_PRIMARY, small_font),
        (f"[F4] MOUSE Y: {inv_lbl}  |  [F5] {'SOLID 3D' if solid_mode else 'WIREFRAME'}", config.HUD_PRIMARY, small_font),
        (f"[F6] AUDIO: {audio_mode}  |  [F7] VOICE: {'ON' if voice_enabled else 'OFF'}", config.HUD_PRIMARY, small_font),
        (f"[F8] DIFF: {difficulty}  |  [F11] RES: {width}x{height}", config.HUD_PRIMARY, small_font),
        ("[B] SWITCH COVER ART  |  [ESC] QUIT", config.HUD_DIM, small_font),
    ]
    y = by + 148
    for txt, col, fnt in rows:
        s = fnt.render(txt, True, col)
        surface.blit(s, (menu_x, y))
        y += 32

    holo_w = 185 if width > 800 else 150
    holo_rect = pygame.Rect(bx + box_w - holo_w - 28, by + 150, holo_w, 175)
    draw_mesh_preview(surface, "corvette", holo_rect, anim_time * 0.65, config.HUD_CYAN)
    cap = small_font.render("CORVETTE MK-IV", True, config.HUD_DIM)
    surface.blit(cap, (holo_rect.centerx - cap.get_width() // 2, holo_rect.bottom + 6))

    pygame.draw.line(surface, config.HUD_DIM, (bx + 28, by + box_h - 38), (bx + box_w - 28, by + box_h - 38), 1)
    foot = small_font.render("KEYBOARD & NUMPAD READY  |  [F3] MOUSE  |  [G] SOL MAP  |  [F1] MANUAL", True, config.HUD_DIM)
    surface.blit(foot, (cx - foot.get_width() // 2, by + box_h - 26))


def draw_intro_overlay(surface, font, small_font, intro_seq, width, height, anim_time=0.0, solid_mode=False, assets=None, backdrop_idx=0):
    slide = intro_seq.current_slide
    cx, cy = width // 2, height // 2

    if assets is not None:
        bg = assets.get_title_backdrop((backdrop_idx + intro_seq.index) % 2, (width, height))
        if bg is not None:
            surface.blit(bg, (0, 0))
    backdrop = pygame.Surface((width, height), pygame.SRCALPHA)
    backdrop.fill((3, 8, 13, 215))
    surface.blit(backdrop, (0, 0))

    box_w = min(820, width - 36)
    box_h = min(640, height - 32)
    bx, by = cx - box_w // 2, cy - box_h // 2
    rect = pygame.Rect(bx, by, box_w, box_h)

    panel = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
    panel.fill((5, 13, 20, 248))
    surface.blit(panel, (bx, by))
    pygame.draw.rect(surface, config.HUD_DIM, rect, 1)
    _draw_corner_brackets(surface, rect, config.HUD_CYAN, length=20, thickness=2)

    tag_surf = small_font.render(slide["tag"], True, config.HUD_AMBER)
    title_surf = font.render(slide["title"], True, config.HUD_WHITE)
    surface.blit(tag_surf, (bx + 24, by + 16))
    surface.blit(title_surf, (bx + 24, by + 38))
    pygame.draw.line(surface, config.HUD_DIM, (bx + 20, by + 64), (bx + box_w - 20, by + 64), 1)

    # Top-centered large illustrated briefing artwork (zero text overlap!)
    mesh_color = getattr(config, slide.get("color_key", "HUD_CYAN"), config.HUD_CYAN)
    art_h = 225 if height >= 768 else 168
    art_w = int(art_h * 4 / 3)
    art_rect = pygame.Rect(cx - art_w // 2, by + 76, art_w, art_h)
    intro_art = assets.get_intro_art(intro_seq.index, (art_w, art_h)) if assets else None
    if intro_art is not None:
        surface.blit(intro_art, art_rect.topleft)
        pygame.draw.rect(surface, mesh_color, art_rect, 2)
    else:
        draw_mesh_preview(surface, slide.get("mesh_kind", "station"), art_rect, anim_time * 0.75, mesh_color)

    # Bottom word-wrapped briefing text
    text_top = art_rect.bottom + 14
    text_bottom = by + box_h - 56
    max_text_w = box_w - 52
    wrapped = []
    for raw_line in slide["lines"]:
        if not raw_line.strip():
            wrapped.append(("", config.HUD_PRIMARY))
        else:
            col = config.HUD_CYAN if raw_line.strip().startswith("STEP") else config.HUD_PRIMARY
            for wl in wrap_text(raw_line, small_font, max_text_w):
                wrapped.append((wl, col))

    reveal_count = max(2, int(intro_seq.elapsed * 9.0) + 3)
    line_h = 20 if height >= 768 else 17
    y = text_top
    for i, (line_txt, col) in enumerate(wrapped):
        if i >= reveal_count or y + line_h > text_bottom:
            break
        if line_txt:
            s = small_font.render(line_txt, True, col)
            surface.blit(s, (bx + 26, y))
        y += line_h if line_txt else int(line_h * 0.55)

    # Slide progress pips & navigation footer
    pygame.draw.line(surface, config.HUD_DIM, (bx + 20, by + box_h - 46), (bx + box_w - 20, by + box_h - 46), 1)
    for i in range(intro_seq.total_slides):
        px = bx + 28 + i * 24
        py = by + box_h - 24
        if i == intro_seq.index:
            pygame.draw.circle(surface, config.HUD_CYAN, (px, py), 5)
        else:
            pygame.draw.circle(surface, config.HUD_DIM, (px, py), 4, 1)

    nav_txt = "[SPACE / ENTER] NEXT   |   [LEFT] BACK   |   [ESC] SKIP TO COCKPIT"
    if intro_seq.index == intro_seq.total_slides - 1:
        nav_txt = "[SPACE / ENTER] LAUNCH INTO COCKPIT   |   [LEFT] BACK"
    n_surf = small_font.render(nav_txt, True, config.HUD_WHITE)
    surface.blit(n_surf, (bx + box_w - n_surf.get_width() - 22, by + box_h - 32))


def draw_elite_radar(surface, player, entities, projectiles, width, height):
    cx = int(width * 0.5)
    cy = int(height - 92)
    rx = int(min(165, width * 0.165))
    ry = int(rx * 0.36)

    radar_rect = pygame.Rect(cx - rx, cy - ry, rx * 2, ry * 2)
    pygame.draw.ellipse(surface, (8, 22, 18), radar_rect)
    pygame.draw.ellipse(surface, config.HUD_PRIMARY, radar_rect, 1)
    inner_rect = pygame.Rect(cx - rx // 2, cy - ry // 2, rx, ry)
    pygame.draw.ellipse(surface, config.HUD_DIM, inner_rect, 1)

    pygame.draw.line(surface, config.HUD_DIM, (cx - rx, cy), (cx + rx, cy), 1)
    pygame.draw.line(surface, config.HUD_DIM, (cx, cy - ry), (cx, cy + ry), 1)
    pygame.draw.line(surface, config.HUD_DIM, (cx, cy), (cx - int(rx * 0.45), cy - ry), 1)
    pygame.draw.line(surface, config.HUD_DIM, (cx, cy), (cx + int(rx * 0.45), cy - ry), 1)

    def plot_blip(world_pos, color, size=3, is_target=False):
        rel = world_pos - player.pos
        dist = float(np.linalg.norm(rel))
        if dist > config.RADAR_RANGE:
            return
        local = player.orient.world_to_local(rel)
        nx = np.clip(local[0] / config.RADAR_RANGE, -1.0, 1.0)
        nz = np.clip(local[2] / config.RADAR_RANGE, -1.0, 1.0)
        ny = np.clip(local[1] / config.RADAR_RANGE, -1.0, 1.0)

        bx = int(cx + nx * rx)
        bz_screen = int(cy - nz * ry)
        stem_h = int(ny * 58)
        by = bz_screen - stem_h

        pygame.draw.line(surface, color, (bx, bz_screen), (bx, by), 1)
        pygame.draw.line(surface, color, (bx - 2, bz_screen), (bx + 2, bz_screen), 1)
        pygame.draw.rect(surface, color, (bx - size // 2, by - size // 2, size, size))
        if is_target:
            pygame.draw.circle(surface, config.HUD_WHITE, (bx, by), size + 4, 1)

    for ent in entities:
        if ent.alive:
            sz = 4 if ent.kind in ("station", "gate", "escort") else 3
            plot_blip(ent.pos, ent.color, size=sz, is_target=(ent == player.target))

    for p in projectiles:
        if p.alive and p.is_torpedo:
            col = config.HUD_RED if p.owner == "enemy" else config.HUD_AMBER
            plot_blip(p.pos, col, size=2)


def draw_nav_compass(surface, small_font, player, width, height):
    tgt = player.target
    if not tgt or not tgt.alive:
        return

    cx, cy = width // 2, height // 2
    rel = tgt.pos - player.pos
    dist = float(np.linalg.norm(rel))
    local = player.orient.world_to_local(normalize(rel))

    ang = math.atan2(-local[1], local[0])
    ring_r = 46
    px = int(cx + math.cos(ang) * ring_r)
    py = int(cy + math.sin(ang) * ring_r)

    col = config.HUD_CYAN if tgt.kind in ("station", "gate") else tgt.color
    if local[2] >= 0:
        pygame.draw.circle(surface, col, (px, py), 5)
    else:
        pygame.draw.circle(surface, col, (px, py), 5, 1)

    if player.autopilot:
        ap_txt = small_font.render(f"NAV AUTOPILOT -> {tgt.name.upper()} ({int(dist)}m)", True, config.HUD_CYAN)
        surface.blit(ap_txt, (cx - ap_txt.get_width() // 2, cy + 58))


def draw_hud(
    surface, font, small_font, player, entities, projectiles, sector_info,
    width, height, focal_length, msg_banner="", hit_marker_timer=0.0,
    comms_msg="", active_mission=None, mission_progress=0, mission_failed=False,
    mouse_flight=False, mouse_invert_y=False, hit_flash_timer=0.0,
    missile_warning_dist=None, solid_mode=False, pilot_rank='CADET', difficulty='PILOT',
):
    cx, cy = width // 2, height // 2

    # Subtle red/amber border flash when taking damage
    if hit_flash_timer > 0.0:
        flash_col = config.HUD_RED if player.shield <= 1.0 else config.HUD_AMBER
        pygame.draw.rect(surface, flash_col, (2, 2, width - 4, height - 4), 3)

    gimbal_deg = config.DIFFICULTY_PRESETS.get(difficulty, config.DIFFICULTY_PRESETS[config.DEFAULT_DIFFICULTY])['gimbal_deg']
    gimbal_r = int(focal_length * math.tan(math.radians(gimbal_deg)))
    pygame.draw.circle(surface, (28, 70, 52), (cx, cy), gimbal_r, 1)

    if mouse_flight:
        dz_r = int(min(width, height) * 0.35 * config.MOUSE_DEADZONE)
        pygame.draw.circle(surface, (35, 95, 110), (cx, cy), max(12, dz_r), 1)
        mx, my = pygame.mouse.get_pos()
        pygame.draw.line(surface, config.HUD_DIM, (cx, cy), (mx, my), 1)
        pygame.draw.circle(surface, config.HUD_CYAN, (mx, my), 5, 1)

    pygame.draw.line(surface, config.HUD_PRIMARY, (cx - 14, cy), (cx - 5, cy), 2)
    pygame.draw.line(surface, config.HUD_PRIMARY, (cx + 5, cy), (cx + 14, cy), 2)
    pygame.draw.line(surface, config.HUD_PRIMARY, (cx, cy - 14), (cx, cy - 5), 2)
    pygame.draw.line(surface, config.HUD_PRIMARY, (cx, cy + 5), (cx, cy + 14), 2)

    if hit_marker_timer > 0.0:
        for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
            pygame.draw.line(
                surface,
                config.HUD_WHITE,
                (cx + dx * 6, cy + dy * 6),
                (cx + dx * 15, cy + dy * 15),
                2,
            )

    draw_nav_compass(surface, small_font, player, width, height)

    if player.target and player.target.alive:
        tgt = player.target
        proj = project_point(player.pos, player.orient, tgt.pos, width, height, focal_length)
        dist = float(np.linalg.norm(tgt.pos - player.pos))

        if proj:
            tx, ty, _ = int(proj[0]), int(proj[1]), proj[2]
            box = int(np.clip(28000.0 / max(dist, 120.0), 16, 80))
            col = tgt.color
            c_len = max(6, box // 3)
            for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
                x0, y0 = tx + dx * box, ty + dy * box
                pygame.draw.line(surface, col, (x0, y0), (x0 - dx * c_len, y0), 2)
                pygame.draw.line(surface, col, (x0, y0), (x0, y0 - dy * c_len), 2)

            if tgt.kind == "enemy":
                tof = dist / config.PLAYER_LASER_SPEED
                lead_pos = tgt.pos + tgt.vel * tof
                lead_proj = project_point(player.pos, player.orient, lead_pos, width, height, focal_length)
                if lead_proj:
                    lx, ly = int(lead_proj[0]), int(lead_proj[1])
                    pygame.draw.circle(surface, config.HUD_WHITE, (lx, ly), 6, 2)

            if player.lock_progress > 0.05:
                r = int(30 - 17 * player.lock_progress)
                lock_col = config.HUD_RED if player.lock_progress >= 1.0 else config.HUD_AMBER
                pygame.draw.circle(surface, lock_col, (tx, ty), r, 2)

        t_lines = [
            f"TGT: {tgt.name.upper()}",
            f"DST: {int(dist)} m",
        ]
        if tgt.kind in ("enemy", "escort"):
            t_lines.append(f"HULL: {int((tgt.hull / tgt.max_hull) * 100)}%")
            if tgt.kind == "escort":
                t_lines.append("IFF: ESCORT CONVOY (PROTECT)")
        elif tgt.kind == "friendly":
            t_lines.append("IFF: FRIENDLY VESSEL")
        elif tgt.kind == "salvage":
            if getattr(tgt, "salvaged", False):
                t_lines.append("IFF: DERELICT (SALVAGED)")
            else:
                t_lines.append(f"IFF: DERELICT (<{int(config.SALVAGE_SCAN_RANGE)}m TO SALVAGE)")
        elif tgt.kind == "station":
            t_lines.append("DOCK: APPROACH < 85 m/s")
        elif tgt.kind == "gate":
            t_lines.append(f"JUMP COST: {tgt.fuel_cost}% MASS")
            if dist < 260.0:
                t_lines.append("PRESS [J] TO ENGAGE DRIVE")

        if player.lock_progress >= 1.0:
            t_lines.append("TORPEDO LOCKED [M]")
        for i, line in enumerate(t_lines):
            surf = small_font.render(line, True, tgt.color)
            surface.blit(surf, (width - surf.get_width() - 18, 18 + i * 20))

    speed = int(np.linalg.norm(player.vel))
    ab_tag = " [BURN]" if player.afterburner else ""
    mf_tag = ("  [MOUSE:INV-Y]" if mouse_invert_y else "  [MOUSE]") if mouse_flight else ""
    cargo_used = total_cargo_tons(player.cargo)
    left_lines = [
        f"SECTOR: {sector_info['name']}  [{pilot_rank} | {difficulty}]",
        f"VEL : {speed:04d} m/s{ab_tag}",
        f"THR : {int(player.throttle * 100):03d}%{mf_tag}",
        f"TORP: {player.torpedoes}/{player.max_torpedoes}  FLR: {player.flares}  HOLD: {cargo_used}/{player.cargo_capacity}t  CR: {player.credits}",
    ]
    if active_mission:
        req = active_mission["kills_required"]
        if mission_failed:
            status_str = "FAILED (DOCK TO CLEAR)"
        elif mission_progress >= req:
            status_str = "DOCK TO CLAIM"
        elif active_mission.get("kind") == "escort":
            convoy_ent = next((e for e in entities if e.alive and e.kind == "escort"), None)
            if convoy_ent is not None and hasattr(convoy_ent, "dest_pos"):
                c_dist = int(np.linalg.norm(convoy_ent.dest_pos - convoy_ent.pos))
                status_str = f"ESCORT CONVOY-1 ({c_dist}m TO GATE)"
            else:
                status_str = "ESCORT TO GATE"
        else:
            status_str = f"{mission_progress}/{req} KILLS"
        left_lines.append(f"OBJ : {active_mission['sector']} ({status_str})")

    for i, line in enumerate(left_lines):
        col = config.HUD_WHITE if i == 0 else (config.HUD_RED if (i == 4 and mission_failed) else (config.HUD_AMBER if i == 4 else config.HUD_PRIMARY))
        surf = small_font.render(line, True, col)
        surface.blit(surf, (18, 18 + i * 20))

    def draw_bar(x, y, label, ratio, color):
        lbl = small_font.render(label, True, config.HUD_WHITE)
        surface.blit(lbl, (x, y))
        bar_x = x + 56
        pygame.draw.rect(surface, config.HUD_DIM, (bar_x, y + 2, 112, 12), 1)
        fill_w = int(110 * np.clip(ratio, 0.0, 1.0))
        if fill_w > 0:
            pygame.draw.rect(surface, color, (bar_x + 1, y + 3, fill_w, 10))

    base_y = height - 110
    draw_bar(18, base_y, "SHLD", player.shield / player.max_shield, config.HUD_CYAN)
    draw_bar(18, base_y + 22, "HULL", player.hull / player.max_hull, config.HUD_PRIMARY if (player.hull / player.max_hull) > 0.35 else config.HUD_RED)
    draw_bar(18, base_y + 44, "MASS", player.fuel / player.max_fuel, config.HUD_AMBER)
    heat_col = config.HUD_RED if player.laser_overheated else config.HUD_AMBER
    draw_bar(18, base_y + 66, "HEAT", player.laser_heat, heat_col)

    help_lines = [
        "[F1] HELP   [G] SOL MAP",
        "[F3] MOUSE  [F5] 3D MODE",
        "[N] NAV  [C] AUTO  [X] MATCH",
        "[T] TGT [SPC] FIRE [M] TORP",
    ]
    for i, line in enumerate(help_lines):
        surf = small_font.render(line, True, config.HUD_PRIMARY)
        surface.blit(surf, (width - surf.get_width() - 18, height - 92 + i * 20))

    draw_elite_radar(surface, player, entities, projectiles, width, height)

    if missile_warning_dist is not None:
        warn = font.render(f"!!! MISSILE LOCK ({int(missile_warning_dist)}m) — DEPLOY FLARES [V] !!!", True, config.HUD_RED)
        surface.blit(warn, (cx - warn.get_width() // 2, 92))

    if comms_msg:
        c_surf = small_font.render(f"COMMS // {comms_msg}", True, config.HUD_AMBER)
        box_w = c_surf.get_width() + 24
        pygame.draw.rect(surface, (10, 20, 26), (cx - box_w // 2, 14, box_w, 24))
        pygame.draw.rect(surface, config.HUD_AMBER, (cx - box_w // 2, 14, box_w, 24), 1)
        surface.blit(c_surf, (cx - c_surf.get_width() // 2, 18))

    if msg_banner:
        b_surf = font.render(msg_banner, True, config.HUD_CYAN)
        surface.blit(b_surf, (cx - b_surf.get_width() // 2, 64))


def draw_solar_map_overlay(surface, font, small_font, sectors, current_sector_id, player, active_mission, width, height):
    overlay = pygame.Surface((width, height), pygame.SRCALPHA)
    overlay.fill((4, 10, 16, 225))
    surface.blit(overlay, (0, 0))

    box_w = min(760, width - 40)
    box_h = min(520, height - 40)
    bx = (width - box_w) // 2
    by = (height - box_h) // 2
    rect = pygame.Rect(bx, by, box_w, box_h)
    pygame.draw.rect(surface, (6, 14, 20), rect)
    pygame.draw.rect(surface, config.HUD_DIM, rect, 1)
    _draw_corner_brackets(surface, rect, config.HUD_CYAN, length=18, thickness=2)

    title = font.render(f"HELIOS ORBITAL TRANSIT CHART // {config.ERA_YEAR}", True, config.HUD_WHITE)
    surface.blit(title, (bx + 24, by + 16))
    sub = small_font.render(
        f"CURRENT: {sectors[current_sector_id]['name']}   |   MASS: {int(player.fuel)}%   |   PRESS [G] OR [F2] TO CLOSE",
        True, config.HUD_CYAN,
    )
    surface.blit(sub, (bx + 24, by + 42))
    pygame.draw.line(surface, config.HUD_DIM, (bx + 20, by + 66), (bx + box_w - 20, by + 66), 1)

    map_x, map_y = bx + 36, by + 84
    map_w, map_h = box_w - 72, box_h - 156

    node_pos = {}
    for sid in sectors:
        nx, ny = SECTOR_MAP_POS.get(sid, (0.5, 0.5))
        node_pos[sid] = (int(map_x + nx * map_w), int(map_y + ny * map_h))

    drawn_links = set()
    for sid, info in sectors.items():
        p1 = node_pos[sid]
        for link in info.get("links", []):
            dst = link["to"]
            if dst not in node_pos:
                continue
            key = tuple(sorted((sid, dst)))
            if key in drawn_links:
                continue
            drawn_links.add(key)
            p2 = node_pos[dst]
            is_adj = (sid == current_sector_id or dst == current_sector_id)
            line_col = config.HUD_PRIMARY if is_adj else config.HUD_DIM
            pygame.draw.line(surface, line_col, p1, p2, 2 if is_adj else 1)

            mx, my = (p1[0] + p2[0]) // 2, (p1[1] + p2[1]) // 2
            cost_lbl = small_font.render(f"{link['fuel_cost']}%", True, config.HUD_AMBER if is_adj else config.HUD_DIM)
            pygame.draw.rect(surface, (6, 14, 20), (mx - 14, my - 9, 28, 18))
            surface.blit(cost_lbl, (mx - cost_lbl.get_width() // 2, my - 8))

    mission_sector = active_mission["sector"] if active_mission else None
    for sid, info in sectors.items():
        px, py = node_pos[sid]
        is_cur = (sid == current_sector_id)
        is_obj = (sid == mission_sector)

        if is_cur:
            pygame.draw.circle(surface, config.HUD_CYAN, (px, py), 14, 2)
            pygame.draw.circle(surface, config.HUD_CYAN, (px, py), 7)
        elif is_obj:
            pygame.draw.circle(surface, config.HUD_AMBER, (px, py), 13, 2)
            pygame.draw.circle(surface, config.HUD_AMBER, (px, py), 5)
        else:
            pygame.draw.circle(surface, config.HUD_PRIMARY, (px, py), 8, 2)

        tag = f"{sid}"
        if is_cur:
            tag += " [YOU]"
        if is_obj:
            tag += " [OBJ]"
        lbl = small_font.render(tag, True, config.HUD_WHITE if (is_cur or is_obj) else config.HUD_PRIMARY)
        surface.blit(lbl, (px - lbl.get_width() // 2, py + 16))

        th_lbl = small_font.render(info.get("threat", ""), True, config.HUD_DIM)
        surface.blit(th_lbl, (px - th_lbl.get_width() // 2, py + 32))

    pygame.draw.line(surface, config.HUD_DIM, (bx + 20, by + box_h - 54), (bx + box_w - 20, by + box_h - 54), 1)
    if active_mission:
        leg = f"ACTIVE CONTRACT: {active_mission['title']} -> TARGET SECTOR: {active_mission['sector']}"
        leg_col = config.HUD_AMBER
    else:
        leg = "JUMP GUIDE: Press [N] to select a Transit Gate -> [C] Auto-Pilot -> [J] Jump (<260m)"
        leg_col = config.HUD_DIM
    surface.blit(small_font.render(leg, True, leg_col), (bx + 24, by + box_h - 38))


def draw_pause_help_overlay(
    surface, font, small_font, sector_id, sector_info, width, height,
    active_mission=None, mission_progress=0, mission_failed=False,
):
    overlay = pygame.Surface((width, height), pygame.SRCALPHA)
    overlay.fill((4, 10, 16, 215))
    surface.blit(overlay, (0, 0))

    box_w = min(760, width - 36)
    box_h = min(565, height - 28)
    bx = (width - box_w) // 2
    by = (height - box_h) // 2
    rect = pygame.Rect(bx, by, box_w, box_h)
    pygame.draw.rect(surface, (8, 18, 24), rect)
    pygame.draw.rect(surface, config.HUD_DIM, rect, 1)
    _draw_corner_brackets(surface, rect, config.HUD_PRIMARY, length=18, thickness=2)

    y = by + 16
    surface.blit(font.render("SIMULATION PAUSED // MISSION DOSSIER & FLIGHT MANUAL", True, config.HUD_WHITE), (bx + 22, y))
    y += 24
    surface.blit(small_font.render(f"CURRENT SECTOR: {sector_info['name']}  |  THREAT: {sector_info['threat']}", True, config.HUD_CYAN), (bx + 22, y))
    y += 22
    pygame.draw.line(surface, config.HUD_DIM, (bx + 20, y), (bx + box_w - 20, y), 1)
    y += 8

    # Active Mission Dossier block
    max_w = box_w - 48
    if active_mission:
        req = active_mission["kills_required"]
        if mission_failed:
            st = "FAILED (DOCK TO CLEAR)"
            st_col = config.HUD_RED
        elif mission_progress >= req:
            st = "COMPLETE — DOCK TO CLAIM"
            st_col = config.HUD_WHITE
        elif active_mission.get("kind") == "escort":
            st = "ESCORT CONVOY-1 TO GATE"
            st_col = config.HUD_AMBER
        else:
            st = f"{mission_progress}/{req} KILLS"
            st_col = config.HUD_AMBER

        m_hdr = f"ACTIVE MISSION [{active_mission['act']}]: {active_mission['title']}"
        m_meta = f"TARGET: {active_mission['sector']}  |  STATUS: {st}  |  REWARD: {active_mission['reward']} CR"
        surface.blit(small_font.render(m_hdr, True, config.HUD_AMBER), (bx + 22, y))
        y += 19
        surface.blit(small_font.render(m_meta, True, st_col), (bx + 22, y))
        y += 19
        brief_joined = " ".join(active_mission.get("briefing", [])[:2])
        for wl in wrap_text(brief_joined, small_font, max_w)[:2]:
            surface.blit(small_font.render(wl, True, config.HUD_PRIMARY), (bx + 22, y))
            y += 18
    else:
        surface.blit(small_font.render("ACTIVE MISSION: NONE — DOCK AT STATION HUB [MISSIONS] FOR CONTRACTS", True, config.HUD_DIM), (bx + 22, y))
        y += 22

    y += 6
    pygame.draw.line(surface, config.HUD_DIM, (bx + 20, y), (bx + box_w - 20, y), 1)
    y += 10

    lines = [
        ("FLIGHT & PROPULSION (KEYBOARD, NUMPAD OR [F3] MOUSE FLIGHT):", config.HUD_AMBER),
        ("  [W / S] or [Up / Down] or [KP8 / KP2]    : Pitch Nose Up / Down", config.HUD_PRIMARY),
        ("  [A / D] or [Left / Right] or [KP4 / KP6] : Roll Left / Right", config.HUD_PRIMARY),
        ("  [Q / E] or [KP7 / KP9]                   : Yaw Left / Right", config.HUD_PRIMARY),
        ("  [R / F] or [KP+ / KP-] or [Mouse Wheel]  : Throttle Up / Down", config.HUD_PRIMARY),
        ("  [F3] : Mouse Flight (Cursor-Follow)   [F4] : Toggle Mouse Invert-Y", config.HUD_PRIMARY),
        ("", config.HUD_WHITE),
        ("NAVIGATION, MAP & STATION TERMINAL:", config.HUD_AMBER),
        ("  [G / F2] : Sol System Transit Map   [N] : Waypoints   [C] : Auto-Pilot", config.HUD_CYAN),
        ("  [J] : Engage Transit Burn when within 260m of a Transit Gate", config.HUD_CYAN),
        ("  * Docked [TAB]: SERVICES <-> OUTFITTING <-> MARKET <-> MISSIONS", config.HUD_WHITE),
        ("", config.HUD_WHITE),
        ("WEAPONS, DEFENSE & AUDIO:", config.HUD_AMBER),
        ("  [T] : Cycle Targets   [SPACE / KP0 / LMB] : Gimbaled Pulse Lasers", config.HUD_PRIMARY),
        ("  [M / KP. / RMB] : Guided Torpedo   [V] : Countermeasure Flares", config.HUD_PRIMARY),
        ("  [F5] 3D  [F6] Audio  [F7] Voice  [F8] Difficulty  [F11] Res  [ESC] Pause", config.HUD_PRIMARY),
    ]

    step = 19 if height >= 768 else 17
    for txt, col in lines:
        if y + step > by + box_h - 42:
            break
        if txt:
            surface.blit(small_font.render(txt, True, col), (bx + 22, y))
            y += step
        else:
            y += int(step * 0.45)

    pygame.draw.line(surface, config.HUD_DIM, (bx + 20, by + box_h - 42), (bx + box_w - 20, by + box_h - 42), 1)
    foot = font.render("[ESC / F1] RESUME   |   [T] TITLE SCREEN   |   [Q] QUIT GAME", True, config.HUD_WHITE)
    surface.blit(foot, (bx + (box_w - foot.get_width()) // 2, by + box_h - 32))


def draw_docked_overlay(
    surface, font, small_font, player, sector_id, sector_info, width, height,
    dock_tab="services", dock_msg="", mission_mgr=None, anim_time=0.0, rank_info=None, assets=None,
):
    # Subtle dark hangar backdrop tint over the live rotating station
    backdrop = pygame.Surface((width, height), pygame.SRCALPHA)
    backdrop.fill((3, 9, 14, 175))
    surface.blit(backdrop, (0, 0))

    box_w = min(760, width - 32)
    box_h = min(515, height - 28)
    bx, by = (width - box_w) // 2, (height - box_h) // 2
    rect = pygame.Rect(bx, by, box_w, box_h)

    panel = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
    panel.fill((7, 16, 23, 238))
    for sy in range(0, box_h, 4):
        pygame.draw.line(panel, (12, 28, 36, 45), (0, sy), (box_w, sy), 1)
    surface.blit(panel, (bx, by))
    pygame.draw.rect(surface, config.HUD_DIM, rect, 1)
    _draw_corner_brackets(surface, rect, config.HUD_CYAN, length=20, thickness=2)

    # Header bar
    pygame.draw.rect(surface, (10, 26, 36), (bx + 2, by + 2, box_w - 4, 34))
    title = font.render(f"{sector_info['station'].upper()}  //  DOCKING BAY TERMINAL", True, config.HUD_CYAN)
    surface.blit(title, (bx + 20, by + 10))
    r_name = rank_info["rank"] if rank_info else "CADET"
    p_name = getattr(player, "pilot_name", "VALKYRIE")
    era_surf = small_font.render(f"{p_name}  //  {r_name}", True, config.HUD_AMBER)
    surface.blit(era_surf, (bx + box_w - era_surf.get_width() - 18, by + 12))

    # Tab strip with highlighted active tab
    tabs = [
        ("services", "SERVICES", 20),
        ("outfitting", "OUTFITTING", 132),
        ("market", "MARKET", 268),
        ("missions", "MISSIONS", 374),
    ]
    for tid, label, offset_x in tabs:
        is_active = (dock_tab == tid)
        txt = f"[ {label} ]" if is_active else f"  {label}  "
        t_surf = small_font.render(txt, True, config.HUD_WHITE if is_active else config.HUD_DIM)
        if is_active:
            pygame.draw.rect(surface, (16, 44, 54), (bx + offset_x - 4, by + 43, t_surf.get_width() + 8, 22))
            pygame.draw.rect(surface, config.HUD_CYAN, (bx + offset_x - 4, by + 43, t_surf.get_width() + 8, 22), 1)
        surface.blit(t_surf, (bx + offset_x, by + 46))
    surface.blit(small_font.render("([TAB] SWITCH)", True, config.HUD_AMBER), (bx + 505, by + 46))

    pygame.draw.line(surface, config.HUD_DIM, (bx + 18, by + 72), (bx + box_w - 18, by + 72), 1)

    # Status strip
    used = total_cargo_tons(player.cargo)
    status_1 = f"CR: {player.credits}   |   KILLS: {player.kills}   |   CARGO: {used}/{player.cargo_capacity}t   |   FLARES: {player.flares}/{player.max_flares}"
    status_2 = f"HULL: {int(player.hull)}/{int(player.max_hull)}   |   SHLD: {int(player.shield)}/{int(player.max_shield)}   |   MASS: {int(player.fuel)}%   |   TORP: {player.torpedoes}/{player.max_torpedoes}"
    surface.blit(small_font.render(status_1, True, config.HUD_WHITE), (bx + 22, by + 80))
    surface.blit(small_font.render(status_2, True, config.HUD_PRIMARY), (bx + 22, by + 102))

    pygame.draw.line(surface, config.HUD_DIM, (bx + 18, by + 126), (bx + box_w - 18, by + 126), 1)

    y = by + 138
    if dock_tab == "services":
        # Left: service rows | Right: live rotating ship hologram
        holo_rect = pygame.Rect(bx + box_w - 196, by + 138, 174, 158)
        portrait_surf = assets.get_portrait(getattr(player, "portrait_id", "p01_valkyrie"), (holo_rect.width, holo_rect.height)) if assets else None
        if portrait_surf is not None:
            surface.blit(portrait_surf, holo_rect.topleft)
            pygame.draw.rect(surface, config.HUD_CYAN, holo_rect, 1)
        else:
            draw_mesh_preview(surface, "corvette", holo_rect, anim_time * 0.7, config.HUD_CYAN)
        if rank_info and rank_info.get("next_rank"):
            h_txt = f"NEXT: {rank_info['next_rank']} ({rank_info['score']}/{rank_info['next_threshold']})"
        else:
            h_txt = f"SCORE: {rank_info['score']} (MAX RANK)" if rank_info else "HULL TELEMETRY"
        h_lbl = small_font.render(h_txt, True, config.HUD_DIM)
        surface.blit(h_lbl, (holo_rect.centerx - h_lbl.get_width() // 2, holo_rect.bottom + 6))

        rows = [
            ("[1] REFUEL REACTION MASS TO 100%", "50 CR", config.HUD_PRIMARY),
            ("[2] REPAIR HULL PLATING TO 100%", "100 CR", config.HUD_PRIMARY),
            (f"[3] REARM TORPEDOES (+2) & FLARES", "150 CR", config.HUD_PRIMARY),
            ("[S] SAVE PILOT PROFILE (save.json)", "AUTO", config.HUD_CYAN),
        ]
        right_edge = holo_rect.left - 18
        for left_txt, right_txt, col in rows:
            s_l = small_font.render(left_txt, True, col)
            s_r = small_font.render(right_txt, True, config.HUD_AMBER)
            surface.blit(s_l, (bx + 22, y))
            surface.blit(s_r, (right_edge - s_r.get_width(), y))
            y += 34
    elif dock_tab == "outfitting":
        for idx, item in enumerate(UPGRADE_CATALOG, start=1):
            key = item["key"]
            lvl = player.upgrades[key]
            pips = "#" * lvl + "-" * (MAX_UPGRADE_LEVEL - lvl)
            cost = get_next_upgrade_cost(key, lvl)
            cost_txt = "MAXED" if cost is None else f"{cost} CR"
            affordable = (cost is not None) and (player.credits >= cost)
            col = config.HUD_PRIMARY if affordable else (config.HUD_CYAN if cost is None else config.HUD_DIM)

            line_top = f"[{idx}] {item['name']}  [{pips}] LV {lvl}/{MAX_UPGRADE_LEVEL}"
            surface.blit(small_font.render(line_top, True, col), (bx + 22, y))
            c_surf = small_font.render(cost_txt, True, config.HUD_AMBER if cost is not None else config.HUD_CYAN)
            surface.blit(c_surf, (bx + box_w - c_surf.get_width() - 22, y))

            desc_surf = small_font.render(f"    {item['desc']}", True, config.HUD_DIM)
            surface.blit(desc_surf, (bx + 22, y + 17))
            y += 42
    elif dock_tab == "market":
        prices = get_sector_prices(sector_id)
        hdr = small_font.render("COMMODITY EXCHANGE  |  [1-4] BUY 1t   |   [5-8] SELL 1t", True, config.HUD_AMBER)
        surface.blit(hdr, (bx + 22, y))
        y += 30
        for idx, item in enumerate(COMMODITIES, start=1):
            k = item["key"]
            price = prices[k]
            held = player.cargo.get(k, 0)
            sell_key = idx + 4
            row_l = f"[{idx}] BUY / [{sell_key}] SELL  {item['name']:<14}  IN HOLD: {held}t"
            row_r = f"{price:3d} CR/t"
            col = config.HUD_PRIMARY if player.credits >= price else config.HUD_DIM
            surface.blit(small_font.render(row_l, True, col), (bx + 22, y))
            r_surf = small_font.render(row_r, True, config.HUD_CYAN)
            surface.blit(r_surf, (bx + box_w - r_surf.get_width() - 22, y))
            y += 34
        tip = small_font.render("TIP: Buy Ice/He-3 in Jovian moons; sell at Luna/Mars for high profit.", True, config.HUD_DIM)
        surface.blit(tip, (bx + 22, y + 10))
    else:
        active = mission_mgr.get_active_mission() if mission_mgr else None
        nxt = mission_mgr.get_next_available_mission() if (mission_mgr and not active) else None
        side = mission_mgr.get_local_side_contract(sector_id) if (mission_mgr and not active) else None

        # Tactical mission briefing artwork on the right
        featured = active or nxt or side
        art_w = 216 if width > 800 else 168
        art_h = int(art_w * 0.75)
        art_rect = pygame.Rect(bx + box_w - art_w - 20, by + 138, art_w, art_h)
        m_art = assets.get_mission_art(featured, (art_w, art_h)) if (assets and featured) else None
        if m_art is not None:
            surface.blit(m_art, art_rect.topleft)
            pygame.draw.rect(surface, config.HUD_AMBER if active else config.HUD_CYAN, art_rect, 2)
            cap_txt = f"INTEL: {featured['sector']}"
            cap = small_font.render(cap_txt, True, config.HUD_DIM)
            surface.blit(cap, (art_rect.centerx - cap.get_width() // 2, art_rect.bottom + 5))

        if active:
            prog = mission_mgr.progress
            req = active["kills_required"]
            done = prog >= req
            failed = mission_mgr.failed
            header = f"ACTIVE [{active['act']}]: {active['title']}"
            surface.blit(small_font.render(header, True, config.HUD_RED if failed else config.HUD_AMBER), (bx + 22, y))
            y += 24
            status_txt = "FAILED" if failed else (f"{prog}/{req} DONE" if done else f"{prog}/{req}")
            meta = f"SECTOR: {active['sector']}  |  {status_txt}  |  {active['reward']} CR"
            surface.blit(small_font.render(meta, True, config.HUD_CYAN), (bx + 22, y))
            y += 26
            left_max_w = art_rect.left - (bx + 22) - 14
            for line in active["briefing"]:
                for wl in wrap_text(line, small_font, left_max_w):
                    surface.blit(small_font.render(wl, True, config.HUD_PRIMARY), (bx + 22, y))
                    y += 19
            y += 14
            if failed:
                surface.blit(small_font.render("[1] CLEAR FAILED CONTRACT FROM LOG", True, config.HUD_RED), (bx + 22, y))
            elif done:
                surface.blit(small_font.render("[1] CLAIM CONTRACT REWARD & DEBRIEF", True, config.HUD_WHITE), (bx + 22, y))
            else:
                surface.blit(small_font.render("[2] ABORT ACTIVE CONTRACT", True, config.HUD_RED), (bx + 22, y))
        else:
            if nxt:
                surface.blit(small_font.render(f"[1] CAMPAIGN [{nxt['act']}]: {nxt['title']}", True, config.HUD_CYAN), (bx + 22, y))
                y += 21
                surface.blit(small_font.render(f"    SECTOR: {nxt['sector']}   |   REWARD: {nxt['reward']} CR", True, config.HUD_AMBER), (bx + 22, y))
                y += 21
                left_max_w = art_rect.left - (bx + 22) - 14
                for line in nxt["briefing"][:2]:
                    for wl in wrap_text(line, small_font, left_max_w - 20):
                        surface.blit(small_font.render(f"  {wl}", True, config.HUD_PRIMARY), (bx + 22, y))
                        y += 18
                y += 14
            else:
                surface.blit(small_font.render("ALL 4 CAMPAIGN ACTS COMPLETED!", True, config.HUD_CYAN), (bx + 22, y))
                y += 28

            if side:
                surface.blit(small_font.render(f"[2] LOCAL [{side['act']}]: {side['title']}", True, config.HUD_AMBER), (bx + 22, y))
                y += 21
                surface.blit(small_font.render(f"    REWARD: {side['reward']} CR", True, config.HUD_CYAN), (bx + 22, y))
                y += 21
                left_max_w = art_rect.left - (bx + 22) - 14
                for line in side["briefing"][:2]:
                    for wl in wrap_text(line, small_font, left_max_w - 20):
                        surface.blit(small_font.render(f"  {wl}", True, config.HUD_PRIMARY), (bx + 22, y))
                        y += 18

    if dock_msg:
        m_surf = small_font.render(f"> {dock_msg}", True, config.HUD_AMBER)
        surface.blit(m_surf, (bx + 22, by + box_h - 62))

    pygame.draw.line(surface, config.HUD_DIM, (bx + 18, by + box_h - 42), (bx + box_w - 18, by + box_h - 42), 1)
    launch_surf = font.render("[ENTER] LAUNCH BACK INTO ORBIT", True, config.HUD_CYAN)
    surface.blit(launch_surf, (bx + 22, by + box_h - 32))


def draw_transit_overlay(surface, font, small_font, dest_name: str, progress: float, width: int, height: int):
    """Render a crisp retro vector octagonal transit tunnel during sector jumps."""
    cx, cy = width // 2, height // 2
    max_r = int(math.hypot(cx, cy))
    p = float(np.clip(progress, 0.0, 1.0))

    # Expanding concentric octagonal rings
    num_rings = 9
    for i in range(num_rings):
        phase = (i / num_rings + p * 2.6) % 1.0
        r = max(12.0, (phase * phase) * max_r)
        fade = 0.25 + 0.75 * phase
        col = (
            int(config.HUD_CYAN[0] * fade),
            int(config.HUD_CYAN[1] * fade),
            int(config.HUD_CYAN[2] * fade),
        )
        pts = []
        rot = phase * 0.35
        for k in range(8):
            ang = rot + k * (math.pi / 4.0)
            pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
        pygame.draw.polygon(surface, col, pts, 2 if phase > 0.55 else 1)

    # Radial warp streaks
    for k in range(24):
        ang = k * (2.0 * math.pi / 24.0)
        r0 = 36.0 + ((k * 37) % 90)
        r1 = r0 + 80.0 + 260.0 * p
        x0, y0 = cx + math.cos(ang) * r0, cy + math.sin(ang) * r0
        x1, y1 = cx + math.cos(ang) * r1, cy + math.sin(ang) * r1
        pygame.draw.line(surface, config.HUD_WHITE, (x0, y0), (x1, y1), 1)

    # Center transit telemetry banner
    title = font.render(f"HELIOS TRANSIT DRIVE ENGAGED", True, config.HUD_WHITE)
    sub = small_font.render(f"DESTINATION: {dest_name.upper()}   //   {int(p * 100):02d}%", True, config.HUD_AMBER)
    surface.blit(title, (cx - title.get_width() // 2, cy - 24))
    surface.blit(sub, (cx - sub.get_width() // 2, cy + 8))


def draw_pilot_creator_overlay(surface, font, small_font, selected_idx: int, name_buf: str, width: int, height: int, assets=None, backdrop_idx=0):
    cx, cy = width // 2, height // 2
    if assets is not None:
        bg = assets.get_title_backdrop(backdrop_idx, (width, height))
        if bg is not None:
            surface.blit(bg, (0, 0))
    dim = pygame.Surface((width, height), pygame.SRCALPHA)
    dim.fill((3, 9, 15, 205))
    surface.blit(dim, (0, 0))

    box_w = min(760, width - 36)
    box_h = min(530, height - 32)
    bx, by = cx - box_w // 2, cy - box_h // 2
    rect = pygame.Rect(bx, by, box_w, box_h)

    panel = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
    panel.fill((6, 15, 22, 244))
    surface.blit(panel, (bx, by))
    pygame.draw.rect(surface, config.HUD_DIM, rect, 1)
    _draw_corner_brackets(surface, rect, config.HUD_CYAN, length=20, thickness=2)

    title = font.render("NEW CAREER // PILOT PROFILE REGISTRATION", True, config.HUD_WHITE)
    sub = small_font.render("CHOOSE YOUR PILOT PORTRAIT [LEFT/RIGHT or 1-6] & TYPE YOUR CALLSIGN", True, config.HUD_CYAN)
    surface.blit(title, (bx + 24, by + 16))
    surface.blit(sub, (bx + 24, by + 42))
    pygame.draw.line(surface, config.HUD_DIM, (bx + 20, by + 66), (bx + box_w - 20, by + 66), 1)

    # 2x3 grid of portraits
    card_w = min(180, (box_w - 96) // 3)
    card_h = int(card_w * 0.90)
    gap_x = (box_w - 48 - card_w * 3) // 2
    start_x = bx + 24
    start_y = by + 78

    for idx, entry in enumerate(PILOT_ROSTER):
        row = idx // 3
        col = idx % 3
        px = start_x + col * (card_w + gap_x)
        py = start_y + row * (card_h + 18)
        c_rect = pygame.Rect(px, py, card_w, card_h)

        p_surf = assets.get_portrait(entry["id"], (card_w, card_h)) if assets else None
        if p_surf is not None:
            surface.blit(p_surf, c_rect.topleft)
        else:
            pygame.draw.rect(surface, (10, 24, 32), c_rect)
            lbl = small_font.render(f"[{idx+1}] {entry['default_callsign']}", True, config.HUD_PRIMARY)
            surface.blit(lbl, (c_rect.centerx - lbl.get_width() // 2, c_rect.centery - 8))

        if idx == selected_idx:
            pygame.draw.rect(surface, config.HUD_AMBER, c_rect.inflate(6, 6), 3)
        else:
            pygame.draw.rect(surface, config.HUD_DIM, c_rect, 1)

    # Callsign input box
    inp_y = by + box_h - 88
    pygame.draw.line(surface, config.HUD_DIM, (bx + 20, inp_y - 10), (bx + box_w - 20, inp_y - 10), 1)
    lbl = font.render("CALLSIGN:", True, config.HUD_AMBER)
    surface.blit(lbl, (bx + 26, inp_y + 4))

    field_rect = pygame.Rect(bx + 150, inp_y, 260, 30)
    pygame.draw.rect(surface, (10, 26, 36), field_rect)
    pygame.draw.rect(surface, config.HUD_CYAN, field_rect, 2)
    val_surf = font.render(f"{name_buf}_", True, config.HUD_WHITE)
    surface.blit(val_surf, (field_rect.left + 10, field_rect.top + 4))

    hint = small_font.render("[ENTER] CONFIRM & LAUNCH   |   [ESC] BACK", True, config.HUD_PRIMARY)
    surface.blit(hint, (bx + 26, by + box_h - 36))


def draw_victory_overlay(surface, font, small_font, player, rank_info, mission_mgr, width, height, assets=None):
    cx, cy = width // 2, height // 2
    if assets is not None:
        bg = assets.get_title_backdrop(0, (width, height))
        if bg is not None:
            surface.blit(bg, (0, 0))
    dim = pygame.Surface((width, height), pygame.SRCALPHA)
    dim.fill((3, 10, 16, 210))
    surface.blit(dim, (0, 0))

    box_w = min(720, width - 40)
    box_h = 440
    bx, by = cx - box_w // 2, cy - box_h // 2
    rect = pygame.Rect(bx, by, box_w, box_h)

    panel = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
    panel.fill((6, 16, 24, 245))
    surface.blit(panel, (bx, by))
    pygame.draw.rect(surface, config.HUD_DIM, rect, 1)
    _draw_corner_brackets(surface, rect, config.HUD_AMBER, length=22, thickness=2)

    title_font = pygame.font.SysFont("monospace", 28 if width > 800 else 22, bold=True)
    t_surf = title_font.render("SOL VECTOR // CAMPAIGN COMPLETE", True, config.HUD_AMBER)
    surface.blit(t_surf, (cx - t_surf.get_width() // 2, by + 22))
    sub = small_font.render(f"SOLAR CONFEDERATION COMMENDATION  //  {config.ERA_YEAR}", True, config.HUD_CYAN)
    surface.blit(sub, (cx - sub.get_width() // 2, by + 58))
    pygame.draw.line(surface, config.HUD_DIM, (bx + 24, by + 84), (bx + box_w - 24, by + 84), 1)

    # Pilot portrait on the left
    p_rect = pygame.Rect(bx + 28, by + 102, 180, 162)
    p_surf = assets.get_portrait(getattr(player, "portrait_id", "p01_valkyrie"), (p_rect.width, p_rect.height)) if assets else None
    if p_surf is not None:
        surface.blit(p_surf, p_rect.topleft)
        pygame.draw.rect(surface, config.HUD_AMBER, p_rect, 2)
    else:
        pygame.draw.rect(surface, (10, 24, 34), p_rect)
        pygame.draw.rect(surface, config.HUD_AMBER, p_rect, 2)

    # Career stats on the right
    sx = p_rect.right + 26
    sy = by + 104
    r_name = rank_info["rank"] if rank_info else "SOL VECTOR ACE"
    r_score = rank_info["score"] if rank_info else 0
    stats_lines = [
        (f"PILOT CALLSIGN : {getattr(player, 'pilot_name', 'VALKYRIE')}", config.HUD_WHITE),
        (f"FINAL RANK     : {r_name}", config.HUD_AMBER),
        (f"CAREER SCORE   : {r_score} PTS", config.HUD_CYAN),
        (f"HOSTILES DOWN  : {player.kills}", config.HUD_PRIMARY),
        (f"TRADES CLOSED  : {getattr(player, 'trades_completed', 0)}", config.HUD_PRIMARY),
        (f"SIDE CONTRACTS : {mission_mgr.side_completed_count if mission_mgr else 0}", config.HUD_PRIMARY),
        (f"CREDITS EARNED : {player.credits} CR", config.HUD_AMBER),
    ]
    for txt, col in stats_lines:
        surface.blit(small_font.render(txt, True, col), (sx, sy))
        sy += 24

    msg_lines = [
        "The Syndicate Command Frigate CS-TYPHON has been neutralized above Europa.",
        "The Helios Transit Network is open from Luna to the Jovian ice rings.",
        "You may continue flying free-roam trading & local contracts across Sol.",
    ]
    my = by + 292
    for ml in msg_lines:
        ms = small_font.render(ml, True, config.HUD_PRIMARY)
        surface.blit(ms, (cx - ms.get_width() // 2, my))
        my += 22

    pygame.draw.line(surface, config.HUD_DIM, (bx + 24, by + box_h - 52), (bx + box_w - 24, by + box_h - 52), 1)
    foot = font.render("[ENTER / SPACE] CONTINUE IN SOL SYSTEM", True, config.HUD_WHITE)
    surface.blit(foot, (cx - foot.get_width() // 2, by + box_h - 36))
