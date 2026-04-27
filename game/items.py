import pygame
from typing import Dict, Any, Optional, List, Tuple
from enum import Enum
from config.settings import WHITE, GRAY, DARK_GRAY, GOLD, RED, GREEN, BLUE
from game.font_manager import font_manager

class ItemType(Enum):
    EQUIPMENT = "equipment"
    CONSUMABLE = "consumable"
    MATERIAL = "material"

class Rarity(Enum):
    COMMON = "common"
    UNCOMMON = "uncommon"
    RARE = "rare"
    EPIC = "epic"
    LEGENDARY = "legendary"

class EquipmentSlot(Enum):
    WEAPON = "weapon"
    ARMOR = "armor"
    HELMET = "helmet"
    BOOTS = "boots"
    ACCESSORY1 = "accessory1"
    ACCESSORY2 = "accessory2"

RARITY_COLORS = {
    "common": (200, 200, 200),
    "uncommon": (100, 200, 100),
    "rare": (100, 150, 255),
    "epic": (200, 100, 200),
    "legendary": (255, 215, 0),
}

RARITY_NAMES = {
    "common": "普通",
    "uncommon": "优质",
    "rare": "稀有",
    "epic": "史诗",
    "legendary": "传说",
}

SLOT_NAMES = {
    "weapon": "武器",
    "armor": "护甲",
    "helmet": "头盔",
    "boots": "靴子",
    "accessory1": "饰品1",
    "accessory2": "饰品2",
}

class Item:
    def __init__(self, item_data: Dict[str, Any]):
        self.id = item_data.get('id', 0)
        self.name = item_data.get('name', '未知物品')
        self.description = item_data.get('description', '')
        self.item_type = item_data.get('item_type', 'material')
        self.rarity = item_data.get('rarity', 'common')
        self.icon = item_data.get('icon', None)
        self.stackable = bool(item_data.get('stackable', 1))
        self.max_stack = item_data.get('max_stack', 99)
        self.sell_price = item_data.get('sell_price', 0)
        self.buy_price = item_data.get('buy_price', 0)
        self._data = item_data
    
    @property
    def rarity_color(self) -> Tuple[int, int, int]:
        return RARITY_COLORS.get(self.rarity, GRAY)
    
    @property
    def rarity_name(self) -> str:
        return RARITY_NAMES.get(self.rarity, '普通')
    
    def can_use(self, in_battle: bool = False) -> bool:
        return False
    
    def use(self, player) -> Dict[str, Any]:
        return {'success': False, 'message': '该物品无法使用'}
    
    def get_display_info(self) -> List[str]:
        info = [
            f"[{self.rarity_name}] {self.name}",
            f"类型: {self._get_type_name()}",
        ]
        if self.description:
            info.append(f"描述: {self.description}")
        if self.sell_price > 0:
            info.append(f"售价: {self.sell_price} 金币")
        return info
    
    def _get_type_name(self) -> str:
        type_names = {
            'equipment': '装备',
            'consumable': '道具',
            'material': '材料',
        }
        return type_names.get(self.item_type, '其他')

class Equipment(Item):
    def __init__(self, item_data: Dict[str, Any]):
        super().__init__(item_data)
        self.slot_type = item_data.get('slot_type', 'weapon')
        self.attack_bonus = item_data.get('attack_bonus', 0)
        self.defense_bonus = item_data.get('defense_bonus', 0)
        self.hp_bonus = item_data.get('hp_bonus', 0)
        self.mp_bonus = item_data.get('mp_bonus', 0)
        self.speed_bonus = item_data.get('speed_bonus', 0)
        self.critical_bonus = item_data.get('critical_bonus', 0.0)
        self.level_requirement = item_data.get('level_requirement', 1)
    
    @property
    def slot_name(self) -> str:
        return SLOT_NAMES.get(self.slot_type, '未知')
    
    def can_equip(self, player_level: int) -> bool:
        return player_level >= self.level_requirement
    
    def get_display_info(self) -> List[str]:
        info = [
            f"[{self.rarity_name}] {self.name}",
            f"类型: 装备 - {self.slot_name}",
            f"需求等级: {self.level_requirement}",
        ]
        
        stats = []
        if self.attack_bonus > 0:
            stats.append(f"攻击 +{self.attack_bonus}")
        if self.defense_bonus > 0:
            stats.append(f"防御 +{self.defense_bonus}")
        if self.hp_bonus > 0:
            stats.append(f"生命 +{self.hp_bonus}")
        if self.mp_bonus > 0:
            stats.append(f"魔法 +{self.mp_bonus}")
        if self.speed_bonus > 0:
            stats.append(f"速度 +{self.speed_bonus}")
        if self.critical_bonus > 0:
            stats.append(f"暴击 +{int(self.critical_bonus * 100)}%")
        
        if stats:
            info.extend(stats)
        
        if self.description:
            info.append(f"描述: {self.description}")
        
        return info

