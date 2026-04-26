import pygame
from typing import Optional
import sys
import os

class FontManager:
    _instance: Optional['FontManager'] = None
    
    CHINESE_FONTS = [
        'msyh.ttc',
        'msyh',
        'simhei.ttf',
        'simhei',
        'simsun.ttc',
        'simsun',
        'simkai.ttf',
        'simkai',
        'mingliu.ttc',
        'mingliu',
        'STHeiti Light.ttc',
        'PingFang.ttc',
    ]
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._font_cache = {}
        self._default_font_path = None
        self._find_chinese_font()
    
    def _find_chinese_font(self):
        for font_name in self.CHINESE_FONTS:
            try:
                if os.path.exists(font_name):
                    self._default_font_path = font_name
                    return
                
                font_path = pygame.font.match_font(font_name)
                if font_path:
                    self._default_font_path = font_path
                    return
            except:
                continue
        
        if sys.platform == 'win32':
            windows_fonts = [
                'C:\\Windows\\Fonts\\msyh.ttc',
                'C:\\Windows\\Fonts\\simhei.ttf',
                'C:\\Windows\\Fonts\\simsun.ttc',
                'C:\\Windows\\Fonts\\simkai.ttf',
            ]
            for font_path in windows_fonts:
                if os.path.exists(font_path):
                    self._default_font_path = font_path
                    return
        
        self._default_font_path = None
        print("警告: 未找到支持中文的字体，中文可能无法正确显示")
    
    def get_font(self, size: int, bold: bool = False, italic: bool = False) -> pygame.font.Font:
        cache_key = (size, bold, italic)
        
        if cache_key in self._font_cache:
            return self._font_cache[cache_key]
        
        try:
            if self._default_font_path:
                font = pygame.font.Font(self._default_font_path, size)
                font.set_bold(bold)
                font.set_italic(italic)
                self._font_cache[cache_key] = font
                return font
        except Exception as e:
            print(f"加载字体失败: {e}")
        
        try:
            font = pygame.font.SysFont('microsoftyahei,microsoft yahei,simhei,simsun', size, bold, italic)
            self._font_cache[cache_key] = font
            return font
        except:
            pass
        
        try:
            font = pygame.font.Font(None, size)
            self._font_cache[cache_key] = font
            return font
        except:
            font = pygame.font.SysFont(None, size)
            self._font_cache[cache_key] = font
            return font
    
    def get_font_large(self) -> pygame.font.Font:
        return self.get_font(48)
    
    def get_font_medium(self) -> pygame.font.Font:
        return self.get_font(32)
    
    def get_font_small(self) -> pygame.font.Font:
        return self.get_font(24)
    
    def get_font_tiny(self) -> pygame.font.Font:
        return self.get_font(18)
    
    def get_font_title(self) -> pygame.font.Font:
        return self.get_font(72)
    
    def get_font_subtitle(self) -> pygame.font.Font:
        return self.get_font(48)
    
    def get_font_menu(self) -> pygame.font.Font:
        return self.get_font(36)

font_manager = FontManager()

def get_font(size: int) -> pygame.font.Font:
    return font_manager.get_font(size)
