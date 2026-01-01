import pygame
import sys
import math
import random
from collections import defaultdict

pygame.init()

# ======= SCREEN & LAYOUT =======
FIELD_AREA_WIDTH = 900
PANEL_WIDTH = 230
WIDTH = FIELD_AREA_WIDTH + 2 * PANEL_WIDTH   # widen for sidebars
HEIGHT = 740
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Baseball Diamond")

# Field dimensions
FIELD_Y_OFFSET = 80  # move field down (tweak to taste)

# Middle play area bounds (so we can center the field there)
PLAY_X0 = PANEL_WIDTH
PLAY_X1 = PANEL_WIDTH + FIELD_AREA_WIDTH
PLAY_Y0 = 0
PLAY_Y1 = HEIGHT

center_x, center_y = WIDTH // 2, HEIGHT // 2 + 150 + FIELD_Y_OFFSET

# Colors
GREEN = (34, 139, 34)
WHITE = (255, 255, 255)
DIRT = (205, 133, 63)
FENCE_COLOR   = (0, 70, 160)
FENCE_WIDTH   = 20     # visual thickness of the fence
FENCE_GAP     = 180     # space between dirt arc and fence (inner edge)
FENCE_STEPS   = 120    # keep same as 'steps' for smoothness
POLE_COLOR    = (255, 255, 0)
POLE_WIDTH    = 6

# ======= COLORS =======
GREEN       = (34, 139, 34)
LIGHT_GREEN = (50, 180, 50)
WHITE       = (255, 255, 255)
DIRT        = (205, 133, 63)
WALL_BLUE   = (0, 70, 160)
UI_BG       = (18, 18, 18)
UI_CARD     = (28, 28, 32)
UI_ACCENT   = (0, 160, 255)
TEXT_PRIMARY= (235, 235, 235)
TEXT_MUTED  = (180, 180, 180)
YELLOW      = (255, 230, 0)
RUNNER_HL   = (255, 230, 0)  # yellow highlight when occupied
BASE_OUTLINE= (0, 0, 0)


# ======= FONTS =======
TITLE_FONT   = pygame.font.SysFont(None, 28)
LABEL_FONT   = pygame.font.SysFont(None, 22)
SMALL_FONT   = pygame.font.SysFont(None, 20)


# ======= SCOREBUG STATE & COLORS =======
inning = 1          # 1..9+
top_half_inning = True     # True = Top (▲), False = Bottom (▼)
outs = 0            # 0..2
away_score = 0
home_score = 0

game_over = False
winner = None  # "Home" or "Away"

# ======= LINEUPS (sample data; plug in your own) =======
away_team = "Visitors"
home_team = "Home"

away_lineup = [
    "1. CF  Mason Grant",
    "2. 2B  Leo Rodriguez",
    "3. RF  Jackson Cole",
    "4. 1B  Victor Hayes",
    "5. 3B  Omar Delgado",
    "6. LF  Aaron Chu",
    "7. DH  Sawyer Kim",
    "8. C   Noah Patel",
    "9. SS  Eli Thompson",
]
away_pitcher = "RHP: Daniel Ruiz"

home_lineup = [
    "1. 2B  Miles Perry",
    "2. SS  Chris Jordan",
    "3. LF  Ben Alvarez",
    "4. 1B  Nate Morgan",
    "5. DH  Ian Brooks",
    "6. RF  Zane Carter",
    "7. 3B  Cole Ramirez",
    "8. C   Theo Park",
    "9. CF  Aiden Fox",
]
home_pitcher = "LHP: Mateo Rivera"

# ======= LINEUP STATE & BASERUNNER NAMES =======
away_batter_idx = 0
home_batter_idx = 0

# Names on bases (None if empty), order: [1B, 2B, 3B]
runner_names = [None, None, None]

# Who is currently “on deck” to appear at home plate (i.e., next batter)
current_batter_label = away_lineup[away_batter_idx]  # game starts top of 1st

# Bases: [first, second, third] as booleans
runners = [False, False, False]


# Per-team player stats keyed by the lineup display string (exact item in lineup list)
# fields: AB/H plus counting stats
away_stats = defaultdict(lambda: {'ab':0,'h':0,'2B':0,'3B':0,'HR':0,'R':0,'RBI':0})
home_stats = defaultdict(lambda: {'ab':0,'h':0,'2B':0,'3B':0,'HR':0,'R':0,'RBI':0})

