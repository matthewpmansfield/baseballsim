# state.py
import math
from typing import Optional, List
import settings as S
from player import Player


# --- Geometry (filled by init_geometry) ---
center_x: Optional[int] = None
center_y: Optional[int] = None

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
FENCE_WIDTH = 20
FENCE_GAP = 180
FENCE_STEPS = 120
POLE_COLOR = (255, 255, 0)
POLE_WIDTH = 6
r_foul = 230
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

# Define players once with all their data
away_lineup: List[Player] = [
    Player("Mason Grant",   "CF"),
    Player("Leo Rodriguez", "2B"),
    Player("Jackson Cole",  "RF"),
    Player("Victor Hayes",  "1B"),
    Player("Omar Delgado",  "3B"),
    Player("Aaron Chu",     "LF"),
    Player("Sawyer Kim",    "DH"),
    Player("Noah Patel",    "C"),
    Player("Eli Thompson",  "SS"),
]

home_lineup: List[Player] = [
    Player("Miles Perry",   "2B"),
    Player("Chris Jordan",  "SS"),
    Player("Ben Alvarez",   "LF"),
    Player("Nate Morgan",   "1B"),
    Player("Ian Brooks",    "DH"),
    Player("Zane Carter",   "RF"),
    Player("Cole Ramirez",  "3B"),
    Player("Theo Park",     "C"),
    Player("Aiden Fox",     "CF"),
]

away_pitcher = "RHP: Daniel Ruiz"
home_pitcher = "LHP: Mateo Rivera"

# --- Batter tracking ---
away_batter_idx = 0
home_batter_idx = 0
current_batter: Optional[Player] = None  # Set after init

# Base occupancy + runner references
runners: List[bool] = [False, False, False]        # [1B, 2B, 3B]
runner_on_base: List[Optional[Player]] = [None, None, None]  # Player objects on each base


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
    global current_batter

    center_x, center_y = S.WIDTH // 2, S.HEIGHT // 2 + 150 + S.FIELD_Y_OFFSET

    home_plate = (center_x, center_y)
    first_base = (center_x + diamond_size // 2, center_y - diamond_size // 2)
    second_base = (center_x, center_y - diamond_size)
    third_base = (center_x - diamond_size // 2, center_y - diamond_size // 2)

    pitcher_mound = ((home_plate[0] + second_base[0]) // 2,
                     (home_plate[1] + second_base[1]) // 2)

    first_base_draw = shifted_base_center(first_base, second_base, base_size)
    third_base_draw = shifted_base_center(third_base, second_base, base_size)

    # Initialize current batter (game starts top of 1st, away team bats)
    current_batter = away_lineup[away_batter_idx]


def reset_all_stats():
    """Reset all player stats for a new game."""
    for player in away_lineup + home_lineup:
        player.reset_stats()


def reset_game():
    """Reset entire game state for a new game."""
    global inning, top_half_inning, outs, away_score, home_score
    global game_over, winner, last_play_text
    global away_batter_idx, home_batter_idx, current_batter
    global runners, runner_on_base

    # Reset score/game state
    inning = 1
    top_half_inning = True
    outs = 0
    away_score = 0
    home_score = 0
    game_over = False
    winner = None
    last_play_text = "Ready."

    # Reset batter tracking
    away_batter_idx = 0
    home_batter_idx = 0
    current_batter = away_lineup[away_batter_idx]

    # Reset base runners
    runners = [False, False, False]
    runner_on_base = [None, None, None]

    # Reset all player stats
    reset_all_stats()