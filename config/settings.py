import pygame
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

PLAYER_SPEED = 5
PLAYER_JUMP_FORCE = 15
GRAVITY = 0.8

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (192, 192, 192)
GOLD = (255, 215, 0)

DB_PATH = BASE_DIR / "data" / "game.db"

ASSETS_DIR = BASE_DIR / "assets"
IMAGES_DIR = ASSETS_DIR / "images"
SOUNDS_DIR = ASSETS_DIR / "sounds"
FONTS_DIR = ASSETS_DIR / "fonts"

LEVELS_DIR = BASE_DIR / "levels"

class GameState:
    MAIN_MENU = "main_menu"
    PLAYING = "playing"
    PAUSED = "paused"
    GAME_OVER = "game_over"
    VICTORY = "victory"
    CUTSCENE = "cutscene"
    SKILL_MENU = "skill_menu"
    INVENTORY = "inventory"
    STORAGE = "storage"
