import pygame
import math
from typing import Optional, List, Dict, Any
from config.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, GRAY, DARK_GRAY, LIGHT_GRAY, GOLD, GameState
)
from game.scene_manager import Scene
from game.player import Player
from game.enemy import Enemy
from game.level import Level
from game.ui import HUD, Button
from game.cutscene import CutsceneManager
from game.font_manager import font_manager
from game.sprite_manager import sprite_manager
from data.database import Database

class Projectile:
    def __init__(self, x: int, y: int, velocity_x: int, velocity_y: int, 
                 damage: int, skill_type: str, max_distance: int = 400):
        self.x = x
        self.y = y
        self.start_x = x
        self.start_y = y
        self.velocity_x = velocity_x
        self.velocity_y = velocity_y
        self.damage = damage
        self.skill_type = skill_type
        self.max_distance = max_distance
        self.frame = 0
        self.alive = True
        self.hitbox = pygame.Rect(x - 15, y - 15, 30, 30)
    
    def update(self):
        self.x += self.velocity_x
        self.y += self.velocity_y
        self.frame += 1
        self.hitbox.center = (self.x, self.y)
        
        distance = math.sqrt((self.x - self.start_x)**2 + (self.y - self.start_y)**2)
        if distance > self.max_distance:
            self.alive = False
    
    def draw(self, surface, camera_x: int = 0):
        screen_x = self.x - camera_x
        screen_y = self.y
        
        facing_right = self.velocity_x >= 0
        sprite_manager.draw_skill_effect(
            surface,
            screen_x,
            screen_y,
            self.skill_type,
            self.frame,
            facing_right,
            "active"
        )

class Explosion:
    def __init__(self, x: int, y: int, skill_type: str, max_frames: int = 15):
        self.x = x
        self.y = y
        self.skill_type = skill_type
        self.frame = 0
        self.max_frames = max_frames
        self.alive = True
    
    def update(self):
        self.frame += 1
        if self.frame >= self.max_frames:
            self.alive = False
    
    def draw(self, surface, camera_x: int = 0):
        screen_x = self.x - camera_x
        screen_y = self.y
        
        sprite_manager.draw_skill_effect(
            surface,
            screen_x,
            screen_y,
            self.skill_type,
            self.frame,
            True,
            "explosion"
        )

class MainMenuScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.db = game.db
        
        self.title_font = font_manager.get_font(72)
        self.menu_font = font_manager.get_font(48)
        
        center_x = SCREEN_WIDTH // 2
        button_width = 250
        button_height = 60
        start_y = 350
        button_spacing = 80
        
        self.start_button = Button(
            center_x - button_width // 2, start_y,
            button_width, button_height, "开始游戏",
            callback=self.start_game
        )
        
        self.continue_button = Button(
            center_x - button_width // 2, start_y + button_spacing,
            button_width, button_height, "继续游戏",
            callback=self.continue_game
        )
        
        self.exit_button = Button(
            center_x - button_width // 2, start_y + button_spacing * 2,
            button_width, button_height, "退出游戏",
            callback=self.exit_game
        )
        
        self.buttons = [self.start_button, self.continue_button, self.exit_button]
    
    def start_game(self):
        self.next_scene = "cutscene"
    
    def continue_game(self):
        self.next_scene = "game"
    
    def exit_game(self):
        pygame.event.post(pygame.event.Event(pygame.QUIT))
    
    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()
        
        for event in events:
            for button in self.buttons:
                button.handle_event(event, mouse_pos)
    
    def update(self, dt):
        pass
    
    def draw(self, surface):
        surface.fill((30, 30, 50))
        
        title_text = "冒险传说"
        title_surface = self.title_font.render(title_text, True, GOLD)
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, 200))
        surface.blit(title_surface, title_rect)
        
        subtitle_text = "剧情向2D横版冒险游戏"
        subtitle_surface = self.menu_font.render(subtitle_text, True, GRAY)
        subtitle_rect = subtitle_surface.get_rect(center=(SCREEN_WIDTH // 2, 280))
        surface.blit(subtitle_surface, subtitle_rect)
        
        for button in self.buttons:
            button.draw(surface)

class GameScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.db = game.db
        
        self.player = Player(100, 500, self.db)
        
        self.level = Level()
        self.enemies = pygame.sprite.Group()
        self._spawn_enemies()
        
        self.hud = HUD(self.player, SCREEN_WIDTH, SCREEN_HEIGHT)
        
        self.is_paused = False
        self.is_victory = False
        self.is_game_over = False
        
        self.damage_numbers = []
        
        self.selected_skill_index = 0
        
        self.active_effects: List[Dict[str, Any]] = []
        
        self.projectiles: List[Projectile] = []
        self.explosions: List[Explosion] = []
    
    def _spawn_enemies(self):
        for i, spawn in enumerate(self.level.enemy_spawns):
            enemy_data = self.level.get_enemy_data(i)
            enemy = Enemy(spawn['x'], spawn['y'], enemy_data)
            enemy.set_target(self.player)
            self.enemies.add(enemy)
    
    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.is_paused = not self.is_paused
                    if self.is_paused:
                        self.next_scene = "pause"
                
                if event.key == pygame.K_1:
                    self._use_skill(0)
                elif event.key == pygame.K_2:
                    self._use_skill(1)
                elif event.key == pygame.K_3:
                    self._use_skill(2)
                elif event.key == pygame.K_4:
                    self._use_skill(3)
                elif event.key == pygame.K_5:
                    self._use_skill(4)
    
    def _use_skill(self, index: int):
        if self.player.use_skill(index):
            if index < len(self.player.unlocked_skills):
                skill = self.player.unlocked_skills[index]
                skill_name = skill.get('name', '').lower()
                skill_damage = skill.get('damage', self.player.attack_power)
                
                effect_type = "basic"
                is_projectile = False
                projectile_speed = 8
                
                if "火球" in skill_name or "fire" in skill_name:
                    effect_type = "fireball"
                    is_projectile = True
                elif "冰霜" in skill_name or "ice" in skill_name or "刃" in skill_name:
                    effect_type = "ice"
                    is_projectile = True
                    projectile_speed = 7
                elif "雷电" in skill_name or "thunder" in skill_name:
                    effect_type = "thunder"
                elif "治疗" in skill_name or "heal" in skill_name:
                    effect_type = "heal"
                elif "护盾" in skill_name or "shield" in skill_name:
                    effect_type = "shield"
                
                effect_x = self.player.rect.centerx
                effect_y = self.player.rect.centery
                
                if is_projectile:
                    velocity_x = projectile_speed if self.player.facing_right else -projectile_speed
                    velocity_y = 0
                    
                    projectile = Projectile(
                        effect_x + (30 if self.player.facing_right else -30),
                        effect_y,
                        velocity_x,
                        velocity_y,
                        skill_damage,
                        effect_type,
                        max_distance=500
                    )
                    self.projectiles.append(projectile)
                else:
                    if effect_type == "basic":
                        self.active_effects.append({
                            'type': effect_type,
                            'x': effect_x + (40 if self.player.facing_right else -40),
                            'y': effect_y,
                            'frame': 0,
                            'facing_right': self.player.facing_right,
                            'max_frames': 20
                        })
                    else:
                        self.active_effects.append({
                            'type': effect_type,
                            'x': effect_x,
                            'y': effect_y,
                            'frame': 0,
                            'facing_right': self.player.facing_right,
                            'max_frames': 30
                        })
    
    def update(self, dt):
        if self.is_paused:
            return
        
        keys = pygame.key.get_pressed()
        self.player.handle_input(keys, self.level.platforms)
        self.player.update(self.level.platforms, dt)
        
        self.level.update_camera(self.player)
        
        for enemy in self.enemies:
            enemy.update(self.level.platforms, self.player)
        
        for proj in self.projectiles:
            proj.update()
        
        for exp in self.explosions:
            exp.update()
        
        self._check_collisions()
        self._check_projectile_collisions()
        self._check_attacks()
        
        self.hud.update()
        
        updated_effects = []
        for effect in self.active_effects:
            effect['frame'] += 1
            if effect['frame'] < effect['max_frames']:
                updated_effects.append(effect)
        self.active_effects = updated_effects
        
        self.projectiles = [p for p in self.projectiles if p.alive]
        self.explosions = [e for e in self.explosions if e.alive]
        
        if self.player.current_hp <= 0:
            self.is_game_over = True
            self.next_scene = "game_over"
        
        if self.level.check_goal(self.player) and len(self.enemies) == 0:
            self._complete_level()
    
    def _check_collisions(self):
        for enemy in self.enemies:
            if enemy.is_dead:
                continue
            
            if self.player.rect.colliderect(enemy.rect):
                if self.player.velocity_y > 0 and self.player.rect.bottom < enemy.rect.top + 20:
                    enemy.apply_damage(self.player.attack_power, 5)
                    self.player.velocity_y = -10
                else:
                    self.player.apply_damage(enemy.attack_power)
    
    def _check_projectile_collisions(self):
        for proj in self.projectiles:
            if not proj.alive:
                continue
            
            for enemy in self.enemies:
                if enemy.is_dead:
                    continue
                
                if proj.hitbox.colliderect(enemy.rect):
                    enemy.apply_damage(proj.damage, 8)
                    proj.alive = False
                    
                    explosion = Explosion(proj.x, proj.y, proj.skill_type, max_frames=15)
                    self.explosions.append(explosion)
                    
                    screen_x = enemy.rect.centerx - self.level.camera_x
                    screen_y = enemy.rect.centery
                    self.hud.add_damage_number(proj.damage, screen_x, screen_y)
                    
                    if enemy.current_hp <= 0:
                        self.player.add_exp(enemy.exp_reward)
                    
                    break
    
    def _check_attacks(self):
        if self.player.is_attacking and self.player.attack_hitbox:
            for enemy in self.enemies:
                if enemy.is_dead:
                    continue
                
                if self.player.attack_hitbox.colliderect(enemy.rect):
                    damage = self.player.attack_power
                    if hasattr(self.player, 'skill_damage') and self.player.skill_damage > 0:
                        damage = self.player.skill_damage
                        
                        if hasattr(self.player, 'skill_type') and self.player.skill_type == 'heal':
                            self.player.heal(abs(self.player.skill_damage))
                            continue
                    
                    enemy.apply_damage(damage, 8)
                    
                    screen_x = enemy.rect.centerx - self.level.camera_x
                    screen_y = enemy.rect.centery
                    self.hud.add_damage_number(damage, screen_x, screen_y)
                    
                    if enemy.current_hp <= 0:
                        self.player.add_exp(enemy.exp_reward)
        
        for enemy in self.enemies:
            if enemy.is_dead:
                continue
            
            if enemy.is_attacking and enemy.attack_hitbox:
                if enemy.attack_hitbox.colliderect(self.player.rect):
                    self.player.apply_damage(enemy.attack_power)
                    screen_x = self.player.rect.centerx - self.level.camera_x
                    screen_y = self.player.rect.centery
                    self.hud.add_damage_number(enemy.attack_power, screen_x, screen_y)
    
    def _complete_level(self):
        levels = self.db.get_levels()
        current_level = levels[0] if levels else None
        
        if current_level:
            self.db.complete_level(current_level['id'])
        
        self.player.add_exp(self.level.reward_exp)
        self.player.save_state()
        
        self.is_victory = True
        self.next_scene = "victory"
    
    def draw(self, surface):
        self.level.draw(surface, SCREEN_WIDTH, SCREEN_HEIGHT)
        
        for enemy in self.enemies:
            enemy.draw(surface, self.level.camera_x)
        
        self.player.draw(surface, self.level.camera_x)
        
        for proj in self.projectiles:
            proj.draw(surface, self.level.camera_x)
        
        for exp in self.explosions:
            exp.draw(surface, self.level.camera_x)
        
        for effect in self.active_effects:
            screen_x = effect['x'] - self.level.camera_x
            screen_y = effect['y']
            sprite_manager.draw_skill_effect(
                surface,
                screen_x,
                screen_y,
                effect['type'],
                effect['frame'],
                effect['facing_right']
            )
        
        self.hud.draw(surface)

class PauseScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        
        self.title_font = font_manager.get_font(64)
        
        center_x = SCREEN_WIDTH // 2
        button_width = 250
        button_height = 60
        start_y = 300
        button_spacing = 80
        
        self.resume_button = Button(
            center_x - button_width // 2, start_y,
            button_width, button_height, "继续游戏",
            callback=self.resume_game
        )
        
        self.skill_button = Button(
            center_x - button_width // 2, start_y + button_spacing,
            button_width, button_height, "技能列表",
            callback=self.show_skills
        )
        
        self.menu_button = Button(
            center_x - button_width // 2, start_y + button_spacing * 2,
            button_width, button_height, "返回主菜单",
            callback=self.return_to_menu
        )
        
        self.buttons = [self.resume_button, self.skill_button, self.menu_button]
    
    def resume_game(self):
        self.next_scene = "game"
    
    def show_skills(self):
        self.next_scene = "skill_menu"
    
    def return_to_menu(self):
        self.next_scene = "main_menu"
    
    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()
        
        for event in events:
            for button in self.buttons:
                button.handle_event(event, mouse_pos)
    
    def update(self, dt):
        pass
    
    def draw(self, surface):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        surface.blit(overlay, (0, 0))
        
        title_text = "游戏暂停"
        title_surface = self.title_font.render(title_text, True, WHITE)
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, 200))
        surface.blit(title_surface, title_rect)
        
        for button in self.buttons:
            button.draw(surface)

class GameOverScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        
        self.title_font = font_manager.get_font(72)
        self.message_font = font_manager.get_font(36)
        
        center_x = SCREEN_WIDTH // 2
        button_width = 250
        button_height = 60
        start_y = 400
        button_spacing = 80
        
        self.retry_button = Button(
            center_x - button_width // 2, start_y,
            button_width, button_height, "重新开始",
            callback=self.retry_game
        )
        
        self.menu_button = Button(
            center_x - button_width // 2, start_y + button_spacing,
            button_width, button_height, "返回主菜单",
            callback=self.return_to_menu
        )
        
        self.buttons = [self.retry_button, self.menu_button]
    
    def retry_game(self):
        self.next_scene = "game"
    
    def return_to_menu(self):
        self.next_scene = "main_menu"
    
    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()
        
        for event in events:
            for button in self.buttons:
                button.handle_event(event, mouse_pos)
    
    def update(self, dt):
        pass
    
    def draw(self, surface):
        surface.fill((20, 0, 0))
        
        title_text = "游戏结束"
        title_surface = self.title_font.render(title_text, True, (255, 50, 50))
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, 200))
        surface.blit(title_surface, title_rect)
        
        message_text = "你倒下了...但冒险还未结束"
        message_surface = self.message_font.render(message_text, True, GRAY)
        message_rect = message_surface.get_rect(center=(SCREEN_WIDTH // 2, 300))
        surface.blit(message_surface, message_rect)
        
        for button in self.buttons:
            button.draw(surface)

class VictoryScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.db = game.db
        
        self.title_font = font_manager.get_font(72)
        self.message_font = font_manager.get_font(36)
        self.reward_font = font_manager.get_font(28)
        
        center_x = SCREEN_WIDTH // 2
        button_width = 250
        button_height = 60
        start_y = 450
        button_spacing = 80
        
        self.next_button = Button(
            center_x - button_width // 2, start_y,
            button_width, button_height, "下一关卡",
            callback=self.next_level
        )
        
        self.menu_button = Button(
            center_x - button_width // 2, start_y + button_spacing,
            button_width, button_height, "返回主菜单",
            callback=self.return_to_menu
        )
        
        self.buttons = [self.next_button, self.menu_button]
        
        self.reward_exp = 0
        self.reward_gold = 0
        self._load_rewards()
    
    def _load_rewards(self):
        levels = self.db.get_levels()
        if levels:
            self.reward_exp = levels[0].get('reward_exp', 50)
            self.reward_gold = levels[0].get('reward_gold', 20)
    
    def next_level(self):
        chapters = self.db.get_chapters()
        if chapters:
            next_chapter = None
            for i, ch in enumerate(chapters):
                if ch.get('is_completed', False):
                    if i + 1 < len(chapters):
                        next_chapter = chapters[i + 1]
                        break
            
            if next_chapter:
                self.next_scene = "cutscene"
            else:
                self.next_scene = "main_menu"
        else:
            self.next_scene = "main_menu"
    
    def return_to_menu(self):
        self.next_scene = "main_menu"
    
    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()
        
        for event in events:
            for button in self.buttons:
                button.handle_event(event, mouse_pos)
    
    def update(self, dt):
        pass
    
    def draw(self, surface):
        surface.fill((20, 40, 20))
        
        title_text = "关卡完成!"
        title_surface = self.title_font.render(title_text, True, GOLD)
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, 150))
        surface.blit(title_surface, title_rect)
        
        message_text = "恭喜你完成了这个关卡!"
        message_surface = self.message_font.render(message_text, True, WHITE)
        message_rect = message_surface.get_rect(center=(SCREEN_WIDTH // 2, 250))
        surface.blit(message_surface, message_rect)
        
        exp_text = f"获得经验: +{self.reward_exp}"
        exp_surface = self.reward_font.render(exp_text, True, (100, 255, 100))
        exp_rect = exp_surface.get_rect(center=(SCREEN_WIDTH // 2, 320))
        surface.blit(exp_surface, exp_rect)
        
        gold_text = f"获得金币: +{self.reward_gold}"
        gold_surface = self.reward_font.render(gold_text, True, GOLD)
        gold_rect = gold_surface.get_rect(center=(SCREEN_WIDTH // 2, 360))
        surface.blit(gold_surface, gold_rect)
        
        for button in self.buttons:
            button.draw(surface)

class CutsceneScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.db = game.db
        self.cutscene_manager = CutsceneManager(self.db)
        
        self.font = font_manager.get_font(24)
        
        self.skip_button = Button(
            SCREEN_WIDTH - 150, 20, 130, 40, "跳过",
            callback=self.skip_cutscene
        )
        
        self.start()
    
    def skip_cutscene(self):
        self.cutscene_manager.skip()
        self.next_scene = "game"
    
    def start(self):
        chapters = self.db.get_chapters()
        for chapter in chapters:
            if chapter.get('is_unlocked', False) and not chapter.get('is_completed', False):
                self.cutscene_manager.start_chapter(chapter['id'])
                break
        else:
            if chapters:
                self.cutscene_manager.start_chapter(chapters[0]['id'])
    
    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()
        
        for event in events:
            self.cutscene_manager.handle_event(event)
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_s:
                    self.skip_cutscene()
            
            self.skip_button.handle_event(event, mouse_pos)
    
    def update(self, dt):
        self.cutscene_manager.update()
        
        if self.cutscene_manager.is_finished:
            self.next_scene = "game"
    
    def draw(self, surface):
        self.cutscene_manager.draw(surface, SCREEN_WIDTH, SCREEN_HEIGHT)
        self.skip_button.draw(surface)

class SkillMenuScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.db = game.db
        
        self.title_font = font_manager.get_font(48)
        self.name_font = font_manager.get_font(32)
        self.desc_font = font_manager.get_font(24)
        
        self.back_button = Button(
            50, 50, 120, 40, "返回",
            callback=self.go_back
        )
        
        self.skills = []
        self.player_level = 1
        self._load_skills()
        
        self.selected_skill_index = 0
    
    def _load_skills(self):
        self.skills = self.db.get_player_skills()
        player = self.db.get_player()
        if player:
            self.player_level = player.get('level', 1)
    
    def go_back(self):
        self.next_scene = "pause"
    
    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()
        
        for event in events:
            self.back_button.handle_event(event, mouse_pos)
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.go_back()
                elif event.key == pygame.K_UP:
                    self.selected_skill_index = max(0, self.selected_skill_index - 1)
                elif event.key == pygame.K_DOWN:
                    self.selected_skill_index = min(len(self.skills) - 1, self.selected_skill_index + 1)
    
    def update(self, dt):
        pass
    
    def draw(self, surface):
        surface.fill((30, 30, 50))
        
        title_text = "技能列表"
        title_surface = self.title_font.render(title_text, True, WHITE)
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, 80))
        surface.blit(title_surface, title_rect)
        
        start_y = 150
        item_height = 100
        spacing = 20
        
        for i, skill in enumerate(self.skills):
            y = start_y + i * (item_height + spacing)
            
            is_selected = i == self.selected_skill_index
            is_unlocked = skill.get('is_unlocked', False)
            unlock_level = skill.get('unlock_level', 1)
            
            if is_selected:
                pygame.draw.rect(surface, (80, 80, 120), (100, y, SCREEN_WIDTH - 200, item_height))
                pygame.draw.rect(surface, GOLD, (100, y, SCREEN_WIDTH - 200, item_height), 2)
            elif not is_unlocked:
                pygame.draw.rect(surface, (40, 40, 40), (100, y, SCREEN_WIDTH - 200, item_height))
            else:
                pygame.draw.rect(surface, (50, 50, 80), (100, y, SCREEN_WIDTH - 200, item_height))
            
            pygame.draw.rect(surface, WHITE, (100, y, SCREEN_WIDTH - 200, item_height), 1)
            
            name_text = skill.get('name', '未知技能')
            if not is_unlocked:
                name_text += f" (Lv.{unlock_level}解锁)"
            
            name_color = GRAY if not is_unlocked else WHITE
            name_surface = self.name_font.render(name_text, True, name_color)
            surface.blit(name_surface, (120, y + 15))
            
            if is_unlocked:
                desc_text = skill.get('description', '')
                desc_surface = self.desc_font.render(desc_text, True, GRAY)
                surface.blit(desc_surface, (120, y + 50))
                
                damage = skill.get('damage', 0)
                mp_cost = skill.get('mp_cost', 0)
                cooldown = skill.get('cooldown', 0)
                
                stats_text = f"伤害: {damage} | 消耗MP: {mp_cost} | 冷却: {cooldown}秒"
                stats_surface = self.desc_font.render(stats_text, True, (150, 200, 255))
                surface.blit(stats_surface, (120, y + 75))
        
        self.back_button.draw(surface)
