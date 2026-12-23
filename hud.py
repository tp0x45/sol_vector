# hud.py
import math
import pygame
import numpy as np
import config
from engine3d import project_point, project_local_point, clip_segment_near, normalize, compute_depth_color
from upgrades import UPGRADE_CATALOG, MAX_UPGRADE_LEVEL, get_next_upgrade_cost
from trade import COMMODITIES, get_sector_prices, total_cargo_tons

SECTOR_MAP_POS = {
    "LUNA": (0.14, 0.50),
    "MARS": (0.30, 0.36),
    "EROS": (0.46, 0.24),
    "CERES": (0.50, 0.52),
    "VESTA": (0.46, 0.78),
    "GANYMEDE": (0.72, 0.42),
    "EUROPA": (0.86, 0.62),
}


def draw_wireframe_entity(surface, cam_pos, cam_orient, entity, width, height, focal_length):
    world_verts = [entity.pos + entity.orient.local_to_world(v) for v in entity.mesh.vertices]
    local_verts = [cam_orient.world_to_local(wv - cam_pos) for wv in world_verts]

    dist = float(np.linalg.norm(entity.pos - cam_pos))
    color = config.HUD_WHITE if entity.hit_flash > 0.0 else compute_depth_color(entity.color, dist)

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

            pygame.draw.line(surface, color, (pa[0], pa[1]), (pb[0], pb[1]), 1)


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
                col = config.HUD_AMBER
            elif p.owner == "player":
                col = config.HUD_WHITE
            elif p.owner == "friendly":
                col = config.HUD_CYAN
            else:
                col = config.HUD_RED
            pygame.draw.line(surface, col, (p1[0], p1[1]), (p2[0], p2[1]), 2 if p.is_torpedo else 1)


def draw_sparks(surface, sparks, cam_pos, cam_orient, width, height, focal_length):
    for s in sparks:
        p1 = project_point(cam_pos, cam_orient, s.pos, width, height, focal_length)
        tail = s.pos - s.vel * 0.04
        p2 = project_point(cam_pos, cam_orient, tail, width, height, focal_length)
        if p1 and p2:
            pygame.draw.line(surface, s.color, (p1[0], p1[1]), (p2[0], p2[1]), 1)


