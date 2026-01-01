# sim.py
import random
import state as ST
from player import Player

# --- Outcome probability constants ---
# Base probabilities (at average 0.5 skill)
BASE_OUT_RATE = 0.70           # 70% out rate for average contact
BASE_SINGLE_SHARE = 16 / 30    # 53.3% of hits are singles
BASE_DOUBLE_SHARE = 8 / 30     # 26.7% of hits are doubles
BASE_TRIPLE_SHARE = 2 / 30     # 6.7% of hits are triples
BASE_HR_SHARE = 4 / 30         # 13.3% of hits are home runs

# Skill modifier ranges (how much each 0.5 deviation affects outcomes)
CONTACT_OUT_MODIFIER = 0.20    # ±10% out rate per 0.5 contact deviation
POWER_HR_MODIFIER = 0.15       # ±7.5% HR share per 0.5 power deviation
POWER_DOUBLE_MODIFIER = 0.10   # ±5% 2B share per 0.5 power deviation
SPEED_TRIPLE_MODIFIER = 0.08   # ±4% 3B share per 0.5 speed deviation


def clear_bases():
    ST.runners = [False, False, False]
    ST.runner_on_base = [None, None, None]


def add_runs(n: int):
    if n <= 0:
        return
    if ST.top_half_inning:
        ST.away_score += n
    else:
        ST.home_score += n


def weighted_outcome(player: Player) -> str:
    """Generate at-bat outcome based on player skill attributes."""
    # Out rate scales with contact skill
    out_rate = BASE_OUT_RATE - (player.contact - 0.5) * CONTACT_OUT_MODIFIER

    r = random.random()
    if r < out_rate:
        return 'OUT'

    # Hit type distribution modified by power/speed
    hr_share = BASE_HR_SHARE + (player.power - 0.5) * POWER_HR_MODIFIER
    triple_share = BASE_TRIPLE_SHARE + (player.speed - 0.5) * SPEED_TRIPLE_MODIFIER
    double_share = BASE_DOUBLE_SHARE + (player.power - 0.5) * POWER_DOUBLE_MODIFIER
    single_share = 1.0 - hr_share - triple_share - double_share

    hit_roll = random.random()
    if hit_roll < single_share:
        return '1B'
    if hit_roll < single_share + double_share:
        return '2B'
    if hit_roll < single_share + double_share + triple_share:
        return '3B'
    return 'HR'


def record_ab(player: Player, result_token: str):
    """Record an at-bat for a player. Updates stats on the Player object."""
    player.ab += 1
    if result_token in ('1B', '2B', '3B', 'HR'):
        player.h += 1
        if result_token == '2B':
            player.doubles += 1
        elif result_token == '3B':
            player.triples += 1
        elif result_token == 'HR':
            player.hr += 1


def record_run(player: Player, n: int = 1):
    """Credit run(s) scored to a player."""
    player.r += n


def record_rbi(player: Player, n: int):
    """Credit RBI(s) to a player."""
    player.rbi += n


def advance_bases(num_bases: int, batter: Player):
    """
    Advance existing runners and the batter.
    Returns (runs_scored: int, scored_players: list[Player], batter_scored: bool).
    Updates ST.runners and ST.runner_on_base.
    """
    runs = 0
    scored_players = []
    batter_scored = False

    new_runners = [False, False, False]
    new_on_base = [None, None, None]

    # Move existing runners from 3B -> 1B
    for i in (2, 1, 0):
        if ST.runners[i]:
            dest = i + num_bases
            runner = ST.runner_on_base[i]
            ST.runners[i] = False
            ST.runner_on_base[i] = None
            if dest >= 3:
                runs += 1
                scored_players.append(runner)
            else:
                new_runners[dest] = True
                new_on_base[dest] = runner

    # Place batter
    if num_bases >= 4:
        runs += 1
        batter_scored = True
    else:
        idx = num_bases - 1
        new_runners[idx] = True
        new_on_base[idx] = batter

    ST.runners = new_runners
    ST.runner_on_base = new_on_base
    return runs, scored_players, batter_scored


