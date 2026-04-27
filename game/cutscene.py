import pygame
from typing import List, Dict, Any, Optional
from config.settings import WHITE, BLACK, GRAY, DARK_GRAY
from game.font_manager import font_manager
from data.database import Database

class CutsceneManager:
    def __init__(self, db: Database):
        self.db = db
        self.current_chapter = None
        self.current_scene_index = 0
        self.cutscenes: List[Dict[str, Any]] = []
        self.is_playing = False
        self.is_finished = False
        
        self.dialogue_text = ""
        self.displayed_text = ""
        self.text_index = 0
        self.text_speed = 2
        self.text_timer = 0
        self.is_typing = False
        
        self.speaker_name = ""
        self.background_image = None
        self.character_image = None
        
        self.font_large = font_manager.get_font(48)
        self.font_medium = font_manager.get_font(32)
        self.font_small = font_manager.get_font(24)
    
    def start_chapter(self, chapter_id: int = 1):
        self.current_chapter = chapter_id
        self.cutscenes = self.db.get_cutscenes_by_chapter(chapter_id)
        self.current_scene_index = 0
        self.is_playing = True
        self.is_finished = False
        
        if self.cutscenes:
            self._load_scene(self.cutscenes[0])
    
    def start_specific_scenes(self, scenes: List[Dict[str, Any]]):
        self.cutscenes = scenes
        self.current_scene_index = 0
        self.is_playing = True
        self.is_finished = False
        
        if self.cutscenes:
            self._load_scene(self.cutscenes[0])
        else:
            self.is_playing = False
            self.is_finished = True
    
    def _load_scene(self, scene_data: Dict[str, Any]):
        self.speaker_name = scene_data.get('speaker_name', '') or ''
        dialogue_text = scene_data.get('dialogue_text', '')
        self.dialogue_text = dialogue_text if dialogue_text is not None else ''
        self.background_image = scene_data.get('background_image')
        self.character_image = scene_data.get('character_image')
        
        self.displayed_text = ""
        self.text_index = 0
        self.is_typing = True
        
        if not self.dialogue_text:
            self.is_typing = False
    
    def handle_event(self, event):
        if not self.is_playing:
            return
        
        if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
            if self.is_typing:
                self.displayed_text = self.dialogue_text if self.dialogue_text is not None else ''
                self.is_typing = False
            else:
                self._next_scene()
    
    def update(self):
        if not self.is_playing:
            return
        
        if self.dialogue_text is None:
            self.dialogue_text = ''
        
        if self.is_typing and self.dialogue_text and self.text_index < len(self.dialogue_text):
            self.text_timer += 1
            if self.text_timer >= self.text_speed:
                self.text_timer = 0
                self.displayed_text += self.dialogue_text[self.text_index]
                self.text_index += 1
        
        if self.dialogue_text and self.text_index >= len(self.dialogue_text):
            self.is_typing = False
    
    def _next_scene(self):
        self.current_scene_index += 1
        
        if self.current_scene_index < len(self.cutscenes):
            self._load_scene(self.cutscenes[self.current_scene_index])
        else:
            self.is_playing = False
            self.is_finished = True
    
    def skip(self):
        self.is_playing = False
        self.is_finished = True
    
    def draw(self, surface, screen_width: int = 1280, screen_height: int = 720):
        if not self.is_playing:
            return
        
        surface.fill((20, 20, 40))
        
        if self.speaker_name:
            name_box_x = 80
            name_box_y = screen_height - 220
            name_box_width = 180
            name_box_height = 40
            
            pygame.draw.rect(surface, DARK_GRAY, (name_box_x, name_box_y, name_box_width, name_box_height))
            pygame.draw.rect(surface, (255, 215, 0), (name_box_x, name_box_y, name_box_width, name_box_height), 2)
            
            name_surface = self.font_medium.render(self.speaker_name, True, (255, 215, 0))
            name_rect = name_surface.get_rect(center=(name_box_x + name_box_width // 2, name_box_y + name_box_height // 2))
            surface.blit(name_surface, name_rect)
        
        dialogue_box_x = 80
        dialogue_box_y = screen_height - 170
        dialogue_box_width = screen_width - 160
        dialogue_box_height = 150
        
        overlay = pygame.Surface((dialogue_box_width, dialogue_box_height))
        overlay.set_alpha(230)
        overlay.fill((20, 20, 40))
        surface.blit(overlay, (dialogue_box_x, dialogue_box_y))
        
        pygame.draw.rect(surface, (100, 100, 150), (dialogue_box_x, dialogue_box_y, dialogue_box_width, dialogue_box_height), 2)
        
        text_padding = 20
        max_width = dialogue_box_width - text_padding * 2
        lines = self._wrap_text(self.displayed_text, max_width)
        
        max_lines = 4
        if len(lines) > max_lines:
            lines = lines[-max_lines:]
        
        line_height = 32
        total_text_height = len(lines) * line_height
        start_y = dialogue_box_y + (dialogue_box_height - total_text_height) // 2
        
        for i, line in enumerate(lines):
            text_surface = self.font_small.render(line, True, WHITE)
            y = start_y + i * line_height
            surface.blit(text_surface, (dialogue_box_x + text_padding, y))
        
        if not self.is_typing:
            blink_timer = pygame.time.get_ticks() // 500
            if blink_timer % 2 == 0:
                indicator_text = "点击继续..."
                indicator_surface = self.font_small.render(indicator_text, True, (200, 200, 200))
                indicator_rect = indicator_surface.get_rect(
                    bottomright=(dialogue_box_x + dialogue_box_width - 20, dialogue_box_y + dialogue_box_height - 10)
                )
                surface.blit(indicator_surface, indicator_rect)
    
    def _wrap_text(self, text: str, max_width: int) -> List[str]:
        if not text:
            return []
        
        words = text.split(' ')
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + (" " if current_line else "") + word
            test_surface = self.font_small.render(test_line, True, WHITE)
            
            if test_surface.get_width() <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        
        if current_line:
            lines.append(current_line)
        
        return lines