def draw_title_screen(surface, font, small_font, has_save, width, height, mouse_invert_y):
    cx, cy = width // 2, height // 2
    box_w = min(640, width - 60)
    box_h = 330
    bx, by = cx - box_w // 2, cy - box_h // 2

    panel = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
    panel.fill((4, 12, 18, 205))
    surface.blit(panel, (bx, by))
    pygame.draw.rect(surface, config.HUD_PRIMARY, (bx, by, box_w, box_h), 2)

    title_font = pygame.font.SysFont("monospace", 38 if width > 800 else 30, bold=True)
    t_surf = title_font.render("SOL VECTOR", True, config.HUD_PRIMARY)
    surface.blit(t_surf, (cx - t_surf.get_width() // 2, by + 26))

    sub = small_font.render(f"ORBITAL COMBAT & NAVIGATION SIM  //  v{config.VERSION}  //  2314 AD", True, config.HUD_CYAN)
    surface.blit(sub, (cx - sub.get_width() // 2, by + 76))
    pygame.draw.line(surface, config.HUD_DIM, (bx + 28, by + 106), (bx + box_w - 28, by + 106), 1)

    launch_lbl = "[ENTER] CONTINUE SAVED CAREER" if has_save else "[ENTER] LAUNCH INTO CERES ORBIT"
    inv_lbl = "INVERTED (FLIGHT SIM)" if mouse_invert_y else "CURSOR-FOLLOW (INTUITIVE)"
    rows = [
        (launch_lbl, config.HUD_WHITE, font),
        ("[N] START NEW CAREER (RESETS SAVE)", config.HUD_AMBER if has_save else config.HUD_DIM, small_font),
        (f"[F4] MOUSE Y-AXIS: {inv_lbl}", config.HUD_PRIMARY, small_font),
        (f"[F11] RESOLUTION: {width}x{height}", config.HUD_PRIMARY, small_font),
        ("[ESC] QUIT", config.HUD_DIM, small_font),
    ]
    y = by + 128
    for txt, col, fnt in rows:
        s = fnt.render(txt, True, col)
        surface.blit(s, (cx - s.get_width() // 2, y))
        y += 36

    foot = small_font.render("F1: MANUAL  |  F3: MOUSE FLIGHT  |  G: SOL MAP", True, config.HUD_DIM)
    surface.blit(foot, (cx - foot.get_width() // 2, by + box_h - 26))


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
            plot_blip(p.pos, config.HUD_AMBER, size=2)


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
    mouse_flight=False, mouse_invert_y=False,
):
    cx, cy = width // 2, height // 2

    gimbal_r = int(focal_length * math.tan(math.radians(config.PLAYER_LASER_GIMBAL_DEG)))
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
        f"SECTOR: {sector_info['name']}",
        f"VEL : {speed:04d} m/s{ab_tag}",
        f"THR : {int(player.throttle * 100):03d}%{mf_tag}",
        f"TORP: {player.torpedoes}/{player.max_torpedoes}  HOLD: {cargo_used}/{player.cargo_capacity}t  CR: {player.credits}",
    ]
    if active_mission:
        req = active_mission["kills_required"]
        if mission_failed:
            status_str = "FAILED (DOCK TO CLEAR)"
        elif mission_progress >= req:
            status_str = "DOCK TO CLAIM"
        elif active_mission.get("kind") == "escort":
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
        "[F3] MOUSE  [F4] INV-Y",
        "[N] NAV  [C] AUTO  [X] MATCH",
        "[T] TGT [SPC] FIRE [M] TORP",
    ]
    for i, line in enumerate(help_lines):
        surf = small_font.render(line, True, config.HUD_PRIMARY)
        surface.blit(surf, (width - surf.get_width() - 18, height - 92 + i * 20))

    draw_elite_radar(surface, player, entities, projectiles, width, height)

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
    pygame.draw.rect(surface, (6, 14, 20), (bx, by, box_w, box_h))
    pygame.draw.rect(surface, config.HUD_CYAN, (bx, by, box_w, box_h), 2)

    title = font.render("SOL SYSTEM ORBITAL TRANSIT CHART // 2314 AD", True, config.HUD_WHITE)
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
        leg = "NO ACTIVE CONTRACT — DOCK AT ANY STATION AND OPEN [ MISSIONS ] TAB"
        leg_col = config.HUD_DIM
    surface.blit(small_font.render(leg, True, leg_col), (bx + 24, by + box_h - 38))


def draw_pause_help_overlay(surface, font, small_font, sector_id, sector_info, width, height):
    overlay = pygame.Surface((width, height), pygame.SRCALPHA)
    overlay.fill((4, 10, 16, 215))
    surface.blit(overlay, (0, 0))

    box_w = min(740, width - 40)
    box_h = min(540, height - 40)
    bx = (width - box_w) // 2
    by = (height - box_h) // 2
    pygame.draw.rect(surface, (8, 18, 24), (bx, by, box_w, box_h))
    pygame.draw.rect(surface, config.HUD_PRIMARY, (bx, by, box_w, box_h), 2)

    lines = [
        ("SIMULATION PAUSED // TACTICAL FLIGHT MANUAL", config.HUD_WHITE, font),
        (f"CURRENT SECTOR: {sector_info['name']}  |  THREAT: {sector_info['threat']}", config.HUD_CYAN, small_font),
        ("----------------------------------------------------------------------", config.HUD_DIM, small_font),
        ("FLIGHT & PROPULSION (KEYBOARD, NUMPAD OR [F3] MOUSE FLIGHT):", config.HUD_AMBER, small_font),
        ("  [W / S] or [Up / Down] or [KP8 / KP2]    : Pitch Nose Up / Down", config.HUD_PRIMARY, small_font),
        ("  [A / D] or [Left / Right] or [KP4 / KP6] : Roll Left / Right", config.HUD_PRIMARY, small_font),
        ("  [Q / E] or [KP7 / KP9]                   : Yaw Left / Right", config.HUD_PRIMARY, small_font),
        ("  [R / F] or [KP+ / KP-] or [Mouse Wheel]  : Throttle Up / Down", config.HUD_PRIMARY, small_font),
        ("  [F3] : Mouse Flight (Cursor-Follow)   [F4] : Toggle Mouse Invert-Y", config.HUD_PRIMARY, small_font),
        ("", config.HUD_WHITE, small_font),
        ("NAVIGATION, MAP & STATION TERMINAL:", config.HUD_AMBER, small_font),
        ("  [G / F2] : Sol System Transit Map   [N] : Waypoints   [C] : Auto-Pilot", config.HUD_CYAN, small_font),
        ("  [J] : Engage Transit Burn when within 260m of a Transit Gate", config.HUD_CYAN, small_font),
        ("  * Docked [TAB]: SERVICES <-> OUTFITTING <-> MARKET <-> MISSIONS", config.HUD_WHITE, small_font),
        ("  * Missions: [1] Campaign Operation   |   [2] Local Escort/Bounty", config.HUD_WHITE, small_font),
        ("", config.HUD_WHITE, small_font),
        ("WEAPONS & UTILITY (GIMBAL ASSIST INSIDE INNER RING):", config.HUD_AMBER, small_font),
        ("  [T] : Cycle Targets   [SPACE / KP0 / LMB] : Gimbaled Pulse Lasers", config.HUD_PRIMARY, small_font),
        ("  [M / KP. / RMB] : Guided Torpedo   [X] : Match Spd  [SHIFT] : Fine", config.HUD_PRIMARY, small_font),
        ("  [F11] : Cycle Resolution   [P] : Spawn Wave   [ESC] : Quit", config.HUD_PRIMARY, small_font),
        ("", config.HUD_WHITE, small_font),
        ("PRESS [F1] TO RESUME FLIGHT", config.HUD_WHITE, font),
    ]

    for i, (txt, col, fnt) in enumerate(lines):
        if txt:
            s = fnt.render(txt, True, col)
            surface.blit(s, (bx + 24, by + 18 + i * 21))


def draw_docked_overlay(
    surface, font, small_font, player, sector_id, sector_info, width, height,
    dock_tab="services", dock_msg="", mission_mgr=None,
):
    box_w = min(740, width - 40)
    box_h = min(500, height - 30)
    bx, by = (width - box_w) // 2, (height - box_h) // 2
    pygame.draw.rect(surface, (8, 16, 22), (bx, by, box_w, box_h))
    pygame.draw.rect(surface, config.HUD_CYAN, (bx, by, box_w, box_h), 2)

    title = font.render(f"{sector_info['station'].upper()} // STATION TERMINAL", True, config.HUD_CYAN)
    surface.blit(title, (bx + 24, by + 16))

    tabs = [
        ("services", "SERVICES", 24),
        ("outfitting", "OUTFITTING", 142),
        ("market", "MARKET", 282),
        ("missions", "MISSIONS", 392),
    ]
    for tid, label, offset_x in tabs:
        col = config.HUD_WHITE if dock_tab == tid else config.HUD_DIM
        txt = f"[ {label} ]" if dock_tab == tid else f"  {label}  "
        surface.blit(small_font.render(txt, True, col), (bx + offset_x, by + 44))
    surface.blit(small_font.render("([TAB])", True, config.HUD_AMBER), (bx + 525, by + 44))

    pygame.draw.line(surface, config.HUD_DIM, (bx + 20, by + 68), (bx + box_w - 20, by + 68), 1)

    used = total_cargo_tons(player.cargo)
    status_1 = f"CREDITS: {player.credits} CR   |   KILLS: {player.kills}   |   CARGO: {used}/{player.cargo_capacity}t"
    status_2 = f"HULL: {int(player.hull)}/{int(player.max_hull)}   |   SHLD: {int(player.shield)}/{int(player.max_shield)}   |   MASS: {int(player.fuel)}%   |   TORP: {player.torpedoes}/{player.max_torpedoes}"
    surface.blit(small_font.render(status_1, True, config.HUD_WHITE), (bx + 24, by + 76))
    surface.blit(small_font.render(status_2, True, config.HUD_PRIMARY), (bx + 24, by + 98))

    pygame.draw.line(surface, config.HUD_DIM, (bx + 20, by + 122), (bx + box_w - 20, by + 122), 1)

    y = by + 134
    if dock_tab == "services":
        rows = [
            ("[1] REFUEL REACTION MASS TO 100%", "50 CR", config.HUD_PRIMARY),
            ("[2] REPAIR HULL PLATING TO 100%", "100 CR", config.HUD_PRIMARY),
            (f"[3] REARM GUIDED TORPEDOES (+2, MAX {player.max_torpedoes})", "150 CR", config.HUD_PRIMARY),
            ("[S] SAVE PILOT PROFILE (save.json)", "AUTO-SAVED", config.HUD_CYAN),
        ]
        for left_txt, right_txt, col in rows:
            s_l = small_font.render(left_txt, True, col)
            s_r = small_font.render(right_txt, True, config.HUD_AMBER)
            surface.blit(s_l, (bx + 24, y))
            surface.blit(s_r, (bx + box_w - s_r.get_width() - 24, y))
            y += 32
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
            surface.blit(small_font.render(line_top, True, col), (bx + 24, y))
            c_surf = small_font.render(cost_txt, True, config.HUD_AMBER if cost is not None else config.HUD_CYAN)
            surface.blit(c_surf, (bx + box_w - c_surf.get_width() - 24, y))

            desc_surf = small_font.render(f"    {item['desc']}", True, config.HUD_DIM)
            surface.blit(desc_surf, (bx + 24, y + 17))
            y += 42
    elif dock_tab == "market":
        prices = get_sector_prices(sector_id)
        hdr = small_font.render("COMMODITY EXCHANGE  |  [1-4] BUY 1t   |   [5-8] SELL 1t", True, config.HUD_AMBER)
        surface.blit(hdr, (bx + 24, y))
        y += 30
        for idx, item in enumerate(COMMODITIES, start=1):
            k = item["key"]
            price = prices[k]
            held = player.cargo.get(k, 0)
            sell_key = idx + 4
            row_l = f"[{idx}] BUY / [{sell_key}] SELL  {item['name']:<14}  IN HOLD: {held}t"
            row_r = f"{price:3d} CR/t"
            col = config.HUD_PRIMARY if player.credits >= price else config.HUD_DIM
            surface.blit(small_font.render(row_l, True, col), (bx + 24, y))
            r_surf = small_font.render(row_r, True, config.HUD_CYAN)
            surface.blit(r_surf, (bx + box_w - r_surf.get_width() - 24, y))
            y += 34
        tip = small_font.render("TIP: Buy Ice/He-3 in Jovian moons; sell at Luna/Mars for high profit.", True, config.HUD_DIM)
        surface.blit(tip, (bx + 24, y + 10))
    else:
        active = mission_mgr.get_active_mission() if mission_mgr else None
        if active:
            prog = mission_mgr.progress
            req = active["kills_required"]
            done = prog >= req
            failed = mission_mgr.failed
            header = f"ACTIVE [{active['act']}]: {active['title']}"
            surface.blit(small_font.render(header, True, config.HUD_RED if failed else config.HUD_AMBER), (bx + 24, y))
            y += 24
            status_txt = "FAILED" if failed else (f"{prog}/{req} COMPLETE" if done else f"{prog}/{req}")
            meta = f"SECTOR: {active['sector']}   |   STATUS: {status_txt}   |   REWARD: {active['reward']} CR"
            surface.blit(small_font.render(meta, True, config.HUD_CYAN), (bx + 24, y))
            y += 26
            for line in active["briefing"]:
                surface.blit(small_font.render(line, True, config.HUD_PRIMARY), (bx + 24, y))
                y += 21
            y += 14
            if failed:
                surface.blit(small_font.render("[1] CLEAR FAILED CONTRACT FROM LOG", True, config.HUD_RED), (bx + 24, y))
            elif done:
                surface.blit(small_font.render("[1] CLAIM CONTRACT REWARD & DEBRIEF", True, config.HUD_WHITE), (bx + 24, y))
            else:
                surface.blit(small_font.render("[2] ABORT ACTIVE CONTRACT", True, config.HUD_RED), (bx + 24, y))
        else:
            nxt = mission_mgr.get_next_available_mission() if mission_mgr else None
            side = mission_mgr.get_local_side_contract(sector_id) if mission_mgr else None
            if nxt:
                surface.blit(small_font.render(f"[1] CAMPAIGN [{nxt['act']}]: {nxt['title']} ({nxt['sector']}) — {nxt['reward']} CR", True, config.HUD_CYAN), (bx + 24, y))
                y += 22
                for line in nxt["briefing"][:2]:
                    surface.blit(small_font.render(f"    {line}", True, config.HUD_PRIMARY), (bx + 24, y))
                    y += 19
                y += 14
            else:
                surface.blit(small_font.render("ALL 4 CAMPAIGN ACTS COMPLETED! SOL SYSTEM IS SECURE.", True, config.HUD_CYAN), (bx + 24, y))
                y += 28

            if side:
                surface.blit(small_font.render(f"[2] LOCAL [{side['act']}]: {side['title']} — {side['reward']} CR", True, config.HUD_AMBER), (bx + 24, y))
                y += 22
                for line in side["briefing"][:2]:
                    surface.blit(small_font.render(f"    {line}", True, config.HUD_PRIMARY), (bx + 24, y))
                    y += 19

    if dock_msg:
        m_surf = small_font.render(f"> {dock_msg}", True, config.HUD_AMBER)
        surface.blit(m_surf, (bx + 24, by + box_h - 62))

    launch_surf = font.render("[ENTER] LAUNCH BACK INTO ORBIT", True, config.HUD_CYAN)
    surface.blit(launch_surf, (bx + 24, by + box_h - 34))
