# sim.py
import random
import state as ST

def clear_bases():
    ST.runners = [False, False, False]
    ST.runner_names = [None, None, None]

def add_runs(n: int):
    if n <= 0: return
    if ST.top_half_inning: ST.away_score += n
    else:                  ST.home_score += n

def weighted_outcome():
    r = random.random()
    if r < 0.70:  return 'OUT'
    if r < 0.86:  return '1B'
    if r < 0.94:  return '2B'
    if r < 0.98:  return 'HR'
    return '3B'

def record_ab(is_away: bool, player_label: str, tok: str):
    stats = ST.away_stats if is_away else ST.home_stats
    s = stats[player_label]
    s['ab'] += 1
    if tok in ('1B','2B','3B','HR'):
        s['h'] += 1
        if tok != '1B':
            s[tok] += 1

def record_run(is_away: bool, player_label: str, n:int=1):
    stats = ST.away_stats if is_away else ST.home_stats
    stats[player_label]['R'] += n

def record_rbi(is_away: bool, player_label: str, n:int):
    stats = ST.away_stats if is_away else ST.home_stats
    stats[player_label]['RBI'] += n

def advance_bases(num_bases: int, batter_name: str):
    """
    Advance existing runners and the batter.
    Returns (runs_scored:int, scored_names:list[str], batter_scored:bool).
    Updates ST.runners/ST.runner_names.
    """
    runs = 0
    scored_names = []
    batter_scored = False

    new_runners = [False, False, False]
    new_names   = [None,  None,  None]

    for i in (2, 1, 0):
        if ST.runners[i]:
            dest = i + num_bases
            name = ST.runner_names[i]
            ST.runners[i] = False
            ST.runner_names[i] = None
            if dest >= 3:
                runs += 1
                scored_names.append(name)
            else:
                new_runners[dest] = True
                new_names[dest]   = name

    if num_bases >= 4:
        runs += 1
        batter_scored = True
    else:
        idx = num_bases - 1
        new_runners[idx] = True
        new_names[idx]   = batter_name

    ST.runners = new_runners
    ST.runner_names = new_names
    return runs, scored_names, batter_scored

def check_game_end(event_source: str = "play"):
    if ST.inning < 9 or ST.game_over:
        return False

    # Bottom 9th+ walk-off
    if not ST.top_half_inning:
        if ST.home_score > ST.away_score:
            ST.game_over = True
            ST.winner = "Home"
            if event_source == "play":
                ST.last_play_text = (ST.last_play_text.rstrip('.') + " Walk-off! Home wins.")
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
        ST.current_batter_label = ST.away_lineup[ST.away_batter_idx]
    else:
        ST.last_play_text = "New half-inning."
        ST.current_batter_label = ST.home_lineup[ST.home_batter_idx]

def simulate_at_bat():
    if ST.game_over:
        ST.last_play_text = f"Game over. {ST.winner} already won."
        return

    # Determine batter
    if ST.top_half_inning:
        batter_idx = ST.away_batter_idx; lineup = ST.away_lineup; is_away = True
    else:
        batter_idx = ST.home_batter_idx; lineup = ST.home_lineup; is_away = False
    batter_name = lineup[batter_idx]

    result = weighted_outcome()

    if result == 'OUT':
        record_ab(is_away, batter_name, result)
        ST.outs += 1
        ST.last_play_text = f"Out. ({batter_name})"

        # advance lineup
        if is_away:
            ST.away_batter_idx = (ST.away_batter_idx + 1) % len(ST.away_lineup)
            ST.current_batter_label = ST.away_lineup[ST.away_batter_idx]
        else:
            ST.home_batter_idx = (ST.home_batter_idx + 1) % len(ST.home_lineup)
            ST.current_batter_label = ST.home_lineup[ST.home_batter_idx]

        if check_game_end("play"):
            return
        if ST.outs >= 3:
            switch_sides()
        return

    # Hit flow
    bases_gained = {'1B':1, '2B':2, '3B':3, 'HR':4}[result]
    record_ab(is_away, batter_name, result)
    runs, scored_names, batter_scored = advance_bases(bases_gained, batter_name)
    add_runs(runs)

    # credit RUNS to scorers
    for pname in scored_names:
        record_run(is_away, pname)
    if batter_scored:
        record_run(is_away, batter_name)
    # credit RBI to batter (all runs on play, incl. self on HR)
    if runs > 0:
        record_rbi(is_away, batter_name, runs)

    msg = {1:"Single.", 2:"Double!", 3:"Triple!", 4:"Home Run!"}[bases_gained]
    if runs > 0:
        msg += f" {runs} run{'s' if runs != 1 else ''} scored."
    ST.last_play_text = f"{msg} ({batter_name})"

    # next batter
    if is_away:
        ST.away_batter_idx = (ST.away_batter_idx + 1) % len(ST.away_lineup)
        ST.current_batter_label = ST.away_lineup[ST.away_batter_idx]
    else:
        ST.home_batter_idx = (ST.home_batter_idx + 1) % len(ST.home_lineup)
        ST.current_batter_label = ST.home_lineup[ST.home_batter_idx]

    check_game_end("play")
