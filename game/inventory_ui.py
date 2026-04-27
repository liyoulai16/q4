import pygame
from typing import Dict, Any, Optional, List, Tuple, Callable
from config.settings import WHITE, BLACK, GRAY, DARK_GRAY, LIGHT_GRAY, GOLD, RED, GREEN, BLUE
from game.font_manager import font_manager
from game.items import (
    Item, Equipment, Consumable, Inventory, InventoryItem,
    EquipmentManager, Storage, DropManager, RARITY_COLORS, SLOT_NAMES
)

class ItemSlot:
    def __init__(self, x: int, y: int, size: int, index: int = 0):
        self.x = x
        self.y = y
        self.size = size
        self.index = index
        self.item: Optional[InventoryItem] = None
        self.hovered = False
        self.selected = False
        self.is_equipment_slot = False
        self.equipment_slot_type: str = ""
    
    def set_item(self, item: Optional[InventoryItem]):
        self.item = item
    
    def draw(self, surface):
        border_color = WHITE
        if self.hovered:
            border_color = GOLD
        elif self.selected:
            border_color = (255, 200, 100)
        
        bg_color = DARK_GRAY
        if self.is_equipment_slot and self.item is None:
            bg_color = (40, 40, 50)
        
        pygame.draw.rect(surface, bg_color, (self.x, self.y, self.size, self.size))
        pygame.draw.rect(surface, border_color, (self.x, self.y, self.size, self.size), 2)
        
        if self.is_equipment_slot and self.item is None:
            slot_name = SLOT_NAMES.get(self.equipment_slot_type, "")
            if slot_name:
                font = font_manager.get_font(14)
                text_surface = font.render(slot_name, True, (80, 80, 100))
                text_rect = text_surface.get_rect(center=(self.x + self.size // 2, self.y + self.size // 2))
                surface.blit(text_surface, text_rect)
        
        if self.item:
            item = self.item.item
            rarity_color = item.rarity_color
            
            inner_margin = 2
            pygame.draw.rect(surface, rarity_color, 
                           (self.x + inner_margin, self.y + inner_margin, 
                            self.size - inner_margin * 2, self.size - inner_margin * 2), 1)
            
            self._draw_item_icon(surface, item)
            
            if item.stackable and self.item.quantity > 1:
                font = font_manager.get_font(14)
                qty_text = str(self.item.quantity)
                text_surface = font.render(qty_text, True, WHITE)
                text_rect = text_surface.get_rect(bottomright=(self.x + self.size - 4, self.y + self.size - 4))
                surface.blit(text_surface, text_rect)
    
    def _draw_item_icon(self, surface, item: Item):
        cx = self.x + self.size // 2
        cy = self.y + self.size // 2
        size = self.size
        
        if isinstance(item, Equipment):
            self._draw_equipment_icon(surface, item, cx, cy, size)
        elif isinstance(item, Consumable):
            self._draw_consumable_icon(surface, item, cx, cy, size)
        else:
            self._draw_material_icon(surface, item, cx, cy, size)
    
    def _draw_equipment_icon(self, surface, item: Equipment, cx: int, cy: int, size: int):
        slot_type = item.slot_type
        base_color = self._get_slot_base_color(slot_type)
        highlight_color = (min(255, base_color[0] + 40), 
                           min(255, base_color[1] + 40), 
                           min(255, base_color[2] + 40))
        shadow_color = (max(0, base_color[0] - 40), 
                        max(0, base_color[1] - 40), 
                        max(0, base_color[2] - 40))
        
        if slot_type == 'weapon':
            self._draw_sword_icon(surface, cx, cy, size, base_color, highlight_color, shadow_color)
        elif slot_type == 'armor':
            self._draw_armor_icon(surface, cx, cy, size, base_color, highlight_color, shadow_color)
        elif slot_type == 'helmet':
            self._draw_helmet_icon(surface, cx, cy, size, base_color, highlight_color, shadow_color)
        elif slot_type == 'boots':
            self._draw_boots_icon(surface, cx, cy, size, base_color, highlight_color, shadow_color)
        elif slot_type in ['accessory1', 'accessory2', 'accessory']:
            self._draw_accessory_icon(surface, cx, cy, size, base_color, highlight_color, shadow_color)
    
    def _draw_sword_icon(self, surface, cx: int, cy: int, size: int, base_color, highlight_color, shadow_color):
        s = size // 6
        
        blade_points = [
            (cx, cy - s * 3),
            (cx + s // 2, cy),
            (cx - s // 2, cy),
        ]
        pygame.draw.polygon(surface, highlight_color, blade_points)
        pygame.draw.polygon(surface, base_color, blade_points, 2)
        
        pygame.draw.line(surface, shadow_color, 
                        (cx - s // 3, cy - s * 2), 
                        (cx + s // 3, cy - s * 2), 2)
        
        pygame.draw.rect(surface, base_color, (cx - s * 2, cy, s * 4, s // 2))
        pygame.draw.rect(surface, highlight_color, (cx - s * 2 + 1, cy + 1, s * 4 - 2, s // 2 - 2))
        
        pygame.draw.rect(surface, shadow_color, (cx - s // 2, cy + s // 2, s, s * 2))
        pygame.draw.rect(surface, base_color, (cx - s // 2 + 1, cy + s // 2 + 1, s - 2, s * 2 - 2))
    
    def _draw_armor_icon(self, surface, cx: int, cy: int, size: int, base_color, highlight_color, shadow_color):
        s = size // 6
        
        pygame.draw.rect(surface, base_color, (cx - s * 2, cy - s, s * 4, s * 3))
        pygame.draw.rect(surface, highlight_color, (cx - s * 2 + 1, cy - s + 1, s * 4 - 2, s * 3 - 2))
        
        pygame.draw.rect(surface, shadow_color, (cx - s // 2, cy - s, s, s // 2))
        
        pygame.draw.line(surface, highlight_color, (cx - s * 2, cy + s), (cx + s * 2, cy + s), 2)
        pygame.draw.line(surface, shadow_color, (cx, cy), (cx, cy + s * 2), 2)
        
        pygame.draw.rect(surface, highlight_color, (cx - s * 2 - s // 2, cy - s // 2, s // 2, s * 2))
        pygame.draw.rect(surface, highlight_color, (cx + s * 2, cy - s // 2, s // 2, s * 2))
    
    def _draw_helmet_icon(self, surface, cx: int, cy: int, size: int, base_color, highlight_color, shadow_color):
        s = size // 6
        
        pygame.draw.ellipse(surface, base_color, (cx - s * 2, cy - s, s * 4, s * 3))
        pygame.draw.ellipse(surface, highlight_color, (cx - s * 2 + 1, cy - s + 1, s * 4 - 2, s * 3 - 2))
        
        pygame.draw.arc(surface, highlight_color, (cx - s * 2, cy - s * 2, s * 4, s * 3), 
                       3.14 * 0.2, 3.14 * 0.8, 2)
        
        pygame.draw.rect(surface, shadow_color, (cx - s, cy + s // 2, s * 2, s))
        
        pygame.draw.circle(surface, highlight_color, (cx - s, cy), s // 2)
        pygame.draw.circle(surface, highlight_color, (cx + s, cy), s // 2)
    
    def _draw_boots_icon(self, surface, cx: int, cy: int, size: int, base_color, highlight_color, shadow_color):
        s = size // 7
        
        pygame.draw.rect(surface, base_color, (cx - s * 2, cy - s, s * 4, s * 2))
        pygame.draw.rect(surface, highlight_color, (cx - s * 2 + 1, cy - s + 1, s * 4 - 2, s * 2 - 2))
        
        pygame.draw.ellipse(surface, base_color, (cx - s * 2 - s // 2, cy + s, s * 2, s))
        pygame.draw.ellipse(surface, base_color, (cx + s // 2, cy + s, s * 2, s))
        
        pygame.draw.ellipse(surface, highlight_color, (cx - s * 2 - s // 2 + 1, cy + s + 1, s * 2 - 2, s - 2))
        pygame.draw.ellipse(surface, highlight_color, (cx + s // 2 + 1, cy + s + 1, s * 2 - 2, s - 2))
        
        pygame.draw.line(surface, shadow_color, (cx - s, cy - s), (cx - s, cy + s), 1)
        pygame.draw.line(surface, shadow_color, (cx + s, cy - s), (cx + s, cy + s), 1)
    
    def _draw_accessory_icon(self, surface, cx: int, cy: int, size: int, base_color, highlight_color, shadow_color):
        s = size // 6
        
        pygame.draw.circle(surface, base_color, (cx, cy), s * 2)
        pygame.draw.circle(surface, highlight_color, (cx, cy), s * 2 - 1)
        
        pygame.draw.circle(surface, shadow_color, (cx, cy), s * 3 // 2)
        pygame.draw.circle(surface, base_color, (cx, cy), s * 3 // 2 - 1)
        
        pygame.draw.circle(surface, highlight_color, (cx, cy), s)
        pygame.draw.circle(surface, (255, 255, 220), (cx - s // 2, cy - s // 2), s // 3)
        
        pygame.draw.circle(surface, highlight_color, (cx - s, cy - s), s // 2)
        pygame.draw.circle(surface, highlight_color, (cx + s, cy - s), s // 2)
    
    def _draw_consumable_icon(self, surface, item: Consumable, cx: int, cy: int, size: int):
        effect_type = item.effect_type.lower()
        s = size // 6
        
        if effect_type == 'heal_hp':
            base_color = (200, 60, 60)
            liquid_color = (220, 80, 80)
            label_color = (255, 100, 100)
        elif effect_type == 'restore_mp':
            base_color = (60, 60, 200)
            liquid_color = (80, 80, 220)
            label_color = (100, 100, 255)
        else:
            base_color = (60, 200, 60)
            liquid_color = (80, 220, 80)
            label_color = (100, 255, 100)
        
        highlight_color = (min(255, base_color[0] + 40), 
                           min(255, base_color[1] + 40), 
                           min(255, base_color[2] + 40))
        
        pygame.draw.rect(surface, (140, 120, 80), (cx - s // 2, cy - s * 3, s, s))
        pygame.draw.rect(surface, (160, 140, 100), (cx - s // 2 + 1, cy - s * 3 + 1, s - 2, s - 2))
        
        pygame.draw.rect(surface, (80, 60, 40), (cx - s, cy - s * 2, s * 2, s // 2))
        
        pygame.draw.ellipse(surface, (60, 60, 70), (cx - s * 2, cy - s * 2, s * 4, s * 5))
        pygame.draw.ellipse(surface, base_color, (cx - s * 2 + 1, cy - s * 2 + 1, s * 4 - 2, s * 5 - 2))
        
        pygame.draw.ellipse(surface, liquid_color, (cx - s * 2 + s // 2, cy, s * 3, s * 2))
        
        pygame.draw.ellipse(surface, highlight_color, (cx - s, cy - s, s * 2, s), 2)
        pygame.draw.ellipse(surface, highlight_color, (cx - s, cy, s * 2, s), 2)
        
        pygame.draw.line(surface, label_color, (cx, cy - s // 2), (cx, cy + s), 2)
        pygame.draw.line(surface, label_color, (cx - s // 2, cy), (cx + s // 2, cy), 2)
    
    def _draw_material_icon(self, surface, item: Item, cx: int, cy: int, size: int):
        s = size // 6
        base_color = (100, 100, 80)
        highlight_color = (140, 140, 120)
        shadow_color = (70, 70, 50)
        
        points = [
            (cx, cy - s * 2),
            (cx + s * 2, cy),
            (cx + s, cy + s * 2),
            (cx - s, cy + s * 2),
            (cx - s * 2, cy),
        ]
        
        pygame.draw.polygon(surface, base_color, points)
        pygame.draw.polygon(surface, highlight_color, points, 2)
        
        pygame.draw.line(surface, highlight_color, (cx, cy - s * 2), (cx, cy), 1)
        pygame.draw.line(surface, highlight_color, (cx - s * 2, cy), (cx, cy), 1)
        
        pygame.draw.circle(surface, highlight_color, (cx - s, cy - s // 2), s // 2)
        pygame.draw.circle(surface, (255, 255, 240), (cx - s, cy - s // 2), s // 4)
        
        pygame.draw.line(surface, shadow_color, (cx, cy), (cx + s, cy + s * 2), 1)
        pygame.draw.line(surface, shadow_color, (cx, cy), (cx - s, cy + s * 2), 1)
    
    def _get_slot_base_color(self, slot_type: str) -> Tuple[int, int, int]:
        slot_colors = {
            'weapon': (180, 140, 80),
            'armor': (100, 120, 140),
            'helmet': (140, 120, 100),
            'boots': (120, 100, 80),
            'accessory1': (160, 120, 180),
            'accessory2': (160, 120, 180),
            'accessory': (160, 120, 180),
        }
        return slot_colors.get(slot_type, (150, 150, 150))
    
    def is_hovered(self, mouse_pos: Tuple[int, int]) -> bool:
        return self.x <= mouse_pos[0] <= self.x + self.size and \
               self.y <= mouse_pos[1] <= self.y + self.size

class ItemTooltip:
    def __init__(self):
        self.visible = False
        self.item: Optional[Item] = None
        self.x = 0
        self.y = 0
        self.max_width = 300
        self.padding = 10
        self.line_spacing = 4
    
    def show(self, item: Item, mouse_x: int, mouse_y: int):
        self.visible = True
        self.item = item
        self.x = mouse_x + 15
        self.y = mouse_y + 15
    
    def hide(self):
        self.visible = False
    
    def draw(self, surface, screen_width: int, screen_height: int):
        if not self.visible or not self.item:
            return
        
        info_lines = self.item.get_display_info()
        
        font = font_manager.get_font(16)
        title_font = font_manager.get_font(20)
        
        line_heights = []
        total_height = self.padding * 2
        
        for i, line in enumerate(info_lines):
            if i == 0:
                line_heights.append(title_font.get_height())
            else:
                line_heights.append(font.get_height())
        
        total_height += sum(line_heights) + (len(line_heights) - 1) * self.line_spacing
        
        max_line_width = 0
        for i, line in enumerate(info_lines):
            if i == 0:
                width = title_font.size(line)[0]
            else:
                width = font.size(line)[0]
            max_line_width = max(max_line_width, width)
        
        bg_width = max(max_line_width + self.padding * 2, 180)
        bg_height = total_height
        
        if self.x + bg_width > screen_width:
            self.x = screen_width - bg_width - 10
        if self.y + bg_height > screen_height:
            self.y = screen_height - bg_height - 10
        
        pygame.draw.rect(surface, (20, 20, 30), (self.x, self.y, bg_width, bg_height))
        pygame.draw.rect(surface, self.item.rarity_color, (self.x, self.y, bg_width, bg_height), 2)
        
        y_offset = self.y + self.padding
        for i, line in enumerate(info_lines):
            if i == 0:
                text_surface = title_font.render(line, True, self.item.rarity_color)
            else:
                text_surface = font.render(line, True, LIGHT_GRAY)
            
            surface.blit(text_surface, (self.x + self.padding, y_offset))
            y_offset += line_heights[i] + self.line_spacing

class InventoryPanel:
    def __init__(self, x: int, y: int, inventory: Inventory, 
                 on_item_click: Optional[Callable] = None,
                 on_item_right_click: Optional[Callable] = None):
        self.x = x
        self.y = y
        self.inventory = inventory
        self.on_item_click = on_item_click
        self.on_item_right_click = on_item_right_click
        
        self.slot_size = 50
        self.slot_margin = 6
        self.cols = 8
        self.rows = 5
        
        self.slots: List[ItemSlot] = []
        self._create_slots()
        
        self.selected_slot: Optional[int] = None
        self.tooltip = ItemTooltip()
    
    def _create_slots(self):
        for i in range(self.rows * self.cols):
            row = i // self.cols
            col = i % self.cols
            slot_x = self.x + col * (self.slot_size + self.slot_margin)
            slot_y = self.y + row * (self.slot_size + self.slot_margin)
            slot = ItemSlot(slot_x, slot_y, self.slot_size, i)
            self.slots.append(slot)
    
    def refresh(self):
        for i, slot in enumerate(self.slots):
            item = self.inventory.get_item_at(i)
            slot.set_item(item)
            slot.selected = (self.selected_slot == i)
    
    def handle_event(self, event, mouse_pos: Tuple[int, int]) -> bool:
        handled = False
        
        for i, slot in enumerate(self.slots):
            was_hovered = slot.hovered
            slot.hovered = slot.is_hovered(mouse_pos)
            
            if slot.hovered and slot.item:
                self.tooltip.show(slot.item.item, mouse_pos[0], mouse_pos[1])
            elif was_hovered and not slot.hovered:
                self.tooltip.hide()
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if slot.hovered and slot.item:
                    if event.button == 1:
                        self.selected_slot = i if self.selected_slot != i else None
                        if self.on_item_click and slot.item:
                            self.on_item_click(slot.item, i)
                        handled = True
                    elif event.button == 3:
                        if self.on_item_right_click and slot.item:
                            self.on_item_right_click(slot.item, i)
                        handled = True
        
        if not any(s.hovered for s in self.slots):
            self.tooltip.hide()
        
        self.refresh()
        return handled
    
    def draw(self, surface):
        self.refresh()
        for slot in self.slots:
            slot.draw(surface)
        self.tooltip.draw(surface, 1280, 720)
    
    def get_size(self) -> Tuple[int, int]:
        width = self.cols * (self.slot_size + self.slot_margin) - self.slot_margin
        height = self.rows * (self.slot_size + self.slot_margin) - self.slot_margin
        return (width, height)

class EquipmentPanel:
    def __init__(self, x: int, y: int, equipment_manager: EquipmentManager,
                 on_slot_click: Optional[Callable] = None):
        self.x = x
        self.y = y
        self.equipment_manager = equipment_manager
        self.on_slot_click = on_slot_click
        
        self.slot_size = 50
        self.slot_margin = 8
        
        self.slots: Dict[str, ItemSlot] = {}
        self._create_slots()
        
        self.selected_slot: Optional[str] = None
        self.tooltip = ItemTooltip()
    
    def _create_slots(self):
        slot_positions = [
            ('weapon', 0, 0),
            ('helmet', 1, 0),
            ('armor', 2, 0),
            ('boots', 3, 0),
            ('accessory1', 1, 1),
            ('accessory2', 2, 1),
        ]
        
        for slot_type, row, col in slot_positions:
            slot_x = self.x + col * (self.slot_size + self.slot_margin)
            slot_y = self.y + row * (self.slot_size + self.slot_margin)
            slot = ItemSlot(slot_x, slot_y, self.slot_size)
            slot.is_equipment_slot = True
            slot.equipment_slot_type = slot_type
            self.slots[slot_type] = slot
    
    def refresh(self):
        for slot_type, slot in self.slots.items():
            inv_item = self.equipment_manager.get_equipped_item(slot_type)
            slot.set_item(inv_item)
            slot.selected = (self.selected_slot == slot_type)
    
    def handle_event(self, event, mouse_pos: Tuple[int, int]) -> bool:
        handled = False
        
        for slot_type, slot in self.slots.items():
            was_hovered = slot.hovered
            slot.hovered = slot.is_hovered(mouse_pos)
            
            if slot.hovered and slot.item:
                self.tooltip.show(slot.item.item, mouse_pos[0], mouse_pos[1])
            elif was_hovered and not slot.hovered:
                self.tooltip.hide()
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if slot.hovered:
                    if event.button == 1:
                        if slot.item:
                            self.selected_slot = slot_type if self.selected_slot != slot_type else None
                            if self.on_slot_click:
                                self.on_slot_click(slot_type, slot.item)
                            handled = True
        
        if not any(s.hovered for s in self.slots.values()):
            self.tooltip.hide()
        
        self.refresh()
        return handled
    
    def draw(self, surface):
        self.refresh()
        for slot in self.slots.values():
            slot.draw(surface)
        self.tooltip.draw(surface, 1280, 720)
    
    def get_size(self) -> Tuple[int, int]:
        return (2 * (self.slot_size + self.slot_margin) - self.slot_margin,
                4 * (self.slot_size + self.slot_margin) - self.slot_margin)

class StoragePanel:
    def __init__(self, x: int, y: int, storage: Storage,
                 on_item_click: Optional[Callable] = None):
        self.x = x
        self.y = y
        self.storage = storage
        self.on_item_click = on_item_click
        
        self.slot_size = 45
        self.slot_margin = 5
        self.cols = 10
        self.rows = 8
        
        self.slots: List[ItemSlot] = []
        self._create_slots()
        
        self.selected_slot: Optional[int] = None
        self.tooltip = ItemTooltip()
    
    def _create_slots(self):
        for i in range(self.rows * self.cols):
            row = i // self.cols
            col = i % self.cols
            slot_x = self.x + col * (self.slot_size + self.slot_margin)
            slot_y = self.y + row * (self.slot_size + self.slot_margin)
            slot = ItemSlot(slot_x, slot_y, self.slot_size, i)
            self.slots.append(slot)
    
    def refresh(self):
        for i, slot in enumerate(self.slots):
            item = self.storage.get_item_at(i)
            slot.set_item(item)
            slot.selected = (self.selected_slot == i)
    
    def handle_event(self, event, mouse_pos: Tuple[int, int]) -> bool:
        handled = False
        
        for i, slot in enumerate(self.slots):
            was_hovered = slot.hovered
            slot.hovered = slot.is_hovered(mouse_pos)
            
            if slot.hovered and slot.item:
                self.tooltip.show(slot.item.item, mouse_pos[0], mouse_pos[1])
            elif was_hovered and not slot.hovered:
                self.tooltip.hide()
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if slot.hovered and slot.item:
                    if event.button == 1:
                        self.selected_slot = i if self.selected_slot != i else None
                        if self.on_item_click and slot.item:
                            self.on_item_click(slot.item, i)
                        handled = True
        
        if not any(s.hovered for s in self.slots):
            self.tooltip.hide()
        
        self.refresh()
        return handled
    
    def draw(self, surface):
        self.refresh()
        for slot in self.slots:
            slot.draw(surface)
        self.tooltip.draw(surface, 1280, 720)
    
    def get_size(self) -> Tuple[int, int]:
        width = self.cols * (self.slot_size + self.slot_margin) - self.slot_margin
        height = self.rows * (self.slot_size + self.slot_margin) - self.slot_margin
        return (width, height)

class DropNotification:
    def __init__(self):
        self.drops: List[Dict[str, Any]] = []
        self.display_duration = 180
        self.fade_start = 120
    
    def add_drops(self, drops: List[Dict[str, Any]]):
        for drop in drops:
            drop['timer'] = self.display_duration
            self.drops.append(drop)
    
    def update(self):
        updated = []
        for drop in self.drops:
            drop['timer'] -= 1
            if drop['timer'] > 0:
                updated.append(drop)
        self.drops = updated
    
    def draw(self, surface):
        if not self.drops:
            return
        
        font = font_manager.get_font(20)
        y_offset = 200
        
        for drop in self.drops:
            timer = drop['timer']
            if timer < self.fade_start:
                alpha = int(255 * (timer / self.fade_start))
            else:
                alpha = 255
            
            rarity = drop.get('rarity', 'common')
            color = RARITY_COLORS.get(rarity, WHITE)
            
            text = f"+{drop['quantity']} {drop['name']}"
            text_surface = font.render(text, True, color)
            text_surface.set_alpha(alpha)
            
            x = 50
            y = y_offset
            
            bg_rect = pygame.Rect(x - 10, y - 5, text_surface.get_width() + 20, text_surface.get_height() + 10)
            bg_surface = pygame.Surface(bg_rect.size, pygame.SRCALPHA)
            bg_surface.fill((30, 30, 40, alpha // 2))
            surface.blit(bg_surface, bg_rect.topleft)
            
            surface.blit(text_surface, (x, y))
            
            y_offset += 30
