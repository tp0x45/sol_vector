# hud.py
import math
import pygame
import numpy as np
import config
from engine3d import project_point, project_local_point, clip_segment_near, normalize
from upgrades import UPGRADE_CATALOG, MAX_UPGRADE_LEVEL, get_next_upgrade_cost


def draw_wireframe_entity(surface, cam_pos, cam_orient, entity, width, height, focal_length):
    world_verts = [entity.pos + entity.orient.local_to_world(v) for v in entity.mesh.vertices]
    local_verts = [cam_orient.world_to_local(wv - cam_pos) for wv in world_verts]

    color = config.HUD_WHITE if entity.hit_flash > 0.0 else entity.color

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
            col = config.HUD_WHITE if p.owner == "player" else config.HUD_RED
            if p.is_torpedo:
                col = config.HUD_AMBER
            pygame.draw.line(surface, col, (p1[0], p1[1]), (p2[0], p2[1]), 2 if p.is_torpedo else 1)


def draw_sparks(surface, sparks, cam_pos, cam_orient, width, height, focal_length):
    for s in sparks:
        p1 = project_point(cam_pos, cam_orient, s.pos, width, height, focal_length)
        tail = s.pos - s.vel * 0.04
        p2 = project_point(cam_pos, cam_orient, tail, width, height, focal_length)
        if p1 and p2:
            pygame.draw.line(surface, s.color, (p1[0], p1[1]), (p2[0], p2[1]), 1)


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
            sz = 4 if ent.kind in ("station", "gate") else 3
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


