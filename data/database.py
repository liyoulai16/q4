import sqlite3
from pathlib import Path
from typing import Optional, List, Dict, Any
from contextlib import contextmanager

class Database:
    _instance: Optional['Database'] = None
    
    def __new__(cls, db_path: str = None):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self, db_path: str = None):
        if self._initialized:
            return
        self._initialized = True
        if db_path is None:
            from config.settings import DB_PATH
            db_path = DB_PATH
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_tables()
    
    @contextmanager
    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()
    
    def _init_tables(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS players (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL DEFAULT '勇者',
                    level INTEGER NOT NULL DEFAULT 1,
                    exp INTEGER NOT NULL DEFAULT 0,
                    exp_to_next_level INTEGER NOT NULL DEFAULT 100,
                    max_hp INTEGER NOT NULL DEFAULT 100,
                    current_hp INTEGER NOT NULL DEFAULT 100,
                    max_mp INTEGER NOT NULL DEFAULT 50,
                    current_mp INTEGER NOT NULL DEFAULT 50,
                    attack INTEGER NOT NULL DEFAULT 10,
                    defense INTEGER NOT NULL DEFAULT 5,
                    speed INTEGER NOT NULL DEFAULT 5,
                    gold INTEGER NOT NULL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS skills (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    description TEXT,
                    damage INTEGER NOT NULL DEFAULT 0,
                    mp_cost INTEGER NOT NULL DEFAULT 0,
                    cooldown REAL NOT NULL DEFAULT 0,
                    unlock_level INTEGER NOT NULL DEFAULT 1,
                    skill_type TEXT NOT NULL DEFAULT 'attack',
                    icon TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS player_skills (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    player_id INTEGER NOT NULL,
                    skill_id INTEGER NOT NULL,
                    is_unlocked INTEGER NOT NULL DEFAULT 0,
                    last_used REAL NOT NULL DEFAULT 0,
                    FOREIGN KEY (player_id) REFERENCES players (id),
                    FOREIGN KEY (skill_id) REFERENCES skills (id),
                    UNIQUE (player_id, skill_id)
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS chapters (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chapter_number INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT,
                    is_unlocked INTEGER NOT NULL DEFAULT 0,
                    is_completed INTEGER NOT NULL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS cutscenes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chapter_id INTEGER NOT NULL,
                    scene_order INTEGER NOT NULL,
                    scene_type TEXT NOT NULL DEFAULT 'dialog',
                    speaker_name TEXT,
                    speaker_icon TEXT,
                    dialogue_text TEXT,
                    background_image TEXT,
                    character_image TEXT,
                    animation_type TEXT,
                    next_scene_id INTEGER,
                    trigger_condition TEXT,
                    FOREIGN KEY (chapter_id) REFERENCES chapters (id),
                    FOREIGN KEY (next_scene_id) REFERENCES cutscenes (id)
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS levels (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chapter_id INTEGER,
                    level_number INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    description TEXT,
                    is_unlocked INTEGER NOT NULL DEFAULT 0,
                    is_completed INTEGER NOT NULL DEFAULT 0,
                    best_time REAL,
                    map_data TEXT,
                    enemy_data TEXT,
                    reward_exp INTEGER NOT NULL DEFAULT 0,
                    reward_gold INTEGER NOT NULL DEFAULT 0,
                    FOREIGN KEY (chapter_id) REFERENCES chapters (id)
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS enemies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    level INTEGER NOT NULL DEFAULT 1,
                    max_hp INTEGER NOT NULL DEFAULT 50,
                    attack INTEGER NOT NULL DEFAULT 5,
                    defense INTEGER NOT NULL DEFAULT 2,
                    speed INTEGER NOT NULL DEFAULT 3,
                    exp_reward INTEGER NOT NULL DEFAULT 20,
                    gold_reward INTEGER NOT NULL DEFAULT 10,
                    ai_type TEXT NOT NULL DEFAULT 'basic',
                    sprite_image TEXT
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS game_progress (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    player_id INTEGER NOT NULL,
                    current_chapter_id INTEGER,
                    current_level_id INTEGER,
                    total_play_time REAL NOT NULL DEFAULT 0,
                    enemies_killed INTEGER NOT NULL DEFAULT 0,
                    skills_used INTEGER NOT NULL DEFAULT 0,
                    FOREIGN KEY (player_id) REFERENCES players (id),
                    FOREIGN KEY (current_chapter_id) REFERENCES chapters (id),
                    FOREIGN KEY (current_level_id) REFERENCES levels (id)
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    description TEXT,
                    item_type TEXT NOT NULL DEFAULT 'material',
                    rarity TEXT NOT NULL DEFAULT 'common',
                    icon TEXT,
                    stackable INTEGER NOT NULL DEFAULT 1,
                    max_stack INTEGER NOT NULL DEFAULT 99,
                    sell_price INTEGER NOT NULL DEFAULT 0,
                    buy_price INTEGER NOT NULL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS equipment (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    item_id INTEGER NOT NULL,
                    slot_type TEXT NOT NULL,
                    attack_bonus INTEGER NOT NULL DEFAULT 0,
                    defense_bonus INTEGER NOT NULL DEFAULT 0,
                    hp_bonus INTEGER NOT NULL DEFAULT 0,
                    mp_bonus INTEGER NOT NULL DEFAULT 0,
                    speed_bonus INTEGER NOT NULL DEFAULT 0,
                    critical_bonus REAL NOT NULL DEFAULT 0.0,
                    level_requirement INTEGER NOT NULL DEFAULT 1,
                    FOREIGN KEY (item_id) REFERENCES items (id)
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS consumables (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    item_id INTEGER NOT NULL,
                    effect_type TEXT NOT NULL,
                    effect_value INTEGER NOT NULL DEFAULT 0,
                    duration REAL NOT NULL DEFAULT 0.0,
                    can_use_in_battle INTEGER NOT NULL DEFAULT 1,
                    can_use_outside_battle INTEGER NOT NULL DEFAULT 1,
                    FOREIGN KEY (item_id) REFERENCES items (id)
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS player_inventory (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    player_id INTEGER NOT NULL,
                    item_id INTEGER NOT NULL,
                    quantity INTEGER NOT NULL DEFAULT 1,
                    slot_index INTEGER NOT NULL DEFAULT 0,
                    FOREIGN KEY (player_id) REFERENCES players (id),
                    FOREIGN KEY (item_id) REFERENCES items (id),
                    UNIQUE (player_id, slot_index)
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS player_equipment (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    player_id INTEGER NOT NULL,
                    slot_type TEXT NOT NULL,
                    inventory_item_id INTEGER,
                    FOREIGN KEY (player_id) REFERENCES players (id),
                    FOREIGN KEY (inventory_item_id) REFERENCES player_inventory (id),
                    UNIQUE (player_id, slot_type)
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS player_storage (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    player_id INTEGER NOT NULL,
                    item_id INTEGER NOT NULL,
                    quantity INTEGER NOT NULL DEFAULT 1,
                    slot_index INTEGER NOT NULL DEFAULT 0,
                    FOREIGN KEY (player_id) REFERENCES players (id),
                    FOREIGN KEY (item_id) REFERENCES items (id),
                    UNIQUE (player_id, slot_index)
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS enemy_drops (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    enemy_id INTEGER NOT NULL,
                    item_id INTEGER NOT NULL,
                    drop_chance REAL NOT NULL DEFAULT 0.1,
                    min_quantity INTEGER NOT NULL DEFAULT 1,
                    max_quantity INTEGER NOT NULL DEFAULT 1,
                    FOREIGN KEY (enemy_id) REFERENCES enemies (id),
                    FOREIGN KEY (item_id) REFERENCES items (id)
                )
            ''')
            
            cursor.execute("SELECT COUNT(*) FROM skills")
            if cursor.fetchone()[0] == 0:
                self._insert_default_skills(cursor)
            
            cursor.execute("SELECT COUNT(*) FROM chapters")
            if cursor.fetchone()[0] == 0:
                self._insert_default_chapters(cursor)
            
            cursor.execute("SELECT COUNT(*) FROM players")
            if cursor.fetchone()[0] == 0:
                self._insert_default_player(cursor)
            
            conn.commit()
    
    def _insert_default_skills(self, cursor):
        skills = [
            ("普通攻击", "基础攻击技能", 10, 0, 0.5, 1, "attack", None),
            ("火球术", "发射一枚火球造成伤害", 25, 10, 2.0, 2, "fireball", None),
            ("冰霜之刃", "用寒冰之力攻击敌人", 20, 8, 1.5, 3, "ice", None),
            ("治疗术", "恢复自身生命值", -30, 15, 5.0, 4, "heal", None),
            ("雷电一击", "召唤雷电攻击敌人", 35, 15, 3.0, 5, "thunder", None),
            ("护盾", "短暂提升防御力", 0, 12, 8.0, 6, "shield", None),
            ("星辰之力", "释放星辰的力量，造成大量伤害", 50, 25, 10.0, 8, "attack", None),
            ("虚空之眼", "洞察敌人弱点，下次攻击必定暴击", 0, 20, 15.0, 10, "buff", None),
        ]
        cursor.executemany('''
            INSERT INTO skills (name, description, damage, mp_cost, cooldown, unlock_level, skill_type, icon)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', skills)
        
        for skill_id in range(1, 3):
            cursor.execute('''
                INSERT INTO player_skills (player_id, skill_id, is_unlocked)
                VALUES (1, ?, 1)
            ''', (skill_id,))
    
    def _insert_default_chapters(self, cursor):
        chapters = [
            (1, "序章：命运的开始", "在宁静的边境村庄中，年轻的莱恩即将面对命运的抉择...", 1, 0),
            (2, "第一章：森林迷踪", "深入神秘的幽暗森林，探寻黑暗力量的来源", 0, 0),
            (3, "第二章：古都遗迹", "前往传说中的星辰王国古都，寻找失落的守护者遗产", 0, 0),
            (4, "第三章：黑暗迫近", "虚空力量增强，黑暗魔物大规模入侵", 0, 0),
            (5, "第四章：最终决战", "到达虚空裂隙的所在地，与虚空领主进行最终对决", 0, 0),
        ]
        cursor.executemany('''
            INSERT INTO chapters (chapter_number, title, description, is_unlocked, is_completed)
            VALUES (?, ?, ?, ?, ?)
        ''', chapters)
        
        cutscenes = [
            (1, 1, "intro", None, None, None, "village", "dawn", None, 2, None),
            (1, 2, "dialog", "村长", "elder", "莱恩啊，你已经长大了。是时候告诉你关于你身世的真相了...", "village_house", None, None, 3, None),
            (1, 3, "dialog", "莱恩", "hero", "村长爷爷，您请说。", "village_house", None, None, 4, None),
            (1, 4, "dialog", "村长", "elder", "三百年来，我们一直在守护着一个秘密。你是星辰王国最后一位守护者的后裔。", "village_house", None, None, 5, None),
            (1, 5, "dialog", "艾尔文", "mentor", "没错，年轻人。我就是前守护者协会的最后一位成员。", "village_house", None, None, 6, None),
            (1, 6, "dialog", "艾尔文", "mentor", "三百年前的大灾变中，星辰王国被虚空力量摧毁。我们用生命封印了虚空裂隙，但封印正在减弱。", "village_house", None, None, 7, None),
            (1, 7, "dialog", "莱恩", "hero", "那我应该怎么做？", "village_house", None, None, 8, None),
            (1, 8, "dialog", "艾尔文", "mentor", "你必须重新觉醒星辰之力，找到失落的守护者遗产，最终封印虚空裂隙。", "village_house", None, None, 9, None),
            (1, 9, "dialog", "村长", "elder", "村子已经被黑暗力量盯上了。快去训练场，艾尔文会教你基本的战斗技巧。", "village_house", None, None, 10, None),
            (1, 10, "dialog", "莱恩", "hero", "我明白了！我会继承守护者的意志！", "village_house", None, None, None, None),
            
            (1, 11, "dialog", "艾尔文", "mentor", "莱恩，在正式开始冒险之前，你需要掌握基本的战斗技巧。", "village_training", None, None, 12, None),
            (1, 12, "dialog", "艾尔文", "mentor", "我会召唤一些训练用的木人桩，你需要学会如何攻击和躲避。", "village_training", None, None, 13, None),
            (1, 13, "dialog", "莱恩", "hero", "是，艾尔文老师！我会全力以赴的！", "village_training", None, None, 14, None),
            (1, 14, "dialog", "艾尔文", "mentor", "很好。记住，守护者的力量不仅仅是战斗技巧，更重要的是保护他人的意志。", "village_training", None, None, None, None),
            
            (1, 21, "dialog", "艾尔文", "mentor", "莱恩，做得不错！你已经掌握了基本的战斗技巧。", "village_training", None, None, 22, None),
            (1, 22, "dialog", "莱恩", "hero", "谢谢您的指导，艾尔文老师！", "village_training", None, None, 23, None),
            (1, 23, "dialog", "艾尔文", "mentor", "现在，我们需要去村庄外围看看。我感应到有黑暗力量正在逼近。", "village_training", None, None, 24, None),
            (1, 24, "dialog", "莱恩", "hero", "什么？难道是魔物要入侵村子了？", "village_training", None, None, 25, None),
            (1, 25, "dialog", "艾尔文", "mentor", "恐怕是的。虚空裂隙的力量正在增强，魔物们变得更加活跃。", "village_training", None, None, None, None),
            
            (1, 31, "dialog", "艾尔文", "mentor", "看那里！村庄外围已经出现了魔物！", "village_outskirts", None, None, 32, None),
            (1, 32, "dialog", "莱恩", "hero", "这些是什么怪物？看起来很可怕...", "village_outskirts", None, None, 33, None),
            (1, 33, "dialog", "艾尔文", "mentor", "它们是被虚空力量腐化的生物。如果不阻止它们，整个村庄都会被吞噬。", "village_outskirts", None, None, 34, None),
            (1, 34, "dialog", "莱恩", "hero", "那我们应该怎么办？", "village_outskirts", None, None, 35, None),
            (1, 35, "dialog", "艾尔文", "mentor", "我们必须击退它们。莱恩，这是你作为守护者的第一次真正战斗。", "village_outskirts", None, None, 36, None),
            (1, 36, "dialog", "莱恩", "hero", "我...我准备好了！", "village_outskirts", None, None, None, None),
            
            (2, 101, "dialog", "艾尔文", "mentor", "干得漂亮，莱恩！你成功击退了入侵村庄的魔物。", "village_outskirts", None, None, 102, None),
            (2, 102, "dialog", "莱恩", "hero", "呼...刚才真是紧张。但我做到了！", "village_outskirts", None, None, 103, None),
            (2, 103, "dialog", "艾尔文", "mentor", "这些魔物是从幽暗森林方向来的。我们需要去那里调查黑暗力量的来源。", "village_outskirts", None, None, 104, None),
            (2, 104, "dialog", "莱恩", "hero", "幽暗森林？听说那里是一个充满危险的地方...", "village_outskirts", None, None, 105, None),
            (2, 105, "dialog", "艾尔文", "mentor", "确实如此。但作为守护者，我们必须面对危险。", "forest_entrance", None, None, 106, None),
            (2, 106, "dialog", "艾尔文", "mentor", "这里就是幽暗森林的入口。你准备好了吗？", "forest_entrance", None, None, 107, None),
            (2, 107, "dialog", "莱恩", "hero", "我准备好了！不管有什么危险，我都会勇敢面对！", "forest_entrance", None, None, None, None),
            
            (2, 111, "dialog", "艾尔文", "mentor", "我们已经进入了幽暗森林深处。这里的气氛越来越诡异了。", "misty_path", None, None, 112, None),
            (2, 112, "dialog", "莱恩", "hero", "艾尔文老师，我感觉...有什么东西在盯着我们看。", "misty_path", None, None, 113, None),
            (2, 113, "dialog", "艾尔文", "mentor", "你的直觉很敏锐，莱恩。这森林里确实有什么存在...", "misty_path", None, None, 114, None),
            (2, 114, "dialog", "???", "mystery", "嘻嘻嘻...又有美味的猎物送上门来了...", "misty_path", None, None, 115, None),
            (2, 115, "dialog", "莱恩", "hero", "什么人？！出来！", "misty_path", None, None, 116, None),
            (2, 116, "dialog", "艾尔文", "mentor", "小心，莱恩！这是森林的魔物！", "misty_path", None, None, None, None),
            
            (2, 121, "dialog", "艾尔文", "mentor", "继续前进，莱恩。我们正在接近森林的核心区域。", "ancient_tree", None, None, 122, None),
            (2, 122, "dialog", "莱恩", "hero", "艾尔文老师，你看那边！那棵树...好大！", "ancient_tree", None, None, 123, None),
            (2, 123, "dialog", "艾尔文", "mentor", "那是古树圣地。据说，三百年前，守护者们曾在这里与黑暗力量战斗过。", "ancient_tree", None, None, 124, None),
            (2, 124, "dialog", "森林守护者", "forest_guardian", "入侵者...离开这片圣地...", "ancient_tree", None, None, 125, None),
            (2, 125, "dialog", "艾尔文", "mentor", "不好！是森林守护者！它被虚空力量腐化了！", "ancient_tree", None, None, 126, None),
            (2, 126, "dialog", "森林守护者", "forest_guardian", "毁灭...一切...", "ancient_tree", None, None, None, None),
        ]
        cursor.executemany('''
            INSERT INTO cutscenes (chapter_id, scene_order, scene_type, speaker_name, speaker_icon, dialogue_text, background_image, character_image, animation_type, next_scene_id, trigger_condition)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', cutscenes)
        
        levels = [
            (1, 1, "村庄训练场", "在艾尔文的指导下学习基本战斗技巧", 1, 0, None, "village_training", "basic", 50, 20),
            (1, 2, "村庄外围", "击退入侵村庄的魔物", 0, 0, None, "village_outskirts", "basic", 80, 30),
            (2, 3, "幽暗森林入口", "进入神秘的幽暗森林", 0, 0, None, "forest_entrance", "forest", 100, 50),
            (2, 4, "迷雾小径", "穿越充满迷雾的森林小径", 0, 0, None, "misty_path", "forest", 120, 60),
            (2, 5, "古树圣地", "在古老的大树下遭遇森林守护者", 0, 0, None, "ancient_tree", "forest_boss", 200, 100),
            (3, 6, "古都入口", "到达传说中的星辰王国古都", 0, 0, None, "ancient_city_entrance", "ruins", 150, 80),
            (3, 7, "废弃神殿", "探索守护者曾经居住的神殿", 0, 0, None, "abandoned_temple", "ruins", 180, 100),
            (3, 8, "地下迷宫", "穿越充满机关的地下迷宫", 0, 0, None, "underground_maze", "ruins", 200, 120),
            (3, 9, "守护者之厅", "面对守护者留下的试炼", 0, 0, None, "guardian_hall", "ruins_boss", 300, 200),
            (4, 10, "被包围的城市", "协助抵御魔物的大规模入侵", 0, 0, None, "besieged_city", "invasion", 250, 150),
            (4, 11, "战场前线", "在最前线击退魔物大军", 0, 0, None, "battle_front", "invasion", 280, 180),
            (4, 12, "暗影森林", "追踪虚空爪牙的踪迹", 0, 0, None, "shadow_forest", "dark", 300, 200),
            (4, 13, "黑暗祭坛", "破坏虚空势力的仪式", 0, 0, None, "dark_altar", "dark_boss", 400, 300),
            (5, 14, "裂隙外围", "突破虚空防线", 0, 0, None, "rift_outer", "void", 350, 250),
            (5, 15, "虚空走廊", "穿越扭曲的虚空空间", 0, 0, None, "void_corridor", "void", 380, 280),
            (5, 16, "幻影之厅", "面对过去守护者的幻影", 0, 0, None, "phantom_hall", "void", 400, 300),
            (5, 17, "裂隙核心", "与虚空领主的第一战", 0, 0, None, "rift_core", "void_boss", 500, 400),
            (5, 18, "最终决战", "决定星陨大陆命运的最终战斗", 0, 0, None, "final_battle", "final_boss", 1000, 800),
        ]
        cursor.executemany('''
            INSERT INTO levels (chapter_id, level_number, name, description, is_unlocked, is_completed, best_time, map_data, enemy_data, reward_exp, reward_gold)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', levels)
    
    def _insert_default_player(self, cursor):
        cursor.execute('''
            INSERT INTO players (name, level, exp, exp_to_next_level, max_hp, current_hp, max_mp, current_mp, attack, defense, speed, gold)
            VALUES ('勇者', 1, 0, 100, 100, 100, 50, 50, 10, 5, 5, 0)
        ''')
        
        cursor.execute('''
            INSERT INTO game_progress (player_id, current_chapter_id, current_level_id)
            VALUES (1, 1, 1)
        ''')
        
        self._insert_default_items(cursor)
        self._init_player_equipment_slots(cursor)
    
    def _insert_default_items(self, cursor):
        items = [
            ("小型生命药水", "恢复30点生命值", "consumable", "common", None, 1, 99, 5, 15),
            ("中型生命药水", "恢复60点生命值", "consumable", "uncommon", None, 1, 99, 15, 40),
            ("大型生命药水", "恢复100点生命值", "consumable", "rare", None, 1, 99, 40, 100),
            ("小型魔法药水", "恢复20点魔法值", "consumable", "common", None, 1, 99, 8, 20),
            ("中型魔法药水", "恢复40点魔法值", "consumable", "uncommon", None, 1, 99, 20, 50),
            ("大型魔法药水", "恢复80点魔法值", "consumable", "rare", None, 1, 99, 50, 120),
            ("铁剑", "普通的铁剑，攻击+5", "equipment", "common", None, 0, 1, 10, 30),
            ("钢剑", "精钢打造的剑，攻击+12", "equipment", "uncommon", None, 0, 1, 30, 80),
            ("烈焰之刃", "附魔火焰的魔法剑，攻击+25", "equipment", "rare", None, 0, 1, 100, 300),
            ("星辰之剑", "传说中的守护者武器，攻击+50", "equipment", "epic", None, 0, 1, 500, 1500),
            ("布甲", "普通的布甲，防御+3", "equipment", "common", None, 0, 1, 8, 25),
            ("皮甲", "皮革制成的护甲，防御+8", "equipment", "uncommon", None, 0, 1, 25, 70),
            ("锁子甲", "金属锁环编织的护甲，防御+15", "equipment", "rare", None, 0, 1, 80, 250),
            ("守护者铠甲", "传说中的护甲，防御+30", "equipment", "epic", None, 0, 1, 400, 1200),
            ("铁质头盔", "普通的铁头盔，防御+2", "equipment", "common", None, 0, 1, 5, 15),
            ("钢质头盔", "精钢头盔，防御+5", "equipment", "uncommon", None, 0, 1, 20, 60),
            ("魔法头盔", "附魔的头盔，防御+10，MP+20", "equipment", "rare", None, 0, 1, 70, 200),
            ("皮靴", "普通的皮靴，速度+1", "equipment", "common", None, 0, 1, 6, 18),
            ("轻甲靴", "轻便的靴子，速度+3", "equipment", "uncommon", None, 0, 1, 18, 50),
            ("疾风之靴", "魔法靴子，速度+5，HP+30", "equipment", "rare", None, 0, 1, 60, 180),
            ("铜戒指", "普通的戒指，攻击+1", "equipment", "common", None, 0, 1, 10, 30),
            ("银戒指", "银制戒指，攻击+3，防御+2", "equipment", "uncommon", None, 0, 1, 35, 100),
            ("星辰戒指", "魔法戒指，全属性+5", "equipment", "rare", None, 0, 1, 150, 450),
            ("怪物碎片", "普通怪物掉落的碎片", "material", "common", None, 1, 99, 2, 5),
            ("黑暗结晶", "黑暗力量的结晶", "material", "uncommon", None, 1, 99, 10, 25),
            ("虚空精华", "稀有的虚空物质", "material", "rare", None, 1, 99, 50, 150),
            ("古老卷轴", "记载着古老知识的卷轴", "material", "uncommon", None, 1, 99, 15, 40),
        ]
        cursor.executemany('''
            INSERT INTO items (name, description, item_type, rarity, icon, stackable, max_stack, sell_price, buy_price)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', items)
        
        consumables = [
            (1, "heal_hp", 30, 0.0, 1, 1),
            (2, "heal_hp", 60, 0.0, 1, 1),
            (3, "heal_hp", 100, 0.0, 1, 1),
            (4, "restore_mp", 20, 0.0, 1, 1),
            (5, "restore_mp", 40, 0.0, 1, 1),
            (6, "restore_mp", 80, 0.0, 1, 1),
        ]
        cursor.executemany('''
            INSERT INTO consumables (item_id, effect_type, effect_value, duration, can_use_in_battle, can_use_outside_battle)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', consumables)
        
        equipment = [
            (7, "weapon", 5, 0, 0, 0, 0, 0.0, 1),
            (8, "weapon", 12, 0, 0, 0, 0, 0.05, 2),
            (9, "weapon", 25, 0, 0, 0, 0, 0.1, 5),
            (10, "weapon", 50, 0, 20, 20, 0, 0.15, 10),
            (11, "armor", 0, 3, 0, 0, 0, 0.0, 1),
            (12, "armor", 0, 8, 20, 0, 0, 0.0, 3),
            (13, "armor", 0, 15, 50, 0, 0, 0.05, 6),
            (14, "armor", 0, 30, 100, 50, 0, 0.1, 15),
            (15, "helmet", 0, 2, 0, 0, 0, 0.0, 1),
            (16, "helmet", 0, 5, 10, 0, 0, 0.0, 3),
            (17, "helmet", 0, 10, 0, 20, 0, 0.05, 8),
            (18, "boots", 0, 0, 0, 0, 1, 0.0, 1),
            (19, "boots", 0, 0, 0, 0, 3, 0.0, 3),
            (20, "boots", 0, 0, 30, 0, 5, 0.05, 7),
            (21, "accessory", 1, 0, 0, 0, 0, 0.0, 1),
            (22, "accessory", 3, 2, 0, 0, 0, 0.03, 5),
            (23, "accessory", 5, 5, 20, 20, 2, 0.08, 12),
        ]
        cursor.executemany('''
            INSERT INTO equipment (item_id, slot_type, attack_bonus, defense_bonus, hp_bonus, mp_bonus, speed_bonus, critical_bonus, level_requirement)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', equipment)
        
        enemies = [
            ("小兵", 1, 50, 5, 2, 3, 20, 10, "basic", None),
            ("精英怪", 3, 100, 10, 5, 4, 50, 25, "aggressive", None),
            ("森林守护者", 5, 200, 15, 8, 5, 100, 50, "boss", None),
        ]
        cursor.executemany('''
            INSERT INTO enemies (name, level, max_hp, attack, defense, speed, exp_reward, gold_reward, ai_type, sprite_image)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', enemies)
        
        drops = [
            (1, 1, 0.4, 1, 2),
            (1, 4, 0.3, 1, 1),
            (1, 24, 0.5, 1, 3),
            (2, 2, 0.2, 1, 1),
            (2, 5, 0.15, 1, 1),
            (2, 7, 0.1, 1, 1),
            (2, 11, 0.1, 1, 1),
            (2, 25, 0.4, 1, 2),
            (3, 3, 0.1, 1, 1),
            (3, 6, 0.1, 1, 1),
            (3, 8, 0.15, 1, 1),
            (3, 12, 0.15, 1, 1),
            (3, 26, 0.3, 1, 2),
            (3, 27, 0.1, 1, 1),
        ]
        cursor.executemany('''
            INSERT INTO enemy_drops (enemy_id, item_id, drop_chance, min_quantity, max_quantity)
            VALUES (?, ?, ?, ?, ?)
        ''', drops)
    
    def _init_player_equipment_slots(self, cursor):
        slots = ['weapon', 'armor', 'helmet', 'boots', 'accessory1', 'accessory2']
        for slot in slots:
            cursor.execute('''
                INSERT INTO player_equipment (player_id, slot_type)
                VALUES (1, ?)
            ''', (slot,))
    
    def get_player(self, player_id: int = 1) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM players WHERE id = ?", (player_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def update_player(self, player_id: int, **kwargs) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            fields = [f"{k} = ?" for k in kwargs.keys()]
            values = list(kwargs.values()) + [player_id]
            cursor.execute(f"UPDATE players SET {', '.join(fields)}, updated_at = CURRENT_TIMESTAMP WHERE id = ?", values)
            conn.commit()
            return cursor.rowcount > 0
    
    def get_player_skills(self, player_id: int = 1) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT s.*, ps.is_unlocked, ps.last_used
                FROM skills s
                JOIN player_skills ps ON s.id = ps.skill_id
                WHERE ps.player_id = ?
                ORDER BY s.unlock_level
            ''', (player_id,))
            return [dict(row) for row in cursor.fetchall()]
    
    def get_chapters(self) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM chapters ORDER BY chapter_number")
            return [dict(row) for row in cursor.fetchall()]
    
    def get_cutscenes_by_chapter(self, chapter_id: int) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM cutscenes 
                WHERE chapter_id = ? 
                ORDER BY scene_order
            ''', (chapter_id,))
            return [dict(row) for row in cursor.fetchall()]
    
    def get_levels(self, chapter_id: int = None) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if chapter_id:
                cursor.execute('''
                    SELECT * FROM levels 
                    WHERE chapter_id = ? 
                    ORDER BY level_number
                ''', (chapter_id,))
            else:
                cursor.execute("SELECT * FROM levels ORDER BY chapter_id, level_number")
            return [dict(row) for row in cursor.fetchall()]
    
    def unlock_skill(self, player_id: int, skill_id: int) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE player_skills 
                SET is_unlocked = 1 
                WHERE player_id = ? AND skill_id = ?
            ''', (player_id, skill_id))
            conn.commit()
            return cursor.rowcount > 0
    
    def add_exp(self, player_id: int, exp_amount: int) -> Dict[str, Any]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM players WHERE id = ?", (player_id,))
            player = dict(cursor.fetchone())
            
            player['exp'] += exp_amount
            leveled_up = False
            
            while player['exp'] >= player['exp_to_next_level']:
                player['exp'] -= player['exp_to_next_level']
                player['level'] += 1
                player['exp_to_next_level'] = int(player['exp_to_next_level'] * 1.5)
                
                player['max_hp'] += 20
                player['max_mp'] += 10
                player['attack'] += 3
                player['defense'] += 2
                player['speed'] += 0.5
                
                player['current_hp'] = player['max_hp']
                player['current_mp'] = player['max_mp']
                
                leveled_up = True
            
            self.update_player(player_id, **player)
            
            return {
                'leveled_up': leveled_up,
                'new_level': player['level'],
                'player': player
            }
    
    def complete_level(self, level_id: int, time: float = None) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM levels WHERE id = ?", (level_id,))
            level = dict(cursor.fetchone())
            
            cursor.execute('''
                UPDATE levels 
                SET is_completed = 1, 
                    best_time = CASE 
                        WHEN best_time IS NULL OR ? < best_time THEN ? 
                        ELSE best_time 
                    END
                WHERE id = ?
            ''', (time, time, level_id))
            
            cursor.execute('''
                UPDATE levels 
                SET is_unlocked = 1 
                WHERE id = ? + 1
            ''', (level_id,))
            
            cursor.execute('''
                UPDATE chapters 
                SET is_unlocked = 1 
                WHERE id = (SELECT chapter_id FROM levels WHERE id = ?) + 1
            ''', (level_id,))
            
            conn.commit()
            return True
    
    def get_game_progress(self, player_id: int = 1) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM game_progress WHERE player_id = ?", (player_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def update_game_progress(self, player_id: int, **kwargs) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            fields = [f"{k} = ?" for k in kwargs.keys()]
            values = list(kwargs.values()) + [player_id]
            cursor.execute(f"UPDATE game_progress SET {', '.join(fields)} WHERE player_id = ?", values)
            conn.commit()
            return cursor.rowcount > 0
    
    def get_all_items(self) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM items")
            return [dict(row) for row in cursor.fetchall()]
    
    def get_item(self, item_id: int) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM items WHERE id = ?", (item_id,))
            row = cursor.fetchone()
            if not row:
                return None
            item = dict(row)
            
            if item['item_type'] == 'equipment':
                cursor.execute("SELECT * FROM equipment WHERE item_id = ?", (item_id,))
                eq_row = cursor.fetchone()
                if eq_row:
                    item.update(dict(eq_row))
            elif item['item_type'] == 'consumable':
                cursor.execute("SELECT * FROM consumables WHERE item_id = ?", (item_id,))
                cons_row = cursor.fetchone()
                if cons_row:
                    item.update(dict(cons_row))
            
            return item
    
    def get_player_inventory(self, player_id: int = 1) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT pi.id as inventory_id, pi.item_id, pi.quantity, pi.slot_index, i.*
                FROM player_inventory pi
                JOIN items i ON pi.item_id = i.id
                WHERE pi.player_id = ?
                ORDER BY pi.slot_index
            ''', (player_id,))
            return [dict(row) for row in cursor.fetchall()]
    
    def add_item_to_inventory(self, player_id: int, item_id: int, quantity: int = 1) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM items WHERE id = ?", (item_id,))
            item = cursor.fetchone()
            if not item:
                return False
            
            item_dict = dict(item)
            stackable = item_dict['stackable']
            max_stack = item_dict['max_stack']
            
            if stackable:
                cursor.execute('''
                    SELECT pi.id, pi.quantity FROM player_inventory pi
                    WHERE pi.player_id = ? AND pi.item_id = ?
                ''', (player_id, item_id))
                existing = cursor.fetchone()
                
                if existing:
                    new_quantity = existing['quantity'] + quantity
                    if new_quantity <= max_stack:
                        cursor.execute('''
                            UPDATE player_inventory SET quantity = ? WHERE id = ?
                        ''', (new_quantity, existing['id']))
                    else:
                        cursor.execute('''
                            UPDATE player_inventory SET quantity = ? WHERE id = ?
                        ''', (max_stack, existing['id']))
                        remaining = new_quantity - max_stack
                        self._add_to_empty_slot(cursor, player_id, item_id, remaining, max_stack)
                else:
                    self._add_to_empty_slot(cursor, player_id, item_id, min(quantity, max_stack), max_stack)
                    remaining = quantity - min(quantity, max_stack)
                    if remaining > 0:
                        self._add_to_empty_slot(cursor, player_id, item_id, remaining, max_stack)
            else:
                for _ in range(quantity):
                    self._add_to_empty_slot(cursor, player_id, item_id, 1, 1)
            
            conn.commit()
            return True
    
    def _add_to_empty_slot(self, cursor, player_id: int, item_id: int, quantity: int, max_stack: int) -> bool:
        cursor.execute('''
            SELECT slot_index FROM player_inventory 
            WHERE player_id = ? 
            ORDER BY slot_index
        ''', (player_id,))
        occupied_slots = set(row['slot_index'] for row in cursor.fetchall())
        
        max_inventory_slots = 40
        slot_index = 0
        for i in range(max_inventory_slots):
            if i not in occupied_slots:
                slot_index = i
                break
        else:
            if occupied_slots:
                slot_index = max(occupied_slots) + 1
            else:
                slot_index = 0
        
        cursor.execute('''
            INSERT INTO player_inventory (player_id, item_id, quantity, slot_index)
            VALUES (?, ?, ?, ?)
        ''', (player_id, item_id, quantity, slot_index))
        return True
    
    def remove_item_from_inventory(self, player_id: int, inventory_id: int, quantity: int = 1) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM player_inventory WHERE id = ? AND player_id = ?
            ''', (inventory_id, player_id))
            item = cursor.fetchone()
            
            if not item:
                return False
            
            if item['quantity'] <= quantity:
                cursor.execute("DELETE FROM player_inventory WHERE id = ?", (inventory_id,))
            else:
                cursor.execute('''
                    UPDATE player_inventory SET quantity = quantity - ? WHERE id = ?
                ''', (quantity, inventory_id))
            
            conn.commit()
            return True
    
    def get_player_equipment(self, player_id: int = 1) -> Dict[str, Optional[Dict[str, Any]]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT pe.slot_type, pe.inventory_item_id, pi.item_id, pi.quantity, i.*, eq.*
                FROM player_equipment pe
                LEFT JOIN player_inventory pi ON pe.inventory_item_id = pi.id
                LEFT JOIN items i ON pi.item_id = i.id
                LEFT JOIN equipment eq ON i.id = eq.item_id
                WHERE pe.player_id = ?
            ''', (player_id,))
            
            equipment = {}
            for row in cursor.fetchall():
                row_dict = dict(row)
                equipment[row_dict['slot_type']] = row_dict if row_dict['item_id'] else None
            
            return equipment
    
    def equip_item(self, player_id: int, inventory_id: int) -> Dict[str, Any]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT pi.*, i.*, eq.slot_type as eq_slot_type
                FROM player_inventory pi
                JOIN items i ON pi.item_id = i.id
                LEFT JOIN equipment eq ON i.id = eq.item_id
                WHERE pi.id = ? AND pi.player_id = ?
            ''', (inventory_id, player_id))
            
            item = cursor.fetchone()
            if not item:
                return {'success': False, 'message': '物品不存在'}
            
            item_dict = dict(item)
            
            if item_dict['item_type'] != 'equipment':
                return {'success': False, 'message': '该物品不能装备'}
            
            base_slot_type = item_dict.get('eq_slot_type', 'weapon')
            
            slot_type = base_slot_type
            if base_slot_type == 'accessory':
                cursor.execute('''
                    SELECT slot_type FROM player_equipment 
                    WHERE player_id = ? AND slot_type IN ('accessory1', 'accessory2')
                    ORDER BY slot_type
                ''', (player_id,))
                
                accessory_slots = cursor.fetchall()
                available_slot = None
                for slot in accessory_slots:
                    cursor.execute('''
                        SELECT inventory_item_id FROM player_equipment 
                        WHERE player_id = ? AND slot_type = ?
                    ''', (player_id, slot['slot_type']))
                    result = cursor.fetchone()
                    if result and result['inventory_item_id'] is None:
                        available_slot = slot['slot_type']
                        break
                
                if available_slot:
                    slot_type = available_slot
                else:
                    slot_type = 'accessory1'
            else:
                slot_type = base_slot_type
            
            cursor.execute('''
                SELECT * FROM player_equipment 
                WHERE player_id = ? AND slot_type = ?
            ''', (player_id, slot_type))
            
            current_eq = cursor.fetchone()
            
            if current_eq and current_eq['inventory_item_id']:
                cursor.execute('''
                    UPDATE player_equipment 
                    SET inventory_item_id = NULL 
                    WHERE player_id = ? AND slot_type = ?
                ''', (player_id, slot_type))
            
            cursor.execute('''
                UPDATE player_equipment 
                SET inventory_item_id = ? 
                WHERE player_id = ? AND slot_type = ?
            ''', (inventory_id, player_id, slot_type))
            
            conn.commit()
            return {'success': True, 'message': '装备成功', 'slot': slot_type}
    
    def unequip_item(self, player_id: int, slot_type: str) -> Dict[str, Any]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM player_equipment 
                WHERE player_id = ? AND slot_type = ?
            ''', (player_id, slot_type))
            
            current_eq = cursor.fetchone()
            
            if not current_eq or not current_eq['inventory_item_id']:
                return {'success': False, 'message': '该槽位没有装备'}
            
            cursor.execute('''
                UPDATE player_equipment 
                SET inventory_item_id = NULL 
                WHERE player_id = ? AND slot_type = ?
            ''', (player_id, slot_type))
            
            conn.commit()
            return {'success': True, 'message': '卸下成功'}
    
    def get_player_storage(self, player_id: int = 1) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT ps.id as storage_id, ps.item_id, ps.quantity, ps.slot_index, i.*
                FROM player_storage ps
                JOIN items i ON ps.item_id = i.id
                WHERE ps.player_id = ?
                ORDER BY ps.slot_index
            ''', (player_id,))
            return [dict(row) for row in cursor.fetchall()]
    
    def add_item_to_storage(self, player_id: int, item_id: int, quantity: int = 1) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM items WHERE id = ?", (item_id,))
            item = cursor.fetchone()
            if not item:
                return False
            
            item_dict = dict(item)
            stackable = item_dict['stackable']
            max_stack = item_dict['max_stack']
            
            if stackable:
                cursor.execute('''
                    SELECT ps.id, ps.quantity FROM player_storage ps
                    WHERE ps.player_id = ? AND ps.item_id = ?
                ''', (player_id, item_id))
                existing = cursor.fetchone()
                
                if existing:
                    new_quantity = existing['quantity'] + quantity
                    if new_quantity <= max_stack:
                        cursor.execute('''
                            UPDATE player_storage SET quantity = ? WHERE id = ?
                        ''', (new_quantity, existing['id']))
                    else:
                        cursor.execute('''
                            UPDATE player_storage SET quantity = ? WHERE id = ?
                        ''', (max_stack, existing['id']))
                        remaining = new_quantity - max_stack
                        self._add_to_storage_empty_slot(cursor, player_id, item_id, remaining, max_stack)
                else:
                    self._add_to_storage_empty_slot(cursor, player_id, item_id, min(quantity, max_stack), max_stack)
                    remaining = quantity - min(quantity, max_stack)
                    if remaining > 0:
                        self._add_to_storage_empty_slot(cursor, player_id, item_id, remaining, max_stack)
            else:
                for _ in range(quantity):
                    self._add_to_storage_empty_slot(cursor, player_id, item_id, 1, 1)
            
            conn.commit()
            return True
    
    def _add_to_storage_empty_slot(self, cursor, player_id: int, item_id: int, quantity: int, max_stack: int) -> bool:
        cursor.execute('''
            SELECT slot_index FROM player_storage 
            WHERE player_id = ? 
            ORDER BY slot_index
        ''', (player_id,))
        occupied_slots = set(row['slot_index'] for row in cursor.fetchall())
        
        max_storage_slots = 80
        slot_index = 0
        for i in range(max_storage_slots):
            if i not in occupied_slots:
                slot_index = i
                break
        else:
            if occupied_slots:
                slot_index = max(occupied_slots) + 1
            else:
                slot_index = 0
        
        cursor.execute('''
            INSERT INTO player_storage (player_id, item_id, quantity, slot_index)
            VALUES (?, ?, ?, ?)
        ''', (player_id, item_id, quantity, slot_index))
        return True
    
    def remove_item_from_storage(self, player_id: int, storage_id: int, quantity: int = 1) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM player_storage WHERE id = ? AND player_id = ?
            ''', (storage_id, player_id))
            item = cursor.fetchone()
            
            if not item:
                return False
            
            if item['quantity'] <= quantity:
                cursor.execute("DELETE FROM player_storage WHERE id = ?", (storage_id,))
            else:
                cursor.execute('''
                    UPDATE player_storage SET quantity = quantity - ? WHERE id = ?
                ''', (quantity, storage_id))
            
            conn.commit()
            return True
    
    def get_enemy_drops(self, enemy_id: int) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT ed.*, i.name, i.item_type, i.rarity
                FROM enemy_drops ed
                JOIN items i ON ed.item_id = i.id
                WHERE ed.enemy_id = ?
            ''', (enemy_id,))
            return [dict(row) for row in cursor.fetchall()]
    
    def move_to_storage(self, player_id: int, inventory_id: int, quantity: int = 1) -> Dict[str, Any]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT pi.*, i.* FROM player_inventory pi
                JOIN items i ON pi.item_id = i.id
                WHERE pi.id = ? AND pi.player_id = ?
            ''', (inventory_id, player_id))
            
            inv_item = cursor.fetchone()
            if not inv_item:
                return {'success': False, 'message': '物品不存在'}
            
            inv_item_dict = dict(inv_item)
            item_id = inv_item_dict['item_id']
            available_qty = inv_item_dict['quantity']
            
            if available_qty < quantity:
                return {'success': False, 'message': '数量不足'}
            
            cursor.execute('''
                SELECT COUNT(*) as count FROM player_storage
                WHERE player_id = ?
            ''', (player_id,))
            storage_count = cursor.fetchone()['count']
            if storage_count >= 80:
                return {'success': False, 'message': '仓库已满'}
            
            if available_qty == quantity:
                self.remove_item_from_inventory(player_id, inventory_id, quantity)
                self.add_item_to_storage(player_id, item_id, quantity)
            else:
                cursor.execute('''
                    UPDATE player_inventory SET quantity = quantity - ?
                    WHERE id = ? AND player_id = ?
                ''', (quantity, inventory_id, player_id))
                self.add_item_to_storage(player_id, item_id, quantity)
            
            conn.commit()
            return {'success': True, 'message': f'已存入 {quantity} 个物品'}
    
    def move_from_storage(self, player_id: int, storage_id: int, quantity: int = 1) -> Dict[str, Any]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT ps.*, i.* FROM player_storage ps
                JOIN items i ON ps.item_id = i.id
                WHERE ps.id = ? AND ps.player_id = ?
            ''', (storage_id, player_id))
            
            storage_item = cursor.fetchone()
            if not storage_item:
                return {'success': False, 'message': '物品不存在'}
            
            storage_item_dict = dict(storage_item)
            item_id = storage_item_dict['item_id']
            available_qty = storage_item_dict['quantity']
            
            if available_qty < quantity:
                return {'success': False, 'message': '数量不足'}
            
            cursor.execute('''
                SELECT COUNT(*) as count FROM player_inventory
                WHERE player_id = ?
            ''', (player_id,))
            inv_count = cursor.fetchone()['count']
            if inv_count >= 40:
                return {'success': False, 'message': '背包已满'}
            
            if available_qty == quantity:
                self.remove_item_from_storage(player_id, storage_id, quantity)
                self.add_item_to_inventory(player_id, item_id, quantity)
            else:
                cursor.execute('''
                    UPDATE player_storage SET quantity = quantity - ?
                    WHERE id = ? AND player_id = ?
                ''', (quantity, storage_id, player_id))
                self.add_item_to_inventory(player_id, item_id, quantity)
            
            conn.commit()
            return {'success': True, 'message': f'已取出 {quantity} 个物品'}
