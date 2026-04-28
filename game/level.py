import pygame
import random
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
        self.level_number = self.level_data.get('level_number', 1)
        
        self.player_start_x = 100
        self.player_start_y = 500
        self.goal_x = 1700
        self.goal_y = 500
        
        self.goal_rect = pygame.Rect(self.goal_x, self.goal_y - 80, 50, 80)
        
        self.camera_x = 0
        self.camera_smoothing = 0.1
        self.level_width = 2000
        self.time_of_day = "day"
        
        self._create_default_platforms()
        self._create_enemies_by_level()
    
    def _create_default_platforms(self):
        self.platforms.add(Platform(0, 600, 2000, 120, (80, 80, 80), is_ground=True))
        
        self.platforms.add(Platform(300, 500, 200, 30, (100, 100, 100)))
        self.platforms.add(Platform(600, 420, 150, 30, (100, 100, 100)))
        self.platforms.add(Platform(900, 350, 200, 30, (100, 100, 100)))
        self.platforms.add(Platform(1200, 450, 150, 30, (100, 100, 100)))
        self.platforms.add(Platform(1500, 380, 200, 30, (100, 100, 100)))
    
    def _create_enemies_by_level(self):
        level_num = self.level_number
        
        base_enemy_count = 3 + (level_num - 1) // 2
        enemy_count = min(base_enemy_count, 8)
        
        self.enemy_spawns = []
        
        spawn_positions = [
            {'x': 400, 'y': 540},
            {'x': 700, 'y': 360},
            {'x': 1000, 'y': 290},
            {'x': 1200, 'y': 390},
            {'x': 900, 'y': 290},
            {'x': 600, 'y': 360},
            {'x': 300, 'y': 440},
            {'x': 1400, 'y': 320},
        ]
        
        for i in range(enemy_count):
            if i < len(spawn_positions):
                pos = spawn_positions[i]
            else:
                pos = {'x': random.randint(300, 1500), 'y': 540}
            
            if level_num >= 3 and i == enemy_count - 1:
                enemy_type = 'strong'
            elif level_num >= 2 and random.random() < 0.2:
                enemy_type = 'strong'
            else:
                enemy_type = 'basic'
            
            self.enemy_spawns.append({
                'x': pos['x'],
                'y': pos['y'],
                'type': enemy_type
            })
        
        if self._is_boss_level():
            self.enemy_spawns.append({
                'x': 1600,
                'y': 480,
                'type': 'boss'
            })
    
    def _is_boss_level(self) -> bool:
        level_num = self.level_number
        return level_num in [5, 9, 13, 17, 18]
    
    def get_enemy_data(self, spawn_index: int) -> dict:
        level_num = self.level_number
        difficulty_scaling = 1.0 + (level_num - 1) * 0.25
        
        enemy_types = {
            'basic': {
                'name': '小兵',
                'level': 1,
                'max_hp': int(200 * difficulty_scaling),
                'attack': int(8 * difficulty_scaling),
                'defense': int(4 * difficulty_scaling),
                'speed': 2,
                'exp_reward': int(30 * difficulty_scaling),
                'gold_reward': int(15 * difficulty_scaling),
                'ai_type': 'basic'
            },
            'strong': {
                'name': '精英敌人',
                'level': 3,
                'max_hp': int(500 * difficulty_scaling),
                'attack': int(15 * difficulty_scaling),
                'defense': int(8 * difficulty_scaling),
                'speed': 2.5,
                'exp_reward': int(80 * difficulty_scaling),
                'gold_reward': int(50 * difficulty_scaling),
                'ai_type': 'aggressive'
            },
            'boss': {
                'name': self._get_boss_name(),
                'level': level_num,
                'max_hp': int(1500 * difficulty_scaling),
                'attack': int(30 * difficulty_scaling),
                'defense': int(15 * difficulty_scaling),
                'speed': 1.5,
                'exp_reward': int(300 * difficulty_scaling),
                'gold_reward': int(200 * difficulty_scaling),
                'ai_type': 'boss',
                'is_boss': True
            }
        }
        
        spawn = self.enemy_spawns[spawn_index] if spawn_index < len(self.enemy_spawns) else {}
        enemy_type = spawn.get('type', 'basic')
        
        base_data = enemy_types.get(enemy_type, enemy_types['basic']).copy()
        base_data['level'] = max(base_data['level'], level_num)
        
        return base_data
    
    def _get_boss_name(self) -> str:
        level_num = self.level_number
        boss_names = {
            5: '森林守护者',
            9: '遗迹守卫者',
            13: '暗影领主',
            17: '虚空先驱',
            18: '虚空领主'
        }
        return boss_names.get(level_num, 'Boss')
    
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