def record_ab(team_is_away: bool, player_label: str, result_token: str):
    """AB++; H++ for hits; notables for 2B/3B/HR."""
    stats = away_stats if team_is_away else home_stats
    s = stats[player_label]
    s['ab'] += 1
    if result_token in ('1B','2B','3B','HR'):
        s['h'] += 1
        if result_token != '1B':
            s[result_token] += 1

def record_run(team_is_away: bool, player_label: str, n:int=1):
    stats = away_stats if team_is_away else home_stats
    stats[player_label]['R'] += n

def record_rbi(team_is_away: bool, player_label: str, n:int):
    stats = away_stats if team_is_away else home_stats
    stats[player_label]['RBI'] += n

def format_notables(stats_dict, player_label: str) -> str:
    """Return only earned notables: '2 2B  1 HR  3 R  4 RBI', or '—' if none."""
    s = stats_dict.get(player_label, {})
    parts = []
    if s.get('2B',0):  parts.append(f"{s['2B']} 2B")
    if s.get('3B',0):  parts.append(f"{s['3B']} 3B")
    if s.get('HR',0):  parts.append(f"{s['HR']} HR")
    if s.get('R',0):   parts.append(f"{s['R']} R")
    if s.get('RBI',0): parts.append(f"{s['RBI']} RBI")
    return "  ".join(parts) if parts else "—"

# Last play text to show on screen
last_play_text = "Ready."

OUT_RED = (220, 30, 30)
BUG_BG = (28, 28, 32)
BUG_BORDER = (0, 160, 255)

# ======= SIMULATE BUTTON =======
SIM_BTN_W, SIM_BTN_H = 220, 52
SIM_BTN_MARGIN = 12
sim_btn_rect = pygame.Rect(
    PLAY_X1 - SIM_BTN_MARGIN - SIM_BTN_W,
    HEIGHT - SIM_BTN_MARGIN - SIM_BTN_H,
    SIM_BTN_W, SIM_BTN_H
)
sim_btn_hover = False

BUTTON_BG        = UI_CARD
BUTTON_BG_HOVER  = (40, 40, 46)
BUTTON_BORDER    = UI_ACCENT
BUTTON_TEXT_COL  = TEXT_PRIMARY

# ======= FIELD GEOMETRY (same base as your version) =======
diamond_size = 200   # home → 2nd base distance
base_size = 20
mound_radius = 25
rubber_width, rubber_height = 18, 6
home_circle_radius = 45
outfield_radius = 240  # smaller than before for dirt arc

