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
        hair_color = (80, 50, 30)
        armor_color = (70, 130, 180)
        armor_dark = (50, 100, 150)
        armor_light = (100, 180, 220)
        
        if is_hurt:
            skin_color = (255, 150, 150)
            armor_color = (150, 70, 70)
        
        left_leg_x = x + width * 0.25
        right_leg_x = x + width * 0.45
        
        if is_jumping:
            left_leg_x -= 3
            right_leg_x += 3
            leg_height *= 0.8
        
        pygame.draw.rect(surface, armor_dark, (left_leg_x, leg_y, leg_width, leg_height))
        pygame.draw.rect(surface, armor_dark, (right_leg_x, leg_y, leg_width, leg_height))
        pygame.draw.rect(surface, armor_color, (left_leg_x + 2, leg_y + 2, leg_width - 4, leg_height * 0.7))
        pygame.draw.rect(surface, armor_color, (right_leg_x + 2, leg_y + 2, leg_width - 4, leg_height * 0.7))
        
        pygame.draw.ellipse(surface, armor_color, (body_x, body_y, body_width, body_height))
        pygame.draw.ellipse(surface, armor_dark, (body_x, body_y + body_height * 0.3, body_width, body_height * 0.4))
        
        belt_y = body_y + body_height * 0.65
        pygame.draw.rect(surface, (139, 69, 19), (body_x, belt_y, body_width, 8))
        pygame.draw.rect(surface, (218, 165, 32), (body_x + body_width * 0.4, belt_y - 2, body_width * 0.2, 12))
        
        pygame.draw.circle(surface, skin_color, (int(head_x), int(head_y)), int(head_radius))
        
        hair_points = [
            (head_x - head_radius, head_y),
            (head_x - head_radius * 0.8, head_y - head_radius * 0.8),
            (head_x, head_y - head_radius * 1.2),
            (head_x + head_radius * 0.8, head_y - head_radius * 0.8),
            (head_x + head_radius, head_y),
        ]
        pygame.draw.polygon(surface, hair_color, hair_points)
        
        eye_y = head_y - head_radius * 0.1
        eye_offset = head_radius * 0.3
        
        if facing_right:
            left_eye_x = head_x - eye_offset * 0.6
            right_eye_x = head_x + eye_offset * 0.6
        else:
            left_eye_x = head_x - eye_offset * 0.4
            right_eye_x = head_x + eye_offset * 0.8
        
        pygame.draw.circle(surface, (30, 30, 60), (int(left_eye_x), int(eye_y)), 3)
        pygame.draw.circle(surface, (30, 30, 60), (int(right_eye_x), int(eye_y)), 3)
        pygame.draw.circle(surface, (255, 255, 255), (int(left_eye_x - 1), int(eye_y - 1)), 1)
        pygame.draw.circle(surface, (255, 255, 255), (int(right_eye_x - 1), int(eye_y - 1)), 1)
        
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
        
        pygame.draw.ellipse(surface, armor_color, (left_arm_x, arm_y, arm_width, arm_height))
        pygame.draw.ellipse(surface, armor_color, (right_arm_x, arm_y, arm_width, arm_height))
        
        hand_color = skin_color
        left_hand_x = left_arm_x + arm_width * 0.2
        right_hand_x = right_arm_x + arm_width * 0.2
        hand_y = arm_y + arm_height * 0.8
        
        pygame.draw.circle(surface, hand_color, (int(left_hand_x), int(hand_y)), 5)
        pygame.draw.circle(surface, hand_color, (int(right_hand_x), int(hand_y)), 5)
        
        if is_attacking:
            sword_length = 50
            sword_width = 6
            
            if facing_right:
                sword_x = right_hand_x + 10
                sword_y = hand_y - sword_length
                sword_points = [
                    (sword_x, sword_y),
                    (sword_x + sword_width, sword_y),
                    (sword_x + sword_width, sword_y + sword_length * 0.8),
                    (sword_x + sword_width + 8, sword_y + sword_length * 0.85),
                    (sword_x + sword_width, sword_y + sword_length * 0.9),
                    (sword_x + sword_width, sword_y + sword_length),
                    (sword_x, sword_y + sword_length),
                    (sword_x, sword_y + sword_length * 0.9),
                    (sword_x - 8, sword_y + sword_length * 0.85),
                    (sword_x, sword_y + sword_length * 0.8),
                ]
            else:
                sword_x = left_hand_x - 10
                sword_y = hand_y - sword_length
                sword_points = [
                    (sword_x, sword_y),
                    (sword_x - sword_width, sword_y),
                    (sword_x - sword_width, sword_y + sword_length * 0.8),
                    (sword_x - sword_width - 8, sword_y + sword_length * 0.85),
                    (sword_x - sword_width, sword_y + sword_length * 0.9),
                    (sword_x - sword_width, sword_y + sword_length),
                    (sword_x, sword_y + sword_length),
                    (sword_x, sword_y + sword_length * 0.9),
                    (sword_x + 8, sword_y + sword_length * 0.85),
                    (sword_x, sword_y + sword_length * 0.8),
                ]
            
            pygame.draw.polygon(surface, (192, 192, 192), sword_points)
            pygame.draw.polygon(surface, (255, 255, 255), [
                (sword_x + (-sword_width if not facing_right else 0), sword_y + 5),
                (sword_x + (-sword_width if not facing_right else sword_width), sword_y + 5),
                (sword_x + (-sword_width if not facing_right else sword_width), sword_y + 20),
                (sword_x + (-sword_width if not facing_right else 0), sword_y + 20),
            ])
            
            glow_surface = pygame.Surface((100, 100), pygame.SRCALPHA)
            glow_alpha = int(100 * (1 - attack_frame / 20.0)) if attack_frame < 20 else 0
            pygame.draw.circle(glow_surface, (255, 200, 100, glow_alpha), (50, 50), 30)
            surface.blit(glow_surface, (right_hand_x - 40, hand_y - 60))
    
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
        armor_color = (100, 60, 60)
        eye_color = (255, 50, 50)
        
        left_leg_x = x + width * 0.25
        right_leg_x = x + width * 0.5
        
        pygame.draw.rect(surface, (80, 50, 50), (left_leg_x, leg_y, leg_width, leg_height))
        pygame.draw.rect(surface, (80, 50, 50), (right_leg_x, leg_y, leg_width, leg_height))
        
        pygame.draw.ellipse(surface, armor_color, (body_x, body_y, body_width, body_height))
        pygame.draw.ellipse(surface, (70, 40, 40), (body_x + 5, body_y + 5, body_width - 10, body_height * 0.4))
        
        pygame.draw.circle(surface, skin_color, (int(head_x), int(head_y)), int(head_radius))
        
        horn_points = [
            (head_x - head_radius * 0.3, head_y - head_radius * 0.5),
            (head_x - head_radius * 0.6, head_y - head_radius * 1.3),
            (head_x - head_radius * 0.1, head_y - head_radius * 0.7),
        ]
        pygame.draw.polygon(surface, (60, 40, 40), horn_points)
        
        horn_points = [
            (head_x + head_radius * 0.3, head_y - head_radius * 0.5),
            (head_x + head_radius * 0.6, head_y - head_radius * 1.3),
            (head_x + head_radius * 0.1, head_y - head_radius * 0.7),
        ]
        pygame.draw.polygon(surface, (60, 40, 40), horn_points)
        
        eye_y = head_y - head_radius * 0.05
        eye_offset = head_radius * 0.35
        
        pygame.draw.circle(surface, eye_color, (int(head_x - eye_offset), int(eye_y)), 4)
        pygame.draw.circle(surface, eye_color, (int(head_x + eye_offset), int(eye_y)), 4)
        pygame.draw.circle(surface, (255, 0, 0), (int(head_x - eye_offset), int(eye_y)), 2)
        pygame.draw.circle(surface, (255, 0, 0), (int(head_x + eye_offset), int(eye_y)), 2)
        
        mouth_y = head_y + head_radius * 0.3
        pygame.draw.arc(surface, (50, 20, 20), 
                        (head_x - head_radius * 0.4, mouth_y - 5, head_radius * 0.8, 15),
                        math.pi, 0, 2)
        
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
        
        pygame.draw.ellipse(surface, skin_color, (left_arm_x, arm_y, arm_width, arm_height))
        pygame.draw.ellipse(surface, skin_color, (right_arm_x, arm_y, arm_width, arm_height))
    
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
            pygame.draw.rect(surface, (60, 40, 20), (x, y, width, height))
            
            grass_height = min(15, height // 3)
            pygame.draw.rect(surface, (34, 139, 34), (x, y, width, grass_height))
            
            for i in range(0, width, 20):
                if random.random() > 0.3:
                    grass_x = x + i + random.randint(-5, 5)
                    grass_h = random.randint(8, 15)
                    pygame.draw.line(surface, (50, 160, 50), 
                                   (grass_x, y), (grass_x, y - grass_h), 2)
                    
                    if random.random() > 0.8:
                        flower_x = grass_x
                        flower_y = y - grass_h - 3
                        flower_color = random.choice([(255, 100, 100), (100, 100, 255), (255, 255, 100), (255, 150, 200)])
                        pygame.draw.circle(surface, flower_color, (flower_x, flower_y), 3)
        else:
            pygame.draw.rect(surface, (100, 80, 60), (x, y, width, height))
            
            pygame.draw.rect(surface, (80, 60, 40), (x, y, width, 3))
            
            pygame.draw.line(surface, (120, 100, 80), (x, y + height // 3), (x + width, y + height // 3), 1)
            pygame.draw.line(surface, (70, 50, 30), (x, y + height * 2 // 3), (x + width, y + height * 2 // 3), 1)
            
            for i in range(0, width, 50):
                if random.random() > 0.5:
                    moss_x = x + i + random.randint(-20, 20)
                    moss_w = random.randint(15, 30)
                    pygame.draw.ellipse(surface, (50, 100, 50), 
                                       (moss_x, y - 2, moss_w, 5))
    
    @staticmethod
    def draw_background(
        surface: pygame.Surface,
        screen_width: int,
        screen_height: int,
        camera_x: int = 0,
        time_of_day: str = "day"
    ):
        if time_of_day == "day":
            sky_color_top = (100, 150, 200)
            sky_color_bottom = (180, 200, 220)
        elif time_of_day == "sunset":
            sky_color_top = (80, 60, 100)
            sky_color_bottom = (255, 150, 100)
        else:
            sky_color_top = (20, 20, 40)
            sky_color_bottom = (40, 40, 60)
        
        for y in range(screen_height):
            ratio = y / screen_height
            r = int(sky_color_top[0] + (sky_color_bottom[0] - sky_color_top[0]) * ratio)
            g = int(sky_color_top[1] + (sky_color_bottom[1] - sky_color_top[1]) * ratio)
            b = int(sky_color_top[2] + (sky_color_bottom[2] - sky_color_top[2]) * ratio)
            pygame.draw.line(surface, (r, g, b), (0, y), (screen_width, y))
        
        if time_of_day == "night":
            for i in range(50):
                star_x = (i * 137 + camera_x * 0.02) % screen_width
                star_y = (i * 73) % (screen_height // 2)
                twinkle = (pygame.time.get_ticks() // 500 + i) % 2 == 0
                if twinkle:
                    pygame.draw.circle(surface, (255, 255, 255), (int(star_x), int(star_y)), 1)
                else:
                    pygame.draw.circle(surface, (200, 200, 220), (int(star_x), int(star_y)), 2)
        
        far_mountain_points = []
        for x in range(-100, screen_width + 100, 50):
            offset_x = (x + camera_x * 0.1) % (screen_width + 200) - 100
            height = 150 + math.sin(offset_x * 0.01) * 80 + math.sin(offset_x * 0.02) * 40
            far_mountain_points.append((x, screen_height - height))
        far_mountain_points.append((screen_width, screen_height))
        far_mountain_points.append((0, screen_height))
        
        if time_of_day == "day":
            pygame.draw.polygon(surface, (100, 120, 140), far_mountain_points)
        elif time_of_day == "sunset":
            pygame.draw.polygon(surface, (120, 80, 100), far_mountain_points)
        else:
            pygame.draw.polygon(surface, (40, 50, 70), far_mountain_points)
        
        near_mountain_points = []
        for x in range(-50, screen_width + 50, 30):
            offset_x = (x + camera_x * 0.2) % (screen_width + 100) - 50
            height = 100 + math.sin(offset_x * 0.015) * 60 + math.sin(offset_x * 0.03) * 30
            near_mountain_points.append((x, screen_height - height - 50))
        near_mountain_points.append((screen_width, screen_height))
        near_mountain_points.append((0, screen_height))
        
        if time_of_day == "day":
            pygame.draw.polygon(surface, (60, 100, 80), near_mountain_points)
        elif time_of_day == "sunset":
            pygame.draw.polygon(surface, (80, 70, 60), near_mountain_points)
        else:
            pygame.draw.polygon(surface, (30, 40, 50), near_mountain_points)
        
        tree_color = (34, 85, 34) if time_of_day != "night" else (15, 30, 20)
        trunk_color = (101, 67, 33) if time_of_day != "night" else (50, 35, 20)
        
        for i in range(20):
            tree_x = (i * 150 - camera_x * 0.3) % (screen_width + 300) - 150
            tree_base_y = screen_height - 120
            tree_height = 60 + (i % 3) * 20
            
            pygame.draw.rect(surface, trunk_color, (tree_x - 5, tree_base_y - tree_height // 2, 10, tree_height // 2))
            
            for j in range(3):
                layer_y = tree_base_y - tree_height // 3 - j * 25
                layer_width = 40 - j * 10
                pygame.draw.polygon(surface, tree_color, [
                    (tree_x, layer_y - 30),
                    (tree_x - layer_width // 2, layer_y),
                    (tree_x + layer_width // 2, layer_y),
                ])
        
        if time_of_day == "day" or time_of_day == "sunset":
            cloud_color = (255, 255, 255, 200) if time_of_day == "day" else (255, 200, 150, 180)
            for i in range(5):
                cloud_x = (i * 300 + pygame.time.get_ticks() // 100 - camera_x * 0.05) % (screen_width + 400) - 200
                cloud_y = 50 + (i % 3) * 40
                
                cloud_surface = pygame.Surface((200, 80), pygame.SRCALPHA)
                pygame.draw.ellipse(cloud_surface, cloud_color, (20, 20, 80, 50))
                pygame.draw.ellipse(cloud_surface, cloud_color, (50, 10, 100, 60))
                pygame.draw.ellipse(cloud_surface, cloud_color, (100, 25, 80, 45))
                
                surface.blit(cloud_surface, (cloud_x, cloud_y))

sprite_manager = SpriteManager()
