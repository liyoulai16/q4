from abc import ABC, abstractmethod
from typing import Dict, Type, Optional
import pygame
from config.settings import GameState

class Scene(ABC):
    def __init__(self, game):
        self.game = game
        self.next_scene: Optional[str] = None
    
    @abstractmethod
    def handle_events(self, events):
        pass
    
    @abstractmethod
    def update(self, dt):
        pass
    
    @abstractmethod
    def draw(self, surface):
        pass
    
    def switch_to_scene(self, scene_name: str):
        self.next_scene = scene_name

class SceneManager:
    def __init__(self, game):
        self.game = game
        self.scenes: Dict[str, Scene] = {}
        self.current_scene: Optional[Scene] = None
        self.scene_history: list = []
    
    def register_scene(self, scene_name: str, scene_class: Type[Scene]):
        self.scenes[scene_name] = scene_class
    
    def switch_to(self, scene_name: str, save_history: bool = True):
        if self.current_scene and save_history:
            self.scene_history.append(type(self.current_scene).__name__)
        
        if scene_name in self.scenes:
            self.current_scene = self.scenes[scene_name](self.game)
            self.current_scene.next_scene = None
        else:
            raise ValueError(f"Scene '{scene_name}' not registered")
    
    def go_back(self):
        if self.scene_history:
            previous_scene = self.scene_history.pop()
            self.switch_to(previous_scene, save_history=False)
    
    def handle_events(self, events):
        if self.current_scene:
            self.current_scene.handle_events(events)
    
    def update(self, dt):
        if self.current_scene:
            self.current_scene.update(dt)
            if self.current_scene.next_scene:
                self.switch_to(self.current_scene.next_scene)
    
    def draw(self, surface):
        if self.current_scene:
            self.current_scene.draw(surface)