def draw_hud(surface, font, small_font, player, entities, projectiles, sector_info, width, height, focal_length, msg_banner="", hit_marker_timer=0.0):
    cx, cy = width // 2, height // 2

    gimbal_r = int(focal_length * math.tan(math.radians(config.PLAYER_LASER_GIMBAL_DEG)))
    pygame.draw.circle(surface, (28, 70, 52), (cx, cy), gimbal_r, 1)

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
        if tgt.kind == "enemy":
            t_lines.append(f"HULL: {int((tgt.hull / tgt.max_hull) * 100)}%")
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
    left_lines = [
        f"SECTOR: {sector_info['name']}",
        f"VEL : {speed:04d} m/s{ab_tag}",
        f"THR : {int(player.throttle * 100):03d}%",
        f"TORP: {player.torpedoes}/{player.max_torpedoes}   CR: {player.credits}",
    ]
    for i, line in enumerate(left_lines):
        surf = small_font.render(line, True, config.HUD_WHITE if i == 0 else config.HUD_PRIMARY)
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
        "[F1] HELP   [N] NAV-COMP",
        "[C] AUTO    [X] MATCH SPD",
        "[T] TGT  [SPC] FIRE  [M] TORP",
        "[J] JUMP    [F11] RES",
    ]
    for i, line in enumerate(help_lines):
        surf = small_font.render(line, True, config.HUD_PRIMARY)
        surface.blit(surf, (width - surf.get_width() - 18, height - 92 + i * 20))

    draw_elite_radar(surface, player, entities, projectiles, width, height)

    if msg_banner:
        b_surf = font.render(msg_banner, True, config.HUD_CYAN)
        surface.blit(b_surf, (cx - b_surf.get_width() // 2, 64))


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
        ("FLIGHT & PROPULSION (KEYBOARD OR NUMERIC KEYPAD):", config.HUD_AMBER, small_font),
        ("  [W / S] or [Up / Down] or [KP8 / KP2]    : Pitch Nose Up / Down", config.HUD_PRIMARY, small_font),
        ("  [A / D] or [Left / Right] or [KP4 / KP6] : Roll Left / Right", config.HUD_PRIMARY, small_font),
        ("  [Q / E] or [KP7 / KP9]                   : Yaw Left / Right", config.HUD_PRIMARY, small_font),
        ("  [R / F] or [KP+ / KP-] or [KP5]          : Throttle Up / Down", config.HUD_PRIMARY, small_font),
        ("  [X] : Match Target Speed   [SHIFT] : Fine-Aim   [TAB] : Torch Boost", config.HUD_PRIMARY, small_font),
        ("", config.HUD_WHITE, small_font),
        ("NAVIGATION, DOCKING & OUTFITTING:", config.HUD_AMBER, small_font),
        ("  [N] : Cycle Waypoints (Station / Gates)   [C] : Nav Auto-Pilot", config.HUD_CYAN, small_font),
        ("  [J] : Engage Transit Burn when within 260m of a Transit Gate", config.HUD_CYAN, small_font),
        ("  * While Docked: Press [TAB] to switch SERVICES <-> OUTFITTING", config.HUD_WHITE, small_font),
        ("  * Progress auto-saves at stations and transit jumps (save.json)", config.HUD_WHITE, small_font),
        ("", config.HUD_WHITE, small_font),
        ("WEAPONS & UTILITY (GIMBAL ASSIST INSIDE INNER RING):", config.HUD_AMBER, small_font),
        ("  [T] : Cycle Combat/All Targets   [SPACE / KP0] : Gimbaled Lasers", config.HUD_PRIMARY, small_font),
        ("  [M / KP.] : Fire Guided Torpedo (Wait for Red Lock Ring)", config.HUD_PRIMARY, small_font),
        ("  [F11] : Cycle Resolution   [P] : Spawn Raiders   [ESC] : Quit", config.HUD_PRIMARY, small_font),
        ("", config.HUD_WHITE, small_font),
        ("PRESS [F1] TO RESUME FLIGHT", config.HUD_WHITE, font),
    ]

    for i, (txt, col, fnt) in enumerate(lines):
        if txt:
            s = fnt.render(txt, True, col)
            surface.blit(s, (bx + 24, by + 18 + i * 21))


def draw_docked_overlay(surface, font, small_font, player, sector_info, width, height, dock_tab="services", dock_msg=""):
    box_w = min(700, width - 40)
    box_h = min(460, height - 40)
    bx, by = (width - box_w) // 2, (height - box_h) // 2
    pygame.draw.rect(surface, (8, 16, 22), (bx, by, box_w, box_h))
    pygame.draw.rect(surface, config.HUD_CYAN, (bx, by, box_w, box_h), 2)

    title = font.render(f"{sector_info['station'].upper()} // STATION TERMINAL", True, config.HUD_CYAN)
    surface.blit(title, (bx + 24, by + 18))

    # Tabs header
    svc_col = config.HUD_WHITE if dock_tab == "services" else config.HUD_DIM
    out_col = config.HUD_WHITE if dock_tab == "outfitting" else config.HUD_DIM
    svc_lbl = "[ SERVICES ]" if dock_tab == "services" else "  SERVICES  "
    out_lbl = "[ OUTFITTING ]" if dock_tab == "outfitting" else "  OUTFITTING  "
    tab_line = small_font.render(f"{svc_lbl}    {out_lbl}        (PRESS [TAB] TO SWITCH)", True, config.HUD_AMBER)
    surface.blit(small_font.render(svc_lbl, True, svc_col), (bx + 24, by + 48))
    surface.blit(small_font.render(out_lbl, True, out_col), (bx + 150, by + 48))
    surface.blit(small_font.render("(PRESS [TAB] TO SWITCH)", True, config.HUD_AMBER), (bx + 310, by + 48))

    pygame.draw.line(surface, config.HUD_DIM, (bx + 20, by + 72), (bx + box_w - 20, by + 72), 1)

    status_1 = f"CREDITS: {player.credits} CR   |   KILLS: {player.kills}   |   MAX SPD: {int(player.max_speed)} m/s"
    status_2 = f"HULL: {int(player.hull)}/{int(player.max_hull)}   |   SHLD: {int(player.shield)}/{int(player.max_shield)}   |   MASS: {int(player.fuel)}%   |   TORP: {player.torpedoes}/{player.max_torpedoes}"
    surface.blit(small_font.render(status_1, True, config.HUD_WHITE), (bx + 24, by + 82))
    surface.blit(small_font.render(status_2, True, config.HUD_PRIMARY), (bx + 24, by + 104))

    pygame.draw.line(surface, config.HUD_DIM, (bx + 20, by + 130), (bx + box_w - 20, by + 130), 1)

    y = by + 144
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
    else:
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
            surface.blit(desc_surf, (bx + 24, y + 18))
            y += 44

    if dock_msg:
        m_surf = small_font.render(f"> {dock_msg}", True, config.HUD_AMBER)
        surface.blit(m_surf, (bx + 24, by + box_h - 66))

    launch_surf = font.render("[ENTER] LAUNCH BACK INTO ORBIT", True, config.HUD_CYAN)
    surface.blit(launch_surf, (bx + 24, by + box_h - 36))
