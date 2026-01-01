# ui.py
import pygame
import settings as S
import state as ST

# --- Simulate button rect/state ---
SIM_BTN_W, SIM_BTN_H = 220, 52
SIM_BTN_MARGIN = 12
sim_btn_rect = pygame.Rect(
    S.PLAY_X1 - SIM_BTN_MARGIN - SIM_BTN_W,
    S.HEIGHT  - SIM_BTN_MARGIN - SIM_BTN_H,
    SIM_BTN_W, SIM_BTN_H
)
sim_btn_hover = False

def team_abbrev(name: str) -> str:
    parts = name.replace("-", " ").split()
    if len(parts) >= 2:
        abbr = "".join(p[0] for p in parts)[:3]
    else:
        abbr = name[:3]
    return abbr.upper()

def draw_arrow(surface, x, y, up=True, size=12, color=S.WHITE):
    if up:   pts = [(x, y+size), (x+size, y+size), (x+size/2, y)]
    else:    pts = [(x, y), (x+size, y), (x+size/2, y+size)]
    pygame.draw.polygon(surface, color, pts)

def draw_scorebug(surface):
    bug_w, bug_h = 280, 76
    bug_x, bug_y = S.PLAY_X0 + 12, S.HEIGHT - bug_h - 12
    bug_rect = pygame.Rect(bug_x, bug_y, bug_w, bug_h)

    pygame.draw.rect(surface, S.BUG_BG, bug_rect, border_radius=10)
    pygame.draw.rect(surface, S.BUG_BORDER, bug_rect, width=2, border_radius=10)

    arrow_x = bug_rect.x + 12
    arrow_y = bug_rect.y + 12
    draw_arrow(surface, arrow_x, arrow_y, up=ST.top_half_inning, size=16, color=S.WHITE)

    inning_surf = S.TITLE_FONT.render(str(ST.inning), True, S.TEXT_PRIMARY)
    surface.blit(inning_surf, (arrow_x + 24, bug_rect.y + 8))

    away_abbr = team_abbrev(ST.away_team)
    home_abbr = team_abbrev(ST.home_team)
    score_text = f"{away_abbr} {ST.away_score}  -  {home_abbr} {ST.home_score}"
    score_surf = S.TITLE_FONT.render(score_text, True, S.TEXT_PRIMARY)
    sx = bug_rect.x + (bug_rect.w - score_surf.get_width()) // 2
    sy = bug_rect.y + 8
    surface.blit(score_surf, (sx, sy))

    outs_label = S.SMALL_FONT.render("OUTS", True, S.TEXT_MUTED)
    surface.blit(outs_label, (bug_rect.x + 12, bug_rect.y + 46))

    dot_r = 8
    d1_x = bug_rect.x + 70
    d2_x = bug_rect.x + 98
    d_y  = bug_rect.y + 54
    c1 = S.OUT_RED if ST.outs >= 1 else S.WHITE
    c2 = S.OUT_RED if ST.outs >= 2 else S.WHITE
    pygame.draw.circle(surface, c1, (d1_x, d_y), dot_r)
    pygame.draw.circle(surface, c2, (d2_x, d_y), dot_r)

def format_notables(stats_dict, player_label: str) -> str:
    s = stats_dict.get(player_label, {})
    parts = []
    if s.get('2B',0):  parts.append(f"{s['2B']} 2B")
    if s.get('3B',0):  parts.append(f"{s['3B']} 3B")
    if s.get('HR',0):  parts.append(f"{s['HR']} HR")
    if s.get('R',0):   parts.append(f"{s['R']} R")
    if s.get('RBI',0): parts.append(f"{s['RBI']} RBI")
    return "  ".join(parts) if parts else "—"

def draw_lineup_panel(rect, team_name, lineup, pitcher, stats_dict, highlight_label=None):
    screen = pygame.display.get_surface()
    pygame.draw.rect(screen, S.UI_BG, rect)

    pad = 14
    card = pygame.Rect(rect.x + pad, rect.y + pad, rect.w - 2*pad, rect.h - 2*pad)
    pygame.draw.rect(screen, S.UI_CARD, card, border_radius=12)
    pygame.draw.rect(screen, S.UI_ACCENT, card, width=2, border_radius=12)

    title_surf = S.TITLE_FONT.render(team_name, True, S.TEXT_PRIMARY)
    screen.blit(title_surf, (card.x + 12, card.y + 10))

    y = card.y + 44
    line_h = 48
    row_pad_x = 8
    row_w = card.w - 24

    for item in lineup:
        if highlight_label == item and not ST.game_over:
            hl_rect = pygame.Rect(card.x + 12, y - 4, row_w, line_h)
            pygame.draw.rect(screen, (50, 80, 120), hl_rect, border_radius=8)
            pygame.draw.rect(screen, S.UI_ACCENT, hl_rect, width=2, border_radius=8)

        name_surf = S.SMALL_FONT.render(item, True, S.TEXT_PRIMARY)
        screen.blit(name_surf, (card.x + 12 + row_pad_x, y))

        st = stats_dict.get(item, {'h':0,'ab':0})
        stat_text = f"{st.get('h',0)}-{st.get('ab',0)}"
        stat_surf = S.SMALL_FONT.render(stat_text, True, S.TEXT_MUTED)
        sx = card.right - 12 - stat_surf.get_width()
        screen.blit(stat_surf, (sx, y))

        notes = format_notables(stats_dict, item)
        notes_surf = S.SMALL_FONT.render(notes, True, S.TEXT_MUTED)
        screen.blit(notes_surf, (card.x + 18, y + 18))

        y += line_h

    # Pitcher box
    box_h = 56
    box = pygame.Rect(card.x + 10, card.bottom - box_h - 12, card.w - 20, box_h)
    pygame.draw.rect(screen, (20, 20, 24), box, border_radius=10)
    pygame.draw.rect(screen, S.UI_ACCENT, box, width=2, border_radius=10)
    label = S.LABEL_FONT.render("Current Pitcher", True, S.TEXT_MUTED)
    name  = S.LABEL_FONT.render(pitcher, True, S.TEXT_PRIMARY)
    screen.blit(label, (box.x + 10, box.y + 6))
    screen.blit(name,  (box.x + 10, box.y + 28))