# Bases (diamond)
home_plate = (center_x, center_y)
first_base = (center_x + diamond_size // 2, center_y - diamond_size // 2)
second_base = (center_x, center_y - diamond_size)
third_base = (center_x - diamond_size // 2, center_y - diamond_size // 2)
bases = [first_base, second_base, third_base, home_plate]

# Pitcher's mound (centered between home & 2nd)
pitcher_mound = ((home_plate[0] + second_base[0]) // 2,
                 (home_plate[1] + second_base[1]) // 2)



def draw_base(surface, x, y, size, fill_color=WHITE, outline_color=BASE_OUTLINE, outline_w=2):
    """Draw a base as a diamond (rotated square) with fill + outline."""
    h = size // 2
    points = [(x, y - h), (x + h, y), (x, y + h), (x - h, y)]
    pygame.draw.polygon(surface, fill_color, points)
    if outline_w and outline_color is not None:
        pygame.draw.polygon(surface, outline_color, points, outline_w)

def draw_home_plate(surface, x, y, size):
    """Draw home plate as a pentagon"""
    half = size // 2
    quarter = size // 4
    points = [
        (x - half, y - quarter),   # left
        (x + half, y - quarter),   # right
        (x + half, y + quarter),   # bottom right
        (x, y + half),             # point
        (x - half, y + quarter)    # bottom left
    ]
    pygame.draw.polygon(surface, WHITE, points)
    pygame.draw.polygon(surface, (0, 0, 0), points, 2)

def draw_field(surface):
    # --- Tunables for the outfield shape ---
    r_foul   = 230   # radius at foul lines (closer to home near 1B/3B)
    r_center = 280   # radius at straight-away center (farther from home)
    curve_power = 1.2  # >1 = flatter near lines, <1 = rounder

    # Grass background
    surface.fill(GREEN)

    # Angles from home to 1B and 3B
    a_first = math.atan2(center_y - first_base[1],  first_base[0]  - center_x)   # ~ +45°
    a_third = math.atan2(center_y - third_base[1],  third_base[0]  - center_x)   # ~ +135°
    start_angle, end_angle = (a_third, a_first) if a_third < a_first else (a_first, a_third)

    # Helper to get radius along the arc (0 at 3B line, 1 at 1B line)
    def r_outfield(u):
        depth_factor = math.sin(math.pi * u) ** curve_power  # 0 at lines, 1 at center
        return r_foul + (r_center - r_foul) * depth_factor

    # --- Outfield dirt arc (solid filled wedge) ---
    field_points = [home_plate]
    steps = 120
    for i in range(steps + 1):
        u = i / steps
        ang = start_angle + u * (end_angle - start_angle)
        r  = r_outfield(u)
        x = center_x + r * math.cos(ang)
        y = center_y - r * math.sin(ang)
        field_points.append((x, y))
    field_points.append(home_plate)
    pygame.draw.polygon(surface, DIRT, field_points)

    # --- Fence band following the same arc ---
    # Inner edge is a small gap past the dirt arc; outer edge is inner + thickness
    inner_arc = []
    outer_arc = []
    for i in range(FENCE_STEPS + 1):
        u = i / FENCE_STEPS
        ang = start_angle + u * (end_angle - start_angle)
        r_inner = r_outfield(u) + FENCE_GAP
        r_outer = r_inner + FENCE_WIDTH
        # inner
        xi = center_x + r_inner * math.cos(ang)
        yi = center_y - r_inner * math.sin(ang)
        inner_arc.append((xi, yi))
        # outer
        xo = center_x + r_outer * math.cos(ang)
        yo = center_y - r_outer * math.sin(ang)
        outer_arc.append((xo, yo))

    # Fence fill (optional): looks like a padded wall strip
    # Stop the fence at the foul poles:
    fence_band = inner_arc + list(reversed(outer_arc))
    pygame.draw.polygon(surface, FENCE_COLOR, fence_band)

    # Foul poles at endpoints of the inner fence (nice visual touch)
    pole1_inner = inner_arc[0]           # near 3B line
    pole2_inner = inner_arc[-1]          # near 1B line
    pole_height = 140
    pygame.draw.line(surface, POLE_COLOR, pole1_inner, (pole1_inner[0], pole1_inner[1]-pole_height), POLE_WIDTH)
    pygame.draw.line(surface, POLE_COLOR, pole2_inner, (pole2_inner[0], pole2_inner[1]-pole_height), POLE_WIDTH)

    # --- Infield dirt basepaths ---
    pygame.draw.polygon(surface, DIRT, [home_plate, first_base, second_base, third_base])
    # Overdraw grass so only the lanes remain dirt
    pygame.draw.polygon(surface, GREEN, [home_plate, first_base, second_base, third_base])

    # Home plate dirt circle
    pygame.draw.circle(surface, DIRT, home_plate, home_circle_radius)

    # Mound + pitching rubber
    pygame.draw.circle(surface, DIRT, pitcher_mound, mound_radius)
    pygame.draw.rect(surface, WHITE, (pitcher_mound[0] - rubber_width//2,
                                      pitcher_mound[1] - rubber_height//2,
                                      rubber_width, rubber_height))

    # Foul lines: extend exactly to the inner fence endpoints
    pygame.draw.line(surface, WHITE, home_plate, pole2_inner, 3)  # home → 1B foul pole
    pygame.draw.line(surface, WHITE, home_plate, pole1_inner, 3)  # home → 3B foul pole

def shifted_base_center(base_pos, toward_pos, size):
    #Move base center inward so the outside edge lies on the foul line.
    h = size / 2.0
    d = h / math.sqrt(2.0)  # distance from center to a side of the diamond
    vx, vy = (toward_pos[0] - base_pos[0], toward_pos[1] - base_pos[1])
    L = math.hypot(vx, vy)
    ux, uy = (vx / L, vy / L)
    return (base_pos[0] + ux * d, base_pos[1] + uy * d)

first_base_draw = shifted_base_center(first_base, second_base, base_size)
third_base_draw = shifted_base_center(third_base, second_base, base_size)

def draw_infield(surface):
    # Decide fill color per base from runner occupancy
    # runners = [on_1B, on_2B, on_3B]
    fill_1B = RUNNER_HL if runners[0] else WHITE
    fill_2B = RUNNER_HL if runners[1] else WHITE
    fill_3B = RUNNER_HL if runners[2] else WHITE

    # Bases (1B & 3B use shifted centers so only the outside edge touches the foul line)
    draw_base(surface, first_base_draw[0], first_base_draw[1], base_size, fill_color=fill_1B)
    draw_base(surface, second_base[0],     second_base[1],     base_size, fill_color=fill_2B)
    draw_base(surface, third_base_draw[0], third_base_draw[1], base_size, fill_color=fill_3B)

    # Home plate stays its proper pentagon shape
    draw_home_plate(surface, home_plate[0], home_plate[1], base_size)


def draw_lineup_panel(rect, team_name, lineup, pitcher, stats_dict, highlight_label=None):
    # Panel bg
    pygame.draw.rect(screen, UI_BG, rect)

    pad = 14
    card = pygame.Rect(rect.x + pad, rect.y + pad, rect.w - 2*pad, rect.h - 2*pad)
    pygame.draw.rect(screen, UI_CARD, card, border_radius=12)
    pygame.draw.rect(screen, UI_ACCENT, card, width=2, border_radius=12)

    # Title
    title_surf = TITLE_FONT.render(team_name, True, TEXT_PRIMARY)
    screen.blit(title_surf, (card.x + 12, card.y + 10))

    # Rows
    y = card.y + 44
    line_h = 48  # room for name + two small sublines
    row_pad_x = 8
    row_w = card.w - 24

    for item in lineup:
        # Highlight if current batter for this team
        if highlight_label == item:
            hl_rect = pygame.Rect(card.x + 12, y - 4, row_w, line_h)
            pygame.draw.rect(screen, (50, 80, 120), hl_rect, border_radius=8)  # subtle blue
            pygame.draw.rect(screen, UI_ACCENT, hl_rect, width=2, border_radius=8)

        # Name (left)
        name_surf = SMALL_FONT.render(item, True, TEXT_PRIMARY)
        screen.blit(name_surf, (card.x + 12 + row_pad_x, y))

        # H-AB (right)
        st = stats_dict.get(item, {'h':0,'ab':0,'R':0,'RBI':0})
        stat_text = f"{st.get('h',0)}-{st.get('ab',0)}"
        stat_surf = SMALL_FONT.render(stat_text, True, TEXT_MUTED)
        sx = card.right - 12 - stat_surf.get_width()
        screen.blit(stat_surf, (sx, y))

        # Subline: Notables (2B/3B/HR/R/RBI if earned)
        notes = format_notables(stats_dict, item)
        notes_surf = SMALL_FONT.render(notes, True, TEXT_MUTED)
        screen.blit(notes_surf, (card.x + 18, y + 18))

        y += line_h

    # Pitcher box
    box_h = 56
    box = pygame.Rect(card.x + 10, card.bottom - box_h - 12, card.w - 20, box_h)
    pygame.draw.rect(screen, (20, 20, 24), box, border_radius=10)
    pygame.draw.rect(screen, UI_ACCENT, box, width=2, border_radius=10)
    label = LABEL_FONT.render("Current Pitcher", True, TEXT_MUTED)
    name  = LABEL_FONT.render(pitcher, True, TEXT_PRIMARY)
    screen.blit(label, (box.x + 10, box.y + 6))
    screen.blit(name,  (box.x + 10, box.y + 28))

def draw_arrow(surface, x, y, up=True, size=12, color=WHITE):
    if up:
        pts = [(x, y+size), (x+size, y+size), (x+size/2, y)]
    else:
        pts = [(x, y), (x+size, y), (x+size/2, y+size)]
    pygame.draw.polygon(surface, color, pts)

def team_abbrev(name: str) -> str:
    parts = name.replace("-", " ").split()
    if len(parts) >= 2:
        abbr = "".join(p[0] for p in parts)[:3]
    else:
        abbr = name[:3]
    return abbr.upper()

def draw_scorebug(surface):
    # Card
    bug_w, bug_h = 280, 76
    bug_x, bug_y = PLAY_X0 + 12, HEIGHT - bug_h - 12
    bug_rect = pygame.Rect(bug_x, bug_y, bug_w, bug_h)

    pygame.draw.rect(surface, BUG_BG, bug_rect, border_radius=10)
    pygame.draw.rect(surface, BUG_BORDER, bug_rect, width=2, border_radius=10)

    # Left: arrow + inning
    arrow_x = bug_rect.x + 12
    arrow_y = bug_rect.y + 12
    draw_arrow(surface, arrow_x, arrow_y, up=top_half_inning, size=16, color=WHITE)

    inning_surf = TITLE_FONT.render(str(inning), True, TEXT_PRIMARY)
    surface.blit(inning_surf, (arrow_x + 24, bug_rect.y + 8))

    # Center: score (AWY 0 - 0 HOM)
    away_abbr = team_abbrev(away_team)
    home_abbr = team_abbrev(home_team)
    score_text = f"{away_abbr} {away_score}  -  {home_abbr} {home_score}"
    score_surf = TITLE_FONT.render(score_text, True, TEXT_PRIMARY)
    sx = bug_rect.x + (bug_rect.w - score_surf.get_width()) // 2
    sy = bug_rect.y + 8
    surface.blit(score_surf, (sx, sy))

    # Bottom row: OUTS label + two dots
    outs_label = SMALL_FONT.render("OUTS", True, TEXT_MUTED)
    surface.blit(outs_label, (bug_rect.x + 12, bug_rect.y + 46))

    dot_r = 8
    d1_x = bug_rect.x + 70
    d2_x = bug_rect.x + 98
    d_y  = bug_rect.y + 54
    c1 = OUT_RED if outs >= 1 else WHITE
    c2 = OUT_RED if outs >= 2 else WHITE
    pygame.draw.circle(surface, c1, (d1_x, d_y), dot_r)
    pygame.draw.circle(surface, c2, (d2_x, d_y), dot_r)

def draw_sim_button(surface):
    bg = BUTTON_BG_HOVER if sim_btn_hover and not game_over else BUTTON_BG
    border_col = BUTTON_BORDER if not game_over else (90, 90, 90)
    text_col = BUTTON_TEXT_COL if not game_over else (150, 150, 150)

    pygame.draw.rect(surface, bg, sim_btn_rect, border_radius=10)
    pygame.draw.rect(surface, border_col, sim_btn_rect, width=2, border_radius=10)

    label_text = "Simulate At-Bat" if not game_over else "Game Over"
    label = TITLE_FONT.render(label_text, True, text_col)
    lx = sim_btn_rect.x + (sim_btn_rect.w - label.get_width()) // 2
    ly = sim_btn_rect.y + (sim_btn_rect.h - label.get_height()) // 2
    surface.blit(label, (lx, ly))

def draw_ui():
    left_rect  = pygame.Rect(0, 0, PANEL_WIDTH, HEIGHT)
    right_rect = pygame.Rect(WIDTH - PANEL_WIDTH, 0, PANEL_WIDTH, HEIGHT)

    away_hl = away_lineup[away_batter_idx] if top_half_inning and not game_over else None
    home_hl = home_lineup[home_batter_idx] if (not top_half_inning) and not game_over else None

    draw_lineup_panel(left_rect,  away_team, away_lineup, away_pitcher, away_stats, highlight_label=away_hl)
    draw_lineup_panel(right_rect, home_team, home_lineup, home_pitcher, home_stats, highlight_label=home_hl)



# Gameplay Functions
def clear_bases():
    global runners, runner_names
    runners = [False, False, False]      # [1B, 2B, 3B] occupancy
    runner_names = [None, None, None]    # matching names

def add_runs(n: int):
    global away_score, home_score, top_half_inning
    if n <= 0: 
        return
    if top_half_inning:
        away_score += n
    else:
        home_score += n

def switch_sides():
    """
    Flip top/bottom, clear bases and outs, and increment inning when moving
    from bottom->top. Includes endgame check after a completed bottom in 9th+.
    """
    global top_half_inning, inning, outs, last_play_text, game_over, winner, current_batter_label

    # We’re about to switch away from whatever half just ended.
    if not top_half_inning and inning >= 9:
        if away_score != home_score:
            game_over = True
            winner = "Away" if away_score > home_score else "Home"
            last_play_text = f"{winner} win."
            return  # do NOT flip sides after game end

    # Normal half switch
    top_half_inning = not top_half_inning
    outs = 0
    clear_bases()

    # If we just moved from bottom -> top, increment inning
    if top_half_inning:
        inning += 1
        last_play_text = "New inning."
        # Next batter label (away bats on top)
        current_batter_label = away_lineup[away_batter_idx]
    else:
        last_play_text = "New half-inning."
        # Next batter label (home bats on bottom)
        current_batter_label = home_lineup[home_batter_idx]



def advance_bases(num_bases: int, batter_name: str):
    """
    Advance existing runners and the batter.
    Returns (runs_scored:int, scored_names:list[str], batter_scored:bool).
    Updates runners[] and runner_names[].
    """
    global runners, runner_names
    runs = 0
    scored_names = []
    batter_scored = False

    new_runners = [False, False, False]
    new_names   = [None,  None,  None]

    # Move existing runners from 3B -> 1B
    for i in (2, 1, 0):
        if runners[i]:
            dest = i + num_bases
            name = runner_names[i]
            runners[i] = False
            runner_names[i] = None
            if dest >= 3:
                runs += 1
                scored_names.append(name)
            else:
                new_runners[dest] = True
                new_names[dest]   = name

    # Batter
    if num_bases >= 4:
        runs += 1
        batter_scored = True
    else:
        idx = num_bases - 1
        new_runners[idx] = True
        new_names[idx]   = batter_name

    runners = new_runners
    runner_names = new_names
    return runs, scored_names, batter_scored

def weighted_outcome():
    r = random.random()
    if r < 0.70:  return 'OUT'
    if r < 0.86:  return '1B'
    if r < 0.94:  return '2B'
    if r < 0.98:  return 'HR'
    return '3B'

def advance_runners(result):
    global runners, away_score, home_score, top_half_inning

    runs_scored = 0
    new_bases = [False, False, False]  # [1B, 2B, 3B]

    if result == "Out":
        return 0  # no runs scored, base state unchanged

    elif result == "Single":
        # existing runners advance one base
        if runners[2]: runs_scored += 1
        new_bases[2] = runners[1]
        new_bases[1] = runners[0]
        new_bases[0] = True  # batter to 1B

    elif result == "Double":
        if runners[2]: runs_scored += 1
        if runners[1]: runs_scored += 1
        new_bases[2] = runners[0]   # 1B -> 3B
        new_bases[1] = True         # batter to 2B

    elif result == "Triple":
        runs_scored += sum(runners)  # all existing runners score
        new_bases[2] = True          # batter to 3B

    elif result == "Home Run":
        runs_scored += sum(runners) + 1  # everyone scores incl. batter
        # new_bases remains all False

    runners = new_bases

    # Assign runs to correct team
    if top_half_inning:
        away_score += runs_scored
    else:
        home_score += runs_scored

    return runs_scored

def simulate_at_bat():
    global outs, last_play_text, game_over
    global away_batter_idx, home_batter_idx, current_batter_label

    if game_over:
        last_play_text = f"Game over. {winner} already won."
        return

    # Who is batting this play?
    if top_half_inning:
        batter_idx = away_batter_idx
        lineup = away_lineup
        is_away = True
    else:
        batter_idx = home_batter_idx
        lineup = home_lineup
        is_away = False

    batter_name = lineup[batter_idx]
    result = weighted_outcome()

    if result == 'OUT':
        # record the at-bat (no hit)
        record_ab(is_away, batter_name, result)
        outs += 1
        last_play_text = f"Out. ({batter_name})"

        # advance lineup for next play
        if is_away:
            away_batter_idx = (away_batter_idx + 1) % len(away_lineup)
            current_batter_label = away_lineup[away_batter_idx]
        else:
            home_batter_idx = (home_batter_idx + 1) % len(home_lineup)
            current_batter_label = home_lineup[home_batter_idx]

        if check_game_end(event_source="play"):
            return
        if outs >= 3:
            switch_sides()
        return

    # Hit cases
    bases_map = {'1B':1, '2B':2, '3B':3, 'HR':4}
    bases_gained = bases_map[result]

    # record the AB (hit)
    record_ab(is_away, batter_name, result)

    runs, scored_names, batter_scored = advance_bases(bases_gained, batter_name)
    add_runs(runs)

    # Credit RUNS to the players who crossed home
    for pname in scored_names:
        record_run(is_away, pname)
    if batter_scored:
        record_run(is_away, batter_name)

    # Credit RBIs to the batter (all runs on the play count, incl. self on HR)
    if runs > 0:
        record_rbi(is_away, batter_name, runs)

    # Message
    msg = {1: "Single.", 2: "Double!", 3: "Triple!", 4: "Home Run!"}[bases_gained]
    if runs > 0:
        msg += f" {runs} run{'s' if runs != 1 else ''} scored."
    last_play_text = f"{msg} ({batter_name})"

    # move lineup to the next batter
    if is_away:
        away_batter_idx = (away_batter_idx + 1) % len(away_lineup)
        current_batter_label = away_lineup[away_batter_idx]
    else:
        home_batter_idx = (home_batter_idx + 1) % len(home_lineup)
        current_batter_label = home_lineup[home_batter_idx]

    if check_game_end(event_source="play"):
        return

    # Console debug
    print(f"Result: {result} ({batter_name})")
    print(f"Bases: {runners} | Names: {runner_names} | Outs: {outs} | "
          f"Score: Away {away_score} - Home {home_score} | "
          f"Inning: {inning} {'Top' if top_half_inning else 'Bottom'}")
    print("----")


def draw_runners(surface):
    """Draw small markers for occupied bases."""
    RUNNER_COL = (255, 230, 0)
    r = 8
    if runners[0]: pygame.draw.circle(surface, RUNNER_COL, (int(first_base[0]),  int(first_base[1]) ),  r)
    if runners[1]: pygame.draw.circle(surface, RUNNER_COL, (int(second_base[0]), int(second_base[1])), r)
    if runners[2]: pygame.draw.circle(surface, RUNNER_COL, (int(third_base[0]),  int(third_base[1]) ),  r)

def draw_last_play(surface):
    """Small banner that shows the last result."""
    CARD_BG = (28, 28, 32)
    CARD_BORDER = (80, 80, 90)
    pad = 12
    w = 350; h = 48
    x = PLAY_X0 + (FIELD_AREA_WIDTH - w) // 2 + 25
    y = HEIGHT - h - 12
    rect = pygame.Rect(x, y, w, h)
    pygame.draw.rect(surface, CARD_BG, rect, border_radius=10)
    pygame.draw.rect(surface, CARD_BORDER, rect, width=2, border_radius=10)

    txt = LABEL_FONT.render(last_play_text, True, TEXT_PRIMARY)
    surface.blit(txt, (rect.x + pad, rect.y + (h - txt.get_height()) // 2))

def draw_name_tag(surface, text, pos, pad=4):
    if not text:
        return
    # Simple dark tag behind text for readability
    txt_surf = SMALL_FONT.render(text, True, TEXT_PRIMARY)
    w, h = txt_surf.get_width(), txt_surf.get_height()
    bg = pygame.Surface((w + 2*pad, h + 2*pad), pygame.SRCALPHA)
    pygame.draw.rect(bg, (0, 0, 0, 140), bg.get_rect(), border_radius=6)
    bg_pos = (int(pos[0]), int(pos[1]))
    surface.blit(bg, bg_pos)
    surface.blit(txt_surf, (bg_pos[0] + pad, bg_pos[1] + pad))

def draw_player_labels(surface):
    # Batter label at home (next batter ready)
    if not game_over and current_batter_label:
        draw_name_tag(surface, current_batter_label, (home_plate[0] + 14, home_plate[1] + 18))

    # Base runner name tags (if present)
    if runner_names[0]:
        draw_name_tag(surface, runner_names[0], (first_base[0] + 16, first_base[1] - 14))   # near 1B
    if runner_names[1]:
        draw_name_tag(surface, runner_names[1], (second_base[0] - 14, second_base[1] - 32)) # near 2B
    if runner_names[2]:
        draw_name_tag(surface, runner_names[2], (third_base[0] - 100, third_base[1] - 14))  # near 3B

def final_line():
    # “FINAL — HOME 4, VIS 3” style
    home_abbr = team_abbrev(home_team)
    away_abbr = team_abbrev(away_team)
    return f"FINAL — {home_abbr} {home_score}, {away_abbr} {away_score}"

def draw_winner_banner(surface):
    if not game_over or winner is None:
        return

    # Semi-transparent overlay centered over the field area
    overlay_height = 80
    overlay_widtth = 200
    overlay = pygame.Surface((overlay_widtth, overlay_height), pygame.SRCALPHA)
    overlay_rect = overlay.get_rect()
    overlay_rect.centerx = (PLAY_X0 + PLAY_X1) // 2
    # place it roughly over center field (tweak Y if you want)
    overlay_rect.centery = center_y - 240

    # Card
    pygame.draw.rect(overlay, (0, 0, 0, 160), overlay.get_rect(), border_radius=18)
    pygame.draw.rect(overlay, (255, 255, 255, 200), overlay.get_rect(), width=2, border_radius=18)

    # Headline: “HOME WIN!” or “AWAY WIN!”
    headline = f"{winner.upper()} WIN!"
    head_surf = TITLE_FONT.render(headline, True, (255, 255, 255))
    head_x = (overlay.get_width() - head_surf.get_width()) // 2
    head_y = 18
    overlay.blit(head_surf, (head_x, head_y))

    # Final line
    final_surf = LABEL_FONT.render(final_line(), True, (255, 255, 255))
    final_x = (overlay.get_width() - final_surf.get_width()) // 2
    final_y = head_y + head_surf.get_height() + 12
    overlay.blit(final_surf, (final_x, final_y))

    # Subtext (optional)
    sub_surf = SMALL_FONT.render("", True, (220, 220, 220))
    sub_x = (overlay.get_width() - sub_surf.get_width()) // 2
    sub_y = final_y + final_surf.get_height() + 8
    overlay.blit(sub_surf, (sub_x, sub_y))

    # Blit overlay onto the main surface
    surface.blit(overlay, overlay_rect)

def check_game_end(event_source: str = "play"):
    """
    Checks if the game should end, based on current inning, half, and score.
    event_source: "play" (after a hit/out) or "side" (right after 3rd out handling).
    Returns True if the game is now over; False otherwise.
    """
    global game_over, winner, last_play_text, top_half_inning

    # No end before 9th
    if inning < 9 or game_over:
        return False

    # If we're in the BOTTOM of the 9th or later:
    # Any time Home pulls ahead during bottom, it's a walk-off.
    if not top_half_inning:
        if home_score > away_score:
            game_over = True
            winner = "Home"
            # If it happened during a play, call it a walk-off
            if event_source == "play":
                last_play_text = (last_play_text.rstrip('.') + " Walk-off! Home wins.")
            else:
                last_play_text = "Home wins."
                clear_bases()
            return True
        # If bottom ends and scores are unequal, the leader wins (handled in side switch below)
        return False

    # If we're in the TOP half (9th or later):
    # If top has just ended and Home is ahead, game over (no need for bottom).
    # We check this right after the 3rd out in top half, before switching sides.
    if top_half_inning:
        if outs >= 3:
            if home_score > away_score:
                game_over = True
                winner = "Home"
                last_play_text = "Home wins. (No bottom of the 9th needed.)"
                clear_bases()
                return True
            # Otherwise, play the bottom (game continues)
    return False

# Game loop
clock = pygame.time.Clock()
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if sim_btn_rect.collidepoint(event.pos) and not game_over:
                simulate_at_bat()

    draw_field(screen)
    draw_infield(screen)
    draw_player_labels(screen)
    draw_ui()  # draw on top / alongside
    draw_scorebug(screen)
    draw_sim_button(screen)
    draw_last_play(screen)   # <-- new banner
    draw_winner_banner(screen)   # <-- add this

    pygame.display.flip()
    clock.tick(60)
