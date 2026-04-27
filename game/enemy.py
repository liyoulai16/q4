import pygame
import random
from typing import Dict, Any
from config.settings import GRAVITY, SCREEN_HEIGHT
from game.sprite_manager import sprite_manager
from game.font_manager import font_manager

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x: int, y: int, enemy_data: Dict[str, Any] = None):
        super().__init__()
        
        self.data = enemy_data or {
            'name': '普通敌人',
            'level': 1,
            'max_hp': 50,
            'attack': 5,
            'defense': 2,
            'speed': 2,
            'exp_reward': 20,
            'gold_reward': 10,
            'ai_type': 'basic'
        }
        
        self.is_boss = self.data.get('is_boss', False)
        
        if self.is_boss:
            self.width = 80
            self.height = 100
            self.character_type = "enemy_boss"
        else:
            self.width = 40
            self.height = 60
            self.character_type = "enemy_basic" if self.data.get('name') == '小兵' else "enemy_strong"
        
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y - (self.height - 60)
        
        self.max_hp = self.data['max_hp']
        self.current_hp = self.max_hp
        self.attack_power = self.data['attack']
        self.defense = self.data['defense']
        self.speed = self.data['speed']
        self.level = self.data['level']
        self.exp_reward = self.data['exp_reward']
        self.gold_reward = self.data['gold_reward']
        self.ai_type = self.data['ai_type']
        
        self.velocity_x = 0
        self.velocity_y = 0
        self.facing_right = False
        
        self.patrol_range = 200
        self.start_x = x
        self.direction = 1
        
        self.is_attacking = False
        self.attack_cooldown = 0
        self.attack_frame = 0
        self.attack_duration = 20
        self.attack_hitbox = None
        self.attack_range = 60
        
        self.is_hurt = False
        self.hurt_timer = 0
        self.hurt_duration = 10
        
        self.is_dead = False
        self.death_timer = 0
        self.death_duration = 30
        
        self.detection_range = 300
        self.is_chasing = False
        self.target = None
    
    def set_target(self, target):
        self.target = target
    
    def update_ai(self, player):
        if self.is_dead:
            return
        
        if player:
            distance_x = player.rect.x - self.rect.x
            distance_y = player.rect.y - self.rect.y
            distance = (distance_x ** 2 + distance_y ** 2) ** 0.5
            
            if distance < self.attack_range:
                self.is_chasing = False
                if self.attack_cooldown <= 0:
                    self.attack()
            elif distance < self.detection_range:
                self.is_chasing = True
                if distance_x > 0:
                    self.velocity_x = self.speed
                    self.facing_right = True
                else:
                    self.velocity_x = -self.speed
                    self.facing_right = False
            else:
                self.is_chasing = False
                self.patrol()
        else:
            self.is_chasing = False
            self.patrol()
    
    def patrol(self):
        if self.ai_type == 'basic':
            self.velocity_x = self.speed * self.direction
            
            if self.rect.x > self.start_x + self.patrol_range:
                self.direction = -1
                self.facing_right = False
            elif self.rect.x < self.start_x - self.patrol_range:
                self.direction = 1
                self.facing_right = True
            
            if self.velocity_x > 0:
                self.facing_right = True
            elif self.velocity_x < 0:
                self.facing_right = False
    
    def attack(self):
        if self.is_dead:
            return
        
        self.is_attacking = True
        self.attack_frame = 0
        self.attack_cooldown = 60
        
        attack_x = self.rect.right if self.facing_right else self.rect.left - self.attack_range
        self.attack_hitbox = pygame.Rect(attack_x, self.rect.y, self.attack_range, self.rect.height)
    
    def apply_damage(self, damage: int, knockback: int = 0):
        if self.is_dead:
            return
        
        actual_damage = max(1, damage - self.defense // 2)
        self.current_hp -= actual_damage
        
        self.is_hurt = True
        self.hurt_timer = self.hurt_duration
        
        if knockback > 0:
            if self.facing_right:
                self.velocity_x = -knockback
            else:
                self.velocity_x = knockback
        
        if self.current_hp <= 0:
            self.current_hp = 0
            self.die()
    
    def die(self):
        self.is_dead = True
        self.death_timer = self.death_duration
        self.velocity_x = 0
    
    def update(self, platforms, player):
        if self.is_dead:
            self.death_timer -= 1
            if self.death_timer <= 0:
                self.kill()
            return
        
        self.update_ai(player)
        
        self.velocity_y += GRAVITY
        
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        
        if self.is_attacking:
            self.attack_frame += 1
            if self.attack_frame >= self.attack_duration:
                self.is_attacking = False
                self.attack_hitbox = None
        
        if self.is_hurt:
            self.hurt_timer -= 1
            if self.hurt_timer <= 0:
                self.is_hurt = False
        
        self.rect.x += self.velocity_x
        self.rect.y += self.velocity_y
        
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.velocity_y > 0 and self.rect.bottom <= platform.rect.bottom:
                    self.rect.bottom = platform.rect.top
                    self.velocity_y = 0
        
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()
    
    def draw(self, surface, camera_x=0):
        if self.is_dead:
            alpha = int(255 * (self.death_timer / self.death_duration))
            temp_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            sprite_manager.draw_character(
                temp_surface,
                0, 0,
                self.width, self.height,
                (200, 50, 50),
                self.facing_right,
                self.is_attacking,
                self.is_hurt,
                False,
                self.attack_frame,
                self.character_type
            )
            temp_surface.set_alpha(alpha)
            surface.blit(temp_surface, (self.rect.x - camera_x, self.rect.y))
            return
        
        sprite_manager.draw_character(
            surface,
            self.rect.x - camera_x,
            self.rect.y,
            self.width,
            self.height,
            (200, 50, 50),
            self.facing_right,
            self.is_attacking,
            self.is_hurt,
            False,
            self.attack_frame,
            self.character_type
        )
        
        self.draw_health_bar(surface, camera_x)
    
    def draw_health_bar(self, surface, camera_x):
        if self.is_boss:
            bar_width = 120
            bar_height = 10
            bar_x = self.rect.x - camera_x + (self.rect.width - bar_width) // 2
            bar_y = self.rect.y - 35
            
            name_font = font_manager.get_font(16)
            name_text = f"{self.data.get('name', 'Boss')} Lv.{self.level}"
            name_surface = name_font.render(name_text, True, (255, 100, 100))
            name_rect = name_surface.get_rect(centerx=bar_x + bar_width // 2, top=bar_y - 20)
            surface.blit(name_surface, name_rect)
            
            pygame.draw.rect(surface, (80, 0, 0), (bar_x, bar_y, bar_width, bar_height))
            pygame.draw.rect(surface, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height), 2)
            
            hp_ratio = self.current_hp / self.max_hp
            hp_color = (255, 50, 50) if hp_ratio > 0.3 else (255, 150, 50) if hp_ratio > 0.15 else (255, 255, 50)
            pygame.draw.rect(surface, hp_color, (bar_x + 1, bar_y + 1, int((bar_width - 2) * hp_ratio), bar_height - 2))
        else:
            bar_width = 40
            bar_height = 5
            bar_x = self.rect.x - camera_x + (self.rect.width - bar_width) // 2
            bar_y = self.rect.y - 10
            
            pygame.draw.rect(surface, (100, 0, 0), (bar_x, bar_y, bar_width, bar_height))
            
            hp_ratio = self.current_hp / self.max_hp
            pygame.draw.rect(surface, (255, 0, 0), (bar_x, bar_y, int(bar_width * hp_ratio), bar_height))