def draw_ui():
    left_rect  = pygame.Rect(0, 0, S.PANEL_WIDTH, S.HEIGHT)
    right_rect = pygame.Rect(S.WIDTH - S.PANEL_WIDTH, 0, S.PANEL_WIDTH, S.HEIGHT)

    away_hl = ST.away_lineup[ST.away_batter_idx] if ST.top_half_inning and not ST.game_over else None
    home_hl = ST.home_lineup[ST.home_batter_idx] if (not ST.top_half_inning) and not ST.game_over else None

    draw_lineup_panel(left_rect,  ST.away_team, ST.away_lineup, ST.away_pitcher, ST.away_stats, highlight_label=away_hl)
    draw_lineup_panel(right_rect, ST.home_team, ST.home_lineup, ST.home_pitcher, ST.home_stats, highlight_label=home_hl)

def draw_name_tag(surface, text, pos, pad=4):
    if not text:
        return
    txt_surf = S.SMALL_FONT.render(text, True, S.TEXT_PRIMARY)
    w, h = txt_surf.get_width(), txt_surf.get_height()
    bg = pygame.Surface((w + 2*pad, h + 2*pad), pygame.SRCALPHA)
    pygame.draw.rect(bg, (0, 0, 0, 140), bg.get_rect(), border_radius=6)
    surface.blit(bg, (int(pos[0]), int(pos[1])))
    surface.blit(txt_surf, (int(pos[0]) + pad, int(pos[1]) + pad))

def draw_player_labels(surface):
    if not ST.game_over and ST.current_batter_label:
        draw_name_tag(surface, ST.current_batter_label, (ST.home_plate[0] + 14, ST.home_plate[1] + 18))
    if ST.runner_names[0]:
        draw_name_tag(surface, ST.runner_names[0], (ST.first_base[0] + 16, ST.first_base[1] - 14))
    if ST.runner_names[1]:
        draw_name_tag(surface, ST.runner_names[1], (ST.second_base[0] - 14, ST.second_base[1] - 32))
    if ST.runner_names[2]:
        draw_name_tag(surface, ST.runner_names[2], (ST.third_base[0] - 100, ST.third_base[1] - 14))

def draw_last_play(surface):
    # matches your latest: wider and shifted a bit right
    CARD_BG = (28, 28, 32)
    CARD_BORDER = (80, 80, 90)
    pad = 12
    w = 350; h = 48
    x = S.PLAY_X0 + (S.FIELD_AREA_WIDTH - w) // 2 + 25
    y = S.HEIGHT - h - 12
    rect = pygame.Rect(x, y, w, h)
    pygame.draw.rect(surface, CARD_BG, rect, border_radius=10)
    pygame.draw.rect(surface, CARD_BORDER, rect, width=2, border_radius=10)
    txt = S.LABEL_FONT.render(ST.last_play_text, True, S.TEXT_PRIMARY)
    surface.blit(txt, (rect.x + pad, rect.y + (h - txt.get_height()) // 2))

def final_line():
    home_abbr = team_abbrev(ST.home_team)
    away_abbr = team_abbrev(ST.away_team)
    return f"FINAL — {home_abbr} {ST.home_score}, {away_abbr} {ST.away_score}"

def draw_winner_banner(surface):
    if not ST.game_over or ST.winner is None:
        return
    overlay_height = 80
    overlay_width  = 200
    overlay = pygame.Surface((overlay_width, overlay_height), pygame.SRCALPHA)
    orect = overlay.get_rect()
    orect.centerx = (S.PLAY_X0 + S.PLAY_X1) // 2
    orect.centery = ST.center_y - 240

    pygame.draw.rect(overlay, (0,0,0,160), overlay.get_rect(), border_radius=18)
    pygame.draw.rect(overlay, (255,255,255,200), overlay.get_rect(), width=2, border_radius=18)

    headline = f"{ST.winner.upper()} WIN!"
    head_surf = S.TITLE_FONT.render(headline, True, (255,255,255))
    overlay.blit(head_surf, ((overlay_width - head_surf.get_width()) // 2, 18))

    fin = final_line()
    fin_surf = S.LABEL_FONT.render(fin, True, (255,255,255))
    overlay.blit(fin_surf, ((overlay_width - fin_surf.get_width()) // 2, 18 + head_surf.get_height() + 12))

    surface.blit(overlay, orect)

def draw_sim_button(surface):
    bg = S.BUTTON_BG_HOVER if sim_btn_hover and not ST.game_over else S.BUTTON_BG
    border_col = S.BUTTON_BORDER if not ST.game_over else (90, 90, 90)
    text_col = S.BUTTON_TEXT_COL if not ST.game_over else (150, 150, 150)

    pygame.draw.rect(surface, bg, sim_btn_rect, border_radius=10)
    pygame.draw.rect(surface, border_col, sim_btn_rect, width=2, border_radius=10)

    label_text = "Simulate At-Bat" if not ST.game_over else "Game Over"
    label = S.TITLE_FONT.render(label_text, True, text_col)
    lx = sim_btn_rect.x + (sim_btn_rect.w - label.get_width()) // 2
    ly = sim_btn_rect.y + (sim_btn_rect.h - label.get_height()) // 2
    surface.blit(label, (lx, ly))
