import pygame
import math
from typing import Tuple, List, Optional
from config.settings import WHITE, BLACK, RED, GREEN, BLUE, GRAY, DARK_GRAY, GOLD
from game.font_manager import font_manager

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
        
        self.font = font_manager.get_font(font_size)
    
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
        
        self.font = font_manager.get_font(24)
    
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
        
        self.key_font = font_manager.get_font(16)
        self.name_font = font_manager.get_font(14)
    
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
    
    def _draw_skill_icon(self, surface, skill_type: str, cx: int, cy: int, size: int):
        s = size // 6
        
        if skill_type == "attack":
            self._draw_sword_icon(surface, cx, cy, s)
        elif skill_type == "fireball":
            self._draw_fireball_icon(surface, cx, cy, s)
        elif skill_type == "ice":
            self._draw_ice_icon(surface, cx, cy, s)
        elif skill_type == "heal":
            self._draw_heal_icon(surface, cx, cy, s)
        elif skill_type == "thunder":
            self._draw_thunder_icon(surface, cx, cy, s)
        elif skill_type == "shield":
            self._draw_shield_icon(surface, cx, cy, s)
        elif skill_type == "buff":
            self._draw_buff_icon(surface, cx, cy, s)
        else:
            self._draw_default_icon(surface, cx, cy, s)
    
    def _draw_sword_icon(self, surface, cx: int, cy: int, s: int):
        blade_points = [
            (cx, cy - s * 3),
            (cx + s // 2, cy),
            (cx - s // 2, cy),
        ]
        pygame.draw.polygon(surface, (192, 192, 192), blade_points)
        pygame.draw.polygon(surface, (255, 255, 255), blade_points, 1)
        
        pygame.draw.rect(surface, (139, 69, 19), (cx - s * 2, cy, s * 4, s // 2))
        pygame.draw.rect(surface, (160, 82, 45), (cx - s * 2 + 1, cy + 1, s * 4 - 2, s // 2 - 2))
        
        pygame.draw.rect(surface, (100, 80, 60), (cx - s // 2, cy + s // 2, s, s * 2))
        pygame.draw.rect(surface, (120, 100, 80), (cx - s // 2 + 1, cy + s // 2 + 1, s - 2, s * 2 - 2))
    
    def _draw_fireball_icon(self, surface, cx: int, cy: int, s: int):
        flame_colors = [
            (255, 50, 0),
            (255, 150, 0),
            (255, 255, 100),
        ]
        
        for i in range(3):
            r = s * 2 - i * s // 2
            if r > 0:
                color = flame_colors[min(i, len(flame_colors)-1)]
                pygame.draw.circle(surface, color, (cx, cy), r)
        
        pygame.draw.circle(surface, (255, 255, 200), (cx, cy), s)
        
        flame_points = [
            (cx, cy - s * 3),
            (cx + s // 2, cy - s),
            (cx - s // 2, cy - s),
        ]
        pygame.draw.polygon(surface, (255, 200, 50), flame_points)
    
    def _draw_ice_icon(self, surface, cx: int, cy: int, s: int):
        for i in range(6):
            angle = i * 60
            rad = math.radians(angle)
            end_x = cx + math.cos(rad) * s * 2
            end_y = cy + math.sin(rad) * s * 2
            
            pygame.draw.line(surface, (150, 220, 255), (cx, cy), (int(end_x), int(end_y)), 4)
            pygame.draw.line(surface, (200, 240, 255), (cx, cy), (int(end_x), int(end_y)), 2)
        
        pygame.draw.circle(surface, (180, 230, 255), (cx, cy), s)
        pygame.draw.circle(surface, (220, 245, 255), (cx, cy), s // 2)
    
    def _draw_heal_icon(self, surface, cx: int, cy: int, s: int):
        cross_w = s // 2
        cross_h = s * 2
        
        pygame.draw.rect(surface, (100, 255, 150), (cx - cross_w, cy - cross_h, cross_w * 2, cross_h * 2))
        pygame.draw.rect(surface, (100, 255, 150), (cx - cross_h, cy - cross_w, cross_h * 2, cross_w * 2))
        
        pygame.draw.rect(surface, (150, 255, 180), (cx - cross_w + 2, cy - cross_h + 2, cross_w * 2 - 4, cross_h * 2 - 4))
        pygame.draw.rect(surface, (150, 255, 180), (cx - cross_h + 2, cy - cross_w + 2, cross_h * 2 - 4, cross_w * 2 - 4))
        
        pygame.draw.circle(surface, (255, 255, 200), (cx, cy), s // 2)
    
    def _draw_thunder_icon(self, surface, cx: int, cy: int, s: int):
        bolt_points = [
            (cx + s // 2, cy - s * 3),
            (cx - s, cy),
            (cx, cy),
            (cx - s // 2, cy + s * 3),
            (cx + s, cy),
            (cx, cy),
        ]
        pygame.draw.polygon(surface, (255, 255, 50), bolt_points)
        pygame.draw.polygon(surface, (255, 255, 200), bolt_points, 1)
        
        spark_positions = [
            (cx - s * 2, cy - s),
            (cx + s * 2, cy + s),
            (cx, cy - s * 2),
        ]
        for spark_x, spark_y in spark_positions:
            pygame.draw.circle(surface, (255, 255, 150), (int(spark_x), int(spark_y)), s // 2)
    
    def _draw_shield_icon(self, surface, cx: int, cy: int, s: int):
        shield_points = [
            (cx, cy - s * 2.5),
            (cx + s * 2, cy - s),
            (cx + s * 2, cy + s),
            (cx, cy + s * 2),
            (cx - s * 2, cy + s),
            (cx - s * 2, cy - s),
        ]
        pygame.draw.polygon(surface, (100, 150, 200), shield_points)
        pygame.draw.polygon(surface, (150, 200, 255), shield_points, 2)
        
        inner_points = [
            (cx, cy - s * 1.5),
            (cx + s * 1.2, cy - s // 2),
            (cx + s * 1.2, cy + s // 2),
            (cx, cy + s * 1.2),
            (cx - s * 1.2, cy + s // 2),
            (cx - s * 1.2, cy - s // 2),
        ]
        pygame.draw.polygon(surface, (70, 120, 170), inner_points)
        
        pygame.draw.circle(surface, (200, 220, 255), (cx, cy), s // 2)
    
    def _draw_buff_icon(self, surface, cx: int, cy: int, s: int):
        star_points = []
        for i in range(5):
            angle = i * 72 - 90
            rad = math.radians(angle)
            star_points.append((cx + math.cos(rad) * s * 2, cy + math.sin(rad) * s * 2))
            
            inner_angle = angle + 36
            inner_rad = math.radians(inner_angle)
            star_points.append((cx + math.cos(inner_rad) * s, cy + math.sin(inner_rad) * s))
        
        pygame.draw.polygon(surface, (255, 200, 50), star_points)
        pygame.draw.polygon(surface, (255, 255, 150), star_points, 2)
        
        pygame.draw.circle(surface, (255, 255, 200), (cx, cy), s // 2)
    
    def _draw_default_icon(self, surface, cx: int, cy: int, s: int):
        pygame.draw.circle(surface, (150, 150, 180), (cx, cy), s * 2)
        pygame.draw.circle(surface, (100, 100, 130), (cx, cy), s * 1.5)
        pygame.draw.circle(surface, (180, 180, 200), (cx, cy), s)
        
        pygame.draw.line(surface, (200, 200, 220), (cx - s, cy), (cx + s, cy), 3)
        pygame.draw.line(surface, (200, 200, 220), (cx, cy - s), (cx, cy + s), 3)
    
    def _draw_slot_background(self, surface, rarity: str = "common"):
        rarity_colors = {
            "common": ((80, 80, 100), (100, 100, 120)),
            "uncommon": ((60, 100, 60), (80, 130, 80)),
            "rare": ((60, 80, 130), (80, 110, 160)),
            "epic": ((100, 60, 100), (130, 80, 130)),
            "legendary": ((130, 100, 30), (180, 150, 50)),
        }
        
        bg_color, highlight_color = rarity_colors.get(rarity, rarity_colors["common"])
        
        pygame.draw.rect(surface, bg_color, (self.x, self.y, self.size, self.size))
        
        pygame.draw.rect(surface, highlight_color, (self.x, self.y, self.size, 3))
        pygame.draw.rect(surface, highlight_color, (self.x, self.y, 3, self.size))
        
        pygame.draw.rect(surface, (40, 40, 60), (self.x, self.y + self.size - 2, self.size, 2))
        pygame.draw.rect(surface, (40, 40, 60), (self.x + self.size - 2, self.y, 2, self.size))
        
        border_color = {
            "common": WHITE,
            "uncommon": (100, 200, 100),
            "rare": (100, 150, 255),
            "epic": (200, 100, 200),
            "legendary": GOLD,
        }.get(rarity, WHITE)
        
        pygame.draw.rect(surface, border_color, (self.x, self.y, self.size, self.size), 1)
    
    def draw(self, surface):
        if not self.visible:
            return
        
        if self.is_selected:
            pygame.draw.rect(surface, GOLD, (self.x - 3, self.y - 3, self.size + 6, self.size + 6), 3)
        
        if self.is_locked:
            pygame.draw.rect(surface, DARK_GRAY, (self.x, self.y, self.size, self.size))
            pygame.draw.rect(surface, (60, 60, 80), (self.x, self.y, self.size, self.size), 1)
            
            lock_cx = self.x + self.size // 2
            lock_cy = self.y + self.size // 2
            s = self.size // 8
            
            pygame.draw.rect(surface, (80, 80, 100), (lock_cx - s * 2, lock_cy, s * 4, s * 2))
            pygame.draw.arc(surface, (80, 80, 100), (lock_cx - s * 1.5, lock_cy - s * 2, s * 3, s * 3), 3.14, 0, 3)
        else:
            skill_rarity = "common"
            if self.skill:
                skill_type = self.skill.get('skill_type', 'attack')
                if skill_type in ['fireball', 'thunder']:
                    skill_rarity = "rare"
                elif skill_type in ['heal', 'shield', 'buff']:
                    skill_rarity = "uncommon"
            
            self._draw_slot_background(surface, skill_rarity)
            
            if self.skill:
                skill_type = self.skill.get('skill_type', 'attack')
                icon_size = self.size // 3
                
                icon_surface = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
                self._draw_skill_icon(icon_surface, skill_type, self.size // 2, self.size // 2, icon_size)
                surface.blit(icon_surface, (self.x, self.y))
        
        key_surface = self.key_font.render(self.keybind, True, WHITE)
        key_bg = pygame.Surface((key_surface.get_width() + 6, key_surface.get_height() + 4), pygame.SRCALPHA)
        pygame.draw.rect(key_bg, (0, 0, 0, 150), (0, 0, key_bg.get_width(), key_bg.get_height()))
        surface.blit(key_bg, (self.x + 2, self.y + 2))
        surface.blit(key_surface, (self.x + 5, self.y + 4))
        
        if self.cooldown_progress > 0 and self.skill:
            cooldown_overlay = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
            overlay_alpha = 180
            pygame.draw.rect(cooldown_overlay, (30, 30, 50, overlay_alpha), (0, 0, self.size, self.size))
            
            cooldown_height = int(self.size * self.cooldown_progress)
            cooldown_surface = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
            pygame.draw.rect(cooldown_surface, (50, 50, 70, 220), (0, self.size - cooldown_height, self.size, cooldown_height))
            
            surface.blit(cooldown_overlay, (self.x, self.y))
            surface.blit(cooldown_surface, (self.x, self.y))
            
            remaining = int(self.skill.get('cooldown', 0) * self.cooldown_progress + 0.9)
            if remaining > 0:
                cd_font = font_manager.get_font(20)
                cd_surface = cd_font.render(str(remaining), True, WHITE)
                cd_rect = cd_surface.get_rect(center=(self.x + self.size // 2, self.y + self.size // 2))
                
                cd_bg = pygame.Surface((cd_surface.get_width() + 8, cd_surface.get_height() + 4), pygame.SRCALPHA)
                pygame.draw.rect(cd_bg, (0, 0, 0, 180), (0, 0, cd_bg.get_width(), cd_bg.get_height()))
                surface.blit(cd_bg, (cd_rect.x - 4, cd_rect.y - 2))
                surface.blit(cd_surface, cd_rect)

class HUD:
    def __init__(self, player, screen_width: int = 1280, screen_height: int = 720):
        self.player = player
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        self.health_bar = HealthBar(20, 20, 250, 30, player.max_hp, player.current_hp)
        self.mana_bar = ManaBar(20, 55, 200, 20, player.max_mp, player.current_mp)
        
        self.font_large = font_manager.get_font(36)
        self.font_medium = font_manager.get_font(28)
        self.font_small = font_manager.get_font(20)
        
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
    
    def _draw_gold_icon(self, surface, x: int, y: int, size: int):
        s = size // 4
        
        pygame.draw.circle(surface, (218, 165, 32), (x + s * 2, y + s * 2), s * 2)
        pygame.draw.circle(surface, (255, 215, 0), (x + s * 2, y + s * 2), s * 2 - 2)
        
        pygame.draw.ellipse(surface, (255, 230, 150), (x + s, y + s, s * 2, s * 2))
        pygame.draw.ellipse(surface, (255, 255, 200), (x + s, y + s, s, s))
        
        pygame.draw.line(surface, (200, 150, 0), (x + s * 2, y + s), (x + s * 2, y + s * 3), 2)
        pygame.draw.line(surface, (200, 150, 0), (x + s, y + s * 2), (x + s * 3, y + s * 2), 2)
    
    def draw(self, surface):
        self.health_bar.draw(surface)
        self.mana_bar.draw(surface)
        
        level_text = f"等级: {self.player.level}"
        level_surface = self.font_medium.render(level_text, True, WHITE)
        surface.blit(level_surface, (20, 90))
        
        exp_text = f"经验: {self.player.exp}/{self.player.data.get('exp_to_next_level', 100)}"
        exp_surface = self.font_small.render(exp_text, True, GRAY)
        surface.blit(exp_surface, (20, 120))
        
        gold_x = 20
        gold_y = 145
        gold_size = 20
        self._draw_gold_icon(surface, gold_x, gold_y, gold_size)
        
        gold_amount = self.player.data.get('gold', self.player.gold) if hasattr(self.player, 'data') else self.player.gold
        gold_text = f"{gold_amount}"
        gold_surface = self.font_medium.render(gold_text, True, GOLD)
        surface.blit(gold_surface, (gold_x + gold_size + 10, gold_y + 5))
        
        gold_label_surface = self.font_small.render("金币", True, GRAY)
        surface.blit(gold_label_surface, (gold_x + gold_size + 10, gold_y + gold_size + 5))
        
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
