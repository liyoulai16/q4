import pygame
from typing import Tuple, List, Optional
from config.settings import WHITE, BLACK, RED, GREEN, BLUE, GRAY, GOLD

class UIElement:
    def __init__(self, x: int, y: int, width: int, height: int):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.visible = True
    
    def draw(self, surface):
        pass
    
    def handle_event(self, event):
        pass

class Button(UIElement):
    def __init__(self, x: int, y: int, width: int, height: int, text: str, 
                 font_size: int = 36, callback=None):
        super().__init__(x, y, width, height)
        self.text = text
        self.font_size = font_size
        self.callback = callback
        self.hovered = False
        self.pressed = False
        
        try:
            self.font = pygame.font.Font(None, font_size)
        except:
            self.font = pygame.font.SysFont('arial', font_size)
    
    def draw(self, surface):
        if not self.visible:
            return
        
        if self.pressed:
            color = (80, 80, 80)
        elif self.hovered:
            color = (150, 150, 150)
        else:
            color = (100, 100, 100)
        
        pygame.draw.rect(surface, color, (self.x, self.y, self.width, self.height))
        pygame.draw.rect(surface, WHITE, (self.x, self.y, self.width, self.height), 2)
        
        text_surface = self.font.render(self.text, True, WHITE)
        text_rect = text_surface.get_rect(center=(self.x + self.width // 2, self.y + self.height // 2))
        surface.blit(text_surface, text_rect)
    
    def handle_event(self, event, mouse_pos: Tuple[int, int]):
        if not self.visible:
            return False
        
        self.hovered = self.x <= mouse_pos[0] <= self.x + self.width and \
                       self.y <= mouse_pos[1] <= self.y + self.height
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.hovered:
                self.pressed = True
                return True
        
        if event.type == pygame.MOUSEBUTTONUP:
            if self.pressed and self.hovered:
                if self.callback:
                    self.callback()
            self.pressed = False
        
        return False

class HealthBar(UIElement):
    def __init__(self, x: int, y: int, width: int, height: int, 
                 max_value: int, current_value: int, 
                 bg_color: Tuple[int, int, int] = (50, 0, 0),
                 fill_color: Tuple[int, int, int] = RED):
        super().__init__(x, y, width, height)
        self.max_value = max_value
        self.current_value = current_value
        self.bg_color = bg_color
        self.fill_color = fill_color
        self.target_value = current_value
        
        try:
            self.font = pygame.font.Font(None, 24)
        except:
            self.font = pygame.font.SysFont('arial', 24)
    
    def set_value(self, value: int, max_value: int = None):
        self.current_value = value
        if max_value is not None:
            self.max_value = max_value
        self.target_value = self.current_value
    
    def draw(self, surface):
        if not self.visible:
            return
        
        pygame.draw.rect(surface, self.bg_color, (self.x, self.y, self.width, self.height))
        
        ratio = self.current_value / self.max_value if self.max_value > 0 else 0
        fill_width = int(self.width * ratio)
        pygame.draw.rect(surface, self.fill_color, (self.x, self.y, fill_width, self.height))
        
        pygame.draw.rect(surface, WHITE, (self.x, self.y, self.width, self.height), 1)
        
        text = f"{int(self.current_value)}/{self.max_value}"
        text_surface = self.font.render(text, True, WHITE)
        text_rect = text_surface.get_rect(center=(self.x + self.width // 2, self.y + self.height // 2))
        surface.blit(text_surface, text_rect)

class ManaBar(HealthBar):
    def __init__(self, x: int, y: int, width: int, height: int, 
                 max_value: int, current_value: int):
        super().__init__(x, y, width, height, max_value, current_value,
                        bg_color=(0, 0, 50), fill_color=BLUE)

class SkillSlot(UIElement):
    def __init__(self, x: int, y: int, size: int, skill: dict = None, 
                 keybind: str = "", index: int = 0, callback=None):
        super().__init__(x, y, size, size)
        self.skill = skill
        self.keybind = keybind
        self.index = index
        self.size = size
        self.callback = callback
        self.cooldown_progress = 0
        self.is_locked = skill is None or not skill.get('is_unlocked', False)
        self.is_selected = False
        
        try:
            self.key_font = pygame.font.Font(None, 16)
            self.name_font = pygame.font.Font(None, 14)
        except:
            self.key_font = pygame.font.SysFont('arial', 16)
            self.name_font = pygame.font.SysFont('arial', 14)
    
    def update_skill(self, skill: dict, current_time: int = 0):
        self.skill = skill
        self.is_locked = skill is None or not skill.get('is_unlocked', False)
        
        if skill:
            last_used = skill.get('last_used', 0)
            cooldown = skill.get('cooldown', 0) * 1000
            if cooldown > 0 and current_time < last_used + cooldown:
                remaining = last_used + cooldown - current_time
                self.cooldown_progress = remaining / cooldown
            else:
                self.cooldown_progress = 0
    
    def draw(self, surface):
        if not self.visible:
            return
        
        if self.is_selected:
            pygame.draw.rect(surface, GOLD, (self.x - 2, self.y - 2, self.size + 4, self.size + 4), 2)
        
        if self.is_locked:
            pygame.draw.rect(surface, DARK_GRAY, (self.x, self.y, self.size, self.size))
        elif self.cooldown_progress > 0:
            pygame.draw.rect(surface, (80, 80, 100), (self.x, self.y, self.size, self.size))
        else:
            pygame.draw.rect(surface, (100, 120, 150), (self.x, self.y, self.size, self.size))
        
        pygame.draw.rect(surface, WHITE, (self.x, self.y, self.size, self.size), 1)
        
        if self.skill and not self.is_locked:
            name = self.skill.get('name', '')
            if len(name) > 4:
                name = name[:4]
            text_surface = self.name_font.render(name, True, WHITE)
            text_rect = text_surface.get_rect(center=(self.x + self.size // 2, self.y + self.size // 2))
            surface.blit(text_surface, text_rect)
        
        key_surface = self.key_font.render(self.keybind, True, WHITE)
        key_rect = key_surface.get_rect(topleft=(self.x + 3, self.y + 3))
        surface.blit(key_surface, key_rect)
        
        if self.cooldown_progress > 0:
            overlay = pygame.Surface((self.size, self.size))
            overlay.set_alpha(180)
            overlay.fill((50, 50, 50))
            cooldown_height = int(self.size * self.cooldown_progress)
            surface.blit(overlay, (self.x, self.y + self.size - cooldown_height),
                        (0, self.size - cooldown_height, self.size, cooldown_height))
            
            remaining = int(self.skill.get('cooldown', 0) * self.cooldown_progress + 0.9)
            if remaining > 0:
                cd_surface = self.key_font.render(str(remaining), True, WHITE)
                cd_rect = cd_surface.get_rect(center=(self.x + self.size // 2, self.y + self.size // 2))
                surface.blit(cd_surface, cd_rect)

class HUD:
    def __init__(self, player, screen_width: int = 1280, screen_height: int = 720):
        self.player = player
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        self.health_bar = HealthBar(20, 20, 250, 30, player.max_hp, player.current_hp)
        self.mana_bar = ManaBar(20, 55, 200, 20, player.max_mp, player.current_mp)
        
        try:
            self.font_large = pygame.font.Font(None, 36)
            self.font_medium = pygame.font.Font(None, 28)
            self.font_small = pygame.font.Font(None, 20)
        except:
            self.font_large = pygame.font.SysFont('arial', 36)
            self.font_medium = pygame.font.SysFont('arial', 28)
            self.font_small = pygame.font.SysFont('arial', 20)
        
        self.skill_slots: List[SkillSlot] = []
        self._create_skill_slots()
        
        self.show_level_up = False
        self.level_up_timer = 0
        self.level_up_duration = 120
        
        self.show_damage_numbers = []
        self.damage_number_duration = 60
    
    def _create_skill_slots(self):
        slot_size = 50
        slot_margin = 10
        start_x = 20
        start_y = self.screen_height - slot_size - 20
        
        keybinds = ['1', '2', '3', '4', '5']
        
        for i in range(5):
            x = start_x + i * (slot_size + slot_margin)
            skill = None
            if i < len(self.player.unlocked_skills):
                skill = self.player.unlocked_skills[i]
            
            slot = SkillSlot(x, start_y, slot_size, skill, keybinds[i], i)
            self.skill_slots.append(slot)
    
    def update(self):
        self.health_bar.set_value(self.player.current_hp, self.player.max_hp)
        self.mana_bar.set_value(self.player.current_mp, self.player.max_mp)
        
        current_time = pygame.time.get_ticks()
        for i, slot in enumerate(self.skill_slots):
            if i < len(self.player.unlocked_skills):
                slot.update_skill(self.player.unlocked_skills[i], current_time)
            else:
                slot.update_skill(None)
        
        if self.show_level_up:
            self.level_up_timer -= 1
            if self.level_up_timer <= 0:
                self.show_level_up = False
        
        self.show_damage_numbers = [
            (text, x, y, timer - 1) 
            for text, x, y, timer in self.show_damage_numbers 
            if timer > 0
        ]
    
    def add_damage_number(self, damage: int, x: int, y: int, is_heal: bool = False):
        color = GREEN if is_heal else RED
        text = f"+{damage}" if is_heal else f"-{damage}"
        self.show_damage_numbers.append((text, x, y, self.damage_number_duration))
    
    def trigger_level_up(self, new_level: int):
        self.show_level_up = True
        self.level_up_timer = self.level_up_duration
    
    def draw(self, surface):
        self.health_bar.draw(surface)
        self.mana_bar.draw(surface)
        
        level_text = f"等级: {self.player.level}"
        level_surface = self.font_medium.render(level_text, True, WHITE)
        surface.blit(level_surface, (20, 90))
        
        exp_text = f"经验: {self.player.exp}/{self.player.data.get('exp_to_next_level', 100)}"
        exp_surface = self.font_small.render(exp_text, True, GRAY)
        surface.blit(exp_surface, (20, 120))
        
        if self.player.combo_count > 1:
            combo_text = f"{self.player.combo_count}连击!"
            combo_surface = self.font_large.render(combo_text, True, GOLD)
            combo_rect = combo_surface.get_rect(center=(self.screen_width // 2, 100))
            surface.blit(combo_surface, combo_rect)
        
        for slot in self.skill_slots:
            slot.draw(surface)
        
        if self.show_level_up:
            overlay = pygame.Surface((self.screen_width, self.screen_height))
            overlay.set_alpha(100)
            overlay.fill((255, 215, 0))
            surface.blit(overlay, (0, 0))
            
            level_up_text = f"等级提升! Lv.{self.player.level}"
            level_up_surface = self.font_large.render(level_up_text, True, GOLD)
            level_up_rect = level_up_surface.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
            surface.blit(level_up_surface, level_up_rect)
        
        for text, x, y, timer in self.show_damage_numbers:
            alpha = int(255 * (timer / self.damage_number_duration))
            text_surface = self.font_medium.render(text, True, GREEN if '+' in text else RED)
            text_surface.set_alpha(alpha)
            y_offset = self.damage_number_duration - timer
            surface.blit(text_surface, (x, y - y_offset))
