import pygame
import math
import random
from typing import Tuple, Dict, Any, List

class SpriteManager:
    @staticmethod
    def draw_character(
        surface: pygame.Surface,
        x: int, y: int,
        width: int, height: int,
        color: Tuple[int, int, int],
        facing_right: bool = True,
        is_attacking: bool = False,
        is_hurt: bool = False,
        is_jumping: bool = False,
        attack_frame: int = 0,
        character_type: str = "player"
    ):
        temp_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        
        if character_type == "player":
            SpriteManager._draw_player(temp_surface, 0, 0, width, height, color, facing_right, is_attacking, is_hurt, is_jumping, attack_frame)
        elif character_type == "enemy_basic":
            SpriteManager._draw_basic_enemy(temp_surface, 0, 0, width, height, color, facing_right, is_attacking, is_hurt, attack_frame)
        elif character_type == "enemy_strong":
            SpriteManager._draw_strong_enemy(temp_surface, 0, 0, width, height, color, facing_right, is_attacking, is_hurt, attack_frame)
        elif character_type == "enemy_boss":
            SpriteManager._draw_boss_enemy(temp_surface, 0, 0, width, height, color, facing_right, is_attacking, is_hurt, attack_frame)
        
        if not facing_right:
            temp_surface = pygame.transform.flip(temp_surface, True, False)
        
        surface.blit(temp_surface, (x, y))
    
    @staticmethod
    def _draw_player(
        surface: pygame.Surface,
        x: int, y: int,
        width: int, height: int,
        color: Tuple[int, int, int],
        facing_right: bool,
        is_attacking: bool,
        is_hurt: bool,
        is_jumping: bool,
        attack_frame: int
    ):
        body_width = width * 0.6
        body_height = height * 0.4
        body_x = x + (width - body_width) / 2
        body_y = y + height * 0.35
        
        head_radius = width * 0.25
        head_x = x + width / 2
        head_y = y + height * 0.2
        
        leg_width = body_width * 0.35
        leg_height = height * 0.25
        leg_y = y + height * 0.72
        
        skin_color = (255, 220, 180)
        skin_shadow = (220, 180, 150)
        skin_highlight = (255, 240, 220)
        hair_color = (80, 50, 30)
        hair_highlight = (120, 80, 50)
        hair_shadow = (50, 30, 20)
        armor_color = (70, 130, 180)
        armor_dark = (40, 80, 120)
        armor_light = (120, 180, 230)
        armor_highlight = (180, 220, 255)
        cape_color = (100, 60, 120)
        cape_dark = (70, 40, 90)
        
        if is_hurt:
            skin_color = (255, 150, 150)
            skin_shadow = (220, 100, 100)
            armor_color = (180, 70, 70)
            armor_dark = (130, 40, 40)
            armor_light = (220, 100, 100)
        
        left_leg_x = x + width * 0.25
        right_leg_x = x + width * 0.45
        
        if is_jumping:
            left_leg_x -= 3
            right_leg_x += 3
            leg_height *= 0.8
        
        SpriteManager._draw_leg_armor(surface, left_leg_x, leg_y, leg_width, leg_height, armor_color, armor_dark, armor_light)
        SpriteManager._draw_leg_armor(surface, right_leg_x, leg_y, leg_width, leg_height, armor_color, armor_dark, armor_light)
        
        SpriteManager._draw_cape(surface, body_x, body_y, body_width, body_height, cape_color, cape_dark, facing_right, is_jumping)
        
        SpriteManager._draw_body_armor(surface, body_x, body_y, body_width, body_height, armor_color, armor_dark, armor_light, armor_highlight)
        
        belt_y = body_y + body_height * 0.65
        SpriteManager._draw_belt(surface, body_x, belt_y, body_width)
        
        SpriteManager._draw_head(surface, head_x, head_y, head_radius, skin_color, skin_shadow, skin_highlight, 
                                 hair_color, hair_highlight, hair_shadow, facing_right)
        
        arm_width = width * 0.2
        arm_height = height * 0.3
        left_arm_x = body_x - arm_width * 0.3
        right_arm_x = body_x + body_width - arm_width * 0.7
        arm_y = body_y + body_height * 0.2
        
        if is_attacking:
            attack_progress = attack_frame / 20.0 if attack_frame < 20 else 1.0
            if facing_right:
                right_arm_x += attack_progress * 30
                right_arm_y = arm_y - attack_progress * 10
            else:
                left_arm_x -= attack_progress * 30
                left_arm_y = arm_y - attack_progress * 10
        
        SpriteManager._draw_arm_armor(surface, left_arm_x, arm_y, arm_width, arm_height, armor_color, armor_dark, armor_light, "left")
        SpriteManager._draw_arm_armor(surface, right_arm_x, arm_y, arm_width, arm_height, armor_color, armor_dark, armor_light, "right")
        
        hand_color = skin_color
        left_hand_x = left_arm_x + arm_width * 0.2
        right_hand_x = right_arm_x + arm_width * 0.2
        hand_y = arm_y + arm_height * 0.8
        
        pygame.draw.circle(surface, hand_color, (int(left_hand_x), int(hand_y)), 5)
        pygame.draw.circle(surface, skin_shadow, (int(left_hand_x), int(hand_y)), 5, 1)
        pygame.draw.circle(surface, hand_color, (int(right_hand_x), int(hand_y)), 5)
        pygame.draw.circle(surface, skin_shadow, (int(right_hand_x), int(hand_y)), 5, 1)
        
        if is_attacking:
            SpriteManager._draw_enhanced_sword(surface, right_hand_x if facing_right else left_hand_x, 
                                                hand_y, facing_right, attack_frame)
    
    @staticmethod
    def _draw_leg_armor(surface, x, y, w, h, color, dark, light):
        boot_h = h * 0.3
        
        pygame.draw.rect(surface, dark, (x, y, w, h))
        pygame.draw.rect(surface, color, (x + 2, y + 2, w - 4, h - 4))
        
        pygame.draw.rect(surface, light, (x + 3, y + 3, (w - 6) // 3, h - 6))
        
        knee_y = y + h * 0.35
        pygame.draw.ellipse(surface, light, (x - 2, knee_y - 3, w + 4, 8))
        pygame.draw.ellipse(surface, color, (x, knee_y - 1, w, 4))
        
        pygame.draw.rect(surface, (60, 50, 40), (x - 1, y + h - boot_h, w + 2, boot_h + 1))
        pygame.draw.rect(surface, (80, 70, 60), (x + 1, y + h - boot_h + 2, w - 2, boot_h - 3))
        
        pygame.draw.line(surface, dark, (x, y), (x, y + h), 1)
        pygame.draw.line(surface, dark, (x + w - 1, y), (x + w - 1, y + h), 1)
    
    @staticmethod
    def _draw_body_armor(surface, x, y, w, h, color, dark, light, highlight):
        pygame.draw.ellipse(surface, dark, (x - 2, y - 2, w + 4, h + 4))
        pygame.draw.ellipse(surface, color, (x, y, w, h))
        
        pygame.draw.ellipse(surface, light, (x + 3, y + 3, w // 3, h // 3))
        pygame.draw.ellipse(surface, highlight, (x + 5, y + 5, w // 6, h // 6))
        
        pygame.draw.ellipse(surface, dark, (x, y + h * 0.3, w, h * 0.4))
        pygame.draw.ellipse(surface, (max(0, dark[0] - 20), max(0, dark[1] - 20), max(0, dark[2] - 20)), 
                           (x + 5, y + h * 0.3 + 5, w - 10, h * 0.2))
        
        chest_x = x + w // 2
        chest_y = y + h * 0.25
        pygame.draw.polygon(surface, (200, 180, 100), [
            (chest_x, chest_y - 8),
            (chest_x - 6, chest_y),
            (chest_x - 4, chest_y + 8),
            (chest_x + 4, chest_y + 8),
            (chest_x + 6, chest_y),
        ])
        pygame.draw.polygon(surface, (255, 220, 150), [
            (chest_x, chest_y - 5),
            (chest_x - 3, chest_y - 1),
            (chest_x - 2, chest_y + 5),
            (chest_x + 2, chest_y + 5),
            (chest_x + 3, chest_y - 1),
        ])
        
        pygame.draw.ellipse(surface, dark, (x - 5, y + 5, w * 0.35, h * 0.35))
        pygame.draw.ellipse(surface, light, (x - 3, y + 7, w * 0.25, h * 0.25))
        pygame.draw.ellipse(surface, dark, (x + w - w * 0.3, y + 5, w * 0.35, h * 0.35))
        pygame.draw.ellipse(surface, light, (x + w - w * 0.25, y + 7, w * 0.25, h * 0.25))
    
    @staticmethod
    def _draw_cape(surface, x, y, w, h, color, dark, facing_right, is_jumping):
        cape_w = w * 0.8
        cape_h = h * 1.2
        cape_x = x + (w - cape_w) // 2
        cape_y = y - h * 0.1
        
        wave_offset = math.sin(pygame.time.get_ticks() * 0.005) * 3 if is_jumping else 0
        side_offset = 5 if facing_right else -5
        
        cape_points = [
            (cape_x, cape_y + 5),
            (cape_x - side_offset + wave_offset, cape_y + cape_h * 0.3),
            (cape_x - side_offset * 2 + wave_offset, cape_y + cape_h),
            (cape_x + cape_w + side_offset * 2 - wave_offset, cape_y + cape_h),
            (cape_x + cape_w + side_offset - wave_offset, cape_y + cape_h * 0.3),
            (cape_x + cape_w, cape_y + 5),
        ]
        
        pygame.draw.polygon(surface, dark, cape_points)
        pygame.draw.polygon(surface, color, [
            (cape_x + 2, cape_y + 7),
            (cape_x - side_offset + wave_offset + 2, cape_y + cape_h * 0.3 + 2),
            (cape_x - side_offset * 2 + wave_offset, cape_y + cape_h - 2),
            (cape_x + cape_w + side_offset * 2 - wave_offset, cape_y + cape_h - 2),
            (cape_x + cape_w + side_offset - wave_offset - 2, cape_y + cape_h * 0.3 + 2),
            (cape_x + cape_w - 2, cape_y + 7),
        ])
        
        inner_color = (min(255, color[0] + 20), min(255, color[1] + 20), min(255, color[2] + 30))
        pygame.draw.polygon(surface, inner_color, [
            (cape_x + cape_w * 0.3, cape_y + 15),
            (cape_x + cape_w * 0.35 - wave_offset * 0.3, cape_y + cape_h * 0.5),
            (cape_x + cape_w * 0.65 + wave_offset * 0.3, cape_y + cape_h * 0.5),
            (cape_x + cape_w * 0.7, cape_y + 15),
        ])
    
    @staticmethod
    def _draw_belt(surface, x, y, w):
        pygame.draw.rect(surface, (100, 60, 30), (x, y, w, 10))
        pygame.draw.rect(surface, (80, 50, 20), (x, y + 6, w, 4))
        
        pygame.draw.rect(surface, (180, 140, 60), (x + w * 0.38, y - 3, w * 0.24, 14))
        pygame.draw.rect(surface, (220, 180, 100), (x + w * 0.4, y - 1, w * 0.2, 10))
        
        pygame.draw.rect(surface, (140, 100, 50), (x + w * 0.45, y + 1, w * 0.1, 6))
        
        for i in range(3):
            ring_x = x + w * 0.1 + i * w * 0.08
            pygame.draw.ellipse(surface, (120, 90, 50), (ring_x, y + 1, 6, 8))
            pygame.draw.ellipse(surface, (160, 130, 80), (ring_x + 1, y + 2, 4, 6))
        
        for i in range(3):
            ring_x = x + w * 0.82 + i * w * 0.06
            pygame.draw.ellipse(surface, (120, 90, 50), (ring_x, y + 1, 6, 8))
            pygame.draw.ellipse(surface, (160, 130, 80), (ring_x + 1, y + 2, 4, 6))
    
    @staticmethod
    def _draw_head(surface, cx, cy, radius, skin_color, skin_shadow, skin_highlight, 
                   hair_color, hair_highlight, hair_shadow, facing_right):
        pygame.draw.circle(surface, skin_shadow, (int(cx + 2), int(cy + 2)), int(radius))
        pygame.draw.circle(surface, skin_color, (int(cx), int(cy)), int(radius))
        
        pygame.draw.ellipse(surface, skin_highlight, (int(cx - radius * 0.4), int(cy - radius * 0.5), 
                                                       int(radius * 0.3), int(radius * 0.4)))
        
        hair_layer1 = [
            (cx - radius, cy),
            (cx - radius * 0.9, cy - radius * 0.6),
            (cx - radius * 0.7, cy - radius * 1.0),
            (cx, cy - radius * 1.3),
            (cx + radius * 0.7, cy - radius * 1.0),
            (cx + radius * 0.9, cy - radius * 0.6),
            (cx + radius, cy),
        ]
        pygame.draw.polygon(surface, hair_shadow, hair_layer1)
        
        hair_layer2 = [
            (cx - radius * 0.9, cy - radius * 0.3),
            (cx - radius * 0.75, cy - radius * 0.8),
            (cx - radius * 0.5, cy - radius * 1.1),
            (cx, cy - radius * 1.2),
            (cx + radius * 0.5, cy - radius * 1.1),
            (cx + radius * 0.75, cy - radius * 0.8),
            (cx + radius * 0.9, cy - radius * 0.3),
        ]
        pygame.draw.polygon(surface, hair_color, hair_layer2)
        
        hair_highlight_points = [
            (cx - radius * 0.3, cy - radius * 0.9),
            (cx, cy - radius * 1.15),
            (cx + radius * 0.2, cy - radius * 1.0),
            (cx - radius * 0.1, cy - radius * 0.8),
        ]
        pygame.draw.polygon(surface, hair_highlight, hair_highlight_points)
        
        ear_left_x = cx - radius * 0.85
        ear_right_x = cx + radius * 0.85
        ear_y = cy - radius * 0.1
        
        pygame.draw.ellipse(surface, skin_color, (int(ear_left_x - 3), int(ear_y - 5), 6, 10))
        pygame.draw.ellipse(surface, skin_color, (int(ear_right_x - 3), int(ear_y - 5), 6, 10))
        pygame.draw.ellipse(surface, skin_shadow, (int(ear_left_x - 1), int(ear_y - 3), 2, 6))
        pygame.draw.ellipse(surface, skin_shadow, (int(ear_right_x - 1), int(ear_y - 3), 2, 6))
        
        eye_y = cy - radius * 0.1
        eye_offset = radius * 0.3
        
        if facing_right:
            left_eye_x = cx - eye_offset * 0.6
            right_eye_x = cx + eye_offset * 0.6
        else:
            left_eye_x = cx - eye_offset * 0.4
            right_eye_x = cx + eye_offset * 0.8
        
        pygame.draw.ellipse(surface, (255, 255, 240), (int(left_eye_x - 4), int(eye_y - 3), 8, 6))
        pygame.draw.ellipse(surface, (255, 255, 240), (int(right_eye_x - 4), int(eye_y - 3), 8, 6))
        
        pygame.draw.circle(surface, (40, 60, 100), (int(left_eye_x), int(eye_y)), 3)
        pygame.draw.circle(surface, (40, 60, 100), (int(right_eye_x), int(eye_y)), 3)
        pygame.draw.circle(surface, (20, 20, 40), (int(left_eye_x), int(eye_y)), 2)
        pygame.draw.circle(surface, (20, 20, 40), (int(right_eye_x), int(eye_y)), 2)
        pygame.draw.circle(surface, (255, 255, 255), (int(left_eye_x - 1), int(eye_y - 1)), 1)
        pygame.draw.circle(surface, (255, 255, 255), (int(right_eye_x - 1), int(eye_y - 1)), 1)
        
        brow_y = eye_y - 6
        brow_offset = 4
        pygame.draw.arc(surface, hair_shadow, 
                       (left_eye_x - brow_offset, brow_y - 3, 12, 6),
                       math.radians(180), math.radians(0), 1)
        pygame.draw.arc(surface, hair_shadow,
                       (right_eye_x - brow_offset, brow_y - 3, 12, 6),
                       math.radians(180), math.radians(0), 1)
        
        nose_y = cy + radius * 0.15
        pygame.draw.arc(surface, skin_shadow,
                       (cx - 2, nose_y - 3, 4, 6),
                       math.radians(90), math.radians(270), 1)
        
        mouth_y = cy + radius * 0.35
        pygame.draw.arc(surface, (180, 120, 120),
                       (cx - radius * 0.25, mouth_y - 3, radius * 0.5, 8),
                       0, math.pi, 1)
        
        cheek_color = (255, 180, 180, 100)
        cheek_surface = pygame.Surface((20, 12), pygame.SRCALPHA)
        pygame.draw.ellipse(cheek_surface, cheek_color, (0, 0, 20, 12))
        surface.blit(cheek_surface, (int(cx - radius * 0.6 - 10), int(cy)))
        surface.blit(cheek_surface, (int(cx + radius * 0.3), int(cy)))
    
    @staticmethod
    def _draw_arm_armor(surface, x, y, w, h, color, dark, light, side):
        pygame.draw.ellipse(surface, dark, (x - 1, y - 1, w + 2, h + 2))
        pygame.draw.ellipse(surface, color, (x, y, w, h))
        
        highlight_dir = 0.2 if side == "left" else 0.8
        pygame.draw.ellipse(surface, light, (x + w * highlight_dir, y + h * 0.2, w * 0.3, h * 0.4))
        
        elbow_x = x + w // 2
        elbow_y = y + h * 0.6
        pygame.draw.ellipse(surface, light, (elbow_x - 4, elbow_y - 3, 8, 6))
        pygame.draw.ellipse(surface, dark, (elbow_x - 3, elbow_y - 2, 6, 4))
    
    @staticmethod
    def _draw_enhanced_sword(surface, hand_x, hand_y, facing_right, attack_frame):
        sword_length = 55
        sword_width = 7
        grip_length = 15
        pommel_radius = 4
        
        progress = attack_frame / 20.0 if attack_frame < 20 else 1.0
        swing_angle = math.radians(-60 + progress * 120) if facing_right else math.radians(240 - progress * 120)
        
        if facing_right:
            base_x = hand_x + 10
            base_y = hand_y - 5
        else:
            base_x = hand_x - 10
            base_y = hand_y - 5
        
        tip_x = base_x + math.cos(swing_angle) * sword_length
        tip_y = base_y - math.sin(swing_angle) * sword_length
        
        mid_x = base_x + math.cos(swing_angle) * (sword_length * 0.7)
        mid_y = base_y - math.sin(swing_angle) * (sword_length * 0.7)
        
        perp_angle = swing_angle + math.radians(90)
        half_width = sword_width / 2
        
        blade_points = [
            (tip_x, tip_y),
            (mid_x + math.cos(perp_angle) * half_width * 0.7, mid_y - math.sin(perp_angle) * half_width * 0.7),
            (base_x + math.cos(perp_angle) * half_width, base_y - math.sin(perp_angle) * half_width),
            (base_x + math.cos(perp_angle + math.radians(90)) * 3, 
             base_y - math.sin(perp_angle + math.radians(90)) * 3),
            (base_x + math.cos(perp_angle) * -half_width, base_y - math.sin(perp_angle) * -half_width),
            (mid_x + math.cos(perp_angle) * -half_width * 0.7, mid_y - math.sin(perp_angle) * -half_width * 0.7),
        ]
        
        guard_width = 16
        guard_height = 6
        guard_points = [
            (base_x + math.cos(perp_angle) * guard_width/2, base_y - math.sin(perp_angle) * guard_width/2),
            (base_x + math.cos(perp_angle) * guard_width/2 + math.cos(swing_angle) * guard_height, 
             base_y - math.sin(perp_angle) * guard_width/2 - math.sin(swing_angle) * guard_height),
            (base_x + math.cos(perp_angle) * -guard_width/2 + math.cos(swing_angle) * guard_height, 
             base_y - math.sin(perp_angle) * -guard_width/2 - math.sin(swing_angle) * guard_height),
            (base_x + math.cos(perp_angle) * -guard_width/2, base_y - math.sin(perp_angle) * -guard_width/2),
        ]
        
        pygame.draw.polygon(surface, (160, 160, 180), blade_points)
        pygame.draw.polygon(surface, (80, 80, 100), blade_points, 1)
        
        edge_offset = 0.15
        edge_points = [
            (tip_x, tip_y),
            (mid_x + math.cos(perp_angle) * half_width * edge_offset, mid_y - math.sin(perp_angle) * half_width * edge_offset),
            (base_x + math.cos(perp_angle) * half_width * (0.3 + edge_offset), 
             base_y - math.sin(perp_angle) * half_width * (0.3 + edge_offset)),
            (base_x + math.cos(perp_angle) * half_width * (0.1 + edge_offset), 
             base_y - math.sin(perp_angle) * half_width * (0.1 + edge_offset)),
        ]
        pygame.draw.lines(surface, (220, 230, 255), False, 
                         [(int(p[0]), int(p[1])) for p in edge_points], 2)
        
        pygame.draw.polygon(surface, (100, 80, 50), guard_points)
        pygame.draw.polygon(surface, (140, 120, 80), guard_points, 1)
        
        gem_x = base_x
        gem_y = base_y - math.sin(swing_angle) * (guard_height / 2)
        pygame.draw.polygon(surface, (200, 100, 100), [
            (gem_x, gem_y - 3),
            (gem_x + 2, gem_y),
            (gem_x, gem_y + 3),
            (gem_x - 2, gem_y),
        ])
        pygame.draw.polygon(surface, (255, 150, 150), [
            (gem_x, gem_y - 1),
            (gem_x + 1, gem_y),
            (gem_x, gem_y + 1),
        ])
        
        grip_base_x = base_x - math.cos(swing_angle) * 2
        grip_base_y = base_y + math.sin(swing_angle) * 2
        grip_end_x = grip_base_x - math.cos(swing_angle) * grip_length
        grip_end_y = grip_base_y + math.sin(swing_angle) * grip_length
        
        grip_surface = pygame.Surface((grip_length + 10, 14), pygame.SRCALPHA)
        pygame.draw.rect(grip_surface, (80, 50, 30), (0, 0, grip_length + 10, 14), border_radius=3)
        pygame.draw.rect(grip_surface, (120, 80, 50), (2, 2, grip_length + 6, 10), border_radius=2)
        
        for i in range(5):
            line_x = 5 + i * (grip_length // 4)
            pygame.draw.line(grip_surface, (60, 40, 20), (line_x, 3), (line_x, 11), 1)
        
        rotated_grip = pygame.transform.rotate(grip_surface, math.degrees(swing_angle) - 90)
        grip_rect = rotated_grip.get_rect(center=((grip_base_x + grip_end_x) // 2, (grip_base_y + grip_end_y) // 2))
        surface.blit(rotated_grip, grip_rect)
        
        pommel_x = grip_end_x
        pommel_y = grip_end_y
        pygame.draw.circle(surface, (100, 80, 50), (int(pommel_x), int(pommel_y)), pommel_radius)
        pygame.draw.circle(surface, (140, 120, 90), (int(pommel_x), int(pommel_y)), pommel_radius - 1)
        pygame.draw.circle(surface, (180, 160, 120), (int(pommel_x - 1), int(pommel_y - 1)), pommel_radius // 2)
        
        if attack_frame < 20:
            glow_intensity = int(80 * (1 - attack_frame / 20.0))
            if glow_intensity > 0:
                glow_surface = pygame.Surface((120, 120), pygame.SRCALPHA)
                
                for r in range(40, 10, -3):
                    alpha = int(glow_intensity * (1 - r / 40.0))
                    pygame.draw.circle(glow_surface, (255, 200, 100, alpha), (60, 60), r)
                
                surface.blit(glow_surface, (int(hand_x - 60), int(hand_y - 65)))
    
    @staticmethod
    def _draw_basic_enemy(
        surface: pygame.Surface,
        x: int, y: int,
        width: int, height: int,
        color: Tuple[int, int, int],
        facing_right: bool,
        is_attacking: bool,
        is_hurt: bool,
        attack_frame: int
    ):
        body_width = width * 0.7
        body_height = height * 0.5
        body_x = x + (width - body_width) / 2
        body_y = y + height * 0.3
        
        head_radius = width * 0.28
        head_x = x + width / 2
        head_y = y + height * 0.22
        
        leg_width = body_width * 0.3
        leg_height = height * 0.2
        leg_y = y + height * 0.8
        
        skin_color = (180, 100, 80) if not is_hurt else (255, 150, 150)
        skin_shadow = (140, 70, 60) if not is_hurt else (220, 100, 100)
        skin_highlight = (220, 140, 120) if not is_hurt else (255, 180, 180)
        armor_color = (100, 60, 60)
        armor_dark = (70, 40, 40)
        armor_light = (130, 80, 80)
        eye_color = (255, 50, 50)
        eye_glow = (255, 100, 100)
        
        left_leg_x = x + width * 0.25
        right_leg_x = x + width * 0.5
        
        SpriteManager._draw_goblin_leg(surface, left_leg_x, leg_y, leg_width, leg_height, armor_color, armor_dark, skin_color)
        SpriteManager._draw_goblin_leg(surface, right_leg_x, leg_y, leg_width, leg_height, armor_color, armor_dark, skin_color)
        
        pygame.draw.ellipse(surface, armor_dark, (body_x - 1, body_y - 1, body_width + 2, body_height + 2))
        pygame.draw.ellipse(surface, armor_color, (body_x, body_y, body_width, body_height))
        pygame.draw.ellipse(surface, armor_dark, (body_x + 5, body_y + 5, body_width - 10, body_height * 0.45))
        pygame.draw.ellipse(surface, armor_light, (body_x + 3, body_y + 3, body_width // 4, body_height // 4))
        
        tunic_points = [
            (body_x + body_width * 0.15, body_y + body_height * 0.6),
            (body_x + body_width * 0.1, body_y + body_height),
            (body_x + body_width * 0.9, body_y + body_height),
            (body_x + body_width * 0.85, body_y + body_height * 0.6),
        ]
        pygame.draw.polygon(surface, (90, 50, 50), tunic_points)
        pygame.draw.polygon(surface, (120, 70, 70), [
            (body_x + body_width * 0.2, body_y + body_height * 0.62),
            (body_x + body_width * 0.15, body_y + body_height - 2),
            (body_x + body_width * 0.85, body_y + body_height - 2),
            (body_x + body_width * 0.8, body_y + body_height * 0.62),
        ])
        
        pygame.draw.ellipse(surface, skin_shadow, (int(head_x + 2), int(head_y + 2)), int(head_radius))
        pygame.draw.circle(surface, skin_color, (int(head_x), int(head_y)), int(head_radius))
        pygame.draw.ellipse(surface, skin_highlight, (int(head_x - head_radius * 0.3), int(head_y - head_radius * 0.4),
                                                       int(head_radius * 0.25), int(head_radius * 0.3)))
        
        SpriteManager._draw_goblin_horn(surface, head_x, head_y, head_radius, "left", (60, 40, 40), (80, 60, 60))
        SpriteManager._draw_goblin_horn(surface, head_x, head_y, head_radius, "right", (60, 40, 40), (80, 60, 60))
        
        ear_left_x = head_x - head_radius * 0.85
        ear_right_x = head_x + head_radius * 0.85
        ear_y = head_y - head_radius * 0.1
        
        ear_points_left = [
            (ear_left_x - 3, ear_y - 8),
            (ear_left_x + 2, ear_y + 5),
            (ear_left_x - 6, ear_y + 3),
        ]
        pygame.draw.polygon(surface, skin_color, ear_points_left)
        pygame.draw.polygon(surface, skin_shadow, ear_points_left, 1)
        
        ear_points_right = [
            (ear_right_x + 3, ear_y - 8),
            (ear_right_x - 2, ear_y + 5),
            (ear_right_x + 6, ear_y + 3),
        ]
        pygame.draw.polygon(surface, skin_color, ear_points_right)
        pygame.draw.polygon(surface, skin_shadow, ear_points_right, 1)
        
        eye_y = head_y - head_radius * 0.05
        eye_offset = head_radius * 0.35
        
        eye_size = 5
        pygame.draw.circle(surface, (40, 20, 20), (int(head_x - eye_offset), int(eye_y)), eye_size + 1)
        pygame.draw.circle(surface, (40, 20, 20), (int(head_x + eye_offset), int(eye_y)), eye_size + 1)
        pygame.draw.circle(surface, eye_color, (int(head_x - eye_offset), int(eye_y)), eye_size - 1)
        pygame.draw.circle(surface, eye_color, (int(head_x + eye_offset), int(eye_y)), eye_size - 1)
        pygame.draw.circle(surface, (255, 0, 0), (int(head_x - eye_offset), int(eye_y)), 2)
        pygame.draw.circle(surface, (255, 0, 0), (int(head_x + eye_offset), int(eye_y)), 2)
        
        eye_glow_alpha = 80 + int(40 * (0.5 + 0.5 * math.sin(pygame.time.get_ticks() * 0.008)))
        glow_surface = pygame.Surface((int(width), int(height * 0.4)), pygame.SRCALPHA)
        pygame.draw.circle(glow_surface, (*eye_glow, eye_glow_alpha), (int(head_x - eye_offset - x), int(eye_y - y + height * 0.1)), 8)
        pygame.draw.circle(glow_surface, (*eye_glow, eye_glow_alpha), (int(head_x + eye_offset - x), int(eye_y - y + height * 0.1)), 8)
        surface.blit(glow_surface, (int(x), int(y)))
        
        brow_y = eye_y - 8
        pygame.draw.line(surface, (50, 30, 30), 
                        (head_x - eye_offset - 6, brow_y), (head_x - eye_offset + 4, brow_y - 3), 2)
        pygame.draw.line(surface, (50, 30, 30), 
                        (head_x + eye_offset + 6, brow_y), (head_x + eye_offset - 4, brow_y - 3), 2)
        
        nose_x = head_x
        nose_y = head_y + head_radius * 0.15
        nose_points = [
            (nose_x - 3, nose_y - 4),
            (nose_x + 3, nose_y - 4),
            (nose_x + 2, nose_y + 5),
            (nose_x - 2, nose_y + 5),
        ]
        pygame.draw.polygon(surface, skin_shadow, nose_points)
        
        mouth_y = head_y + head_radius * 0.25
        pygame.draw.rect(surface, (40, 15, 15), (head_x - head_radius * 0.35, mouth_y, head_radius * 0.7, 10))
        pygame.draw.rect(surface, (30, 10, 10), (head_x - head_radius * 0.32, mouth_y + 2, head_radius * 0.64, 6))
        
        for i in range(4):
            tooth_x = head_x - head_radius * 0.25 + i * head_radius * 0.17
            pygame.draw.polygon(surface, (180, 180, 160), [
                (tooth_x, mouth_y),
                (tooth_x + 3, mouth_y),
                (tooth_x + 1.5, mouth_y + 5),
            ])
        
        arm_width = width * 0.2
        arm_height = height * 0.25
        left_arm_x = body_x - arm_width * 0.2
        right_arm_x = body_x + body_width - arm_width * 0.8
        arm_y = body_y + body_height * 0.3
        
        if is_attacking and attack_frame > 10:
            if facing_right:
                right_arm_x += 20
            else:
                left_arm_x -= 20
        
        pygame.draw.ellipse(surface, skin_shadow, (left_arm_x - 1, arm_y - 1, arm_width + 2, arm_height + 2))
        pygame.draw.ellipse(surface, skin_color, (left_arm_x, arm_y, arm_width, arm_height))
        pygame.draw.ellipse(surface, skin_highlight, (left_arm_x + 2, arm_y + 2, arm_width // 3, arm_height // 3))
        
        pygame.draw.ellipse(surface, skin_shadow, (right_arm_x - 1, arm_y - 1, arm_width + 2, arm_height + 2))
        pygame.draw.ellipse(surface, skin_color, (right_arm_x, arm_y, arm_width, arm_height))
        pygame.draw.ellipse(surface, skin_highlight, (right_arm_x + 2, arm_y + 2, arm_width // 3, arm_height // 3))
        
        hand_y = arm_y + arm_height * 0.85
        pygame.draw.circle(surface, skin_color, (int(left_arm_x + arm_width * 0.5), int(hand_y)), 6)
        pygame.draw.circle(surface, skin_shadow, (int(left_arm_x + arm_width * 0.5), int(hand_y)), 6, 1)
        pygame.draw.circle(surface, skin_color, (int(right_arm_x + arm_width * 0.5), int(hand_y)), 6)
        pygame.draw.circle(surface, skin_shadow, (int(right_arm_x + arm_width * 0.5), int(hand_y)), 6, 1)
        
        if is_attacking and attack_frame > 5:
            club_hand_x = right_arm_x + arm_width * 0.5 if facing_right else left_arm_x + arm_width * 0.5
            SpriteManager._draw_goblin_club(surface, club_hand_x, hand_y, facing_right, attack_frame)
    
    @staticmethod
    def _draw_goblin_leg(surface, x, y, w, h, armor_color, armor_dark, skin_color):
        boot_h = h * 0.4
        
        pygame.draw.ellipse(surface, skin_color, (x + 2, y, w - 4, h * 0.6))
        pygame.draw.ellipse(surface, (min(255, skin_color[0] + 20), min(255, skin_color[1] + 20), min(255, skin_color[2] + 20)),
                           (x + 3, y + 1, (w - 6) // 3, (h * 0.6) // 3))
        
        pygame.draw.rect(surface, armor_dark, (x - 1, y + h - boot_h - 2, w + 2, boot_h + 4))
        pygame.draw.rect(surface, armor_color, (x, y + h - boot_h, w, boot_h))
        pygame.draw.rect(surface, (min(255, armor_color[0] + 20), min(255, armor_color[1] + 20), min(255, armor_color[2] + 20)),
                        (x + 2, y + h - boot_h + 2, w // 3, boot_h - 4))
    
    @staticmethod
    def _draw_goblin_horn(surface, cx, cy, radius, side, color, highlight):
        if side == "left":
            points = [
                (cx - radius * 0.3, cy - radius * 0.5),
                (cx - radius * 0.65, cy - radius * 1.4),
                (cx - radius * 0.5, cy - radius * 1.5),
                (cx - radius * 0.15, cy - radius * 0.75),
            ]
        else:
            points = [
                (cx + radius * 0.3, cy - radius * 0.5),
                (cx + radius * 0.65, cy - radius * 1.4),
                (cx + radius * 0.5, cy - radius * 1.5),
                (cx + radius * 0.15, cy - radius * 0.75),
            ]
        
        pygame.draw.polygon(surface, color, points)
        pygame.draw.polygon(surface, highlight, points, 1)
    
    @staticmethod
    def _draw_goblin_club(surface, hand_x, hand_y, facing_right, attack_frame):
        club_length = 35
        club_thickness = 8
        
        progress = attack_frame / 20.0 if attack_frame < 20 else 1.0
        swing_angle = math.radians(-45 + progress * 90) if facing_right else math.radians(225 - progress * 90)
        
        start_x = hand_x
        start_y = hand_y
        
        end_x = start_x + math.cos(swing_angle) * club_length
        end_y = start_y - math.sin(swing_angle) * club_length
        
        perp_angle = swing_angle + math.radians(90)
        half_thick = club_thickness / 2
        
        club_points = [
            (start_x + math.cos(perp_angle) * half_thick * 0.5, start_y - math.sin(perp_angle) * half_thick * 0.5),
            (end_x + math.cos(perp_angle) * half_thick, end_y - math.sin(perp_angle) * half_thick),
            (end_x + math.cos(perp_angle) * half_thick * 0.8, end_y - math.sin(perp_angle) * half_thick * 0.8 + 5),
            (end_x - math.cos(perp_angle) * half_thick * 0.8, end_y + math.sin(perp_angle) * half_thick * 0.8 + 5),
            (end_x - math.cos(perp_angle) * half_thick, end_y + math.sin(perp_angle) * half_thick),
            (start_x - math.cos(perp_angle) * half_thick * 0.5, start_y + math.sin(perp_angle) * half_thick * 0.5),
        ]
        
        pygame.draw.polygon(surface, (80, 50, 30), club_points)
        pygame.draw.polygon(surface, (60, 40, 20), club_points, 1)
        
        spike_count = 4
        for i in range(spike_count):
            t = 0.3 + i * 0.15
            spike_x = start_x + (end_x - start_x) * t
            spike_y = start_y + (end_y - start_y) * t
            spike_height = 6 + (i % 2) * 4
            
            spike_points = [
                (spike_x, spike_y - math.sin(swing_angle) * 3),
                (spike_x + math.cos(perp_angle) * spike_height, spike_y - math.sin(perp_angle) * spike_height - math.sin(swing_angle) * 3),
                (spike_x, spike_y),
            ]
            pygame.draw.polygon(surface, (100, 70, 50), spike_points)
    
    @staticmethod
    def _draw_strong_enemy(
        surface: pygame.Surface,
        x: int, y: int,
        width: int, height: int,
        color: Tuple[int, int, int],
        facing_right: bool,
        is_attacking: bool,
        is_hurt: bool,
        attack_frame: int
    ):
        body_width = width * 0.8
        body_height = height * 0.55
        body_x = x + (width - body_width) / 2
        body_y = y + height * 0.28
        
        head_radius = width * 0.32
        head_x = x + width / 2
        head_y = y + height * 0.18
        
        leg_width = body_width * 0.35
        leg_height = height * 0.17
        leg_y = y + height * 0.82
        
        skin_color = (120, 60, 60) if not is_hurt else (200, 100, 100)
        armor_color = (50, 30, 50)
        eye_color = (255, 100, 0)
        
        left_leg_x = x + width * 0.15
        right_leg_x = x + width * 0.55
        
        pygame.draw.rect(surface, (40, 20, 40), (left_leg_x - 2, leg_y - 2, leg_width + 4, leg_height + 2))
        pygame.draw.rect(surface, (60, 30, 60), (left_leg_x, leg_y, leg_width, leg_height))
        pygame.draw.rect(surface, (60, 30, 60), (right_leg_x, leg_y, leg_width, leg_height))
        
        pygame.draw.ellipse(surface, armor_color, (body_x - 2, body_y - 2, body_width + 4, body_height + 4))
        pygame.draw.ellipse(surface, (70, 40, 80), (body_x + 3, body_y + 3, body_width - 6, body_height * 0.5 - 3))
        
        shoulder_width = body_width * 0.4
        shoulder_height = body_height * 0.25
        pygame.draw.ellipse(surface, (80, 50, 90), (body_x - shoulder_width * 0.15, body_y, shoulder_width, shoulder_height))
        pygame.draw.ellipse(surface, (80, 50, 90), (body_x + body_width - shoulder_width * 0.85, body_y, shoulder_width, shoulder_height))
        
        pygame.draw.circle(surface, skin_color, (int(head_x), int(head_y)), int(head_radius))
        pygame.draw.circle(surface, (80, 50, 90), (int(head_x), int(head_y - 3)), int(head_radius * 0.9))
        
        crown_points = [
            (head_x - head_radius * 0.7, head_y - head_radius * 0.8),
            (head_x - head_radius * 0.5, head_y - head_radius * 1.4),
            (head_x - head_radius * 0.2, head_y - head_radius * 1.0),
            (head_x, head_y - head_radius * 1.6),
            (head_x + head_radius * 0.2, head_y - head_radius * 1.0),
            (head_x + head_radius * 0.5, head_y - head_radius * 1.4),
            (head_x + head_radius * 0.7, head_y - head_radius * 0.8),
        ]
        pygame.draw.polygon(surface, (180, 150, 50), crown_points)
        pygame.draw.polygon(surface, (255, 215, 0), [
            (head_x - head_radius * 0.6, head_y - head_radius * 0.85),
            (head_x - head_radius * 0.45, head_y - head_radius * 1.3),
            (head_x - head_radius * 0.15, head_y - head_radius * 0.95),
            (head_x, head_y - head_radius * 1.5),
            (head_x + head_radius * 0.15, head_y - head_radius * 0.95),
            (head_x + head_radius * 0.45, head_y - head_radius * 1.3),
            (head_x + head_radius * 0.6, head_y - head_radius * 0.85),
        ])
        
        eye_y = head_y - head_radius * 0.05
        eye_offset = head_radius * 0.4
        
        pygame.draw.circle(surface, (30, 10, 30), (int(head_x - eye_offset), int(eye_y)), 6)
        pygame.draw.circle(surface, (30, 10, 30), (int(head_x + eye_offset), int(eye_y)), 6)
        pygame.draw.circle(surface, eye_color, (int(head_x - eye_offset), int(eye_y)), 4)
        pygame.draw.circle(surface, eye_color, (int(head_x + eye_offset), int(eye_y)), 4)
        
        mouth_y = head_y + head_radius * 0.25
        pygame.draw.rect(surface, (20, 5, 20), (head_x - head_radius * 0.35, mouth_y, head_radius * 0.7, 10))
        
        for i in range(4):
            tooth_x = head_x - head_radius * 0.25 + i * head_radius * 0.15
            pygame.draw.polygon(surface, (200, 200, 200), [
                (tooth_x, mouth_y),
                (tooth_x + 4, mouth_y),
                (tooth_x + 2, mouth_y + 6),
            ])
        
        arm_width = width * 0.25
        arm_height = height * 0.28
        left_arm_x = body_x - arm_width * 0.3
        right_arm_x = body_x + body_width - arm_width * 0.7
        arm_y = body_y + body_height * 0.25
        
        if is_attacking and attack_frame > 8:
            if facing_right:
                right_arm_x += 25
            else:
                left_arm_x -= 25
        
        pygame.draw.ellipse(surface, skin_color, (left_arm_x, arm_y, arm_width, arm_height))
        pygame.draw.ellipse(surface, skin_color, (right_arm_x, arm_y, arm_width, arm_height))
        
        hand_color = skin_color
        pygame.draw.circle(surface, hand_color, (int(left_arm_x + arm_width * 0.5), int(arm_y + arm_height * 0.9)), 8)
        pygame.draw.circle(surface, hand_color, (int(right_arm_x + arm_width * 0.5), int(arm_y + arm_height * 0.9)), 8)
        
        if is_attacking and attack_frame > 5:
            aura_surface = pygame.Surface((width + 40, height + 40), pygame.SRCALPHA)
            aura_alpha = int(80 * (1 - attack_frame / 20.0)) if attack_frame < 20 else 0
            pygame.draw.circle(aura_surface, (255, 100, 0, aura_alpha), ((width + 40) // 2, (height + 40) // 2), width // 2 + 10)
            surface.blit(aura_surface, (x - 20, y - 20))
    
    @staticmethod
    def _draw_boss_enemy(
        surface: pygame.Surface,
        x: int, y: int,
        width: int, height: int,
        color: Tuple[int, int, int],
        facing_right: bool,
        is_attacking: bool,
        is_hurt: bool,
        attack_frame: int
    ):
        body_width = width * 0.75
        body_height = height * 0.5
        body_x = x + (width - body_width) / 2
        body_y = y + height * 0.28
        
        head_radius = width * 0.3
        head_x = x + width / 2
        head_y = y + height * 0.18
        
        leg_width = body_width * 0.3
        leg_height = height * 0.22
        leg_y = y + height * 0.78
        
        skin_color = (80, 40, 60) if not is_hurt else (180, 80, 100)
        armor_color = (40, 20, 50)
        armor_light = (70, 50, 90)
        eye_color = (255, 0, 100)
        aura_color = (180, 50, 150)
        
        left_leg_x = x + width * 0.15
        right_leg_x = x + width * 0.55
        
        pygame.draw.rect(surface, (30, 15, 40), (left_leg_x - 2, leg_y - 2, leg_width + 4, leg_height + 2))
        pygame.draw.rect(surface, armor_color, (left_leg_x, leg_y, leg_width, leg_height))
        pygame.draw.rect(surface, armor_light, (left_leg_x + 2, leg_y + 2, leg_width - 4, leg_height * 0.6))
        pygame.draw.rect(surface, armor_color, (right_leg_x, leg_y, leg_width, leg_height))
        pygame.draw.rect(surface, armor_light, (right_leg_x + 2, leg_y + 2, leg_width - 4, leg_height * 0.6))
        
        pygame.draw.ellipse(surface, armor_color, (body_x - 3, body_y - 3, body_width + 6, body_height + 6))
        pygame.draw.ellipse(surface, (50, 30, 60), (body_x + 3, body_y + 3, body_width - 6, body_height * 0.5 - 3))
        
        pygame.draw.ellipse(surface, armor_light, (body_x + 5, body_y + 5, body_width - 10, body_height * 0.3))
        
        shoulder_width = body_width * 0.45
        shoulder_height = body_height * 0.3
        pygame.draw.ellipse(surface, armor_color, (body_x - shoulder_width * 0.2, body_y, shoulder_width, shoulder_height))
        pygame.draw.ellipse(surface, armor_color, (body_x + body_width - shoulder_width * 0.8, body_y, shoulder_width, shoulder_height))
        
        spike_count = 5
        for i in range(spike_count):
            spike_x = body_x + body_width * 0.1 + i * body_width * 0.2
            spike_height = 15 + (i % 2) * 10
            spike_points = [
                (spike_x, body_y),
                (spike_x + 5, body_y - spike_height),
                (spike_x + 10, body_y),
            ]
            pygame.draw.polygon(surface, (100, 60, 120), spike_points)
            pygame.draw.polygon(surface, armor_light, spike_points, 1)
        
        pygame.draw.circle(surface, skin_color, (int(head_x), int(head_y)), int(head_radius))
        pygame.draw.circle(surface, (60, 40, 70), (int(head_x), int(head_y - 3)), int(head_radius * 0.9))
        
        horn_points = [
            (head_x - head_radius * 0.5, head_y - head_radius * 0.3),
            (head_x - head_radius * 0.8, head_y - head_radius * 1.5),
            (head_x - head_radius * 0.6, head_y - head_radius * 1.3),
            (head_x - head_radius * 0.4, head_y - head_radius * 1.6),
            (head_x - head_radius * 0.2, head_y - head_radius * 0.8),
        ]
        pygame.draw.polygon(surface, (80, 40, 100), horn_points)
        pygame.draw.polygon(surface, (120, 80, 140), horn_points, 2)
        
        horn_points = [
            (head_x + head_radius * 0.5, head_y - head_radius * 0.3),
            (head_x + head_radius * 0.8, head_y - head_radius * 1.5),
            (head_x + head_radius * 0.6, head_y - head_radius * 1.3),
            (head_x + head_radius * 0.4, head_y - head_radius * 1.6),
            (head_x + head_radius * 0.2, head_y - head_radius * 0.8),
        ]
        pygame.draw.polygon(surface, (80, 40, 100), horn_points)
        pygame.draw.polygon(surface, (120, 80, 140), horn_points, 2)
        
        crown_points = [
            (head_x - head_radius * 0.6, head_y - head_radius * 0.7),
            (head_x - head_radius * 0.5, head_y - head_radius * 1.1),
            (head_x - head_radius * 0.3, head_y - head_radius * 0.9),
            (head_x - head_radius * 0.1, head_y - head_radius * 1.3),
            (head_x + head_radius * 0.1, head_y - head_radius * 1.3),
            (head_x + head_radius * 0.3, head_y - head_radius * 0.9),
            (head_x + head_radius * 0.5, head_y - head_radius * 1.1),
            (head_x + head_radius * 0.6, head_y - head_radius * 0.7),
        ]
        pygame.draw.polygon(surface, (180, 150, 50), crown_points)
        pygame.draw.polygon(surface, (255, 215, 0), [
            (head_x - head_radius * 0.55, head_y - head_radius * 0.75),
            (head_x - head_radius * 0.45, head_y - head_radius * 1.0),
            (head_x - head_radius * 0.25, head_y - head_radius * 0.85),
            (head_x - head_radius * 0.05, head_y - head_radius * 1.2),
            (head_x + head_radius * 0.05, head_y - head_radius * 1.2),
            (head_x + head_radius * 0.25, head_y - head_radius * 0.85),
            (head_x + head_radius * 0.45, head_y - head_radius * 1.0),
            (head_x + head_radius * 0.55, head_y - head_radius * 0.75),
        ])
        
        gem_positions = [
            (head_x - head_radius * 0.35, head_y - head_radius * 0.9),
            (head_x, head_y - head_radius * 1.05),
            (head_x + head_radius * 0.35, head_y - head_radius * 0.9),
        ]
        for gem_x, gem_y in gem_positions:
            pygame.draw.circle(surface, (255, 50, 100), (int(gem_x), int(gem_y)), 4)
            pygame.draw.circle(surface, (255, 150, 200), (int(gem_x - 1), int(gem_y - 1)), 2)
        
        eye_y = head_y - head_radius * 0.05
        eye_offset = head_radius * 0.4
        
        pygame.draw.circle(surface, (40, 10, 40), (int(head_x - eye_offset), int(eye_y)), 7)
        pygame.draw.circle(surface, (40, 10, 40), (int(head_x + eye_offset), int(eye_y)), 7)
        pygame.draw.circle(surface, eye_color, (int(head_x - eye_offset), int(eye_y)), 5)
        pygame.draw.circle(surface, eye_color, (int(head_x + eye_offset), int(eye_y)), 5)
        pygame.draw.circle(surface, (255, 100, 200), (int(head_x - eye_offset - 1), int(eye_y - 1)), 2)
        pygame.draw.circle(surface, (255, 100, 200), (int(head_x + eye_offset - 1), int(eye_y - 1)), 2)
        
        mouth_y = head_y + head_radius * 0.25
        pygame.draw.rect(surface, (20, 5, 30), (head_x - head_radius * 0.4, mouth_y, head_radius * 0.8, 12))
        
        for i in range(5):
            tooth_x = head_x - head_radius * 0.3 + i * head_radius * 0.15
            pygame.draw.polygon(surface, (180, 180, 200), [
                (tooth_x, mouth_y),
                (tooth_x + 5, mouth_y),
                (tooth_x + 2.5, mouth_y + 8),
            ])
        
        arm_width = width * 0.28
        arm_height = height * 0.32
        left_arm_x = body_x - arm_width * 0.3
        right_arm_x = body_x + body_width - arm_width * 0.7
        arm_y = body_y + body_height * 0.25
        
        if is_attacking and attack_frame > 8:
            if facing_right:
                right_arm_x += 30
            else:
                left_arm_x -= 30
        
        pygame.draw.ellipse(surface, armor_color, (left_arm_x, arm_y, arm_width, arm_height))
        pygame.draw.ellipse(surface, armor_light, (left_arm_x + 2, arm_y + 2, arm_width - 4, arm_height * 0.6))
        pygame.draw.ellipse(surface, armor_color, (right_arm_x, arm_y, arm_width, arm_height))
        pygame.draw.ellipse(surface, armor_light, (right_arm_x + 2, arm_y + 2, arm_width - 4, arm_height * 0.6))
        
        hand_color = skin_color
        pygame.draw.circle(surface, hand_color, (int(left_arm_x + arm_width * 0.5), int(arm_y + arm_height * 0.9)), 10)
        pygame.draw.circle(surface, hand_color, (int(right_arm_x + arm_width * 0.5), int(arm_y + arm_height * 0.9)), 10)
        
        if is_attacking and attack_frame > 5:
            weapon_length = 70
            weapon_width = 10
            
            if facing_right:
                weapon_x = right_arm_x + arm_width * 0.5 + 15
                weapon_y = arm_y + arm_height * 0.5 - weapon_length
                weapon_points = [
                    (weapon_x, weapon_y),
                    (weapon_x + weapon_width, weapon_y),
                    (weapon_x + weapon_width, weapon_y + weapon_length * 0.8),
                    (weapon_x + weapon_width + 12, weapon_y + weapon_length * 0.85),
                    (weapon_x + weapon_width, weapon_y + weapon_length * 0.9),
                    (weapon_x + weapon_width, weapon_y + weapon_length),
                    (weapon_x, weapon_y + weapon_length),
                    (weapon_x, weapon_y + weapon_length * 0.9),
                    (weapon_x - 12, weapon_y + weapon_length * 0.85),
                    (weapon_x, weapon_y + weapon_length * 0.8),
                ]
            else:
                weapon_x = left_arm_x + arm_width * 0.5 - 15
                weapon_y = arm_y + arm_height * 0.5 - weapon_length
                weapon_points = [
                    (weapon_x, weapon_y),
                    (weapon_x - weapon_width, weapon_y),
                    (weapon_x - weapon_width, weapon_y + weapon_length * 0.8),
                    (weapon_x - weapon_width - 12, weapon_y + weapon_length * 0.85),
                    (weapon_x - weapon_width, weapon_y + weapon_length * 0.9),
                    (weapon_x - weapon_width, weapon_y + weapon_length),
                    (weapon_x, weapon_y + weapon_length),
                    (weapon_x, weapon_y + weapon_length * 0.9),
                    (weapon_x + 12, weapon_y + weapon_length * 0.85),
                    (weapon_x, weapon_y + weapon_length * 0.8),
                ]
            
            pygame.draw.polygon(surface, (120, 80, 150), weapon_points)
            pygame.draw.polygon(surface, (160, 120, 180), weapon_points, 2)
        
        aura_surface = pygame.Surface((width + 60, height + 60), pygame.SRCALPHA)
        pulse_alpha = 50 + int(30 * math.sin(pygame.time.get_ticks() * 0.005))
        pygame.draw.circle(aura_surface, (*aura_color, pulse_alpha), 
                          ((width + 60) // 2, (height + 60) // 2), width // 2 + 20)
        surface.blit(aura_surface, (x - 30, y - 30))
        
        if is_attacking:
            attack_aura = pygame.Surface((width + 80, height + 80), pygame.SRCALPHA)
            attack_alpha = int(100 * (1 - attack_frame / 20.0)) if attack_frame < 20 else 0
            pygame.draw.circle(attack_aura, (255, 100, 150, attack_alpha), 
                              ((width + 80) // 2, (height + 80) // 2), width // 2 + 30)
            surface.blit(attack_aura, (x - 40, y - 40))
    
    @staticmethod
    def draw_fireball_projectile(
        surface: pygame.Surface,
        x: int, y: int,
        frame: int,
        facing_right: bool = True,
        max_frames: int = 30
    ):
        progress = frame / max_frames
        radius = 15 + math.sin(progress * math.pi * 2) * 3
        
        fireball_surface = pygame.Surface((100, 60), pygame.SRCALPHA)
        center_x, center_y = 50, 30
        
        flame_colors = [
            (255, 50, 0),
            (255, 150, 0),
            (255, 255, 100),
        ]
        
        for i in range(5):
            r = radius - i * 2
            if r > 0:
                alpha = int(255 - i * 40)
                color = flame_colors[min(i, len(flame_colors)-1)]
                pygame.draw.circle(fireball_surface, (color[0], color[1], color[2], alpha), 
                                   (center_x, center_y), r)
        
        core_color = (255, 255, 200)
        pygame.draw.circle(fireball_surface, core_color, (center_x, center_y), radius // 2)
        
        trail_length = 30
        for i in range(trail_length):
            t = i / trail_length
            trail_radius = int(radius * (1 - t * 0.8))
            trail_alpha = int(150 * (1 - t))
            
            trail_x = center_x + (30 if facing_right else -30) * t
            trail_y = center_y + math.sin(frame * 0.5 + i * 0.3) * 3
            
            if trail_radius > 0:
                pygame.draw.circle(fireball_surface, 
                                   (255, int(100 + t * 100), 0, trail_alpha),
                                   (int(trail_x), int(trail_y)), trail_radius)
        
        spark_count = 8
        for i in range(spark_count):
            angle = math.radians(i * (360 / spark_count) + frame * 20)
            dist = radius + 5 + math.sin(frame * 0.3 + i) * 3
            spark_x = center_x + math.cos(angle) * dist
            spark_y = center_y + math.sin(angle) * dist
            
            spark_alpha = int(200 + math.sin(frame * 0.5 + i) * 55)
            pygame.draw.circle(fireball_surface, (255, 255, 200, spark_alpha),
                               (int(spark_x), int(spark_y)), 3)
        
        if not facing_right:
            fireball_surface = pygame.transform.flip(fireball_surface, True, False)
        
        surface.blit(fireball_surface, (x - 50, y - 30))
    
    @staticmethod
    def draw_fireball_explosion(
        surface: pygame.Surface,
        x: int, y: int,
        frame: int,
        max_frames: int = 15
    ):
        explosion_surface = pygame.Surface((200, 200), pygame.SRCALPHA)
        center_x, center_y = 100, 100
        
        progress = frame / max_frames
        radius = 20 + progress * 60
        alpha = int(255 * (1 - progress))
        
        for i in range(5):
            r = radius - i * 8
            if r > 0:
                color_alpha = max(0, alpha - i * 30)
                if i == 0:
                    color = (255, 255, 200, color_alpha)
                elif i == 1:
                    color = (255, 200, 50, color_alpha)
                elif i == 2:
                    color = (255, 100, 0, color_alpha)
                elif i == 3:
                    color = (200, 50, 0, color_alpha)
                else:
                    color = (100, 50, 0, color_alpha)
                
                pygame.draw.circle(explosion_surface, color, (center_x, center_y), int(r))
        
        debris_count = 12
        for i in range(debris_count):
            angle = math.radians(i * (360 / debris_count))
            dist = 20 + progress * 80 + math.sin(frame + i) * 5
            debris_x = center_x + math.cos(angle) * dist
            debris_y = center_y + math.sin(angle) * dist
            
            debris_size = int(5 + math.sin(i * 2) * 3)
            debris_alpha = max(0, int(200 * (1 - progress)))
            
            debris_color = random.choice([
                (255, 150, 0),
                (255, 100, 0),
                (255, 50, 0),
                (255, 255, 100),
            ])
            
            pygame.draw.circle(explosion_surface, 
                               (debris_color[0], debris_color[1], debris_color[2], debris_alpha),
                               (int(debris_x), int(debris_y)), debris_size)
        
        surface.blit(explosion_surface, (x - 100, y - 100))
    
    @staticmethod
    def draw_weapon_swing(
        surface: pygame.Surface,
        x: int, y: int,
        frame: int,
        facing_right: bool = True,
        max_frames: int = 20
    ):
        swing_surface = pygame.Surface((150, 120), pygame.SRCALPHA)
        center_x, center_y = 75, 60
        
        progress = frame / max_frames
        
        start_angle = math.radians(45) if facing_right else math.radians(135)
        end_angle = math.radians(-45) if facing_right else math.radians(225)
        
        current_angle = start_angle + (end_angle - start_angle) * progress
        
        swing_alpha = int(255 * (1 - progress * 0.5))
        
        arc_radius = 40 + progress * 20
        
        for i in range(3):
            arc_width = 6 - i * 2
            arc_alpha = max(0, swing_alpha - i * 60)
            arc_r = arc_radius - i * 8
            
            if arc_r > 0 and arc_alpha > 0:
                color = (255, 220, 150, arc_alpha) if i == 0 else (255, 200, 100, arc_alpha)
                
                angle_offset = math.radians(-15 + progress * 10) if facing_right else math.radians(15 + progress * 10)
                
                pygame.draw.arc(
                    swing_surface,
                    color,
                    (center_x - arc_r, center_y - arc_r, arc_r * 2, arc_r * 2),
                    current_angle + angle_offset,
                    current_angle - angle_offset + math.radians(10),
                    arc_width
                )
        
        sword_length = 50
        sword_width = 8
        
        sword_angle = current_angle
        sword_end_x = center_x + math.cos(sword_angle) * sword_length
        sword_end_y = center_y + math.sin(sword_angle) * sword_length
        
        sword_surface = pygame.Surface((100, 100), pygame.SRCALPHA)
        sword_center_x, sword_center_y = 50, 50
        
        sword_points = [
            (sword_center_x, sword_center_y - 3),
            (sword_center_x + sword_length * 0.9, sword_center_y - 2),
            (sword_center_x + sword_length, sword_center_y),
            (sword_center_x + sword_length * 0.9, sword_center_y + 2),
            (sword_center_x, sword_center_y + 3),
            (sword_center_x + 10, sword_center_y + 1),
            (sword_center_x + 10, sword_center_y - 1),
        ]
        
        pygame.draw.polygon(sword_surface, (200, 200, 220, swing_alpha), sword_points)
        pygame.draw.polygon(sword_surface, (255, 255, 255, swing_alpha), [
            (sword_center_x + 15, sword_center_y - 1),
            (sword_center_x + sword_length * 0.7, sword_center_y - 0.5),
            (sword_center_x + sword_length * 0.7, sword_center_y + 0.5),
            (sword_center_x + 15, sword_center_y + 1),
        ])
        
        rotated_sword = pygame.transform.rotate(sword_surface, -math.degrees(sword_angle))
        sword_rect = rotated_sword.get_rect(center=(center_x, center_y))
        
        if not facing_right:
            swing_surface = pygame.transform.flip(swing_surface, True, False)
        
        surface.blit(swing_surface, (x - 75, y - 60))
        
        if not facing_right:
            rotated_sword = pygame.transform.flip(rotated_sword, True, False)
        
        surface.blit(rotated_sword, sword_rect.move(x - 75, y - 60))
    
    @staticmethod
    def draw_punch_attack(
        surface: pygame.Surface,
        x: int, y: int,
        frame: int,
        facing_right: bool = True,
        max_frames: int = 15
    ):
        punch_surface = pygame.Surface((120, 80), pygame.SRCALPHA)
        center_x, center_y = 60, 40
        
        progress = frame / max_frames
        
        extend_distance = 40 * progress
        fist_x = center_x + (extend_distance if facing_right else -extend_distance)
        fist_y = center_y + math.sin(progress * math.pi) * 5
        
        fist_alpha = int(255 * (1 - progress * 0.3))
        
        for i in range(3):
            f_r = 12 - i * 3
            if f_r > 0:
                if i == 0:
                    color = (255, 220, 180, fist_alpha)
                elif i == 1:
                    color = (255, 200, 150, int(fist_alpha * 0.7))
                else:
                    color = (255, 180, 120, int(fist_alpha * 0.4))
                
                pygame.draw.circle(punch_surface, color, (int(fist_x), int(fist_y)), f_r)
        
        if progress > 0.3:
            trail_alpha = int(150 * (1 - progress))
            for i in range(5):
                t = i / 5
                trail_x = fist_x + (-20 if facing_right else 20) * t
                trail_y = fist_y + math.sin(frame * 0.5 + i) * 3
                trail_r = int(8 * (1 - t))
                
                if trail_r > 0:
                    pygame.draw.circle(punch_surface, (255, 200, 150, trail_alpha),
                                       (int(trail_x), int(trail_y)), trail_r)
        
        if progress > 0.5 and progress < 0.9:
            impact_x = fist_x + (15 if facing_right else -15)
            impact_alpha = int(200 * (1 - (progress - 0.5) * 3))
            
            for i in range(6):
                angle = math.radians(i * 60)
                dist = 5 + math.sin(frame * 0.5 + i) * 3
                spark_x = impact_x + math.cos(angle) * dist
                spark_y = fist_y + math.sin(angle) * dist
                
                pygame.draw.circle(punch_surface, (255, 255, 200, impact_alpha),
                                   (int(spark_x), int(spark_y)), 2)
        
        if not facing_right:
            punch_surface = pygame.transform.flip(punch_surface, True, False)
        
        surface.blit(punch_surface, (x - 60, y - 40))
    
    @staticmethod
    def draw_skill_effect(
        surface: pygame.Surface,
        x: int, y: int,
        skill_type: str,
        frame: int,
        facing_right: bool = True,
        effect_state: str = "active"
    ):
        if skill_type == "fireball":
            if effect_state == "explosion":
                SpriteManager.draw_fireball_explosion(surface, x, y, frame, 15)
            else:
                SpriteManager.draw_fireball_projectile(surface, x, y, frame, facing_right, 30)
        
        elif skill_type == "basic":
            SpriteManager.draw_weapon_swing(surface, x, y, frame, facing_right, 20)
        
        elif skill_type == "punch":
            SpriteManager.draw_punch_attack(surface, x, y, frame, facing_right, 15)
        
        elif skill_type == "ice":
            effect_surface = pygame.Surface((200, 200), pygame.SRCALPHA)
            center_x, center_y = 100, 100
            alpha = max(0, 255 - frame * 10)
            
            for i in range(8):
                angle = math.radians(i * 45 + frame * 15)
                length = 30 + frame * 3
                end_x = center_x + math.cos(angle) * length
                end_y = center_y + math.sin(angle) * length
                
                pygame.draw.line(effect_surface, (150, 220, 255, alpha), 
                                (center_x, center_y), (end_x, end_y), 4)
                pygame.draw.line(effect_surface, (200, 240, 255, alpha), 
                                (center_x, center_y), (end_x, end_y), 2)
            
            for i in range(6):
                angle = math.radians(i * 60 + 30)
                mid_length = length * 0.6
                mid_x = center_x + math.cos(angle) * mid_length
                mid_y = center_y + math.sin(angle) * mid_length
                
                perp_angle = angle + math.radians(90)
                spike_length = 8
                pygame.draw.line(effect_surface, (180, 230, 255, alpha),
                                (mid_x, mid_y),
                                (mid_x + math.cos(perp_angle) * spike_length, 
                                 mid_y + math.sin(perp_angle) * spike_length), 2)
                pygame.draw.line(effect_surface, (180, 230, 255, alpha),
                                (mid_x, mid_y),
                                (mid_x - math.cos(perp_angle) * spike_length, 
                                 mid_y - math.sin(perp_angle) * spike_length), 2)
            
            core_radius = 15 + frame
            pygame.draw.circle(effect_surface, (200, 240, 255, alpha), (center_x, center_y), core_radius)
            pygame.draw.circle(effect_surface, (255, 255, 255, int(alpha * 0.5)), (center_x, center_y), core_radius // 2)
            
            if not facing_right:
                effect_surface = pygame.transform.flip(effect_surface, True, False)
            
            surface.blit(effect_surface, (x - 100, y - 100))
        
        elif skill_type == "thunder":
            effect_surface = pygame.Surface((200, 200), pygame.SRCALPHA)
            center_x, center_y = 100, 100
            alpha = max(0, 255 - frame * 15)
            
            flash_alpha = int(200 * (1 - frame / 20.0))
            if flash_alpha > 0:
                pygame.draw.circle(effect_surface, (255, 255, 200, flash_alpha), (center_x, center_y), 60 + frame * 2)
            
            for bolt in range(4):
                start_x = center_x + (bolt - 1.5) * 20
                start_y = center_y - 80
                points = [(start_x, start_y)]
                current_x, current_y = start_x, start_y
                
                for seg in range(10):
                    current_x += random.randint(-15, 15)
                    current_y += 12
                    points.append((current_x, current_y))
                
                pygame.draw.lines(effect_surface, (255, 255, 100, alpha), False, points, 4)
                pygame.draw.lines(effect_surface, (255, 255, 255, int(alpha * 0.7)), False, points, 2)
                
                for point in points:
                    if random.random() > 0.6:
                        spark_alpha = int(alpha * 0.5)
                        pygame.draw.circle(effect_surface, (255, 255, 200, spark_alpha),
                                          (int(point[0]), int(point[1])), 3)
            
            if not facing_right:
                effect_surface = pygame.transform.flip(effect_surface, True, False)
            
            surface.blit(effect_surface, (x - 100, y - 100))
        
        elif skill_type == "heal":
            effect_surface = pygame.Surface((200, 200), pygame.SRCALPHA)
            center_x, center_y = 100, 100
            alpha = max(0, 255 - frame * 5)
            
            pulse_radius = 30 + math.sin(frame * 0.3) * 10
            pygame.draw.circle(effect_surface, (100, 255, 150, int(alpha * 0.3)),
                               (center_x, center_y), int(pulse_radius))
            
            for i in range(16):
                angle = math.radians(i * 22.5 + frame * 8)
                dist = 25 + frame * 2 + math.sin(frame * 0.2 + i) * 5
                orb_x = center_x + math.cos(angle) * dist
                orb_y = center_y + math.sin(angle) * dist
                
                orb_size = 5 + math.sin(frame * 0.3 + i * 0.5) * 2
                pygame.draw.circle(effect_surface, (100, 255, 150, alpha),
                                   (int(orb_x), int(orb_y)), int(orb_size))
                pygame.draw.circle(effect_surface, (200, 255, 200, int(alpha * 0.6)),
                                   (int(orb_x), int(orb_y)), int(orb_size * 0.6))
            
            cross_size = 30 + frame
            cross_alpha = int(alpha * 0.8)
            cross_w = cross_size // 4
            cross_h = cross_size
            
            cx, cy = center_x, center_y
            pygame.draw.rect(effect_surface, (150, 255, 180, cross_alpha),
                           (cx - cross_w//2, cy - cross_h//2, cross_w, cross_h))
            pygame.draw.rect(effect_surface, (150, 255, 180, cross_alpha),
                           (cx - cross_h//2, cy - cross_w//2, cross_h, cross_w))
            
            pygame.draw.circle(effect_surface, (255, 255, 255, int(alpha * 0.5)),
                               (cx, cy), int(cross_size * 0.2))
            
            if not facing_right:
                effect_surface = pygame.transform.flip(effect_surface, True, False)
            
            surface.blit(effect_surface, (x - 100, y - 100))
        
        elif skill_type == "shield":
            effect_surface = pygame.Surface((200, 200), pygame.SRCALPHA)
            center_x, center_y = 100, 100
            alpha = max(0, 200 - frame * 3)
            
            for i in range(4):
                r = 35 + i * 12 + frame * 0.5
                line_alpha = max(0, alpha - i * 40)
                
                segments = 12
                for seg in range(segments):
                    angle1 = math.radians(seg * (360 / segments) + frame * 5)
                    angle2 = math.radians((seg + 0.8) * (360 / segments) + frame * 5)
                    
                    x1 = center_x + math.cos(angle1) * r
                    y1 = center_y + math.sin(angle1) * r
                    x2 = center_x + math.cos(angle2) * r
                    y2 = center_y + math.sin(angle2) * r
                    
                    pygame.draw.line(effect_surface, (180, 200, 255, line_alpha),
                                    (x1, y1), (x2, y2), 5 - i)
            
            for i in range(8):
                angle = math.radians(i * 45 + frame * 10)
                dist = 45 + frame * 0.3
                particle_x = center_x + math.cos(angle) * dist
                particle_y = center_y + math.sin(angle) * dist
                
                particle_alpha = int(150 * (1 - frame / 60.0))
                pygame.draw.circle(effect_surface, (200, 220, 255, particle_alpha),
                                   (int(particle_x), int(particle_y)), 4)
            
            if not facing_right:
                effect_surface = pygame.transform.flip(effect_surface, True, False)
            
            surface.blit(effect_surface, (x - 100, y - 100))
    
    @staticmethod
    def draw_platform(
        surface: pygame.Surface,
        x: int, y: int,
        width: int, height: int,
        color: Tuple[int, int, int],
        is_ground: bool = False
    ):
        if is_ground:
            pygame.draw.rect(surface, (50, 30, 10), (x, y, width, height))
            
            for layer in range(3, 8):
                layer_y = y + layer * (height // 8)
                for dx in range(0, width, 30):
                    offset = (dx + int(pygame.time.get_ticks() // 100) * 0) % 30
                    rock_x = x + dx + offset
                    if rock_x < x + width:
                        rock_color = (60, 40, 15) if (dx // 30) % 2 == 0 else (45, 28, 12)
                        pygame.draw.ellipse(surface, rock_color, (rock_x, layer_y, 25, 10))
            
            for px in range(0, width, 3):
                soil_color_variation = random.randint(-10, 10)
                soil_color = (
                    min(max(50 + soil_color_variation, 30), 70),
                    min(max(30 + soil_color_variation, 15), 45),
                    min(max(10 + soil_color_variation // 2, 5), 20)
                )
                soil_y = y + random.randint(0, 5)
                pygame.draw.line(surface, soil_color, (x + px, soil_y), (x + px, y + height), 3)
            
            grass_height = min(18, height // 3)
            pygame.draw.rect(surface, (28, 120, 28), (x, y, width, grass_height))
            
            for shade_y in range(y, y + grass_height, 3):
                shade_alpha = 255 - int((shade_y - y) / grass_height * 50)
                for sx in range(0, width, 4):
                    if (sx + shade_y // 3) % 5 == 0:
                        shade_color = (20, 90, 20, shade_alpha)
                        pygame.draw.line(surface, shade_color, (x + sx, shade_y), (x + sx + 2, shade_y + 1), 1)
            
            for i in range(0, width, 8):
                seed = int(x + i)
                random.seed(seed)
                if random.random() > 0.25:
                    grass_base_x = x + i + random.randint(-3, 3)
                    grass_h = random.randint(6, 18)
                    
                    sway = math.sin(pygame.time.get_ticks() * 0.003 + grass_base_x * 0.1) * 2
                    grass_top_x = grass_base_x + sway
                    
                    for gh in range(grass_h):
                        gh_ratio = gh / grass_h
                        grass_green = int(60 + 80 * (1 - gh_ratio))
                        grass_color = (30 + int(20 * gh_ratio), grass_green, 25 + int(15 * gh_ratio))
                        swayed_x = grass_base_x + sway * gh_ratio
                        pygame.draw.line(surface, grass_color, 
                                       (swayed_x, y - gh + 2), 
                                       (swayed_x + 1, y - gh + 1), 
                                       max(1, 3 - int(gh_ratio * 3)))
                    
                    grass_tip_color = (80, 180, 60)
                    pygame.draw.line(surface, grass_tip_color, 
                                   (grass_top_x, y - grass_h), 
                                   (grass_top_x + 1, y - grass_h - 2), 2)
                    
                    random.seed(seed * 2)
                    if random.random() > 0.88:
                        flower_x = grass_base_x
                        flower_y = y - grass_h - 4
                        
                        petal_colors = [
                            (255, 120, 120), 
                            (120, 120, 255), 
                            (255, 255, 120), 
                            (255, 160, 200),
                            (255, 180, 80),
                            (180, 255, 180)
                        ]
                        flower_color = random.choice(petal_colors)
                        
                        for petal_angle in range(0, 360, 90):
                            petal_sway = math.sin(pygame.time.get_ticks() * 0.002 + petal_angle) * 1
                            petal_x = flower_x + math.cos(math.radians(petal_angle)) * 4 + petal_sway
                            petal_y = flower_y + math.sin(math.radians(petal_angle)) * 3
                            pygame.draw.ellipse(surface, flower_color, 
                                               (petal_x - 2, petal_y - 1.5, 4, 3))
                        
                        pygame.draw.circle(surface, (255, 220, 50), (flower_x, flower_y), 2)
                    
                    random.seed(seed * 3)
                    if random.random() > 0.92:
                        mushroom_x = grass_base_x
                        mushroom_y = y - random.randint(5, 10)
                        
                        pygame.draw.rect(surface, (220, 200, 180), 
                                        (mushroom_x - 1, mushroom_y, 3, 6))
                        
                        mushroom_cap_colors = [(200, 50, 50), (150, 100, 150), (100, 150, 100)]
                        cap_color = random.choice(mushroom_cap_colors)
                        pygame.draw.ellipse(surface, cap_color, 
                                           (mushroom_x - 4, mushroom_y - 3, 8, 5))
                        
                        pygame.draw.circle(surface, (255, 255, 255, 150), 
                                          (mushroom_x - 1, mushroom_y - 1), 1)
                        pygame.draw.circle(surface, (255, 255, 255, 120), 
                                          (mushroom_x + 2, mushroom_y - 2), 1)
        else:
            base_wood_color = (90, 70, 50)
            pygame.draw.rect(surface, base_wood_color, (x, y, width, height))
            
            pygame.draw.rect(surface, (130, 100, 70), (x + 1, y + 1, width - 2, 4))
            pygame.draw.rect(surface, (70, 50, 30), (x, y + height - 3, width, 3))
            
            for grain_layer in range(3):
                grain_y = y + 5 + grain_layer * ((height - 10) // 3)
                grain_color = (80 + grain_layer * 15, 60 + grain_layer * 10, 40 + grain_layer * 8)
                
                for grain_x in range(0, width, 15):
                    seed = int(x + grain_x + y)
                    random.seed(seed)
                    
                    if random.random() > 0.3:
                        grain_length = random.randint(8, 20)
                        grain_waviness = random.uniform(0, 1)
                        
                        for gx in range(grain_length):
                            actual_x = x + grain_x + gx
                            if actual_x < x + width:
                                y_offset = math.sin(actual_x * 0.3 + seed) * grain_waviness
                                pygame.draw.line(surface, grain_color,
                                               (actual_x, grain_y + y_offset),
                                               (actual_x + 1, grain_y + y_offset + 0.5), 1)
            
            for knot_idx in range(0, width, 60):
                seed = int(x + knot_idx + y * 100)
                random.seed(seed)
                
                if random.random() > 0.5:
                    knot_x = x + knot_idx + random.randint(-15, 15)
                    knot_y = y + random.randint(6, height - 8)
                    knot_size = random.randint(4, 8)
                    
                    pygame.draw.ellipse(surface, (55, 35, 25), 
                                       (knot_x - knot_size // 2, knot_y - knot_size // 3, 
                                        knot_size, knot_size * 0.7))
                    
                    pygame.draw.ellipse(surface, (40, 25, 15), 
                                       (knot_x - knot_size // 3, knot_y - knot_size // 4,
                                        knot_size // 2, knot_size // 3))
            
            pygame.draw.line(surface, (60, 40, 25), (x, y), (x, y + height), 2)
            pygame.draw.line(surface, (140, 110, 80), (x + 2, y + 2), (x + 2, y + height - 4), 1)
            pygame.draw.line(surface, (60, 40, 25), (x + width - 1, y), (x + width - 1, y + height), 2)
            
            for moss_idx in range(0, width, 35):
                seed = int(x + moss_idx + y * 50)
                random.seed(seed)
                
                if random.random() > 0.45:
                    moss_x = x + moss_idx + random.randint(-12, 12)
                    moss_width = random.randint(12, 28)
                    moss_height = random.randint(3, 6)
                    
                    moss_base_color = (45, 95, 45)
                    pygame.draw.ellipse(surface, moss_base_color, 
                                       (moss_x - moss_width // 2, y - moss_height, 
                                        moss_width, moss_height + 2))
                    
                    for mdx in range(moss_width // 3):
                        individual_moss_x = moss_x - moss_width // 2 + mdx * 3 + random.randint(-1, 1)
                        individual_moss_h = random.randint(2, 5)
                        moss_tip_color = (65 + random.randint(-10, 10), 
                                         120 + random.randint(-15, 15), 
                                         55 + random.randint(-10, 10))
                        pygame.draw.line(surface, moss_tip_color,
                                        (individual_moss_x, y - 1),
                                        (individual_moss_x, y - 1 - individual_moss_h),
                                        2)
    
    @staticmethod
    def draw_background(
        surface: pygame.Surface,
        screen_width: int,
        screen_height: int,
        camera_x: int = 0,
        time_of_day: str = "day"
    ):
        if time_of_day == "day":
            sky_color_top = (80, 140, 210)
            sky_color_mid = (120, 170, 220)
            sky_color_bottom = (160, 195, 230)
            sun_color = (255, 245, 200)
            sun_glow = (255, 220, 150, 100)
        elif time_of_day == "sunset":
            sky_color_top = (60, 40, 90)
            sky_color_mid = (180, 80, 100)
            sky_color_bottom = (255, 160, 100)
            sun_color = (255, 150, 80)
            sun_glow = (255, 100, 50, 120)
        else:
            sky_color_top = (10, 10, 30)
            sky_color_mid = (20, 20, 50)
            sky_color_bottom = (30, 30, 60)
            sun_color = (200, 200, 220)
            sun_glow = (150, 150, 180, 80)
        
        for y in range(screen_height):
            ratio = y / screen_height
            if ratio < 0.33:
                mid_ratio = ratio / 0.33
                r = int(sky_color_top[0] + (sky_color_mid[0] - sky_color_top[0]) * mid_ratio)
                g = int(sky_color_top[1] + (sky_color_mid[1] - sky_color_top[1]) * mid_ratio)
                b = int(sky_color_top[2] + (sky_color_mid[2] - sky_color_top[2]) * mid_ratio)
            else:
                mid_ratio = (ratio - 0.33) / 0.67
                r = int(sky_color_mid[0] + (sky_color_bottom[0] - sky_color_mid[0]) * mid_ratio)
                g = int(sky_color_mid[1] + (sky_color_bottom[1] - sky_color_mid[1]) * mid_ratio)
                b = int(sky_color_mid[2] + (sky_color_bottom[2] - sky_color_mid[2]) * mid_ratio)
            pygame.draw.line(surface, (r, g, b), (0, y), (screen_width, y))
        
        if time_of_day != "night":
            sun_x = screen_width - 150 + math.sin(pygame.time.get_ticks() * 0.0001) * 20
            sun_y = 100 + math.cos(pygame.time.get_ticks() * 0.00005) * 10
            
            for glow_radius in range(120, 40, -15):
                alpha = int(30 * (1 - glow_radius / 120))
                glow_color = (sun_color[0], sun_color[1], sun_color[2], alpha)
                glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
                pygame.draw.circle(glow_surface, glow_color, (glow_radius, glow_radius), glow_radius)
                surface.blit(glow_surface, (sun_x - glow_radius, sun_y - glow_radius))
            
            pygame.draw.circle(surface, sun_color, (int(sun_x), int(sun_y)), 35)
            pygame.draw.circle(surface, (255, 255, 255, 150), (int(sun_x - 5), int(sun_y - 5)), 12)
        
        if time_of_day == "night":
            moon_x = screen_width - 200 + math.sin(pygame.time.get_ticks() * 0.00005) * 30
            moon_y = 80
            
            moon_surface = pygame.Surface((80, 80), pygame.SRCALPHA)
            pygame.draw.circle(moon_surface, (200, 200, 220), (40, 40), 30)
            pygame.draw.circle(moon_surface, (150, 150, 180, 100), (50, 35), 8)
            pygame.draw.circle(moon_surface, (150, 150, 180, 80), (35, 50), 6)
            pygame.draw.circle(moon_surface, (150, 150, 180, 60), (45, 45), 4)
            surface.blit(moon_surface, (int(moon_x) - 40, int(moon_y) - 40))
            
            for glow_radius in range(60, 30, -10):
                alpha = int(20 * (1 - glow_radius / 60))
                glow_color = (200, 200, 240, alpha)
                glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
                pygame.draw.circle(glow_surface, glow_color, (glow_radius, glow_radius), glow_radius)
                surface.blit(glow_surface, (int(moon_x) - glow_radius, int(moon_y) - glow_radius))
            
            for i in range(80):
                random.seed(i * 137)
                star_base_x = (i * 173) % screen_width
                star_base_y = (i * 89) % (screen_height // 2)
                star_x = (star_base_x - camera_x * 0.01) % screen_width
                
                twinkle_speed = random.uniform(0.002, 0.008)
                twinkle = math.sin(pygame.time.get_ticks() * twinkle_speed + i)
                
                brightness = int(150 + 105 * (0.5 + 0.5 * twinkle))
                star_color = (brightness, brightness, brightness)
                star_size = 1 if twinkle < 0 else 2
                
                pygame.draw.circle(surface, star_color, (int(star_x), int(star_base_y)), star_size)
                
                if random.random() > 0.92:
                    glare_size = star_size + 2
                    glare_alpha = int(100 * (0.5 + 0.5 * twinkle))
                    glare_surface = pygame.Surface((glare_size * 4, glare_size * 4), pygame.SRCALPHA)
                    pygame.draw.circle(glare_surface, (255, 255, 255, glare_alpha), 
                                      (glare_size * 2, glare_size * 2), glare_size)
                    surface.blit(glare_surface, (int(star_x) - glare_size * 2, int(star_base_y) - glare_size * 2))
        
        atmosphere_color = (100, 130, 160, 30) if time_of_day == "day" else \
                           (100, 60, 80, 40) if time_of_day == "sunset" else \
                           (30, 30, 50, 50)
        
        for layer in range(3):
            parallax = 0.05 + layer * 0.03
            mountain_points = []
            base_height = 120 + layer * 30
            height_variation = 60 + layer * 20
            
            for x in range(-100, screen_width + 100, 40):
                offset_x = (x + camera_x * parallax) % (screen_width + 200) - 100
                height = base_height + math.sin(offset_x * 0.008 + layer) * height_variation + \
                        math.sin(offset_x * 0.015 - layer * 0.5) * (height_variation // 2)
                mountain_points.append((x, screen_height - height))
            
            mountain_points.append((screen_width, screen_height))
            mountain_points.append((0, screen_height))
            
            if time_of_day == "day":
                mountain_color = (
                    100 + layer * 15,
                    120 + layer * 15,
                    140 + layer * 15,
                    255
                )
            elif time_of_day == "sunset":
                mountain_color = (
                    120 + layer * 20,
                    80 + layer * 10,
                    100 + layer * 15,
                    255
                )
            else:
                mountain_color = (
                    40 + layer * 10,
                    50 + layer * 10,
                    70 + layer * 10,
                    255
                )
            
            pygame.draw.polygon(surface, mountain_color[:3], mountain_points)
        
        near_mountain_points = []
        for x in range(-50, screen_width + 50, 25):
            offset_x = (x + camera_x * 0.2) % (screen_width + 100) - 50
            height = 90 + math.sin(offset_x * 0.012) * 50 + math.sin(offset_x * 0.028) * 25
            near_mountain_points.append((x, screen_height - height - 60))
        near_mountain_points.append((screen_width, screen_height))
        near_mountain_points.append((0, screen_height))
        
        if time_of_day == "day":
            pygame.draw.polygon(surface, (50, 90, 70), near_mountain_points)
            pygame.draw.polygon(surface, (70, 120, 90), 
                              [(x, y + 5) for x, y in near_mountain_points[:-2]] + 
                              near_mountain_points[-2:])
        elif time_of_day == "sunset":
            pygame.draw.polygon(surface, (70, 60, 50), near_mountain_points)
            pygame.draw.polygon(surface, (100, 80, 70), 
                              [(x, y + 5) for x, y in near_mountain_points[:-2]] + 
                              near_mountain_points[-2:])
        else:
            pygame.draw.polygon(surface, (25, 35, 45), near_mountain_points)
        
        if time_of_day == "day" or time_of_day == "sunset":
            hill_color = (40, 100, 50) if time_of_day == "day" else (60, 50, 40)
            
            for hill_idx in range(2):
                hill_points = []
                parallax = 0.15 + hill_idx * 0.08
                base_y = screen_height - 160 - hill_idx * 30
                
                for x in range(-30, screen_width + 30, 20):
                    offset_x = (x + camera_x * parallax) % (screen_width + 60) - 30
                    hill_height = 20 + math.sin(offset_x * 0.02 + hill_idx * 2) * 15 + \
                                 math.sin(offset_x * 0.035) * 10
                    hill_points.append((x, base_y - hill_height))
                
                hill_points.append((screen_width, screen_height))
                hill_points.append((0, screen_height))
                
                pygame.draw.polygon(surface, hill_color, hill_points)
        
        tree_base_color = (30, 75, 30) if time_of_day != "night" else (12, 25, 15)
        tree_dark_color = (20, 55, 20) if time_of_day != "night" else (8, 18, 10)
        trunk_base_color = (90, 60, 30) if time_of_day != "night" else (45, 32, 18)
        
        for tree_layer in range(3):
            tree_parallax = 0.25 + tree_layer * 0.1
            tree_density = 15 - tree_layer * 3
            tree_scale = 0.6 + tree_layer * 0.15
            base_tree_y = screen_height - 130 + tree_layer * 15
            
            for i in range(tree_density):
                tree_seed = i * 131 + tree_layer * 7
                random.seed(tree_seed)
                
                tree_x = (i * (screen_width // tree_density) + random.randint(-30, 30) - 
                         camera_x * tree_parallax) % (screen_width + 300) - 150
                
                tree_height = int((50 + (i % 4) * 15) * tree_scale)
                trunk_width = int(8 * tree_scale)
                
                trunk_x = tree_x
                trunk_height = int(tree_height * 0.45)
                
                pygame.draw.rect(surface, trunk_base_color, 
                                (trunk_x - trunk_width // 2, base_tree_y - trunk_height, 
                                 trunk_width, trunk_height))
                
                trunk_shade_color = (trunk_base_color[0] - 20, 
                                    trunk_base_color[1] - 15, 
                                    trunk_base_color[2] - 10)
                pygame.draw.rect(surface, trunk_shade_color,
                                (trunk_x - trunk_width // 2, base_tree_y - trunk_height,
                                 trunk_width // 3, trunk_height))
                
                crown_layers = 3 + tree_layer
                crown_start_y = base_tree_y - trunk_height
                
                for layer in range(crown_layers):
                    layer_y = crown_start_y - layer * int(18 * tree_scale)
                    layer_width = int((45 - layer * 12) * tree_scale)
                    layer_height = int((35 - layer * 5) * tree_scale)
                    
                    layer_width = max(layer_width, 8)
                    layer_height = max(layer_height, 5)
                    
                    current_color = tree_dark_color if layer % 2 == 0 else tree_base_color
                    if layer == crown_layers - 1:
                        current_color = (tree_base_color[0] + 10, 
                                        tree_base_color[1] + 20, 
                                        tree_base_color[2])
                    
                    pygame.draw.polygon(surface, current_color, [
                        (tree_x, layer_y - layer_height),
                        (tree_x - layer_width // 2, layer_y),
                        (tree_x + layer_width // 2, layer_y),
                    ])
                    
                    if layer_width > 10 and layer_height > 5:
                        highlight_color = (current_color[0] + 15, 
                                          current_color[1] + 20, 
                                          current_color[2] + 5, 
                                          100)
                        highlight_surface = pygame.Surface((layer_width, layer_height), pygame.SRCALPHA)
                        
                        hx1 = max(layer_width // 2 - 10, 2)
                        hx2 = min(layer_width // 2 + 5, layer_width - 2)
                        hy = layer_height // 2
                        
                        pygame.draw.polygon(highlight_surface, highlight_color, [
                            (layer_width // 2, 0),
                            (hx1, hy),
                            (hx2, hy),
                        ])
                        surface.blit(highlight_surface, (tree_x - layer_width // 2, layer_y - layer_height))
        
        if time_of_day == "day":
            bird_count = 3
            for bird_i in range(bird_count):
                bird_seed = bird_i * 251
                random.seed(bird_seed)
                
                base_speed = random.uniform(0.5, 1.5)
                bird_x = (pygame.time.get_ticks() * base_speed * 0.05 - camera_x * 0.01 + 
                         bird_i * 400) % (screen_width + 200) - 100
                bird_y = 60 + bird_i * 30 + math.sin(pygame.time.get_ticks() * 0.002 + bird_i) * 10
                
                wing_flap = math.sin(pygame.time.get_ticks() * 0.01 + bird_i)
                
                bird_color = (30, 30, 40)
                pygame.draw.ellipse(surface, bird_color, (bird_x - 4, bird_y - 2, 8, 5))
                
                wing_up = wing_flap > 0
                wing_y_offset = -6 if wing_up else 2
                pygame.draw.line(surface, bird_color,
                                (bird_x, bird_y),
                                (bird_x - 8, bird_y + wing_y_offset), 2)
                pygame.draw.line(surface, bird_color,
                                (bird_x, bird_y),
                                (bird_x + 8, bird_y + wing_y_offset), 2)
        
        if time_of_day == "day" or time_of_day == "sunset":
            cloud_base_color = (255, 255, 255) if time_of_day == "day" else (255, 200, 160)
            
            for cloud_i in range(7):
                cloud_seed = cloud_i * 317
                random.seed(cloud_seed)
                
                parallax = 0.02 + (cloud_i % 3) * 0.015
                base_speed = random.uniform(0.01, 0.03)
                
                cloud_x = (cloud_i * 250 + pygame.time.get_ticks() * base_speed - 
                          camera_x * parallax) % (screen_width + 500) - 250
                cloud_y = 30 + (cloud_i % 4) * 35
                
                cloud_scale = 0.8 + (cloud_i % 3) * 0.3
                alpha = 180 + (cloud_i % 2) * 40
                
                cloud_width = int(160 * cloud_scale)
                cloud_height = int(60 * cloud_scale)
                
                cloud_surface = pygame.Surface((cloud_width + 40, cloud_height + 20), pygame.SRCALPHA)
                
                main_color = (cloud_base_color[0], cloud_base_color[1], cloud_base_color[2], alpha)
                shadow_color = (cloud_base_color[0] - 20, 
                               cloud_base_color[1] - 20, 
                               cloud_base_color[2] - 10, 
                               alpha - 30)
                
                pygame.draw.ellipse(cloud_surface, shadow_color, 
                                   (30, 35, int(70 * cloud_scale), int(40 * cloud_scale)))
                pygame.draw.ellipse(cloud_surface, main_color,
                                   (15, 20, int(90 * cloud_scale), int(50 * cloud_scale)))
                pygame.draw.ellipse(cloud_surface, main_color,
                                   (50, 10, int(110 * cloud_scale), int(55 * cloud_scale)))
                pygame.draw.ellipse(cloud_surface, main_color,
                                   (90, 25, int(80 * cloud_scale), int(45 * cloud_scale)))
                pygame.draw.ellipse(cloud_surface, main_color,
                                   (120, 35, int(60 * cloud_scale), int(35 * cloud_scale)))
                
                highlight_color = (255, 255, 255, 80)
                pygame.draw.ellipse(cloud_surface, highlight_color,
                                   (60, 15, int(50 * cloud_scale), int(30 * cloud_scale)))
                pygame.draw.ellipse(cloud_surface, highlight_color,
                                   (100, 20, int(40 * cloud_scale), int(25 * cloud_scale)))
                
                surface.blit(cloud_surface, (cloud_x, cloud_y))
        
        if time_of_day != "night":
            ray_color = (255, 255, 200, 15)
            ray_surface = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
            
            sun_pos_x = screen_width - 150
            sun_pos_y = 100
            
            for ray_i in range(5):
                ray_angle = 30 + ray_i * 25
                ray_length = 400
                
                ray_points = [
                    (sun_pos_x, sun_pos_y),
                    (sun_pos_x + math.cos(math.radians(ray_angle)) * ray_length,
                     sun_pos_y + math.sin(math.radians(ray_angle)) * ray_length),
                    (sun_pos_x + math.cos(math.radians(ray_angle + 10)) * ray_length,
                     sun_pos_y + math.sin(math.radians(ray_angle + 10)) * ray_length),
                ]
                
                pygame.draw.polygon(ray_surface, ray_color, ray_points)
            
            surface.blit(ray_surface, (0, 0))
        
        fog_alpha = 10 if time_of_day == "day" else 20 if time_of_day == "sunset" else 30
        fog_color = (180, 200, 220, fog_alpha) if time_of_day == "day" else \
                    (150, 100, 80, fog_alpha) if time_of_day == "sunset" else \
                    (30, 30, 50, fog_alpha)
        
        fog_surface = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
        for fog_y in range(screen_height - 200, screen_height, 5):
            fog_ratio = (fog_y - (screen_height - 200)) / 200
            current_alpha = int(fog_alpha * fog_ratio)
            pygame.draw.line(fog_surface, 
                           (fog_color[0], fog_color[1], fog_color[2], current_alpha),
                           (0, fog_y), (screen_width, fog_y))
        surface.blit(fog_surface, (0, 0))

sprite_manager = SpriteManager()