class Consumable(Item):
    def __init__(self, item_data: Dict[str, Any]):
        super().__init__(item_data)
        self.effect_type = item_data.get('effect_type', 'heal_hp')
        self.effect_value = item_data.get('effect_value', 0)
        self.duration = item_data.get('duration', 0.0)
        self.can_use_in_battle = bool(item_data.get('can_use_in_battle', 1))
        self.can_use_outside_battle = bool(item_data.get('can_use_outside_battle', 1))
    
    def can_use(self, in_battle: bool = False) -> bool:
        if in_battle:
            return self.can_use_in_battle
        return self.can_use_outside_battle
    
    def use(self, player) -> Dict[str, Any]:
        effect_type = self.effect_type.lower()
        
        if effect_type == 'heal_hp':
            if player.current_hp >= player.max_hp:
                return {'success': False, 'message': '生命值已满'}
            player.heal(self.effect_value)
            return {'success': True, 'message': f'恢复了 {self.effect_value} 点生命值'}
        
        elif effect_type == 'restore_mp':
            if player.current_mp >= player.max_mp:
                return {'success': False, 'message': '魔法值已满'}
            player.restore_mp(self.effect_value)
            return {'success': True, 'message': f'恢复了 {self.effect_value} 点魔法值'}
        
        return {'success': False, 'message': '未知的效果类型'}
    
    def get_display_info(self) -> List[str]:
        info = [
            f"[{self.rarity_name}] {self.name}",
            f"类型: 道具",
        ]
        
        effect_desc = self._get_effect_description()
        if effect_desc:
            info.append(f"效果: {effect_desc}")
        
        if self.can_use_in_battle:
            info.append("战斗中可用")
        if self.can_use_outside_battle:
            info.append("非战斗时可用")
        
        if self.description:
            info.append(f"描述: {self.description}")
        
        return info
    
    def _get_effect_description(self) -> str:
        effect_type = self.effect_type.lower()
        if effect_type == 'heal_hp':
            return f"恢复 {self.effect_value} 点生命值"
        elif effect_type == 'restore_mp':
            return f"恢复 {self.effect_value} 点魔法值"
        return f"{self.effect_type}: {self.effect_value}"

class Material(Item):
    def __init__(self, item_data: Dict[str, Any]):
        super().__init__(item_data)

def create_item(item_data: Dict[str, Any]) -> Item:
    item_type = item_data.get('item_type', 'material')
    
    if item_type == 'equipment':
        return Equipment(item_data)
    elif item_type == 'consumable':
        return Consumable(item_data)
    else:
        return Material(item_data)

class InventoryItem:
    def __init__(self, inventory_data: Dict[str, Any], item: Item):
        self.inventory_id = inventory_data.get('inventory_id', inventory_data.get('storage_id', 0))
        self.storage_id = inventory_data.get('storage_id', inventory_data.get('inventory_id', 0))
        self.item_id = inventory_data.get('item_id', 0)
        self.quantity = inventory_data.get('quantity', 1)
        self.slot_index = inventory_data.get('slot_index', 0)
        self.item = item

class Inventory:
    def __init__(self, db, player_id: int = 1):
        self.db = db
        self.player_id = player_id
        self.max_slots = 40
        self.items: List[Optional[InventoryItem]] = [None] * self.max_slots
        self._load_from_db()
    
    def _load_from_db(self):
        inventory_data = self.db.get_player_inventory(self.player_id)
        for item_data in inventory_data:
            slot_index = item_data.get('slot_index', 0)
            if 0 <= slot_index < self.max_slots:
                item = create_item(item_data)
                inv_item = InventoryItem(item_data, item)
                self.items[slot_index] = inv_item
    
    def add_item(self, item_id: int, quantity: int = 1) -> Dict[str, Any]:
        item = self.db.get_item(item_id)
        if not item:
            return {'success': False, 'message': '物品不存在'}
        
        if not self.db.add_item_to_inventory(self.player_id, item_id, quantity):
            return {'success': False, 'message': '背包已满'}
        
        self._load_from_db()
        return {'success': True, 'message': f'获得 {quantity} 个 {item["name"]}'}
    
    def remove_item(self, inventory_id: int, quantity: int = 1) -> bool:
        if self.db.remove_item_from_inventory(self.player_id, inventory_id, quantity):
            self._load_from_db()
            return True
        return False
    
    def get_item_at(self, slot_index: int) -> Optional[InventoryItem]:
        if 0 <= slot_index < self.max_slots:
            return self.items[slot_index]
        return None
    
    def get_empty_slot_count(self) -> int:
        return sum(1 for item in self.items if item is None)
    
    def has_item(self, item_id: int, min_quantity: int = 1) -> bool:
        total = 0
        for item in self.items:
            if item and item.item_id == item_id:
                total += item.quantity
                if total >= min_quantity:
                    return True
        return False
    
    def get_item_quantity(self, item_id: int) -> int:
        total = 0
        for item in self.items:
            if item and item.item_id == item_id:
                total += item.quantity
        return total