def check_game_end(event_source: str = "play") -> bool:
    if ST.inning < 9 or ST.game_over:
        return False

    # Bottom 9th+ walk-off
    if not ST.top_half_inning:
        if ST.home_score > ST.away_score:
            ST.game_over = True
            ST.winner = "Home"
            if event_source == "play":
                ST.last_play_text = ST.last_play_text.rstrip('.') + " Walk-off! Home wins."
            else:
                ST.last_play_text = "Home wins."
            return True
        return False

    # Top 9th+ ended and home already leads => no bottom needed
    if ST.top_half_inning and ST.outs >= 3:
        if ST.home_score > ST.away_score:
            ST.game_over = True
            ST.winner = "Home"
            ST.last_play_text = "Home wins. (No bottom of the 9th needed.)"
            return True
    return False


def switch_sides():
    # Leaving bottom 9th+ with unequal score ends the game
    if not ST.top_half_inning and ST.inning >= 9:
        if ST.away_score != ST.home_score:
            ST.game_over = True
            ST.winner = "Away" if ST.away_score > ST.home_score else "Home"
            ST.last_play_text = f"{ST.winner} win."
            return

    ST.top_half_inning = not ST.top_half_inning
    ST.outs = 0
    clear_bases()

    if ST.top_half_inning:
        ST.inning += 1
        ST.last_play_text = "New inning."
        ST.current_batter = ST.away_lineup[ST.away_batter_idx]
    else:
        ST.last_play_text = "New half-inning."
        ST.current_batter = ST.home_lineup[ST.home_batter_idx]


def simulate_at_bat():
    if ST.game_over:
        ST.last_play_text = f"Game over. {ST.winner} already won."
        return

    # Determine batter
    if ST.top_half_inning:
        batter_idx = ST.away_batter_idx
        lineup = ST.away_lineup
    else:
        batter_idx = ST.home_batter_idx
        lineup = ST.home_lineup

    batter = lineup[batter_idx]
    result = weighted_outcome(batter)

    if result == 'OUT':
        record_ab(batter, result)
        ST.outs += 1
        ST.last_play_text = f"Out. ({batter.name})"

        # Advance lineup
        if ST.top_half_inning:
            ST.away_batter_idx = (ST.away_batter_idx + 1) % len(ST.away_lineup)
            ST.current_batter = ST.away_lineup[ST.away_batter_idx]
        else:
            ST.home_batter_idx = (ST.home_batter_idx + 1) % len(ST.home_lineup)
            ST.current_batter = ST.home_lineup[ST.home_batter_idx]

        if check_game_end("play"):
            return
        if ST.outs >= 3:
            switch_sides()
        return

    # Hit flow
    bases_gained = {'1B': 1, '2B': 2, '3B': 3, 'HR': 4}[result]
    record_ab(batter, result)
    runs, scored_players, batter_scored = advance_bases(bases_gained, batter)
    add_runs(runs)

    # Credit runs to scorers
    for player in scored_players:
        record_run(player)
    if batter_scored:
        record_run(batter)

    # Credit RBI to batter (all runs on play, incl. self on HR)
    if runs > 0:
        record_rbi(batter, runs)

    msg = {1: "Single.", 2: "Double!", 3: "Triple!", 4: "Home Run!"}[bases_gained]
    if runs > 0:
        msg += f" {runs} run{'s' if runs != 1 else ''} scored."
    ST.last_play_text = f"{msg} ({batter.name})"

    # Next batter
    if ST.top_half_inning:
        ST.away_batter_idx = (ST.away_batter_idx + 1) % len(ST.away_lineup)
        ST.current_batter = ST.away_lineup[ST.away_batter_idx]
    else:
        ST.home_batter_idx = (ST.home_batter_idx + 1) % len(ST.home_lineup)
        ST.current_batter = ST.home_lineup[ST.home_batter_idx]

    check_game_end("play")
