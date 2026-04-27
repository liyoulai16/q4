import pygame
from typing import List, Tuple
from config.settings import WHITE
from game.sprite_manager import sprite_manager

class Platform(pygame.sprite.Sprite):
    def __init__(self, x: int, y: int, width: int, height: int, color: Tuple[int, int, int] = (100, 100, 100), is_ground: bool = False):
        super().__init__()
        self.width = width
        self.height = height
        self.is_ground = is_ground
        self.image = pygame.Surface((width, height))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

class Level:
    def __init__(self, level_data: dict = None):
        self.platforms = pygame.sprite.Group()
        self.enemy_spawns = []
        self.level_data = level_data or {}
        
        self.name = self.level_data.get('name', '未命名关卡')
        self.description = self.level_data.get('description', '')
        self.reward_exp = self.level_data.get('reward_exp', 50)
        self.reward_gold = self.level_data.get('reward_gold', 20)
        
        self.player_start_x = 100
        self.player_start_y = 500
        self.goal_x = 1100
        self.goal_y = 500
        
        self.goal_rect = pygame.Rect(self.goal_x, self.goal_y - 80, 50, 80)
        
        self.camera_x = 0
        self.camera_smoothing = 0.1
        self.level_width = 2000
        self.time_of_day = "day"
        
        self._create_default_platforms()
        self._create_default_enemies()
    
    def _create_default_platforms(self):
        self.platforms.add(Platform(0, 600, 2000, 120, (80, 80, 80), is_ground=True))
        
        self.platforms.add(Platform(300, 500, 200, 30, (100, 100, 100)))
        self.platforms.add(Platform(600, 420, 150, 30, (100, 100, 100)))
        self.platforms.add(Platform(900, 350, 200, 30, (100, 100, 100)))
        self.platforms.add(Platform(1200, 450, 150, 30, (100, 100, 100)))
        self.platforms.add(Platform(1500, 380, 200, 30, (100, 100, 100)))
    
    def _create_default_enemies(self):
        self.enemy_spawns = [
            {'x': 400, 'y': 540, 'type': 'basic'},
            {'x': 700, 'y': 360, 'type': 'basic'},
            {'x': 1000, 'y': 290, 'type': 'basic'},
            {'x': 1400, 'y': 540, 'type': 'basic'},
        ]
    
    def get_enemy_data(self, spawn_index: int) -> dict:
        enemy_types = {
            'basic': {
                'name': '小兵',
                'level': 1,
                'max_hp': 50,
                'attack': 5,
                'defense': 2,
                'speed': 2,
                'exp_reward': 20,
                'gold_reward': 10,
                'ai_type': 'basic'
            },
            'strong': {
                'name': '精英敌人',
                'level': 3,
                'max_hp': 100,
                'attack': 10,
                'defense': 5,
                'speed': 2.5,
                'exp_reward': 50,
                'gold_reward': 30,
                'ai_type': 'basic'
            }
        }
        
        spawn = self.enemy_spawns[spawn_index] if spawn_index < len(self.enemy_spawns) else {}
        enemy_type = spawn.get('type', 'basic')
        
        return enemy_types.get(enemy_type, enemy_types['basic'])
    
    def update_camera(self, player):
        target_camera_x = player.rect.centerx - 640
        
        if target_camera_x < 0:
            target_camera_x = 0
        if target_camera_x > self.level_width - 1280:
            target_camera_x = self.level_width - 1280
        
        self.camera_x += (target_camera_x - self.camera_x) * self.camera_smoothing
        self.camera_x = int(self.camera_x)
    
    def check_goal(self, player) -> bool:
        return player.rect.colliderect(self.goal_rect)
    
    def draw(self, surface, screen_width: int = 1280, screen_height: int = 720):
        sprite_manager.draw_background(surface, screen_width, screen_height, self.camera_x, self.time_of_day)
        
        for platform in self.platforms:
            sprite_manager.draw_platform(
                surface,
                platform.rect.x - self.camera_x,
                platform.rect.y,
                platform.rect.width,
                platform.rect.height,
                (100, 100, 100),
                platform.is_ground
            )
        
        goal_surface = pygame.Surface((self.goal_rect.width, self.goal_rect.height), pygame.SRCALPHA)
        pygame.draw.polygon(goal_surface, (255, 215, 0, 200), [
            (self.goal_rect.width // 2, 0),
            (0, self.goal_rect.height),
            (self.goal_rect.width, self.goal_rect.height),
        ])
        
        pulse = (pygame.time.get_ticks() // 300) % 2 == 0
        if pulse:
            glow_surface = pygame.Surface((self.goal_rect.width + 20, self.goal_rect.height + 20), pygame.SRCALPHA)
            pygame.draw.polygon(glow_surface, (255, 255, 100, 100), [
                ((self.goal_rect.width + 20) // 2, 0),
                (0, self.goal_rect.height + 20),
                (self.goal_rect.width + 20, self.goal_rect.height + 20),
            ])
            surface.blit(glow_surface, (self.goal_rect.x - self.camera_x - 10, self.goal_rect.y - 10))
        
        surface.blit(goal_surface, (self.goal_rect.x - self.camera_x, self.goal_rect.y))
