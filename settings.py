# settings.py
import pygame

# --- Screen & layout ---
FIELD_AREA_WIDTH = 900
PANEL_WIDTH = 230
WIDTH  = FIELD_AREA_WIDTH + 2 * PANEL_WIDTH
HEIGHT = 740

# Field vertical offset (move field down a bit)
FIELD_Y_OFFSET = 80

# Derived play area
PLAY_X0 = PANEL_WIDTH
PLAY_X1 = PANEL_WIDTH + FIELD_AREA_WIDTH
PLAY_Y0 = 0
PLAY_Y1 = HEIGHT

# --- Colors ---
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
BASE_OUTLINE= (0, 0, 0)
OUT_RED     = (220, 30, 30)

BUTTON_BG        = UI_CARD
BUTTON_BG_HOVER  = (40, 40, 46)
BUTTON_BORDER    = UI_ACCENT
BUTTON_TEXT_COL  = TEXT_PRIMARY

BUG_BG     = UI_CARD
BUG_BORDER = UI_ACCENT

# --- Fonts (initialized after pygame.init()) ---
TITLE_FONT = None
LABEL_FONT = None
SMALL_FONT = None

def init_fonts():
    global TITLE_FONT, LABEL_FONT, SMALL_FONT
    TITLE_FONT = pygame.font.SysFont(None, 28)
    LABEL_FONT = pygame.font.SysFont(None, 22)
    SMALL_FONT = pygame.font.SysFont(None, 20)
