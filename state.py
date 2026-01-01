# state.py
import math
from collections import defaultdict
import settings as S

# --- Geometry (filled by init_geometry) ---
center_x = None
center_y = None

# Bases / mound positions
home_plate = None
first_base = None
second_base = None
third_base = None
pitcher_mound = None

# Draw helpers
base_size = 20
diamond_size = 200
mound_radius = 25
rubber_width, rubber_height = 18, 6
home_circle_radius = 45

# Fence styling / outfield curve
FENCE_WIDTH   = 20
FENCE_GAP     = 180
FENCE_STEPS   = 120
POLE_COLOR    = (255, 255, 0)
POLE_WIDTH    = 6
r_foul   = 230
r_center = 280
curve_power = 1.2

# Shifted centers so 1B/3B sit inside foul lines
first_base_draw = None
third_base_draw = None

# --- Score/game state ---
inning = 1
top_half_inning = True   # True = top (away bat)
outs = 0
away_score = 0
home_score = 0
game_over = False
winner = None
last_play_text = "Ready."

# --- Teams / lineups ---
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
away_pitcher = "RHP: Daniel Ruiz"
home_pitcher = "LHP: Mateo Rivera"

away_batter_idx = 0
home_batter_idx = 0
current_batter_label = away_lineup[away_batter_idx]  # start top 1st

# Base occupancy + names
runners = [False, False, False]        # [1B,2B,3B]
runner_names = [None, None, None]

# Per-player stats
away_stats = defaultdict(lambda: {'ab':0,'h':0,'2B':0,'3B':0,'HR':0,'R':0,'RBI':0})
home_stats = defaultdict(lambda: {'ab':0,'h':0,'2B':0,'3B':0,'HR':0,'R':0,'RBI':0})

def shifted_base_center(base_pos, toward_pos, size):
    h = size / 2.0
    d = h / math.sqrt(2.0)
    vx, vy = (toward_pos[0] - base_pos[0], toward_pos[1] - base_pos[1])
    L = math.hypot(vx, vy)
    ux, uy = (vx / L, vy / L)
    return (base_pos[0] + ux * d, base_pos[1] + uy * d)

def init_geometry():
    global center_x, center_y
    global home_plate, first_base, second_base, third_base, pitcher_mound
    global first_base_draw, third_base_draw

    center_x, center_y = S.WIDTH // 2, S.HEIGHT // 2 + 150 + S.FIELD_Y_OFFSET

    home_plate  = (center_x, center_y)
    first_base  = (center_x + diamond_size // 2, center_y - diamond_size // 2)
    second_base = (center_x, center_y - diamond_size)
    third_base  = (center_x - diamond_size // 2, center_y - diamond_size // 2)

    pitcher_mound = ((home_plate[0] + second_base[0]) // 2,
                     (home_plate[1] + second_base[1]) // 2)

    first_base_draw = shifted_base_center(first_base, second_base, base_size)
    third_base_draw = shifted_base_center(third_base, second_base, base_size)
