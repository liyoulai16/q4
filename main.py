import pygame
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, WHITE, BLACK, GameState,
    ASSETS_DIR, IMAGES_DIR, SOUNDS_DIR, FONTS_DIR, LEVELS_DIR
)
from game.scene_manager import SceneManager
from game.font_manager import font_manager
from game.scenes import (
    MainMenuScene, GameScene, PauseScene, GameOverScene, 
    VictoryScene, CutsceneScene, SkillMenuScene, LevelSelectScene,
    InventoryScene, StorageScene, ShopScene
)
from data.database import Database

class Game:
    def __init__(self):
        pygame.init()
        
        self._create_directories()
        
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("冒险传说 - 剧情向2D横版冒险游戏")
        self.clock = pygame.time.Clock()
        
        self.running = True
        self.paused = False
        
        try:
            self.icon = pygame.Surface((32, 32))
            self.icon.fill((0, 150, 255))
            pygame.display.set_icon(self.icon)
        except:
            pass
        
        self.db = Database()
        
        self.scene_manager = SceneManager(self)
        self._register_scenes()
        self.scene_manager.switch_to("main_menu")
        
        try:
            pygame.mixer.init()
        except:
            print("警告: 音频初始化失败，游戏将以静音模式运行")
    
    def _create_directories(self):
        for directory in [ASSETS_DIR, IMAGES_DIR, SOUNDS_DIR, FONTS_DIR, LEVELS_DIR]:
            directory.mkdir(parents=True, exist_ok=True)
    
    def _register_scenes(self):
        self.scene_manager.register_scene("main_menu", MainMenuScene)
        self.scene_manager.register_scene("level_select", LevelSelectScene)
        self.scene_manager.register_scene("game", GameScene)
        self.scene_manager.register_scene("pause", PauseScene)
        self.scene_manager.register_scene("game_over", GameOverScene)
        self.scene_manager.register_scene("victory", VictoryScene)
        self.scene_manager.register_scene("cutscene", CutsceneScene)
        self.scene_manager.register_scene("skill_menu", SkillMenuScene)
        self.scene_manager.register_scene("inventory", InventoryScene)
        self.scene_manager.register_scene("storage", StorageScene)
        self.scene_manager.register_scene("shop", ShopScene)
    
    def handle_events(self):
        events = pygame.event.get()
        
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    self._toggle_fullscreen()
        
        self.scene_manager.handle_events(events)
    
    def _toggle_fullscreen(self):
        current_flags = self.screen.get_flags()
        if current_flags & pygame.FULLSCREEN:
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        else:
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
    
    def update(self, dt):
        self.scene_manager.update(dt)
    
    def draw(self):
        self.screen.fill(BLACK)
        
        self.scene_manager.draw(self.screen)
        
        fps_text = f"FPS: {int(self.clock.get_fps())}"
        font = font_manager.get_font(24)
        fps_surface = font.render(fps_text, True, WHITE)
        self.screen.blit(fps_surface, (SCREEN_WIDTH - 80, 10))
        
        pygame.display.flip()
    
    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            
            self.handle_events()
            self.update(dt)
            self.draw()
        
        self.quit()
    
    def quit(self):
        pygame.quit()
        sys.exit()

def main():
    game = Game()
    game.run()

if __name__ == "__main__":
    main()