class EquipmentManager:
    def __init__(self, db, player_id: int = 1):
        self.db = db
        self.player_id = player_id
        self.equipment: Dict[str, Optional[InventoryItem]] = {}
        self._load_from_db()
    
    def _load_from_db(self):
        equipment_data = self.db.get_player_equipment(self.player_id)
        for slot_type, item_data in equipment_data.items():
            if item_data and item_data.get('item_id'):
                item = create_item(item_data)
                inv_item = InventoryItem(item_data, item)
                self.equipment[slot_type] = inv_item
            else:
                self.equipment[slot_type] = None
    
    def get_total_stats(self) -> Dict[str, int]:
        stats = {
            'attack': 0,
            'defense': 0,
            'hp': 0,
            'mp': 0,
            'speed': 0,
            'critical': 0.0,
        }
        
        for slot_type, inv_item in self.equipment.items():
            if inv_item and isinstance(inv_item.item, Equipment):
                stats['attack'] += inv_item.item.attack_bonus
                stats['defense'] += inv_item.item.defense_bonus
                stats['hp'] += inv_item.item.hp_bonus
                stats['mp'] += inv_item.item.mp_bonus
                stats['speed'] += inv_item.item.speed_bonus
                stats['critical'] += inv_item.item.critical_bonus
        
        return stats
    
    def equip(self, inventory_id: int, player_level: int) -> Dict[str, Any]:
        for slot_type, inv_item in self.equipment.items():
            if inv_item and inv_item.inventory_id == inventory_id:
                return {'success': False, 'message': '该物品已装备'}
        
        result = self.db.equip_item(self.player_id, inventory_id)
        
        if result['success']:
            self._load_from_db()
        
        return result
    
    def unequip(self, slot_type: str) -> Dict[str, Any]:
        result = self.db.unequip_item(self.player_id, slot_type)
        
        if result['success']:
            self._load_from_db()
        
        return result
    
    def get_equipped_item(self, slot_type: str) -> Optional[InventoryItem]:
        return self.equipment.get(slot_type)

class Storage:
    def __init__(self, db, player_id: int = 1):
        self.db = db
        self.player_id = player_id
        self.max_slots = 80
        self.items: List[Optional[InventoryItem]] = [None] * self.max_slots
        self._load_from_db()
    
    def _load_from_db(self):
        storage_data = self.db.get_player_storage(self.player_id)
        for item_data in storage_data:
            slot_index = item_data.get('slot_index', 0)
            if 0 <= slot_index < self.max_slots:
                item = create_item(item_data)
                storage_item = InventoryItem(item_data, item)
                self.items[slot_index] = storage_item
    
    def add_item(self, item_id: int, quantity: int = 1) -> Dict[str, Any]:
        item = self.db.get_item(item_id)
        if not item:
            return {'success': False, 'message': '物品不存在'}
        
        if not self.db.add_item_to_storage(self.player_id, item_id, quantity):
            return {'success': False, 'message': '仓库已满'}
        
        self._load_from_db()
        return {'success': True, 'message': f'存入 {quantity} 个 {item["name"]}'}
    
    def remove_item(self, storage_id: int, quantity: int = 1) -> bool:
        if self.db.remove_item_from_storage(self.player_id, storage_id, quantity):
            self._load_from_db()
            return True
        return False
    
    def get_item_at(self, slot_index: int) -> Optional[InventoryItem]:
        if 0 <= slot_index < self.max_slots:
            return self.items[slot_index]
        return None
    
    def get_empty_slot_count(self) -> int:
        return sum(1 for item in self.items if item is None)

class DropManager:
    def __init__(self, db):
        self.db = db
    
    def roll_drops(self, enemy_id: int) -> List[Dict[str, Any]]:
        drops = self.db.get_enemy_drops(enemy_id)
        if not drops:
            return []
        
        import random
        dropped_items = []
        
        for drop in drops:
            if random.random() <= drop['drop_chance']:
                min_qty = drop['min_quantity']
                max_qty = drop['max_quantity']
                quantity = random.randint(min_qty, max_qty)
                
                dropped_items.append({
                    'item_id': drop['item_id'],
                    'quantity': quantity,
                    'name': drop['name'],
                    'rarity': drop['rarity'],
                })
        
        return dropped_items
    
    def add_drops_to_inventory(self, inventory: Inventory, drops: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        results = []
        for drop in drops:
            result = inventory.add_item(drop['item_id'], drop['quantity'])
            result['item_name'] = drop['name']
            results.append(result)
        return results
