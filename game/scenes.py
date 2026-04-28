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
from game.items import DropManager
from game.inventory_ui import DropNotification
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
        self.info_font = font_manager.get_font(24)
        
        center_x = SCREEN_WIDTH // 2
        button_width = 250
        button_height = 60
        start_y = 350
        button_spacing = 80
        
        self.start_button = Button(
            center_x - button_width // 2, start_y,
            button_width, button_height, "开始冒险",
            callback=self.start_game
        )
        
        self.exit_button = Button(
            center_x - button_width // 2, start_y + button_spacing,
            button_width, button_height, "退出游戏",
            callback=self.exit_game
        )
        
        self.buttons = [self.start_button, self.exit_button]
        
        self.particles = []
        self._create_background_particles()
    
    def _create_background_particles(self):
        import random
        self.particles = []
        for _ in range(30):
            self.particles.append({
                'x': random.randint(0, SCREEN_WIDTH),
                'y': random.randint(0, SCREEN_HEIGHT),
                'size': random.randint(2, 6),
                'alpha': random.randint(30, 100),
                'speed': random.uniform(0.2, 0.8),
                'offset': random.uniform(0, 3.14 * 2),
            })
    
    def start_game(self):
        progress = self.db.get_game_progress()
        if progress:
            current_level_id = progress.get('current_level_id')
            if current_level_id:
                self.next_scene = "level_select"
            else:
                self.next_scene = "cutscene"
        else:
            self.next_scene = "cutscene"
    
    def exit_game(self):
        pygame.event.post(pygame.event.Event(pygame.QUIT))
    
    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()
        
        for event in events:
            for button in self.buttons:
                button.handle_event(event, mouse_pos)
    
    def update(self, dt):
        import math
        
        for particle in self.particles:
            particle['y'] -= particle['speed']
            particle['alpha'] = 30 + int(70 * (0.5 + 0.5 * math.sin(pygame.time.get_ticks() * 0.002 + particle['offset'])))
            
            if particle['y'] < -10:
                import random
                particle['y'] = SCREEN_HEIGHT + 10
                particle['x'] = random.randint(0, SCREEN_WIDTH)
    
    def draw(self, surface):
        import math
        
        for y in range(SCREEN_HEIGHT):
            ratio = y / SCREEN_HEIGHT
            r = int(20 + 15 * ratio)
            g = int(25 + 20 * ratio)
            b = int(40 + 30 * ratio)
            pygame.draw.line(surface, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        
        for particle in self.particles:
            particle_color = (
                180 + int(75 * (0.5 + 0.5 * math.sin(pygame.time.get_ticks() * 0.003 + particle['offset']))),
                180 + int(75 * (0.5 + 0.5 * math.sin(pygame.time.get_ticks() * 0.002 + particle['offset'] + 1))),
                220,
            )
            
            pygame.draw.circle(
                surface,
                (*particle_color, particle['alpha']),
                (int(particle['x']), int(particle['y'])),
                particle['size']
            )
        
        title_text = "星陨大陆"
        title_surface = self.title_font.render(title_text, True, GOLD)
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, 150))
        
        title_glow = pygame.Surface((title_rect.width + 40, title_rect.height + 40), pygame.SRCALPHA)
        for r in range(30, 0, -2):
            alpha = int(50 * (1 - r / 30))
            pygame.draw.circle(title_glow, (255, 215, 0, alpha), 
                              (title_rect.width // 2 + 20, title_rect.height // 2 + 20), r)
        surface.blit(title_glow, (title_rect.x - 20, title_rect.y - 20))
        
        surface.blit(title_surface, title_rect)
        
        subtitle_text = "破碎的希望"
        subtitle_surface = self.menu_font.render(subtitle_text, True, (200, 180, 150))
        subtitle_rect = subtitle_surface.get_rect(center=(SCREEN_WIDTH // 2, 230))
        surface.blit(subtitle_surface, subtitle_rect)
        
        tagline_text = "星辰王国的传说，等待你来书写..."
        tagline_surface = self.info_font.render(tagline_text, True, (150, 150, 180))
        tagline_rect = tagline_surface.get_rect(center=(SCREEN_WIDTH // 2, 280))
        surface.blit(tagline_surface, tagline_rect)
        
        for button in self.buttons:
            button.draw(surface)

class GameScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.db = game.db
        
        self.player = Player(100, 500, self.db)
        
        self.current_level_data = self._get_current_level_data()
        self.level = Level(self.current_level_data)
        self.enemies = pygame.sprite.Group()
        
        self.hud = HUD(self.player, SCREEN_WIDTH, SCREEN_HEIGHT)
        
        self.is_paused = False
        self.is_victory = False
        self.is_game_over = False
        
        self.damage_numbers = []
        
        self.selected_skill_index = 0
        
        self.active_effects: List[Dict[str, Any]] = []
        
        self.projectiles: List[Projectile] = []
        self.explosions: List[Explosion] = []
        
        self.drop_manager = DropManager(self.db)
        self.drop_notification = DropNotification()
        
        self.dead_enemies: List[Enemy] = []
        
        self.show_proceed_hint = False
        self.proceed_hint_timer = 0
        self.proceed_hint_duration = 180
        
        self.current_wave = 1
        self.total_waves = 3
        self.wave_configs = []
        
        self.move_right_count = 0
        self.move_right_needed = 3
        self.last_player_x = self.player.rect.x
        self.player_start_x = self.player.rect.x
        self.move_threshold = 300
        self.wave_complete_x = [
            self.player_start_x + self.move_threshold,
            self.player_start_x + self.move_threshold * 2,
            self.player_start_x + self.move_threshold * 3,
        ]
        
        self.portal_visible = False
        self.all_waves_complete = False
        self.wave_complete = [False, False, False]
        
        self.show_move_hint = True
        self.move_hint_timer = 0
        self.move_hint_displayed = [False, False, False]
        self.wave_spawned = [False, False, False]
        
        self.wave_announce_timer = 0
        self.wave_announce_duration = 120
        self.show_wave_announce = False
        self.current_announce_wave = 1
        
        self._init_wave_configs()
        
        self._spawn_wave(1)
    
    def _get_current_level_data(self) -> dict:
        levels = self.db.get_levels()
        progress = self.db.get_game_progress()
        
        if progress and progress.get('current_level_id'):
            current_level_id = progress['current_level_id']
            for level in levels:
                if level['id'] == current_level_id:
                    return level
        
        return levels[0] if levels else {}
    
    def _init_wave_configs(self):
        level_num = self.current_level_data.get('level_number', 1)
        total_spawns = len(self.level.enemy_spawns)
        
        if total_spawns == 0:
            self.wave_configs = [
                {'type': 'basic', 'x': 400, 'y': 540},
            ] * 3
            return
        
        wave1_count = max(1, total_spawns // 3)
        wave2_count = max(1, total_spawns // 3)
        wave3_count = max(1, total_spawns - wave1_count - wave2_count)
        
        self.wave_configs = []
        
        for i in range(total_spawns):
            if i < wave1_count:
                wave = 1
            elif i < wave1_count + wave2_count:
                wave = 2
            else:
                wave = 3
            
            if i < len(self.level.enemy_spawns):
                spawn = self.level.enemy_spawns[i]
                self.wave_configs.append({
                    'wave': wave,
                    'x': spawn['x'],
                    'y': spawn['y'],
                    'type': spawn.get('type', 'basic'),
                    'spawn_index': i
                })
            else:
                base_x = 400 + i * 150
                enemy_type = 'basic'
                if wave == 2 and i % 2 == 0:
                    enemy_type = 'strong'
                elif wave == 3:
                    enemy_type = 'strong' if i % 2 == 0 else 'basic'
                
                self.wave_configs.append({
                    'wave': wave,
                    'x': min(base_x, 1600),
                    'y': 540,
                    'type': enemy_type,
                    'spawn_index': i
                })
    
    def _spawn_wave(self, wave_number: int):
        wave_spawns = [c for c in self.wave_configs if c['wave'] == wave_number]
        
        for config in wave_spawns:
            spawn_index = config['spawn_index']
            x = config['x']
            y = config['y']
            
            if spawn_index < len(self.level.enemy_spawns):
                enemy_data = self.level.get_enemy_data(spawn_index)
            else:
                enemy_types = {
                    'basic': {
                        'name': '小兵', 'level': 1, 'max_hp': 200,
                        'attack': 8, 'defense': 4, 'speed': 2,
                        'exp_reward': 30, 'gold_reward': 15, 'ai_type': 'basic'
                    },
                    'strong': {
                        'name': '精英敌人', 'level': 3, 'max_hp': 500,
                        'attack': 15, 'defense': 8, 'speed': 2.5,
                        'exp_reward': 80, 'gold_reward': 50, 'ai_type': 'aggressive'
                    }
                }
                enemy_type = config.get('type', 'basic')
                enemy_data = enemy_types.get(enemy_type, enemy_types['basic']).copy()
                
                level_num = self.current_level_data.get('level_number', 1)
                difficulty_scaling = 1.0 + (level_num - 1) * 0.25
                enemy_data['max_hp'] = int(enemy_data['max_hp'] * difficulty_scaling)
                enemy_data['attack'] = int(enemy_data['attack'] * difficulty_scaling)
                enemy_data['defense'] = int(enemy_data['defense'] * difficulty_scaling)
                enemy_data['level'] = max(enemy_data['level'], level_num)
            
            enemy = Enemy(x, y, enemy_data)
            enemy.set_target(self.player)
            self.enemies.add(enemy)
        
        self.wave_spawned[wave_number - 1] = True
        self.current_wave = wave_number
        
        self.show_wave_announce = True
        self.wave_announce_timer = self.wave_announce_duration
        self.current_announce_wave = wave_number
    
    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.is_paused = not self.is_paused
                    if self.is_paused:
                        self.next_scene = "pause"
                
                if event.key == pygame.K_i:
                    self.is_paused = True
                    self.next_scene = "inventory"
                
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
        
        self._update_wave_logic()
        
        if self.wave_announce_timer > 0:
            self.wave_announce_timer -= 1
            if self.wave_announce_timer <= 0:
                self.show_wave_announce = False
        
        self.drop_notification.update()
    
    def _update_wave_logic(self):
        current_player_x = self.player.rect.x
        alive_enemies = [e for e in self.enemies if not e.is_dead]
        
        for wave_idx in range(self.total_waves):
            if self.wave_spawned[wave_idx] and not self.wave_complete[wave_idx]:
                wave_enemies = [c for c in self.wave_configs if c['wave'] == wave_idx + 1]
                if len(wave_enemies) > 0:
                    wave_enemy_count = len(wave_enemies)
                    current_alive = len(alive_enemies)
                    
                    if wave_idx == self.current_wave - 1 and current_alive == 0:
                        total_spawned = sum([len([c for c in self.wave_configs if c['wave'] == w + 1]) 
                                           for w in range(wave_idx + 1)])
                        current_dead = len([e for e in self.enemies if e.is_dead])
                        
                        if current_dead >= total_spawned:
                            self.wave_complete[wave_idx] = True
                            
                            if wave_idx < self.total_waves - 1:
                                self.show_move_hint = True
                                self.move_hint_displayed[wave_idx] = False
        
        for wave_idx in range(self.total_waves - 1):
            if self.wave_complete[wave_idx] and not self.wave_spawned[wave_idx + 1]:
                threshold_x = self.player_start_x + self.move_threshold * (wave_idx + 1)
                
                if current_player_x >= threshold_x and not self.move_hint_displayed[wave_idx]:
                    self._spawn_wave(wave_idx + 2)
                    self.move_hint_displayed[wave_idx] = True
                    self.move_right_count += 1
        
        if all(self.wave_complete):
            if not self.all_waves_complete:
                self.all_waves_complete = True
                self.portal_visible = True
                self.show_proceed_hint = True
                self.proceed_hint_timer = self.proceed_hint_duration
        
        if self.portal_visible:
            if self.level.check_goal(self.player):
                self._complete_level()
        
        if self.show_proceed_hint:
            self.proceed_hint_timer -= 1
            if self.proceed_hint_timer <= 0:
                self.proceed_hint_timer = self.proceed_hint_duration
        
        self.last_player_x = current_player_x
    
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
                        self._handle_enemy_death(enemy)
                    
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
                        self._handle_enemy_death(enemy)
        
        for enemy in self.enemies:
            if enemy.is_dead:
                continue
            
            if enemy.is_attacking and enemy.attack_hitbox:
                if enemy.attack_hitbox.colliderect(self.player.rect):
                    self.player.apply_damage(enemy.attack_power)
                    screen_x = self.player.rect.centerx - self.level.camera_x
                    screen_y = self.player.rect.centery
                    self.hud.add_damage_number(enemy.attack_power, screen_x, screen_y)
    
    def _handle_enemy_death(self, enemy):
        import random
        
        self.player.add_exp(enemy.exp_reward)
        
        self.db.update_player(
            1,
            gold=self.player.data.get('gold', 0) + enemy.gold_reward
        )
        self.player.data = self.db.get_player(1) or self.player.data
        
        enemy_data = enemy.data
        enemy_level = enemy_data.get('level', 1)
        enemy_name = enemy_data.get('name', '普通敌人')
        
        enemy_id = 1
        if enemy_name == '精英怪':
            enemy_id = 2
        elif enemy_name == '森林守护者':
            enemy_id = 3
        
        drops = self.drop_manager.roll_drops(enemy_id)
        
        if drops:
            for drop in drops:
                self.player.inventory.add_item(drop['item_id'], drop['quantity'])
            
            self.drop_notification.add_drops(drops)
    
    def _complete_level(self):
        levels = self.db.get_levels()
        current_level = None
        
        progress = self.db.get_game_progress()
        if progress and progress.get('current_level_id'):
            current_level_id = progress['current_level_id']
            for level in levels:
                if level['id'] == current_level_id:
                    current_level = level
                    break
        
        if current_level is None:
            current_level = levels[0] if levels else None
        
        if current_level:
            self.db.complete_level(current_level['id'])
            self.player.add_exp(current_level.get('reward_exp', 50))
        else:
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
        
        self.drop_notification.draw(surface)
        
        self._draw_wave_indicator(surface)
        
        self._draw_move_hint(surface)
        
        self._draw_proceed_hint(surface)
        
        self._draw_wave_announce(surface)
    
    def _draw_wave_indicator(self, surface):
        indicator_font = font_manager.get_font(28)
        
        wave_text = f"波次: {self.current_wave}/{self.total_waves}"
        wave_surface = indicator_font.render(wave_text, True, (255, 255, 255))
        
        move_count_text = f"移动次数: {self.move_right_count}/{self.move_right_needed}"
        move_count_surface = indicator_font.render(move_count_text, True, (200, 200, 200))
        
        total_width = max(wave_surface.get_width(), move_count_surface.get_width()) + 40
        total_height = wave_surface.get_height() + move_count_surface.get_height() + 20
        
        bg_surface = pygame.Surface((total_width, total_height), pygame.SRCALPHA)
        pygame.draw.rect(bg_surface, (20, 20, 40, 220), (0, 0, total_width, total_height), border_radius=8)
        pygame.draw.rect(bg_surface, (100, 150, 255, 150), (0, 0, total_width, total_height), 2, border_radius=8)
        
        surface.blit(bg_surface, (15, 80))
        surface.blit(wave_surface, (30, 88))
        surface.blit(move_count_surface, (30, 88 + wave_surface.get_height() + 5))
        
        wave_status_y = 88 + total_height + 10
        status_font = font_manager.get_font(20)
        for i in range(self.total_waves):
            status_x = 15 + i * 100
            if self.wave_complete[i]:
                color = (0, 255, 0)
                status_text = "✓ 已完成"
            elif self.wave_spawned[i]:
                color = (255, 200, 0)
                status_text = "● 进行中"
            else:
                color = (100, 100, 100)
                status_text = "○ 未开始"
            
            status_surface = status_font.render(f"波次{i+1}: {status_text}", True, color)
            surface.blit(status_surface, (status_x, wave_status_y))
    
    def _draw_move_hint(self, surface):
        should_show = False
        hint_text = ""
        
        for wave_idx in range(self.total_waves - 1):
            if self.wave_complete[wave_idx] and not self.wave_spawned[wave_idx + 1]:
                if not self.move_hint_displayed[wave_idx]:
                    should_show = True
                    hint_text = f"按 → 向右移动以触发第 {wave_idx + 2} 波敌人！"
                    break
        
        if not should_show:
            return
        
        alpha = 180 + int(75 * (0.5 + 0.5 * math.sin(pygame.time.get_ticks() * 0.006)))
        
        hint_font = font_manager.get_font(32)
        hint_surface = hint_font.render(hint_text, True, (100, 255, 150))
        hint_surface.set_alpha(alpha)
        hint_rect = hint_surface.get_rect(centerx=SCREEN_WIDTH // 2, y=200)
        
        arrow_font = font_manager.get_font(48)
        arrow_text = "→ → →"
        arrow_surface = arrow_font.render(arrow_text, True, (255, 255, 100))
        arrow_surface.set_alpha(alpha)
        arrow_rect = arrow_surface.get_rect(centerx=SCREEN_WIDTH // 2, y=245)
        
        bg_width = max(hint_rect.width, arrow_rect.width) + 60
        bg_height = hint_rect.height + arrow_rect.height + 40
        bg_surface = pygame.Surface((bg_width, bg_height), pygame.SRCALPHA)
        
        hint_bg_y = hint_rect.y - 15
        pygame.draw.rect(bg_surface, (30, 60, 30, 200), (0, 0, bg_width, bg_height), border_radius=15)
        pygame.draw.rect(bg_surface, (100, 255, 150, 180), (0, 0, bg_width, bg_height), 3, border_radius=15)
        bg_surface.set_alpha(alpha)
        
        surface.blit(bg_surface, (hint_rect.x - 30, hint_bg_y))
        surface.blit(hint_surface, hint_rect)
        surface.blit(arrow_surface, arrow_rect)
    
    def _draw_proceed_hint(self, surface):
        if not self.show_proceed_hint or not self.portal_visible:
            return
        
        alpha = 180 + int(75 * (0.5 + 0.5 * math.sin(pygame.time.get_ticks() * 0.005)))
        
        hint_font = font_manager.get_font(36)
        hint_text = "所有敌人已清除！前往传送门继续 →"
        hint_surface = hint_font.render(hint_text, True, (255, 215, 0))
        hint_surface.set_alpha(alpha)
        hint_rect = hint_surface.get_rect(centerx=SCREEN_WIDTH // 2, y=150)
        
        bg_rect = hint_rect.inflate(40, 20)
        bg_surface = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(bg_surface, (30, 30, 50, 200), (0, 0, bg_rect.width, bg_rect.height), border_radius=10)
        pygame.draw.rect(bg_surface, (255, 215, 0, 150), (0, 0, bg_rect.width, bg_rect.height), 2, border_radius=10)
        bg_surface.set_alpha(alpha)
        surface.blit(bg_surface, bg_rect)
        
        surface.blit(hint_surface, hint_rect)
    
    def _draw_wave_announce(self, surface):
        if not self.show_wave_announce or self.wave_announce_timer <= 0:
            return
        
        alpha = int(255 * (self.wave_announce_timer / self.wave_announce_duration))
        
        title_font = font_manager.get_font(64)
        title_text = f"第 {self.current_announce_wave} 波"
        title_surface = title_font.render(title_text, True, (255, 100, 100))
        title_surface.set_alpha(alpha)
        title_rect = title_surface.get_rect(centerx=SCREEN_WIDTH // 2, y=200)
        
        wave_enemies = [c for c in self.wave_configs if c['wave'] == self.current_announce_wave]
        enemy_count = len(wave_enemies)
        
        count_font = font_manager.get_font(32)
        count_text = f"敌人数量: {enemy_count}"
        count_surface = count_font.render(count_text, True, (255, 200, 200))
        count_surface.set_alpha(alpha)
        count_rect = count_surface.get_rect(centerx=SCREEN_WIDTH // 2, y=280)
        
        max_width = max(title_rect.width, count_rect.width) + 100
        total_height = title_rect.height + count_rect.height + 60
        bg_surface = pygame.Surface((max_width, total_height), pygame.SRCALPHA)
        
        pygame.draw.rect(bg_surface, (60, 20, 20, 180), (0, 0, max_width, total_height), border_radius=20)
        pygame.draw.rect(bg_surface, (255, 100, 100, 200), (0, 0, max_width, total_height), 4, border_radius=20)
        bg_surface.set_alpha(alpha)
        
        bg_x = SCREEN_WIDTH // 2 - max_width // 2
        bg_y = title_rect.y - 25
        surface.blit(bg_surface, (bg_x, bg_y))
        
        surface.blit(title_surface, title_rect)
        surface.blit(count_surface, count_rect)


class PauseScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        
        self.title_font = font_manager.get_font(64)
        
        center_x = SCREEN_WIDTH // 2
        button_width = 250
        button_height = 60
        start_y = 250
        button_spacing = 70
        
        self.resume_button = Button(
            center_x - button_width // 2, start_y,
            button_width, button_height, "继续游戏",
            callback=self.resume_game
        )
        
        self.inventory_button = Button(
            center_x - button_width // 2, start_y + button_spacing,
            button_width, button_height, "背包/装备",
            callback=self.show_inventory
        )
        
        self.skill_button = Button(
            center_x - button_width // 2, start_y + button_spacing * 2,
            button_width, button_height, "技能列表",
            callback=self.show_skills
        )
        
        self.menu_button = Button(
            center_x - button_width // 2, start_y + button_spacing * 3,
            button_width, button_height, "返回主菜单",
            callback=self.return_to_menu
        )
        
        self.buttons = [self.resume_button, self.inventory_button, self.skill_button, self.menu_button]
    
    def resume_game(self):
        self.next_scene = "game"
    
    def show_inventory(self):
        self.next_scene = "inventory"
    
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
        
        self.continue_button = Button(
            center_x - button_width // 2, start_y,
            button_width, button_height, "继续冒险",
            callback=self.continue_adventure
        )
        
        self.map_button = Button(
            center_x - button_width // 2, start_y + button_spacing,
            button_width, button_height, "查看地图",
            callback=self.show_map
        )
        
        self.buttons = [self.continue_button, self.map_button]
        
        self.reward_exp = 0
        self.reward_gold = 0
        self.completed_level_name = ""
        self._load_rewards()
        
        self.particles = []
        self._create_victory_particles()
    
    def _create_victory_particles(self):
        import random
        self.particles = []
        for _ in range(40):
            self.particles.append({
                'x': random.randint(100, SCREEN_WIDTH - 100),
                'y': random.randint(0, SCREEN_HEIGHT // 2),
                'size': random.randint(3, 8),
                'alpha': random.randint(50, 150),
                'speed_y': random.uniform(1, 3),
                'speed_x': random.uniform(-0.5, 0.5),
                'offset': random.uniform(0, 3.14 * 2),
            })
    
    def _load_rewards(self):
        progress = self.db.get_game_progress()
        if progress:
            current_level_id = progress.get('current_level_id')
            if current_level_id:
                levels = self.db.get_levels()
                for level in levels:
                    if level['id'] == current_level_id:
                        self.reward_exp = level.get('reward_exp', 50)
                        self.reward_gold = level.get('reward_gold', 20)
                        self.completed_level_name = level.get('name', '')
                        break
        
        if self.reward_exp == 0:
            levels = self.db.get_levels()
            if levels:
                self.reward_exp = levels[0].get('reward_exp', 50)
                self.reward_gold = levels[0].get('reward_gold', 20)
    
    def continue_adventure(self):
        levels = self.db.get_levels()
        current_unlocked_index = 0
        
        for i, level in enumerate(levels):
            if level.get('is_unlocked', False) and not level.get('is_completed', False):
                current_unlocked_index = i
                break
        
        if current_unlocked_index < len(levels):
            next_level = levels[current_unlocked_index]
            if next_level.get('is_unlocked', False):
                progress = self.db.get_game_progress()
                if progress:
                    self.db.update_game_progress(1, current_level_id=next_level['id'])
                
                if next_level.get('level_number') == 1 or next_level.get('level_number') % 5 == 1:
                    self.next_scene = "cutscene"
                else:
                    self.next_scene = "game"
            else:
                self.next_scene = "level_select"
        else:
            self.next_scene = "main_menu"
    
    def show_map(self):
        self.next_scene = "level_select"
    
    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()
        
        for event in events:
            for button in self.buttons:
                button.handle_event(event, mouse_pos)
    
    def update(self, dt):
        import math
        import random
        
        for particle in self.particles:
            particle['y'] += particle['speed_y']
            particle['x'] += particle['speed_x']
            particle['speed_x'] *= 0.99
            particle['speed_y'] += 0.05
            particle['alpha'] = max(0, particle['alpha'] - 0.5)
            
            if particle['y'] > SCREEN_HEIGHT + 10 or particle['alpha'] <= 0:
                particle['x'] = random.randint(100, SCREEN_WIDTH - 100)
                particle['y'] = random.randint(-20, 0)
                particle['size'] = random.randint(3, 8)
                particle['alpha'] = random.randint(50, 150)
                particle['speed_y'] = random.uniform(1, 3)
                particle['speed_x'] = random.uniform(-0.5, 0.5)
    
    def draw(self, surface):
        import math
        
        for y in range(SCREEN_HEIGHT):
            ratio = y / SCREEN_HEIGHT
            r = int(20 + 20 * ratio)
            g = int(40 + 30 * ratio)
            b = int(20 + 15 * ratio)
            pygame.draw.line(surface, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        
        for particle in self.particles:
            particle_color = (
                200 + int(55 * (0.5 + 0.5 * math.sin(pygame.time.get_ticks() * 0.003 + particle['offset']))),
                255,
                100 + int(55 * (0.5 + 0.5 * math.sin(pygame.time.get_ticks() * 0.002 + particle['offset']))),
            )
            
            if particle['alpha'] > 0:
                pygame.draw.circle(
                    surface,
                    (*particle_color, particle['alpha']),
                    (int(particle['x']), int(particle['y'])),
                    particle['size']
                )
        
        title_text = "关卡完成!"
        title_surface = self.title_font.render(title_text, True, GOLD)
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, 150))
        
        title_glow = pygame.Surface((title_rect.width + 60, title_rect.height + 60), pygame.SRCALPHA)
        for r in range(40, 0, -2):
            alpha = int(60 * (1 - r / 40))
            pygame.draw.circle(title_glow, (255, 215, 0, alpha), 
                              (title_rect.width // 2 + 30, title_rect.height // 2 + 30), r)
        surface.blit(title_glow, (title_rect.x - 30, title_rect.y - 30))
        
        surface.blit(title_surface, title_rect)
        
        if self.completed_level_name:
            level_text = f"{self.completed_level_name}"
            level_surface = self.message_font.render(level_text, True, (200, 180, 150))
            level_rect = level_surface.get_rect(center=(SCREEN_WIDTH // 2, 220))
            surface.blit(level_surface, level_rect)
        
        message_text = "恭喜你完成了这个关卡!"
        message_surface = self.message_font.render(message_text, True, WHITE)
        message_rect = message_surface.get_rect(center=(SCREEN_WIDTH // 2, 280))
        surface.blit(message_surface, message_rect)
        
        exp_text = f"获得经验: +{self.reward_exp}"
        exp_surface = self.reward_font.render(exp_text, True, (100, 255, 100))
        exp_rect = exp_surface.get_rect(center=(SCREEN_WIDTH // 2, 340))
        surface.blit(exp_surface, exp_rect)
        
        gold_text = f"获得金币: +{self.reward_gold}"
        gold_surface = self.reward_font.render(gold_text, True, GOLD)
        gold_rect = gold_surface.get_rect(center=(SCREEN_WIDTH // 2, 380))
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
        progress = self.db.get_game_progress()
        current_level_id = None
        if progress:
            current_level_id = progress.get('current_level_id')
        
        if current_level_id:
            levels = self.db.get_levels()
            current_level = None
            for level in levels:
                if level['id'] == current_level_id:
                    current_level = level
                    break
            
            if current_level:
                level_number = current_level.get('level_number', 1)
                chapter_id = current_level.get('chapter_id', 1)
                
                cutscenes = self.db.get_cutscenes_by_chapter(chapter_id)
                
                level_cutscene_map = {
                    1: (11, 14),
                    2: (31, 36),
                    3: (101, 107),
                    4: (111, 116),
                    5: (121, 126),
                }
                
                if level_number in level_cutscene_map:
                    start_order, end_order = level_cutscene_map[level_number]
                    level_cutscenes = [
                        cs for cs in cutscenes
                        if start_order <= cs.get('scene_order', 0) <= end_order
                    ]
                    
                    if level_cutscenes:
                        self.cutscene_manager.start_specific_scenes(level_cutscenes)
                        return
                
                if level_number == 1 and chapter_id == 1:
                    intro_cutscenes = [
                        cs for cs in cutscenes
                        if 1 <= cs.get('scene_order', 0) <= 10
                    ]
                    if intro_cutscenes:
                        self.cutscene_manager.start_specific_scenes(intro_cutscenes)
                        return
        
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


class InventoryScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.db = game.db
        
        from game.items import Inventory, EquipmentManager, Equipment, Consumable
        from game.inventory_ui import InventoryPanel, EquipmentPanel
        
        self.title_font = font_manager.get_font(48)
        self.info_font = font_manager.get_font(20)
        
        self.back_button = Button(
            50, 50, 120, 40, "返回",
            callback=self.go_back
        )
        
        self.sell_button = Button(
            SCREEN_WIDTH - 180, 50, 120, 40, "出售",
            callback=self.sell_selected_item
        )
        self.sell_button.visible = False
        
        self.player = None
        self.inventory = None
        self.equipment_manager = None
        self._load_player_data()
        
        self.inventory_panel = InventoryPanel(
            350, 120, self.inventory,
            on_item_click=self.on_inventory_item_click,
            on_item_right_click=self.on_inventory_item_right_click
        )
        
        self.equipment_panel = EquipmentPanel(
            80, 120, self.equipment_manager,
            on_slot_click=self.on_equipment_slot_click
        )
        
        self.message = ""
        self.message_timer = 0
        self.message_duration = 120
        
        self.selected_inventory_item = None
        self.selected_slot_index = None
    
    def _load_player_data(self):
        from game.items import Inventory, EquipmentManager
        self.player_data = self.db.get_player()
        self.inventory = Inventory(self.db)
        self.equipment_manager = EquipmentManager(self.db)
    
    def go_back(self):
        self.next_scene = "pause"
    
    def on_inventory_item_click(self, inv_item, slot_index):
        from game.items import Equipment
        
        self.selected_inventory_item = inv_item
        self.selected_slot_index = slot_index
        self.sell_button.visible = True
        
        if isinstance(inv_item.item, Equipment):
            result = self.equipment_manager.equip(inv_item.inventory_id, self.player_data.get('level', 1))
            if result.get('success', False):
                self._show_message(f"装备了 {inv_item.item.name}")
                self.sell_button.visible = False
                self.selected_inventory_item = None
            else:
                self._show_message(result.get('message', '装备失败'))
        else:
            self._show_message(f"已选择 {inv_item.item.name}，点击'出售'按钮出售")
    
    def on_inventory_item_right_click(self, inv_item, slot_index):
        from game.items import Consumable
        if isinstance(inv_item.item, Consumable):
            if inv_item.item.can_use(in_battle=False):
                effect_type = inv_item.item.effect_type.lower()
                if effect_type == 'heal_hp':
                    if self.player_data.get('current_hp', 0) >= self.player_data.get('max_hp', 100):
                        self._show_message("生命值已满")
                    else:
                        new_hp = min(self.player_data.get('max_hp', 100), 
                                    self.player_data.get('current_hp', 0) + inv_item.item.effect_value)
                        self.db.update_player(1, current_hp=new_hp)
                        self.player_data['current_hp'] = new_hp
                        self.inventory.remove_item(inv_item.inventory_id, 1)
                        self._show_message(f"使用了 {inv_item.item.name}，恢复了 {inv_item.item.effect_value} 点生命值")
                elif effect_type == 'restore_mp':
                    if self.player_data.get('current_mp', 0) >= self.player_data.get('max_mp', 50):
                        self._show_message("魔法值已满")
                    else:
                        new_mp = min(self.player_data.get('max_mp', 50),
                                    self.player_data.get('current_mp', 0) + inv_item.item.effect_value)
                        self.db.update_player(1, current_mp=new_mp)
                        self.player_data['current_mp'] = new_mp
                        self.inventory.remove_item(inv_item.inventory_id, 1)
                        self._show_message(f"使用了 {inv_item.item.name}，恢复了 {inv_item.item.effect_value} 点魔法值")
            else:
                self._show_message("无法在此时使用该物品")
    
    def sell_selected_item(self):
        if not self.selected_inventory_item:
            return
        
        inv_item = self.selected_inventory_item
        sell_price = inv_item.item.sell_price
        
        if sell_price <= 0:
            self._show_message("该物品无法出售")
            return
        
        current_gold = self.player_data.get('gold', 0)
        new_gold = current_gold + sell_price
        
        if self.db.update_player(1, gold=new_gold):
            if self.inventory.remove_item(inv_item.inventory_id, 1):
                self.player_data['gold'] = new_gold
                self._show_message(f"出售了 {inv_item.item.name}，获得 {sell_price} 金币")
                self.selected_inventory_item = None
                self.selected_slot_index = None
                self.sell_button.visible = False
            else:
                self._show_message("出售失败")
        else:
            self._show_message("出售失败")
    
    def on_equipment_slot_click(self, slot_type, inv_item):
        result = self.equipment_manager.unequip(slot_type)
        if result.get('success', False):
            self._show_message(f"卸下了 {inv_item.item.name}")
        else:
            self._show_message(result.get('message', '卸下失败'))
    
    def _show_message(self, message: str):
        self.message = message
        self.message_timer = self.message_duration
    
    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()
        
        for event in events:
            self.back_button.handle_event(event, mouse_pos)
            
            if self.sell_button.visible:
                self.sell_button.handle_event(event, mouse_pos)
            
            self.inventory_panel.handle_event(event, mouse_pos)
            self.equipment_panel.handle_event(event, mouse_pos)
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_i:
                    self.go_back()
                elif event.key == pygame.K_s and self.sell_button.visible:
                    self.sell_selected_item()
    
    def update(self, dt):
        if self.message_timer > 0:
            self.message_timer -= 1
    
    def draw(self, surface):
        surface.fill((25, 25, 35))
        
        title_text = "背包"
        title_surface = self.title_font.render(title_text, True, GOLD)
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, 60))
        surface.blit(title_surface, title_rect)
        
        pygame.draw.rect(surface, (35, 35, 50), (60, 110, 200, 380))
        pygame.draw.rect(surface, WHITE, (60, 110, 200, 380), 2)
        
        eq_title = font_manager.get_font(24).render("装备", True, LIGHT_GRAY)
        surface.blit(eq_title, (130, 85))
        
        stats_y = 520
        stats = self.equipment_manager.get_total_stats()
        
        stat_texts = [
            f"装备加成:",
            f"  攻击: +{stats['attack']}",
            f"  防御: +{stats['defense']}",
            f"  生命: +{stats['hp']}",
            f"  魔法: +{stats['mp']}",
            f"  速度: +{stats['speed']}",
            f"  暴击: +{int(stats['critical'] * 100)}%",
        ]
        
        for i, text in enumerate(stat_texts):
            text_surface = self.info_font.render(text, True, LIGHT_GRAY)
            surface.blit(text_surface, (80, stats_y + i * 22))
        
        pygame.draw.rect(surface, (35, 35, 50), (330, 110, 470, 300))
        pygame.draw.rect(surface, WHITE, (330, 110, 470, 300), 2)
        
        inv_title = font_manager.get_font(24).render("物品", True, LIGHT_GRAY)
        surface.blit(inv_title, (540, 85))
        
        empty_slots = self.inventory.get_empty_slot_count()
        total_slots = self.inventory.max_slots
        count_text = f"空格: {empty_slots}/{total_slots}"
        count_surface = self.info_font.render(count_text, True, GRAY)
        surface.blit(count_surface, (700, 87))
        
        gold_text = f"金币: {self.player_data.get('gold', 0)}"
        gold_surface = font_manager.get_font(20).render(gold_text, True, GOLD)
        surface.blit(gold_surface, (350, 430))
        
        help_text = "提示: 左键选择/装备 | 右键使用消耗品 | S键出售"
        help_surface = self.info_font.render(help_text, True, GRAY)
        surface.blit(help_surface, (470, 430))
        
        if self.selected_inventory_item:
            item = self.selected_inventory_item.item
            info_x = 850
            info_y = 120
            
            pygame.draw.rect(surface, (30, 30, 45), (info_x, info_y, 250, 250))
            pygame.draw.rect(surface, item.rarity_color, (info_x, info_y, 250, 250), 2)
            
            info_lines = item.get_display_info()
            info_lines.append("")
            info_lines.append(f"出售价格: {item.sell_price} 金币")
            
            for i, line in enumerate(info_lines):
                if i == 0:
                    line_surface = font_manager.get_font(20).render(line, True, item.rarity_color)
                else:
                    line_surface = self.info_font.render(line, True, LIGHT_GRAY)
                surface.blit(line_surface, (info_x + 15, info_y + 15 + i * 22))
        
        self.equipment_panel.draw(surface)
        self.inventory_panel.draw(surface)
        
        if self.message_timer > 0 and self.message:
            alpha = 255
            if self.message_timer < 30:
                alpha = int(255 * (self.message_timer / 30))
            
            msg_font = font_manager.get_font(28)
            msg_surface = msg_font.render(self.message, True, GOLD)
            msg_surface.set_alpha(alpha)
            msg_rect = msg_surface.get_rect(center=(SCREEN_WIDTH // 2, 450))
            surface.blit(msg_surface, msg_rect)
        
        self.back_button.draw(surface)
        self.sell_button.draw(surface)


class StorageScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.db = game.db
        
        from game.items import Inventory, Storage, Equipment
        from game.inventory_ui import InventoryPanel, StoragePanel
        
        self.title_font = font_manager.get_font(48)
        self.info_font = font_manager.get_font(20)
        self.small_font = font_manager.get_font(16)
        
        self.back_button = Button(
            50, 50, 120, 40, "返回",
            callback=self.go_back
        )
        
        self.inventory = None
        self.storage = None
        self.player_data = None
        self._load_player_data()
        
        self.inv_panel_x = 80
        self.inv_panel_y = 150
        self.inventory_panel = InventoryPanel(
            self.inv_panel_x, self.inv_panel_y, self.inventory,
            on_item_click=self.on_inventory_item_click,
            on_item_right_click=self.on_inventory_item_right_click
        )
        
        self.storage_panel_x = 660
        self.storage_panel_y = 130
        self.storage_panel = StoragePanel(
            self.storage_panel_x, self.storage_panel_y, self.storage,
            on_item_click=self.on_storage_item_click
        )
        
        self.inv_bg_x = 60
        self.inv_bg_y = 100
        self.inv_bg_w = 490
        self.inv_bg_h = 360
        
        self.storage_bg_x = 640
        self.storage_bg_y = 80
        self.storage_bg_w = 590
        self.storage_bg_h = 480
        
        self.message = ""
        self.message_timer = 0
        self.message_duration = 120
        
        self.selected_inventory_item = None
        self.selected_storage_item = None
    
    def _load_player_data(self):
        from game.items import Inventory, Storage
        self.player_data = self.db.get_player()
        self.inventory = Inventory(self.db)
        self.storage = Storage(self.db)
    
    def go_back(self):
        self.next_scene = "level_select"
    
    def on_inventory_item_click(self, inv_item, slot_index):
        self.selected_inventory_item = inv_item
        self.selected_storage_item = None
        self._show_message(f"已选择 {inv_item.item.name}，点击仓库空格存入")
    
    def on_inventory_item_right_click(self, inv_item, slot_index):
        result = self.db.move_to_storage(1, inv_item.inventory_id, inv_item.quantity)
        if result.get('success', False):
            self._load_player_data()
            self.inventory_panel.inventory = self.inventory
            self.storage_panel.storage = self.storage
            self.selected_inventory_item = None
            self._show_message(f"已存入 {inv_item.item.name}")
        else:
            self._show_message(result.get('message', '存入失败'))
    
    def on_storage_item_click(self, storage_item, slot_index):
        result = self.db.move_from_storage(1, storage_item.storage_id, storage_item.quantity)
        if result.get('success', False):
            self._load_player_data()
            self.inventory_panel.inventory = self.inventory
            self.storage_panel.storage = self.storage
            self.selected_storage_item = None
            self._show_message(f"已取出 {storage_item.item.name}")
        else:
            self._show_message(result.get('message', '取出失败'))
    
    def _show_message(self, message: str):
        self.message = message
        self.message_timer = self.message_duration
    
    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()
        
        for event in events:
            self.back_button.handle_event(event, mouse_pos)
            
            self.inventory_panel.handle_event(event, mouse_pos)
            self.storage_panel.handle_event(event, mouse_pos)
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.go_back()
    
    def update(self, dt):
        if self.message_timer > 0:
            self.message_timer -= 1
    
    def draw(self, surface):
        surface.fill((25, 25, 35))
        
        title_text = "仓库管理"
        title_surface = self.title_font.render(title_text, True, GOLD)
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, 45))
        surface.blit(title_surface, title_rect)
        
        inv_bg_rect = pygame.Rect(self.inv_bg_x, self.inv_bg_y, self.inv_bg_w, self.inv_bg_h)
        pygame.draw.rect(surface, (35, 35, 50), inv_bg_rect)
        pygame.draw.rect(surface, (100, 150, 200), inv_bg_rect, 2)
        
        inv_title = font_manager.get_font(28).render("背包", True, (100, 150, 200))
        inv_title_rect = inv_title.get_rect(center=(self.inv_bg_x + self.inv_bg_w // 2, self.inv_bg_y - 25))
        surface.blit(inv_title, inv_title_rect)
        
        inv_empty = self.inventory.get_empty_slot_count()
        inv_total = self.inventory.max_slots
        inv_count = f"空格: {inv_empty}/{inv_total}"
        inv_count_surface = self.info_font.render(inv_count, True, GRAY)
        inv_count_rect = inv_count_surface.get_rect(topright=(self.inv_bg_x + self.inv_bg_w - 10, self.inv_bg_y - 22))
        surface.blit(inv_count_surface, inv_count_rect)
        
        storage_bg_rect = pygame.Rect(self.storage_bg_x, self.storage_bg_y, self.storage_bg_w, self.storage_bg_h)
        pygame.draw.rect(surface, (35, 35, 50), storage_bg_rect)
        pygame.draw.rect(surface, (200, 150, 100), storage_bg_rect, 2)
        
        storage_title = font_manager.get_font(28).render("仓库", True, (200, 150, 100))
        storage_title_rect = storage_title.get_rect(center=(self.storage_bg_x + self.storage_bg_w // 2, self.storage_bg_y - 25))
        surface.blit(storage_title, storage_title_rect)
        
        storage_empty = self.storage.get_empty_slot_count()
        storage_total = self.storage.max_slots
        storage_count = f"空格: {storage_empty}/{storage_total}"
        storage_count_surface = self.info_font.render(storage_count, True, GRAY)
        storage_count_rect = storage_count_surface.get_rect(topright=(self.storage_bg_x + self.storage_bg_w - 10, self.storage_bg_y - 22))
        surface.blit(storage_count_surface, storage_count_rect)
        
        self.inventory_panel.draw(surface)
        self.storage_panel.draw(surface)
        
        help_text1 = "背包: 右键存入仓库"
        help_text2 = "仓库: 点击取出到背包"
        help_surface1 = self.small_font.render(help_text1, True, GRAY)
        help_surface2 = self.small_font.render(help_text2, True, GRAY)
        surface.blit(help_surface1, (self.inv_bg_x + 10, self.inv_bg_y + self.inv_bg_h + 10))
        surface.blit(help_surface2, (self.storage_bg_x + 10, self.storage_bg_y + self.storage_bg_h + 10))
        
        mid_x = (self.inv_bg_x + self.inv_bg_w + self.storage_bg_x) // 2
        arrow_surface = self.info_font.render("← 取出   存入 →", True, GOLD)
        surface.blit(arrow_surface, (mid_x - 90, 350))
        
        if self.message_timer > 0 and self.message:
            alpha = 255
            if self.message_timer < 30:
                alpha = int(255 * (self.message_timer / 30))
            
            msg_font = font_manager.get_font(24)
            msg_surface = msg_font.render(self.message, True, GOLD)
            msg_surface.set_alpha(alpha)
            msg_rect = msg_surface.get_rect(center=(SCREEN_WIDTH // 2, 620))
            surface.blit(msg_surface, msg_rect)
        
        self.back_button.draw(surface)


class LevelSelectScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.db = game.db
        
        self.title_font = font_manager.get_font(48)
        self.chapter_font = font_manager.get_font(36)
        self.level_font = font_manager.get_font(24)
        self.info_font = font_manager.get_font(20)
        
        self.back_button = Button(
            50, 50, 120, 40, "返回",
            callback=self.go_back
        )
        
        self.shop_button = Button(
            560, 50, 120, 40, "商店",
            callback=self.go_shop
        )
        
        self.storage_button = Button(
            710, 50, 120, 40, "仓库",
            callback=self.go_storage
        )
        
        self.levels = []
        self.chapters = []
        self.current_chapter_index = 0
        self.selected_level_index = -1
        
        self.map_camera_x = 0
        self.map_camera_y = 0
        self.map_target_camera_x = 0
        self.map_target_camera_y = 0
        self.is_dragging = False
        self.last_mouse_pos = (0, 0)
        
        self._load_data()
        self._init_map_layout()
        
        self.hovered_level = None
        self.selected_level = None
        
        self.particles = []
        self._create_map_particles()
    
    def _load_data(self):
        self.levels = self.db.get_levels()
        self.chapters = self.db.get_chapters()
    
    def _init_map_layout(self):
        self.level_nodes = []
        self.current_level_index = 0
        self.fully_visible_index = 0
        self.name_only_index = -1
        self.question_mark_index = -1
        
        chapter_colors = {
            1: (200, 180, 140),
            2: (100, 160, 100),
            3: (160, 140, 120),
            4: (140, 100, 100),
            5: (100, 80, 120),
        }
        
        base_positions = [
            (200, 500),
            (350, 450),
            (550, 400),
            (700, 350),
            (900, 300),
            (1100, 350),
            (1300, 400),
            (1500, 350),
            (1700, 300),
            (1900, 250),
            (2100, 200),
            (2300, 150),
            (2500, 200),
            (2700, 250),
            (2900, 200),
            (3100, 150),
            (3300, 100),
            (3500, 50),
        ]
        
        for i, level in enumerate(self.levels):
            chapter_id = level.get('chapter_id', 1)
            x, y = base_positions[i] if i < len(base_positions) else (200 + i * 200, 400)
            
            self.level_nodes.append({
                'level_id': level['id'],
                'level_number': level['level_number'],
                'name': level['name'],
                'description': level['description'],
                'chapter_id': chapter_id,
                'x': x,
                'y': y,
                'is_unlocked': level.get('is_unlocked', False),
                'is_completed': level.get('is_completed', False),
                'color': chapter_colors.get(chapter_id, (150, 150, 150)),
                'reward_exp': level.get('reward_exp', 50),
                'reward_gold': level.get('reward_gold', 20),
            })
        
        for i, node in enumerate(self.level_nodes):
            if node['is_completed'] and i + 1 < len(self.level_nodes):
                next_node = self.level_nodes[i + 1]
                next_node['is_unlocked'] = True
        
        last_completed_index = -1
        current_unlocked_index = -1
        
        for i, node in enumerate(self.level_nodes):
            if node['is_completed']:
                last_completed_index = i
            if node['is_unlocked'] and not node['is_completed'] and current_unlocked_index == -1:
                current_unlocked_index = i
        
        if current_unlocked_index == -1:
            current_unlocked_index = max(0, last_completed_index + 1)
        
        self.current_level_index = current_unlocked_index
        
        self.fully_visible_index = max(last_completed_index, current_unlocked_index)
        self.name_only_index = current_unlocked_index + 1 if current_unlocked_index + 1 < len(self.level_nodes) else -1
        self.question_mark_index = current_unlocked_index + 2 if current_unlocked_index + 2 < len(self.level_nodes) else -1
        
        for node in self.level_nodes:
            if node['is_unlocked']:
                self.map_target_camera_x = node['x'] - SCREEN_WIDTH // 2
                self.map_target_camera_y = node['y'] - SCREEN_HEIGHT // 2
                self.map_camera_x = self.map_target_camera_x
                self.map_camera_y = self.map_target_camera_y
                break
    
    def _create_map_particles(self):
        import random
        self.particles = []
        for _ in range(50):
            self.particles.append({
                'x': random.randint(0, 4000),
                'y': random.randint(0, 800),
                'size': random.randint(2, 5),
                'alpha': random.randint(50, 150),
                'speed': random.uniform(0.1, 0.5),
                'offset': random.uniform(0, 3.14 * 2),
            })
    
    def go_back(self):
        self.next_scene = "main_menu"
    
    def go_shop(self):
        self.next_scene = "shop"
    
    def go_storage(self):
        self.next_scene = "storage"
    
    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()
        
        for event in events:
            self.back_button.handle_event(event, mouse_pos)
            self.shop_button.handle_event(event, mouse_pos)
            self.storage_button.handle_event(event, mouse_pos)
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    level_clicked = False
                    for node in self.level_nodes:
                        screen_x = node['x'] - self.map_camera_x
                        screen_y = node['y'] - self.map_camera_y
                        
                        dist = ((mouse_pos[0] - screen_x) ** 2 + (mouse_pos[1] - screen_y) ** 2) ** 0.5
                        if dist < 40 and node['is_unlocked']:
                            self.selected_level = node
                            level_clicked = True
                            break
                    
                    if not level_clicked:
                        self.is_dragging = True
                        self.last_mouse_pos = mouse_pos
            
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    self.is_dragging = False
            
            elif event.type == pygame.MOUSEMOTION:
                if self.is_dragging:
                    dx = mouse_pos[0] - self.last_mouse_pos[0]
                    dy = mouse_pos[1] - self.last_mouse_pos[1]
                    self.map_camera_x -= dx
                    self.map_camera_y -= dy
                    self.last_mouse_pos = mouse_pos
                
                else:
                    self.hovered_level = None
                    for node in self.level_nodes:
                        screen_x = node['x'] - self.map_camera_x
                        screen_y = node['y'] - self.map_camera_y
                        
                        dist = ((mouse_pos[0] - screen_x) ** 2 + (mouse_pos[1] - screen_y) ** 2) ** 0.5
                        if dist < 40:
                            self.hovered_level = node
                            break
    
    def update(self, dt):
        import math
        
        if not self.is_dragging:
            self.map_camera_x += (self.map_target_camera_x - self.map_camera_x) * 0.05
            self.map_camera_y += (self.map_target_camera_y - self.map_camera_y) * 0.05
        
        min_camera_x = -200
        max_camera_x = 4000 - SCREEN_WIDTH
        min_camera_y = -200
        max_camera_y = 800 - SCREEN_HEIGHT
        
        self.map_camera_x = max(min_camera_x, min(max_camera_x, self.map_camera_x))
        self.map_camera_y = max(min_camera_y, min(max_camera_y, self.map_camera_y))
        
        for particle in self.particles:
            particle['y'] += particle['speed']
            particle['alpha'] = 50 + int(100 * (0.5 + 0.5 * math.sin(pygame.time.get_ticks() * 0.002 + particle['offset'])))
            
            if particle['y'] > 800:
                particle['y'] = -10
                particle['x'] = pygame.time.get_ticks() % 4000
        
        if self.selected_level:
            self._start_level(self.selected_level)
    
    def _start_level(self, level_node):
        progress = self.db.get_game_progress()
        if progress:
            self.db.update_game_progress(1, current_level_id=level_node['level_id'])
        
        self.next_scene = "cutscene"
    
    def draw(self, surface):
        import math
        
        self._draw_map_background(surface)
        
        self._draw_paths(surface)
        
        self._draw_fog(surface)
        
        for i, node in enumerate(self.level_nodes):
            if i <= self.question_mark_index or (self.question_mark_index == -1 and (node['is_unlocked'] or node['is_completed'])):
                self._draw_level_node(surface, node, i)
        
        self._draw_particles(surface)
        
        if self.hovered_level:
            hovered_index = -1
            for i, node in enumerate(self.level_nodes):
                if node == self.hovered_level:
                    hovered_index = i
                    break
            self._draw_level_info(surface, self.hovered_level, hovered_index)
        
        self._draw_map_controls(surface)
        
        self.back_button.draw(surface)
        self.shop_button.draw(surface)
        self.storage_button.draw(surface)
        
        self._draw_chapter_info(surface)
    
    def _draw_map_background(self, surface):
        for x in range(-200, 4000, 100):
            for y in range(-200, 800, 100):
                screen_x = x - self.map_camera_x
                screen_y = y - self.map_camera_y
                
                if -100 <= screen_x <= SCREEN_WIDTH + 100 and -100 <= screen_y <= SCREEN_HEIGHT + 100:
                    tile_offset = (x // 200 + y // 200) % 2
                    base_color = (30, 40, 50) if tile_offset == 0 else (35, 45, 55)
                    
                    noise = int(10 * (0.5 + 0.5 * math.sin(x * 0.01) * math.cos(y * 0.01)))
                    color = (
                        max(0, min(255, base_color[0] + noise)),
                        max(0, min(255, base_color[1] + noise)),
                        max(0, min(255, base_color[2] + noise)),
                    )
                    
                    pygame.draw.rect(surface, color, (screen_x, screen_y, 100, 100))
        
        self._draw_landmarks(surface)
    
    def _draw_landmarks(self, surface):
        landmarks = [
            {'x': 200, 'y': 550, 'type': 'village', 'name': '边境村庄'},
            {'x': 600, 'y': 450, 'type': 'forest', 'name': '幽暗森林'},
            {'x': 1200, 'y': 380, 'type': 'ancient_tree', 'name': '古树圣地'},
            {'x': 1800, 'y': 280, 'type': 'ruins', 'name': '古都遗迹'},
            {'x': 2400, 'y': 180, 'type': 'battlefield', 'name': '古战场'},
            {'x': 3000, 'y': 150, 'type': 'dark', 'name': '暗影之地'},
            {'x': 3500, 'y': 80, 'type': 'rift', 'name': '虚空裂隙'},
        ]
        
        for landmark in landmarks:
            screen_x = landmark['x'] - self.map_camera_x
            screen_y = landmark['y'] - self.map_camera_y
            
            if -100 <= screen_x <= SCREEN_WIDTH + 100 and -100 <= screen_y <= SCREEN_HEIGHT + 100:
                if landmark['type'] == 'village':
                    pygame.draw.rect(surface, (180, 160, 120), (screen_x - 30, screen_y - 15, 60, 40))
                    pygame.draw.polygon(surface, (150, 100, 60), [
                        (screen_x - 35, screen_y - 15),
                        (screen_x, screen_y - 40),
                        (screen_x + 35, screen_y - 15),
                    ])
                    pygame.draw.rect(surface, (100, 80, 60), (screen_x - 5, screen_y, 10, 25))
                
                elif landmark['type'] == 'forest':
                    for i in range(3):
                        tree_x = screen_x - 20 + i * 20
                        tree_y = screen_y + 10
                        pygame.draw.rect(surface, (100, 70, 40), (tree_x - 3, tree_y - 10, 6, 25))
                        pygame.draw.polygon(surface, (50, 120, 50), [
                            (tree_x, tree_y - 40),
                            (tree_x - 15, tree_y - 10),
                            (tree_x + 15, tree_y - 10),
                        ])
                
                elif landmark['type'] == 'ancient_tree':
                    pygame.draw.rect(surface, (80, 50, 30), (screen_x - 15, screen_y - 20, 30, 50))
                    pygame.draw.circle(surface, (40, 100, 40), (int(screen_x), int(screen_y - 40)), 50)
                    pygame.draw.circle(surface, (60, 140, 60), (int(screen_x), int(screen_y - 50)), 35)
                
                elif landmark['type'] == 'ruins':
                    pygame.draw.rect(surface, (140, 130, 110), (screen_x - 40, screen_y - 10, 80, 35))
                    for i in range(4):
                        pillar_x = screen_x - 30 + i * 25
                        pygame.draw.rect(surface, (120, 110, 90), (pillar_x - 4, screen_y - 50, 8, 40))
                
                elif landmark['type'] == 'battlefield':
                    pygame.draw.rect(surface, (100, 80, 80), (screen_x - 35, screen_y, 70, 30))
                    pygame.draw.line(surface, (80, 60, 60), (screen_x - 20, screen_y - 30), (screen_x - 20, screen_y), 3)
                    pygame.draw.polygon(surface, (180, 60, 60), [
                        (screen_x - 20, screen_y - 30),
                        (screen_x - 20, screen_y - 15),
                        (screen_x - 5, screen_y - 22),
                    ])
                
                elif landmark['type'] == 'dark':
                    pygame.draw.rect(surface, (40, 30, 50), (screen_x - 40, screen_y, 80, 35))
                    for i in range(3):
                        eye_x = screen_x - 20 + i * 20
                        eye_glow = 50 + int(50 * (0.5 + 0.5 * math.sin(pygame.time.get_ticks() * 0.005 + i)))
                        pygame.draw.circle(surface, (eye_glow, 0, eye_glow), (int(eye_x), int(screen_y - 10)), 5)
                
                elif landmark['type'] == 'rift':
                    rift_glow = 100 + int(50 * (0.5 + 0.5 * math.sin(pygame.time.get_ticks() * 0.003)))
                    pygame.draw.ellipse(surface, (rift_glow, 50, rift_glow), (screen_x - 40, screen_y - 60, 80, 120))
                    pygame.draw.ellipse(surface, (50, 20, 50), (screen_x - 25, screen_y - 40, 50, 80))
                    pygame.draw.ellipse(surface, (10, 0, 10), (screen_x - 10, screen_y - 20, 20, 40))
                
                name_surface = self.info_font.render(landmark['name'], True, (200, 200, 200))
                name_rect = name_surface.get_rect(center=(screen_x, screen_y + 50))
                surface.blit(name_surface, name_rect)
    
    def _draw_paths(self, surface):
        for i in range(len(self.level_nodes) - 1):
            node1 = self.level_nodes[i]
            node2 = self.level_nodes[i + 1]
            
            screen_x1 = node1['x'] - self.map_camera_x
            screen_y1 = node1['y'] - self.map_camera_y
            screen_x2 = node2['x'] - self.map_camera_x
            screen_y2 = node2['y'] - self.map_camera_y
            
            if node1['is_completed'] or node2['is_unlocked']:
                mid_x = (screen_x1 + screen_x2) // 2
                mid_y = (screen_y1 + screen_y2) // 2 - 30
                
                pygame.draw.line(surface, (80, 100, 120), (screen_x1, screen_y1), (mid_x, mid_y), 4)
                pygame.draw.line(surface, (80, 100, 120), (mid_x, mid_y), (screen_x2, screen_y2), 4)
                
                pygame.draw.line(surface, (120, 150, 180), (screen_x1, screen_y1), (mid_x, mid_y), 2)
                pygame.draw.line(surface, (120, 150, 180), (mid_x, mid_y), (screen_x2, screen_y2), 2)
            else:
                mid_x = (screen_x1 + screen_x2) // 2
                mid_y = (screen_y1 + screen_y2) // 2 - 30
                
                pygame.draw.line(surface, (50, 50, 60), (screen_x1, screen_y1), (mid_x, mid_y), 3)
                pygame.draw.line(surface, (50, 50, 60), (mid_x, mid_y), (screen_x2, screen_y2), 3)
    
    def _draw_fog(self, surface):
        fog_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        
        fully_visible_x = 0
        if self.question_mark_index >= 0 and self.question_mark_index < len(self.level_nodes):
            fully_visible_x = self.level_nodes[self.question_mark_index]['x']
        elif self.name_only_index >= 0 and self.name_only_index < len(self.level_nodes):
            fully_visible_x = self.level_nodes[self.name_only_index]['x']
        else:
            for node in self.level_nodes:
                if node['is_completed'] or node['is_unlocked']:
                    fully_visible_x = max(fully_visible_x, node['x'])
        
        for i, node in enumerate(self.level_nodes):
            screen_x = node['x'] - self.map_camera_x
            screen_y = node['y'] - self.map_camera_y
            
            if i > self.question_mark_index or (self.question_mark_index == -1 and not node['is_unlocked'] and not node['is_completed']):
                for radius in range(100, 0, -10):
                    alpha = int(230 * (1 - radius / 100.0))
                    pygame.draw.circle(fog_surface, (15, 15, 25, alpha), (int(screen_x), int(screen_y)), radius)
        
        for x in range(0, SCREEN_WIDTH, 50):
            world_x = x + self.map_camera_x
            if self.question_mark_index >= 0 and self.question_mark_index < len(self.level_nodes):
                threshold_x = self.level_nodes[self.question_mark_index]['x'] + 100
                if world_x > threshold_x:
                    fog_alpha = min(230, int((world_x - threshold_x) * 0.8))
                    pygame.draw.rect(fog_surface, (15, 15, 25, fog_alpha), (x, 0, 50, SCREEN_HEIGHT))
            else:
                if not self.level_nodes:
                    continue
                max_unlocked_x = 0
                for node in self.level_nodes:
                    if node['is_completed'] or node['is_unlocked']:
                        max_unlocked_x = max(max_unlocked_x, node['x'])
                
                if world_x > max_unlocked_x + 200:
                    fog_alpha = min(230, int((world_x - max_unlocked_x - 200) * 0.8))
                    pygame.draw.rect(fog_surface, (15, 15, 25, fog_alpha), (x, 0, 50, SCREEN_HEIGHT))
        
        surface.blit(fog_surface, (0, 0))
    
    def _draw_level_node(self, surface, node, index):
        import math
        
        screen_x = node['x'] - self.map_camera_x
        screen_y = node['y'] - self.map_camera_y
        
        if not (-50 <= screen_x <= SCREEN_WIDTH + 50 and -50 <= screen_y <= SCREEN_HEIGHT + 50):
            return
        
        is_hovered = self.hovered_level == node
        radius = 35
        
        is_fully_visible = index <= self.fully_visible_index
        is_name_only = index == self.name_only_index
        is_question_mark = index == self.question_mark_index
        
        if node['is_completed']:
            glow_color = (100, 200, 100)
            node_color = (50, 150, 50)
        elif node['is_unlocked']:
            glow_color = (200, 180, 100)
            node_color = (150, 130, 50)
        elif is_name_only:
            glow_color = (100, 120, 150)
            node_color = (60, 80, 100)
        elif is_question_mark:
            glow_color = (80, 80, 100)
            node_color = (50, 50, 70)
        else:
            return
        
        if is_hovered and node['is_unlocked']:
            pulse = 0.5 + 0.5 * math.sin(pygame.time.get_ticks() * 0.005)
            glow_radius = int(radius + 15 + pulse * 10)
            glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
            
            for r in range(glow_radius, 0, -2):
                alpha = int(100 * (1 - r / glow_radius))
                pygame.draw.circle(glow_surface, (*glow_color, alpha), (glow_radius, glow_radius), r)
            
            surface.blit(glow_surface, (screen_x - glow_radius, screen_y - glow_radius))
        
        pygame.draw.circle(surface, node_color, (int(screen_x), int(screen_y)), radius)
        pygame.draw.circle(surface, (255, 255, 255), (int(screen_x), int(screen_y)), radius, 2)
        
        if node['is_completed']:
            star_points = []
            for i in range(5):
                angle = math.radians(i * 72 - 90)
                star_points.append((
                    screen_x + math.cos(angle) * 15,
                    screen_y + math.sin(angle) * 15
                ))
                inner_angle = math.radians(i * 72 + 36 - 90)
                star_points.append((
                    screen_x + math.cos(inner_angle) * 7,
                    screen_y + math.sin(inner_angle) * 7
                ))
            pygame.draw.polygon(surface, (255, 215, 0), star_points)
        
        elif node['is_unlocked']:
            level_text = str(node['level_number'])
            text_surface = self.level_font.render(level_text, True, (255, 255, 255))
            text_rect = text_surface.get_rect(center=(screen_x, screen_y))
            surface.blit(text_surface, text_rect)
        
        elif is_name_only:
            level_text = "?"
            text_surface = self.level_font.render(level_text, True, (200, 200, 220))
            text_rect = text_surface.get_rect(center=(screen_x, screen_y))
            surface.blit(text_surface, text_rect)
        
        elif is_question_mark:
            level_text = "？"
            text_surface = self.level_font.render(level_text, True, (150, 150, 170))
            text_rect = text_surface.get_rect(center=(screen_x, screen_y))
            surface.blit(text_surface, text_rect)
    
    def _draw_particles(self, surface):
        import math
        
        for particle in self.particles:
            screen_x = particle['x'] - self.map_camera_x
            screen_y = particle['y'] - self.map_camera_y
            
            if -20 <= screen_x <= SCREEN_WIDTH + 20 and -20 <= screen_y <= SCREEN_HEIGHT + 20:
                particle_color = (
                    200 + int(55 * (0.5 + 0.5 * math.sin(pygame.time.get_ticks() * 0.003 + particle['offset']))),
                    200 + int(55 * (0.5 + 0.5 * math.sin(pygame.time.get_ticks() * 0.002 + particle['offset'] + 1))),
                    220,
                )
                
                pygame.draw.circle(
                    surface,
                    (*particle_color, particle['alpha']),
                    (int(screen_x), int(screen_y)),
                    particle['size']
                )
    
    def _draw_level_info(self, surface, node, index):
        if index < 0:
            return
        
        is_fully_visible = index <= self.fully_visible_index
        is_name_only = index == self.name_only_index
        is_question_mark = index == self.question_mark_index
        
        if not is_fully_visible and not is_name_only and not is_question_mark:
            return
        
        if is_question_mark and not node['is_unlocked'] and not node['is_completed']:
            info_width = 200
            info_height = 100
            
            mouse_pos = pygame.mouse.get_pos()
            info_x = mouse_pos[0] + 20
            info_y = mouse_pos[1] + 20
            
            if info_x + info_width > SCREEN_WIDTH:
                info_x = mouse_pos[0] - info_width - 20
            if info_y + info_height > SCREEN_HEIGHT:
                info_y = mouse_pos[1] - info_height - 20
            
            info_surface = pygame.Surface((info_width, info_height), pygame.SRCALPHA)
            
            pygame.draw.rect(info_surface, (30, 35, 45, 240), (0, 0, info_width, info_height))
            pygame.draw.rect(info_surface, (80, 90, 110, 255), (0, 0, info_width, info_height), 2)
            
            name_surface = self.chapter_font.render("？？？", True, (150, 150, 170))
            name_rect = name_surface.get_rect(center=(info_width // 2, info_height // 2 - 10))
            info_surface.blit(name_surface, name_rect)
            
            hint_surface = self.info_font.render("继续冒险解锁", True, (100, 100, 120))
            hint_rect = hint_surface.get_rect(center=(info_width // 2, info_height // 2 + 25))
            info_surface.blit(hint_surface, hint_rect)
            
            surface.blit(info_surface, (info_x, info_y))
            return
        
        if is_name_only and not node['is_unlocked'] and not node['is_completed']:
            info_width = 280
            info_height = 120
            
            mouse_pos = pygame.mouse.get_pos()
            info_x = mouse_pos[0] + 20
            info_y = mouse_pos[1] + 20
            
            if info_x + info_width > SCREEN_WIDTH:
                info_x = mouse_pos[0] - info_width - 20
            if info_y + info_height > SCREEN_HEIGHT:
                info_y = mouse_pos[1] - info_height - 20
            
            info_surface = pygame.Surface((info_width, info_height), pygame.SRCALPHA)
            
            pygame.draw.rect(info_surface, (30, 35, 45, 240), (0, 0, info_width, info_height))
            pygame.draw.rect(info_surface, (100, 120, 150, 255), (0, 0, info_width, info_height), 2)
            
            name_surface = self.chapter_font.render(node['name'], True, (200, 180, 150))
            info_surface.blit(name_surface, (15, 15))
            
            desc_surface = self.info_font.render("完成当前关卡后解锁", True, (100, 100, 120))
            info_surface.blit(desc_surface, (15, 55))
            
            hint_surface = self.info_font.render("详细信息待解锁", True, (80, 80, 100))
            info_surface.blit(hint_surface, (15, 80))
            
            surface.blit(info_surface, (info_x, info_y))
            return
        
        info_width = 300
        info_height = 200
        
        mouse_pos = pygame.mouse.get_pos()
        info_x = mouse_pos[0] + 20
        info_y = mouse_pos[1] + 20
        
        if info_x + info_width > SCREEN_WIDTH:
            info_x = mouse_pos[0] - info_width - 20
        if info_y + info_height > SCREEN_HEIGHT:
            info_y = mouse_pos[1] - info_height - 20
        
        info_surface = pygame.Surface((info_width, info_height), pygame.SRCALPHA)
        
        pygame.draw.rect(info_surface, (30, 35, 45, 240), (0, 0, info_width, info_height))
        pygame.draw.rect(info_surface, (100, 120, 150, 255), (0, 0, info_width, info_height), 2)
        
        name_surface = self.chapter_font.render(node['name'], True, (255, 215, 0))
        info_surface.blit(name_surface, (15, 15))
        
        desc_lines = self._wrap_text(node['description'], info_width - 30)
        for i, line in enumerate(desc_lines):
            desc_surface = self.info_font.render(line, True, (180, 180, 180))
            info_surface.blit(desc_surface, (15, 55 + i * 22))
        
        rewards_y = 120
        exp_text = f"经验奖励: +{node['reward_exp']}"
        exp_surface = self.info_font.render(exp_text, True, (100, 255, 100))
        info_surface.blit(exp_surface, (15, rewards_y))
        
        gold_text = f"金币奖励: +{node['reward_gold']}"
        gold_surface = self.info_font.render(gold_text, True, (255, 215, 0))
        info_surface.blit(gold_surface, (15, rewards_y + 25))
        
        if node['is_completed']:
            status_text = "已完成"
            status_color = (100, 255, 100)
        elif node['is_unlocked']:
            status_text = "点击开始"
            status_color = (255, 215, 0)
        else:
            status_text = "未解锁"
            status_color = (150, 150, 150)
        
        status_surface = self.info_font.render(status_text, True, status_color)
        status_rect = status_surface.get_rect(bottomright=(info_width - 15, info_height - 15))
        info_surface.blit(status_surface, status_rect)
        
        surface.blit(info_surface, (info_x, info_y))
    
    def _wrap_text(self, text, max_width):
        if not text:
            return []
        
        words = text.split(' ')
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + (" " if current_line else "") + word
            test_surface = self.info_font.render(test_line, True, (255, 255, 255))
            
            if test_surface.get_width() <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        
        if current_line:
            lines.append(current_line)
        
        return lines
    
    def _draw_map_controls(self, surface):
        controls_text = "拖拽地图查看 | 点击关卡开始"
        controls_surface = self.info_font.render(controls_text, True, (150, 150, 150))
        controls_rect = controls_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
        surface.blit(controls_surface, controls_rect)
    
    def _draw_chapter_info(self, surface):
        current_chapter = None
        for chapter in self.chapters:
            if chapter.get('is_unlocked', False) and not chapter.get('is_completed', False):
                current_chapter = chapter
                break
        
        if current_chapter:
            chapter_text = f"当前: {current_chapter['title']}"
            chapter_surface = self.chapter_font.render(chapter_text, True, (200, 180, 150))
            chapter_rect = chapter_surface.get_rect(topright=(SCREEN_WIDTH - 50, 50))
            surface.blit(chapter_surface, chapter_rect)
            
            desc_surface = self.info_font.render(current_chapter['description'], True, (150, 150, 150))
            desc_rect = desc_surface.get_rect(topright=(SCREEN_WIDTH - 50, 90))
            surface.blit(desc_surface, desc_rect)


class ShopScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.db = game.db
        
        self.title_font = font_manager.get_font(48)
        self.info_font = font_manager.get_font(20)
        self.small_font = font_manager.get_font(16)
        
        self.back_button = Button(
            50, 50, 120, 40, "返回",
            callback=self.go_back
        )
        
        self.buy_button = Button(
            SCREEN_WIDTH - 180, 120, 120, 40, "购买",
            callback=self.buy_selected_item
        )
        self.buy_button.visible = False
        
        self.player_data = None
        self.shop_items = []
        self.selected_item = None
        self.selected_index = -1
        
        self.scroll_offset = 0
        self.max_scroll = 0
        self.item_height = 85
        self.items_per_page = 7
        
        self.list_x = 50
        self.list_y = 120
        self.list_width = 680
        
        self.info_x = 770
        self.info_width = 460
        
        self.message = ""
        self.message_timer = 0
        self.message_duration = 120
        
        self._load_data()
    
    def _load_data(self):
        self.player_data = self.db.get_player()
        
        all_items = self.db.get_all_items()
        self.shop_items = []
        
        for item in all_items:
            if item.get('buy_price', 0) > 0:
                item_data = self.db.get_item(item['id'])
                if item_data:
                    self.shop_items.append(item_data)
        
        self.shop_items.sort(key=lambda x: x.get('buy_price', 0))
        
        total_items = len(self.shop_items)
        if total_items > self.items_per_page:
            self.max_scroll = (total_items - self.items_per_page) * self.item_height
        else:
            self.max_scroll = 0
    
    def go_back(self):
        self.next_scene = "level_select"
    
    def buy_selected_item(self):
        if not self.selected_item or not self.player_data:
            return
        
        item = self.selected_item
        buy_price = item.get('buy_price', 0)
        current_gold = self.player_data.get('gold', 0)
        
        if current_gold < buy_price:
            self._show_message("金币不足！")
            return
        
        if not self._has_inventory_space(item):
            self._show_message("背包已满！")
            return
        
        new_gold = current_gold - buy_price
        
        if self.db.update_player(1, gold=new_gold):
            if self.db.add_item_to_inventory(1, item['id'], 1):
                self.player_data['gold'] = new_gold
                self._show_message(f"购买了 {item['name']}，花费 {buy_price} 金币")
            else:
                self.db.update_player(1, gold=current_gold)
                self._show_message("购买失败，无法添加到背包")
        else:
            self._show_message("购买失败")
    
    def _has_inventory_space(self, item):
        inventory = self.db.get_player_inventory(1)
        
        if item.get('stackable', 1):
            for inv_item in inventory:
                if inv_item['item_id'] == item['id']:
                    if inv_item['quantity'] < item.get('max_stack', 99):
                        return True
        
        if len(inventory) < 40:
            return True
        
        return False
    
    def _show_message(self, message: str):
        self.message = message
        self.message_timer = self.message_duration
    
    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()
        
        for event in events:
            self.back_button.handle_event(event, mouse_pos)
            
            if self.buy_button.visible:
                self.buy_button.handle_event(event, mouse_pos)
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 4:
                    self.scroll_offset = max(0, self.scroll_offset - 20)
                elif event.button == 5:
                    self.scroll_offset = min(self.max_scroll, self.scroll_offset + 20)
                elif event.button == 1:
                    self._handle_item_click(mouse_pos)
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.go_back()
                elif event.key == pygame.K_UP:
                    self._select_prev_item()
                elif event.key == pygame.K_DOWN:
                    self._select_next_item()
                elif event.key == pygame.K_RETURN and self.buy_button.visible:
                    self.buy_selected_item()
    
    def _handle_item_click(self, mouse_pos):
        list_x = 80
        list_y = 120
        list_width = 400
        list_height = self.items_per_page * self.item_height
        
        if not (list_x <= mouse_pos[0] <= list_x + list_width and 
                list_y <= mouse_pos[1] <= list_y + list_height):
            return
        
        click_y = mouse_pos[1] - list_y + self.scroll_offset
        index = int(click_y // self.item_height)
        
        if 0 <= index < len(self.shop_items):
            self.selected_index = index
            self.selected_item = self.shop_items[index]
            self.buy_button.visible = True
    
    def _select_prev_item(self):
        if self.shop_items:
            if self.selected_index > 0:
                self.selected_index -= 1
                self.selected_item = self.shop_items[self.selected_index]
                self.buy_button.visible = True
                
                if self.selected_index * self.item_height < self.scroll_offset:
                    self.scroll_offset = max(0, self.selected_index * self.item_height)
    
    def _select_next_item(self):
        if self.shop_items:
            if self.selected_index < len(self.shop_items) - 1:
                self.selected_index += 1
                self.selected_item = self.shop_items[self.selected_index]
                self.buy_button.visible = True
                
                visible_bottom = self.scroll_offset + self.items_per_page * self.item_height
                if (self.selected_index + 1) * self.item_height > visible_bottom:
                    self.scroll_offset = min(self.max_scroll, (self.selected_index + 1) * self.item_height - 
                                              self.items_per_page * self.item_height + self.item_height // 2)
    
    def update(self, dt):
        if self.message_timer > 0:
            self.message_timer -= 1
    
    def draw(self, surface):
        surface.fill((25, 25, 35))
        
        title_text = "商店"
        title_surface = self.title_font.render(title_text, True, GOLD)
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, 60))
        surface.blit(title_surface, title_rect)
        
        gold_text = f"金币: {self.player_data.get('gold', 0)}"
        gold_surface = font_manager.get_font(24).render(gold_text, True, GOLD)
        surface.blit(gold_surface, (80, 80))
        
        list_height = self.items_per_page * self.item_height
        
        pygame.draw.rect(surface, (35, 35, 50), (self.list_x, self.list_y, self.list_width, list_height))
        pygame.draw.rect(surface, WHITE, (self.list_x, self.list_y, self.list_width, list_height), 2)
        
        icon_size = 65
        icon_margin = 10
        
        for i, item in enumerate(self.shop_items):
            item_top = self.list_y + i * self.item_height - self.scroll_offset
            
            if item_top < self.list_y - self.item_height or item_top > self.list_y + list_height:
                continue
            
            item_bg_color = (45, 45, 60) if i != self.selected_index else (80, 80, 120)
            pygame.draw.rect(surface, item_bg_color, 
                           (self.list_x + 3, item_top + 2, self.list_width - 6, self.item_height - 4))
            
            rarity_color = self._get_rarity_color(item.get('rarity', 'common'))
            pygame.draw.rect(surface, rarity_color,
                           (self.list_x + 3, item_top + 2, self.list_width - 6, self.item_height - 4), 2)
            
            icon_x = self.list_x + icon_margin
            icon_y = item_top + (self.item_height - icon_size) // 2
            icon_bg_rect = (icon_x, icon_y, icon_size, icon_size)
            pygame.draw.rect(surface, (30, 30, 45), icon_bg_rect)
            pygame.draw.rect(surface, rarity_color, icon_bg_rect, 1)
            
            self._draw_item_icon(surface, item, icon_x, icon_y, icon_size)
            
            text_x = icon_x + icon_size + 15
            
            name_surface = font_manager.get_font(22).render(item['name'], True, rarity_color)
            surface.blit(name_surface, (text_x, item_top + 12))
            
            type_text = self._get_item_type_text(item)
            type_surface = self.small_font.render(type_text, True, GRAY)
            surface.blit(type_surface, (text_x, item_top + 40))
            
            desc_text = item.get('description', '')[:35]
            if len(desc_text) >= 35:
                desc_text = desc_text[:32] + "..."
            desc_surface = self.small_font.render(desc_text, True, LIGHT_GRAY)
            surface.blit(desc_surface, (text_x, item_top + 58))
            
            price_text = f"{item.get('buy_price', 0)} 金币"
            price_surface = font_manager.get_font(20).render(price_text, True, (255, 215, 0))
            price_rect = price_surface.get_rect(right=self.list_x + self.list_width - 15)
            surface.blit(price_surface, (price_rect.x, item_top + (self.item_height - 25) // 2))
        
        self._draw_item_details(surface)
        
        if self.max_scroll > 0:
            scroll_x = self.list_x + self.list_width + 5
            scroll_y = self.list_y
            scroll_w = 15
            scroll_h = list_height
            
            pygame.draw.rect(surface, (50, 50, 70), (scroll_x, scroll_y, scroll_w, scroll_h))
            
            thumb_h = max(30, int(list_height * (self.items_per_page / len(self.shop_items))))
            thumb_y = scroll_y + int(self.scroll_offset / self.max_scroll * (list_height - thumb_h))
            pygame.draw.rect(surface, (100, 100, 140), (scroll_x + 2, thumb_y, scroll_w - 4, thumb_h))
        
        if self.message_timer > 0 and self.message:
            alpha = 255
            if self.message_timer < 30:
                alpha = int(255 * (self.message_timer / 30))
            
            msg_font = font_manager.get_font(28)
            msg_surface = msg_font.render(self.message, True, GOLD)
            msg_surface.set_alpha(alpha)
            msg_rect = msg_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
            surface.blit(msg_surface, msg_rect)
        
        self.back_button.draw(surface)
        self.buy_button.draw(surface)
    
    def _draw_item_details(self, surface):
        if not self.selected_item:
            return
        
        item = self.selected_item
        info_height = 545
        
        pygame.draw.rect(surface, (30, 30, 45), (self.info_x, self.list_y, self.info_width, info_height))
        pygame.draw.rect(surface, self._get_rarity_color(item.get('rarity', 'common')),
                        (self.info_x, self.list_y, self.info_width, info_height), 2)
        
        y_offset = 15
        
        icon_size = 90
        icon_x = self.info_x + (self.info_width - icon_size) // 2
        icon_y = self.list_y + y_offset
        
        icon_bg_rect = (icon_x, icon_y, icon_size, icon_size)
        pygame.draw.rect(surface, (40, 40, 55), icon_bg_rect)
        pygame.draw.rect(surface, self._get_rarity_color(item.get('rarity', 'common')), icon_bg_rect, 2)
        
        self._draw_item_icon(surface, item, icon_x, icon_y, icon_size)
        
        y_offset += icon_size + 20
        
        rarity_color = self._get_rarity_color(item.get('rarity', 'common'))
        name_surface = font_manager.get_font(28).render(item['name'], True, rarity_color)
        name_rect = name_surface.get_rect(center=(self.info_x + self.info_width // 2, self.list_y + y_offset))
        surface.blit(name_surface, name_rect)
        y_offset += 35
        
        rarity_text = self._get_rarity_text(item.get('rarity', 'common'))
        rarity_surface = self.info_font.render(rarity_text, True, rarity_color)
        rarity_rect = rarity_surface.get_rect(center=(self.info_x + self.info_width // 2, self.list_y + y_offset))
        surface.blit(rarity_surface, rarity_rect)
        y_offset += 30
        
        type_text = self._get_item_type_text(item)
        type_surface = self.info_font.render(type_text, True, LIGHT_GRAY)
        type_rect = type_surface.get_rect(center=(self.info_x + self.info_width // 2, self.list_y + y_offset))
        surface.blit(type_surface, type_rect)
        y_offset += 25
        
        desc_lines = self._wrap_text(item.get('description', ''), self.info_width - 40)
        for line in desc_lines:
            desc_surface = self.small_font.render(line, True, LIGHT_GRAY)
            desc_rect = desc_surface.get_rect(center=(self.info_x + self.info_width // 2, self.list_y + y_offset))
            surface.blit(desc_surface, desc_rect)
            y_offset += 22
        
        y_offset += 10
        pygame.draw.line(surface, (80, 80, 100), (self.info_x + 20, self.list_y + y_offset),
                        (self.info_x + self.info_width - 20, self.list_y + y_offset), 1)
        y_offset += 20
        
        if item.get('item_type') == 'equipment':
            stats_y = y_offset
            
            stats = [
                ('攻击', item.get('attack_bonus', 0), (255, 150, 100)),
                ('防御', item.get('defense_bonus', 0), (150, 200, 255)),
                ('生命', item.get('hp_bonus', 0), (150, 255, 150)),
                ('魔法', item.get('mp_bonus', 0), (200, 150, 255)),
                ('速度', item.get('speed_bonus', 0), (255, 255, 150)),
                ('暴击', item.get('critical_bonus', 0), (255, 180, 220)),
            ]
            
            for name, value, color in stats:
                if value > 0:
                    if name == '暴击':
                        stat_text = f"{name}: +{int(value * 100)}%"
                    else:
                        stat_text = f"{name}: +{value}"
                    stat_surface = self.info_font.render(stat_text, True, color)
                    stat_rect = stat_surface.get_rect(center=(self.info_x + self.info_width // 2, self.list_y + stats_y))
                    surface.blit(stat_surface, stat_rect)
                    stats_y += 28
            
            if item.get('level_requirement', 1) > 1:
                req_color = (100, 255, 100) if self.player_data.get('level', 1) >= item.get('level_requirement', 1) else (255, 100, 100)
                req_surface = self.small_font.render(f"需要等级: {item['level_requirement']}", True, req_color)
                req_rect = req_surface.get_rect(center=(self.info_x + self.info_width // 2, self.list_y + stats_y))
                surface.blit(req_surface, req_rect)
        
        elif item.get('item_type') == 'consumable':
            effect_text = f"效果: {self._get_effect_text(item)}"
            effect_surface = self.info_font.render(effect_text, True, (180, 255, 180))
            effect_rect = effect_surface.get_rect(center=(self.info_x + self.info_width // 2, self.list_y + y_offset))
            surface.blit(effect_surface, effect_rect)
        
        buy_y = self.list_y + info_height - 50
        buy_text = f"购买价格: {item.get('buy_price', 0)} 金币"
        buy_surface = font_manager.get_font(22).render(buy_text, True, GOLD)
        buy_rect = buy_surface.get_rect(center=(self.info_x + self.info_width // 2, self.list_y + buy_y))
        surface.blit(buy_surface, buy_rect)
        
        current_gold = self.player_data.get('gold', 0)
        buy_price = item.get('buy_price', 0)
        can_afford = current_gold >= buy_price
        
        afford_color = (100, 255, 100) if can_afford else (255, 100, 100)
        afford_text = "可购买" if can_afford else "金币不足"
        afford_surface = self.info_font.render(afford_text, True, afford_color)
        afford_rect = afford_surface.get_rect(center=(self.info_x + self.info_width // 2, self.list_y + buy_y + 25))
        surface.blit(afford_surface, afford_rect)
    
    def _get_rarity_color(self, rarity: str):
        rarity_colors = {
            'common': WHITE,
            'uncommon': (0, 200, 0),
            'rare': (0, 150, 255),
            'epic': (180, 100, 255),
            'legendary': (255, 150, 0),
        }
        return rarity_colors.get(rarity, WHITE)
    
    def _get_rarity_text(self, rarity: str):
        rarity_texts = {
            'common': '普通',
            'uncommon': '优秀',
            'rare': '稀有',
            'epic': '史诗',
            'legendary': '传说',
        }
        return rarity_texts.get(rarity, '普通')
    
    def _get_item_type_text(self, item):
        item_type = item.get('item_type', 'material')
        if item_type == 'equipment':
            slot_type = item.get('slot_type', 'weapon')
            slot_texts = {
                'weapon': '武器',
                'armor': '护甲',
                'helmet': '头盔',
                'boots': '靴子',
                'accessory': '饰品',
            }
            return slot_texts.get(slot_type, '装备')
        elif item_type == 'consumable':
            return '消耗品'
        elif item_type == 'material':
            return '材料'
        return '物品'
    
    def _get_effect_text(self, item):
        effect_type = item.get('effect_type', '')
        effect_value = item.get('effect_value', 0)
        
        if effect_type == 'heal_hp':
            return f"恢复 {effect_value} 点生命值"
        elif effect_type == 'restore_mp':
            return f"恢复 {effect_value} 点魔法值"
        else:
            return f"{effect_type} +{effect_value}"
    
    def _draw_item_icon(self, surface, item, x: int, y: int, size: int):
        item_type = item.get('item_type', 'material')
        slot_type = item.get('slot_type', '')
        
        if item_type == 'equipment':
            if slot_type == 'weapon':
                self._draw_weapon_icon(surface, x, y, size)
            elif slot_type == 'armor':
                self._draw_armor_icon(surface, x, y, size)
            elif slot_type == 'helmet':
                self._draw_helmet_icon(surface, x, y, size)
            elif slot_type == 'boots':
                self._draw_boots_icon(surface, x, y, size)
            elif slot_type == 'accessory':
                self._draw_accessory_icon(surface, x, y, size)
            else:
                self._draw_default_item_icon(surface, x, y, size)
        elif item_type == 'consumable':
            effect_type = item.get('effect_type', '')
            if 'hp' in effect_type.lower() or 'heal' in effect_type.lower():
                self._draw_potion_icon(surface, x, y, size, 'red')
            elif 'mp' in effect_type.lower() or 'magic' in effect_type.lower():
                self._draw_potion_icon(surface, x, y, size, 'blue')
            else:
                self._draw_potion_icon(surface, x, y, size, 'green')
        elif item_type == 'material':
            self._draw_material_icon(surface, x, y, size, item.get('rarity', 'common'))
        else:
            self._draw_default_item_icon(surface, x, y, size)
    
    def _draw_weapon_icon(self, surface, x: int, y: int, size: int):
        cx = x + size // 2
        cy = y + size // 2
        s = size // 6
        
        pygame.draw.rect(surface, (80, 50, 30), (cx - s, cy + s, s * 2, s * 2))
        pygame.draw.rect(surface, (100, 70, 50), (cx - s + 2, cy + s + 2, s * 2 - 4, s * 2 - 4))
        
        pygame.draw.rect(surface, (180, 160, 140), (cx - s // 2, cy - s * 3, s, s * 4))
        pygame.draw.rect(surface, (200, 180, 160), (cx - s // 2 + 1, cy - s * 3 + 1, s - 2, s * 4 - 2))
        
        pygame.draw.rect(surface, (120, 100, 80), (cx - s * 1.5, cy - s // 2, s * 3, s))
        
        pygame.draw.polygon(surface, (200, 190, 170), [
            (cx, cy - s * 4),
            (cx - s // 2, cy - s * 3),
            (cx + s // 2, cy - s * 3),
        ])
        
        pygame.draw.line(surface, (255, 255, 255), (cx - s // 2 + 1, cy - s * 2), (cx - s // 2 + 1, cy - s), 1)
    
    def _draw_armor_icon(self, surface, x: int, y: int, size: int):
        cx = x + size // 2
        cy = y + size // 2
        s = size // 6
        
        pygame.draw.polygon(surface, (100, 80, 60), [
            (cx - s * 2, cy - s * 2),
            (cx + s * 2, cy - s * 2),
            (cx + s * 2, cy + s * 2),
            (cx, cy + s * 3),
            (cx - s * 2, cy + s * 2),
        ])
        
        pygame.draw.polygon(surface, (130, 110, 90), [
            (cx - s * 1.8, cy - s * 1.8),
            (cx + s * 1.8, cy - s * 1.8),
            (cx + s * 1.8, cy + s * 1.8),
            (cx, cy + s * 2.8),
            (cx - s * 1.8, cy + s * 1.8),
        ])
        
        pygame.draw.rect(surface, (80, 60, 40), (cx - s, cy - s, s * 2, s * 2))
        pygame.draw.rect(surface, (90, 70, 50), (cx - s + 2, cy - s + 2, s * 2 - 4, s * 2 - 4))
        
        pygame.draw.line(surface, (150, 130, 110), (cx - s * 1.8, cy), (cx - s, cy), 2)
        pygame.draw.line(surface, (150, 130, 110), (cx + s, cy), (cx + s * 1.8, cy), 2)
    
    def _draw_helmet_icon(self, surface, x: int, y: int, size: int):
        cx = x + size // 2
        cy = y + size // 2
        s = size // 6
        
        pygame.draw.ellipse(surface, (100, 80, 60), (cx - s * 2, cy - s * 2.5, s * 4, s * 4))
        pygame.draw.ellipse(surface, (130, 110, 90), (cx - s * 1.8, cy - s * 2.3, s * 3.6, s * 3.6))
        
        pygame.draw.ellipse(surface, (80, 60, 40), (cx - s * 1.5, cy - s, s * 3, s * 2))
        pygame.draw.ellipse(surface, (70, 50, 30), (cx - s * 1.3, cy - s * 0.8, s * 2.6, s * 1.6))
        
        pygame.draw.line(surface, (150, 130, 110), (cx - s * 2, cy - s), (cx - s * 2, cy + s), 2)
        pygame.draw.line(surface, (150, 130, 110), (cx + s * 2, cy - s), (cx + s * 2, cy + s), 2)
        
        pygame.draw.rect(surface, (120, 100, 80), (cx - s * 0.5, cy - s * 3, s, s * 0.5))
    
    def _draw_boots_icon(self, surface, x: int, y: int, size: int):
        cx = x + size // 2
        cy = y + size // 2
        s = size // 7
        
        pygame.draw.rect(surface, (100, 70, 40), (cx - s * 2.5, cy - s, s * 2, s * 3))
        pygame.draw.rect(surface, (120, 90, 60), (cx - s * 2.3, cy - s + 2, s * 1.6, s * 2.6 - 4))
        
        pygame.draw.ellipse(surface, (90, 60, 30), (cx - s * 3, cy + s * 1.5, s * 3, s * 1.2))
        pygame.draw.ellipse(surface, (110, 80, 50), (cx - s * 2.8, cy + s * 1.7, s * 2.6, s * 0.8))
        
        pygame.draw.rect(surface, (100, 70, 40), (cx + s * 0.5, cy - s, s * 2, s * 3))
        pygame.draw.rect(surface, (120, 90, 60), (cx + s * 0.7, cy - s + 2, s * 1.6, s * 2.6 - 4))
        
        pygame.draw.ellipse(surface, (90, 60, 30), (cx, cy + s * 1.5, s * 3, s * 1.2))
        pygame.draw.ellipse(surface, (110, 80, 50), (cx + s * 0.2, cy + s * 1.7, s * 2.6, s * 0.8))
        
        pygame.draw.rect(surface, (80, 60, 40), (cx - s * 2.5, cy + s, s * 5, s * 0.5))
    
    def _draw_accessory_icon(self, surface, x: int, y: int, size: int):
        cx = x + size // 2
        cy = y + size // 2
        s = size // 6
        
        pygame.draw.ellipse(surface, (200, 180, 100), (cx - s * 2.5, cy - s * 2.5, s * 5, s * 5))
        pygame.draw.ellipse(surface, (220, 200, 130), (cx - s * 2.2, cy - s * 2.2, s * 4.4, s * 4.4))
        
        pygame.draw.ellipse(surface, (180, 160, 80), (cx - s * 1.8, cy - s * 1.8, s * 3.6, s * 3.6))
        pygame.draw.ellipse(surface, (200, 180, 100), (cx - s * 1.5, cy - s * 1.5, s * 3, s * 3))
        
        pygame.draw.circle(surface, (255, 215, 0), (cx, cy), s)
        pygame.draw.circle(surface, (255, 240, 100), (cx, cy), s - 2)
        
        pygame.draw.circle(surface, (255, 255, 255), (cx - s // 3, cy - s // 3), s // 3)
        
        for i in range(8):
            angle = i * 45
            import math
            rad = math.radians(angle)
            outer_x = cx + math.cos(rad) * s * 2
            outer_y = cy + math.sin(rad) * s * 2
            inner_x = cx + math.cos(rad) * s * 1.6
            inner_y = cy + math.sin(rad) * s * 1.6
            pygame.draw.line(surface, (220, 200, 120), (int(inner_x), int(inner_y)), (int(outer_x), int(outer_y)), 2)
    
    def _draw_potion_icon(self, surface, x: int, y: int, size: int, color: str):
        cx = x + size // 2
        cy = y + size // 2
        s = size // 6
        
        colors = {
            'red': ((180, 50, 50), (220, 80, 80), (255, 100, 100)),
            'blue': ((50, 80, 180), (80, 120, 220), (100, 150, 255)),
            'green': ((50, 150, 50), (80, 200, 80), (100, 255, 100)),
        }
        dark, mid, light = colors.get(color, colors['red'])
        
        pygame.draw.rect(surface, (200, 180, 140), (cx - s, cy - s * 4, s * 2, s))
        pygame.draw.rect(surface, (180, 160, 120), (cx - s, cy - s * 4, s * 2, s), 2)
        
        pygame.draw.rect(surface, (150, 120, 80), (cx - s * 1.2, cy - s * 3.5, s * 2.4, s * 0.5))
        
        pygame.draw.ellipse(surface, (100, 80, 50), (cx - s * 1.5, cy - s * 3, s * 3, s * 1.5))
        pygame.draw.ellipse(surface, (120, 100, 70), (cx - s * 1.3, cy - s * 2.8, s * 2.6, s * 1.1))
        
        pygame.draw.ellipse(surface, dark, (cx - s * 2, cy - s * 1.5, s * 4, s * 4.5))
        pygame.draw.ellipse(surface, mid, (cx - s * 1.7, cy - s * 1.2, s * 3.4, s * 3.9))
        
        pygame.draw.ellipse(surface, light, (cx - s, cy - s * 0.8, s * 1.5, s * 2))
        
        pygame.draw.ellipse(surface, (255, 255, 255), (cx - s, cy - s * 0.5, s * 0.8, s * 1.2))
    
    def _draw_material_icon(self, surface, x: int, y: int, size: int, rarity: str):
        cx = x + size // 2
        cy = y + size // 2
        s = size // 6
        
        rarity_colors = {
            'common': ((100, 100, 100), (130, 130, 130), (160, 160, 160)),
            'uncommon': ((60, 120, 60), (80, 160, 80), (100, 200, 100)),
            'rare': ((60, 80, 140), (80, 110, 180), (100, 150, 220)),
            'epic': ((120, 60, 120), (160, 80, 160), (200, 100, 200)),
            'legendary': ((140, 100, 30), (180, 140, 50), (220, 180, 80)),
        }
        dark, mid, light = rarity_colors.get(rarity, rarity_colors['common'])
        
        pygame.draw.polygon(surface, mid, [
            (cx, cy - s * 3),
            (cx + s * 2.5, cy - s),
            (cx + s * 1.5, cy + s * 2.5),
            (cx - s * 1.5, cy + s * 2.5),
            (cx - s * 2.5, cy - s),
        ])
        
        pygame.draw.polygon(surface, light, [
            (cx, cy - s * 2.5),
            (cx + s * 2, cy - s * 0.5),
            (cx + s * 1.2, cy + s * 2),
            (cx - s * 1.2, cy + s * 2),
            (cx - s * 2, cy - s * 0.5),
        ])
        
        pygame.draw.polygon(surface, dark, [
            (cx - s * 0.5, cy - s * 1.5),
            (cx + s * 1, cy),
            (cx + s * 0.5, cy + s),
            (cx - s, cy + s * 0.5),
        ])
        
        pygame.draw.circle(surface, (255, 255, 255), (cx - s, cy - s), s // 2)
    
    def _draw_default_item_icon(self, surface, x: int, y: int, size: int):
        cx = x + size // 2
        cy = y + size // 2
        s = size // 6
        
        pygame.draw.rect(surface, (120, 120, 140), (cx - s * 2, cy - s * 2, s * 4, s * 4))
        pygame.draw.rect(surface, (140, 140, 160), (cx - s * 1.8, cy - s * 1.8, s * 3.6, s * 3.6))
        
        pygame.draw.rect(surface, (100, 100, 120), (cx - s * 1.5, cy - s * 1.5, s * 3, s * 3))
        pygame.draw.rect(surface, (110, 110, 130), (cx - s * 1.3, cy - s * 1.3, s * 2.6, s * 2.6))
        
        pygame.draw.rect(surface, (80, 80, 100), (cx - s, cy - s, s * 2, s * 2))
        
        pygame.draw.line(surface, (160, 160, 180), (cx - s * 1.5, cy - s * 1.5), (cx - s, cy - s), 1)
        pygame.draw.line(surface, (160, 160, 180), (cx + s, cy - s), (cx + s * 1.5, cy - s * 1.5), 1)
    
    def _wrap_text(self, text, max_width):
        if not text:
            return []
        
        lines = []
        words = text.split(' ')
        current_line = ''
        
        for word in words:
            test_line = current_line + (' ' if current_line else '') + word
            text_surface = self.small_font.render(test_line, True, WHITE)
            
            if text_surface.get_width() > max_width:
                if current_line:
                    lines.append(current_line)
                    current_line = word
                else:
                    lines.append(word)
            else:
                current_line = test_line
        
        if current_line:
            lines.append(current_line)
        
        return lines
