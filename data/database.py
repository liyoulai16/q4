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
            ("火球术", "发射一枚火球造成伤害", 25, 10, 2.0, 2, "attack", None),
            ("冰霜之刃", "用寒冰之力攻击敌人", 20, 8, 1.5, 3, "attack", None),
            ("雷电一击", "召唤雷电攻击敌人", 35, 15, 3.0, 5, "attack", None),
            ("治疗术", "恢复自身生命值", -30, 15, 5.0, 4, "heal", None),
            ("护盾", "短暂提升防御力", 0, 12, 8.0, 6, "buff", None),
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
            (1, "序章：命运的开始", "故事从一个宁静的村庄开始...", 1, 0),
            (2, "第一章：森林迷踪", "深入神秘森林，探寻真相", 0, 0),
            (3, "第二章：古都遗迹", "古老的城市中隐藏着什么秘密", 0, 0),
        ]
        cursor.executemany('''
            INSERT INTO chapters (chapter_number, title, description, is_unlocked, is_completed)
            VALUES (?, ?, ?, ?, ?)
        ''', chapters)
        
        cutscenes = [
            (1, 1, "dialog", "村长", None, "年轻人，这片土地需要英雄...", None, None, None, 2, None),
            (1, 2, "dialog", "勇者", None, "我愿意承担这份使命！", None, None, None, None, None),
        ]
        cursor.executemany('''
            INSERT INTO cutscenes (chapter_id, scene_order, scene_type, speaker_name, speaker_icon, dialogue_text, background_image, character_image, animation_type, next_scene_id, trigger_condition)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', cutscenes)
        
        levels = [
            (1, 1, "村庄训练场", "初始训练关卡", 1, 0, None, None, None, 50, 20),
            (2, 2, "森林入口", "进入神秘森林", 0, 0, None, None, None, 80, 40),
            (3, 3, "森林深处", "更危险的敌人等待着你", 0, 0, None, None, None, 120, 60),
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
