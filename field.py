# field.py
import math
import pygame
import settings as S
import state as ST

def _draw_base(surface, x, y, size, fill_color=S.WHITE, outline_color=S.BASE_OUTLINE, outline_w=2):
    h = size // 2
    points = [(x, y - h), (x + h, y), (x, y + h), (x - h, y)]
    pygame.draw.polygon(surface, fill_color, points)
    if outline_w and outline_color is not None:
        pygame.draw.polygon(surface, outline_color, points, outline_w)

def _draw_home_plate(surface, x, y, size):
    half = size // 2
    quarter = size // 4
    pts = [(x - half, y - quarter),(x + half, y - quarter),(x + half, y + quarter),
           (x, y + half),(x - half, y + quarter)]
    pygame.draw.polygon(surface, S.WHITE, pts)
    pygame.draw.polygon(surface, (0,0,0), pts, 2)

def draw_field(surface):
    # background grass
    surface.fill(S.GREEN)

    # outfield shape along foul lines
    a_first = math.atan2(ST.center_y - ST.first_base[1],  ST.first_base[0] - ST.center_x)
    a_third = math.atan2(ST.center_y - ST.third_base[1],  ST.third_base[0] - ST.center_x)
    start_angle, end_angle = (a_third, a_first) if a_third < a_first else (a_first, a_third)

    def r_outfield(u):
        depth_factor = math.sin(math.pi * u) ** ST.curve_power
        return ST.r_foul + (ST.r_center - ST.r_foul) * depth_factor

    # dirt wedge
    steps = 120
    wedge = [ST.home_plate]
    for i in range(steps + 1):
        u = i / steps
        ang = start_angle + u * (end_angle - start_angle)
        r  = r_outfield(u)
        x = ST.center_x + r * math.cos(ang)
        y = ST.center_y - r * math.sin(ang)
        wedge.append((x, y))
    wedge.append(ST.home_plate)
    pygame.draw.polygon(surface, S.DIRT, wedge)

    # fence band
    inner_arc, outer_arc = [], []
    for i in range(ST.FENCE_STEPS + 1):
        u = i / ST.FENCE_STEPS
        ang = start_angle + u * (end_angle - start_angle)
        r_in  = r_outfield(u) + ST.FENCE_GAP
        r_out = r_in + ST.FENCE_WIDTH
        inner_arc.append((ST.center_x + r_in  * math.cos(ang), ST.center_y - r_in  * math.sin(ang)))
        outer_arc.append((ST.center_x + r_out * math.cos(ang), ST.center_y - r_out * math.sin(ang)))
    fence_band = inner_arc + list(reversed(outer_arc))
    pygame.draw.polygon(surface, S.WALL_BLUE, fence_band)

    pole1_inner = inner_arc[0]
    pole2_inner = inner_arc[-1]
    pole_height = 140
    pygame.draw.line(surface, ST.POLE_COLOR, pole1_inner, (pole1_inner[0], pole1_inner[1]-pole_height), ST.POLE_WIDTH)
    pygame.draw.line(surface, ST.POLE_COLOR, pole2_inner, (pole2_inner[0], pole2_inner[1]-pole_height), ST.POLE_WIDTH)

    # infield dirt / grass lanes
    pygame.draw.polygon(surface, S.DIRT, [ST.home_plate, ST.first_base, ST.second_base, ST.third_base])
    pygame.draw.polygon(surface, S.GREEN, [ST.home_plate, ST.first_base, ST.second_base, ST.third_base])

    pygame.draw.circle(surface, S.DIRT, ST.home_plate, ST.home_circle_radius)
    pygame.draw.circle(surface, S.DIRT, ST.pitcher_mound, ST.mound_radius)
    pygame.draw.rect(surface, S.WHITE, (ST.pitcher_mound[0]-ST.rubber_width//2,
                                        ST.pitcher_mound[1]-ST.rubber_height//2,
                                        ST.rubber_width, ST.rubber_height))
    # foul lines to poles
    pygame.draw.line(surface, S.WHITE, ST.home_plate, pole2_inner, 3)
    pygame.draw.line(surface, S.WHITE, ST.home_plate, pole1_inner, 3)

def draw_infield(surface):
    fill_1B = S.YELLOW if ST.runners[0] else S.WHITE
    fill_2B = S.YELLOW if ST.runners[1] else S.WHITE
    fill_3B = S.YELLOW if ST.runners[2] else S.WHITE

    _draw_base(surface, ST.first_base_draw[0], ST.first_base_draw[1], ST.base_size, fill_1B)
    _draw_base(surface, ST.second_base[0],     ST.second_base[1],     ST.base_size, fill_2B)
    _draw_base(surface, ST.third_base_draw[0], ST.third_base_draw[1], ST.base_size, fill_3B)
    _draw_home_plate(surface, ST.home_plate[0], ST.home_plate[1], ST.base_size)
