import pygame
from typing import List, Optional, Dict, Any
from config.settings import PLAYER_SPEED, PLAYER_JUMP_FORCE, GRAVITY, SCREEN_HEIGHT
from data.database import Database
from game.sprite_manager import sprite_manager
from game.items import (
    Inventory, InventoryItem, EquipmentManager, 
    Storage, Consumable, Equipment, create_item
)

class Player(pygame.sprite.Sprite):
    def __init__(self, x: int, y: int, db: Database):
        super().__init__()
        self.db = db
        self.load_player_data()
        
        self.width = 50
        self.height = 80
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        self.velocity_x = 0
        self.velocity_y = 0
        self.is_jumping = False
        self.is_grounded = False
        self.facing_right = True
        
        self.is_attacking = False
        self.attack_cooldown = 0
        self.attack_frame = 0
        self.attack_duration = 15
        self.attack_hitbox = None
        
        self._base_max_hp = self.data['max_hp']
        self._base_max_mp = self.data['max_mp']
        self._base_attack = self.data['attack']
        self._base_defense = self.data['defense']
        self._base_speed = self.data['speed']
        
        self.current_hp = self.data['current_hp']
        self.current_mp = self.data['current_mp']
        self.level = self.data['level']
        self.exp = self.data['exp']
        
        self.inventory = Inventory(db)
        self.equipment_manager = EquipmentManager(db)
        self.storage = Storage(db)
        
        self._update_stats_from_equipment()
        
        self.is_invincible = False
        self.invincible_timer = 0
        self.invincible_duration = 60
        
        self.combo_count = 0
        self.combo_timer = 0
        self.combo_timeout = 30
        
        self.skills: List[Dict[str, Any]] = []
        self.load_skills()
    
    def load_player_data(self):
        self.data = self.db.get_player()
        if not self.data:
            self.data = {
                'max_hp': 100, 'current_hp': 100,
                'max_mp': 50, 'current_mp': 50,
                'level': 1, 'exp': 0,
                'attack': 10, 'defense': 5, 'speed': 5
            }
    
    def _update_stats_from_equipment(self):
        if not hasattr(self, 'equipment_manager'):
            return
        
        stats = self.equipment_manager.get_total_stats()
        
        self.max_hp = self._base_max_hp + stats['hp']
        self.max_mp = self._base_max_mp + stats['mp']
        self.attack_power = self._base_attack + stats['attack']
        self.defense = self._base_defense + stats['defense']
        self.speed = self._base_speed + stats['speed']
        self.critical_bonus = stats.get('critical', 0.0)
    
    def refresh_equipment_stats(self):
        self.equipment_manager._load_from_db()
        self._update_stats_from_equipment()
    
    def equip_item(self, inventory_id: int) -> Dict[str, Any]:
        result = self.equipment_manager.equip(inventory_id, self.level)
        if result.get('success', False):
            self._update_stats_from_equipment()
        return result
    
    def unequip_item(self, slot_type: str) -> Dict[str, Any]:
        result = self.equipment_manager.unequip(slot_type)
        if result.get('success', False):
            self._update_stats_from_equipment()
        return result
    
    def use_consumable(self, inv_item: InventoryItem, in_battle: bool = False) -> Dict[str, Any]:
        if not isinstance(inv_item.item, Consumable):
            return {'success': False, 'message': '该物品不是消耗品'}
        
        if not inv_item.item.can_use(in_battle):
            return {'success': False, 'message': '无法在此时使用该物品'}
        
        result = inv_item.item.use(self)
        
        if result.get('success', False):
            self.inventory.remove_item(inv_item.inventory_id, 1)
        
        return result
    
    def load_skills(self):
        self.skills = self.db.get_player_skills()
        self.unlocked_skills = [s for s in self.skills if s['is_unlocked']]
    
    def handle_input(self, keys, platforms):
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.velocity_x = -self.speed
            self.facing_right = False
        elif keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.velocity_x = self.speed
            self.facing_right = True
        else:
            self.velocity_x = 0
        
        if (keys[pygame.K_w] or keys[pygame.K_UP] or keys[pygame.K_SPACE]) and self.is_grounded:
            self.jump()
        
        if keys[pygame.K_j] and not self.is_attacking and self.attack_cooldown <= 0:
            self.attack()
    
    def jump(self):
        self.velocity_y = -PLAYER_JUMP_FORCE
        self.is_jumping = True
        self.is_grounded = False
    
    def attack(self):
        self.is_attacking = True
        self.attack_frame = 0
        self.attack_cooldown = 30
        self.combo_count += 1
        self.combo_timer = self.combo_timeout
        
        attack_x = self.rect.right if self.facing_right else self.rect.left - 60
        self.attack_hitbox = pygame.Rect(attack_x, self.rect.y + 10, 60, 60)
    
    def use_skill(self, skill_index: int) -> bool:
        if skill_index >= len(self.unlocked_skills):
            return False
        
        skill = self.unlocked_skills[skill_index]
        
        if self.current_mp < skill['mp_cost']:
            return False
        
        if pygame.time.get_ticks() - skill['last_used'] < skill['cooldown'] * 1000:
            return False
        
        self.current_mp -= skill['mp_cost']
        skill['last_used'] = pygame.time.get_ticks()
        
        self.is_attacking = True
        self.attack_frame = 0
        self.attack_duration = 20
        
        skill_range = 80
        attack_x = self.rect.right if self.facing_right else self.rect.left - skill_range
        self.attack_hitbox = pygame.Rect(attack_x, self.rect.y, skill_range, self.rect.height)
        
        self.skill_damage = skill['damage']
        self.skill_type = skill['skill_type']
        
        return True
    
    def apply_damage(self, damage: int):
        if self.is_invincible:
            return
        
        actual_damage = max(1, damage - self.defense // 2)
        self.current_hp -= actual_damage
        
        self.is_invincible = True
        self.invincible_timer = self.invincible_duration
        
        if self.current_hp <= 0:
            self.current_hp = 0
            self.die()
    
    def heal(self, amount: int):
        self.current_hp = min(self.max_hp, self.current_hp + amount)
    
    def restore_mp(self, amount: int):
        self.current_mp = min(self.max_mp, self.current_mp + amount)
    
    def die(self):
        pass
    
    def add_exp(self, amount: int) -> bool:
        result = self.db.add_exp(1, amount)
        if result['leveled_up']:
            self.load_player_data()
            self._base_max_hp = self.data['max_hp']
            self._base_max_mp = self.data['max_mp']
            self._base_attack = self.data['attack']
            self._base_defense = self.data['defense']
            self._base_speed = self.data['speed']
            
            self.current_hp = self.data['current_hp']
            self.current_mp = self.data['current_mp']
            self.level = self.data['level']
            self.exp = self.data['exp']
            
            self._update_stats_from_equipment()
            
            self.load_skills()
            
            return True
        return False
    
    def update(self, platforms, dt):
        self.velocity_y += GRAVITY
        
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        
        if self.is_attacking:
            self.attack_frame += 1
            if self.attack_frame >= self.attack_duration:
                self.is_attacking = False
                self.attack_hitbox = None
        
        if self.is_invincible:
            self.invincible_timer -= 1
            if self.invincible_timer <= 0:
                self.is_invincible = False
        
        if self.combo_timer > 0:
            self.combo_timer -= 1
        else:
            self.combo_count = 0
        
        self.current_mp = min(self.max_mp, self.current_mp + 0.01)
        
        self.rect.x += self.velocity_x
        self.rect.y += self.velocity_y
        
        self.is_grounded = False
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.velocity_y > 0 and self.rect.bottom <= platform.rect.bottom:
                    self.rect.bottom = platform.rect.top
                    self.velocity_y = 0
                    self.is_grounded = True
                    self.is_jumping = False
                elif self.velocity_y < 0:
                    self.rect.top = platform.rect.bottom
                    self.velocity_y = 0
        
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > 1280:
            self.rect.right = 1280
        if self.rect.top > SCREEN_HEIGHT:
            self.current_hp = 0
    
    def draw(self, surface, camera_x=0):
        if self.is_invincible and self.invincible_timer % 10 < 5:
            pass
        else:
            sprite_manager.draw_character(
                surface,
                self.rect.x - camera_x,
                self.rect.y,
                self.width,
                self.height,
                (0, 150, 255),
                self.facing_right,
                self.is_attacking,
                self.is_invincible and self.invincible_timer % 10 >= 5,
                self.is_jumping,
                self.attack_frame,
                "player"
            )
    
    def save_state(self):
        self.db.update_player(
            1,
            current_hp=self.current_hp,
            current_mp=self.current_mp
        )
